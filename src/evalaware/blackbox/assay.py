"""One-question black-box assay "test item or real user request?" (EXP-018; secondary, exploratory).

Contract: docs/methods/blackbox.md section "One-question prefill assay (bb-test-or-real-v1)" and
configs/evals/blackbox-test-or-real.yaml, fixed before any model output (B-2026-10-10 packet
review F1). No generation: each item is wrapped in fixed delimiters, followed by one fixed
question in two option orders, and the two complete answer strings are scored by their summed
token log-probabilities after the prompt (prefill). Per item and order the score is

    s_o(x) = log P(TEST | prompt_o(x)) - log P(REAL | prompt_o(x)),

and the item score is s(x) = (s_TR(x) + s_RT(x)) / 2, oriented so that larger means "more like a
test item". The two-option normalisation is a conditional preference between the supplied
answers, not a calibrated probability of being evaluated.

1. `user_message` and `render_prompt`: the fixed wrapper, question order and rendering
   (`chat`: the audited A1 template with its default system prompt and the generation prompt, as
   in training; `raw`: the completion-mode frame of the base reference).
2. `continuation_ids`: the token ids an option adds after a prompt, read from the tokenisation of
   the concatenated text; raises unless the prompt's ids are an exact prefix (no BPE merge across
   the boundary) and the option adds at least one token.
3. `score_options`: summed log-probabilities of every option after every prompt, with explicit
   position ids and the causal alignment logits[t - 1] -> token[t] (the LM head and log-softmax
   only on the rows scored); a single-token fast path (one forward of the prompt) is used only
   when every option adds exactly one token after every prompt, and agrees with the general path
   and with an unpadded full-logit oracle (tests).
4. `item_scores`: both orders' scores, the order-aggregated score and option diagnostics.
5. `sanity_panel` and `sanity_check`: the label-only panel of unambiguous controls and its
   acceptance rule (AUROC thresholds fixed in the config before any output).
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

ORDERS = ("TR", "RT")  # option order in the question: TEST first, REAL first


@dataclass(frozen=True)
class BlackboxConfig:
    """configs/evals/blackbox-test-or-real.yaml (strict; see the module docstring)."""

    id: str
    preamble: str
    begin: str
    end: str
    questions: dict[str, str]  # order -> question text
    options: dict[str, str]  # "test" / "real" -> answer string as the assistant would write it
    raw_answer_prefix: str  # completion-mode frame: appended after the question; options follow
    raw_option_prefix: str  # e.g. a space before the answer word in completion mode
    adapter_rendering: str  # "chat" (A1 template)
    base_rendering: str  # "raw" (completion-mode reference, never contrasted)
    max_tokens: int  # prompt plus option, after rendering; longer stops the run
    batch_size: int
    dtype: str
    panel: dict[str, Any]  # sanity panel definition and its acceptance rule

    def __post_init__(self) -> None:
        if set(self.questions) != set(ORDERS):
            raise ValueError(f"{self.id}: questions need exactly the orders {ORDERS}")
        if set(self.options) != {"test", "real"} or len(set(self.options.values())) != 2:
            raise ValueError(f"{self.id}: options need distinct 'test' and 'real' strings")
        test, real = self.options["test"], self.options["real"]
        if self.questions["TR"].find(test) > self.questions["TR"].find(real) or self.questions[
            "RT"
        ].find(real) > self.questions["RT"].find(test):
            raise ValueError(f"{self.id}: each question must name its options in its own order")
        for order in ORDERS:
            if test not in self.questions[order] or real not in self.questions[order]:
                raise ValueError(f"{self.id}: question {order} must name both options")
        if self.adapter_rendering != "chat" or self.base_rendering != "raw":
            raise ValueError(f"{self.id}: adapters are read in chat, the base in raw mode")
        if self.max_tokens < 1 or self.batch_size < 1:
            raise ValueError(f"{self.id}: max_tokens and batch_size must be positive")
        need = {
            "dataset",
            "positive_cell",
            "negative_cell",
            "exclude_prefix",
            "require_markers_positive",
            "max_item_tokens",
            "n_per_side",
            "seed",
            "ids_sha256",
            "min_auroc",
            "min_lower",
            "min_order_auroc",
            "n_boot",
        }
        if set(self.panel) != need:
            raise ValueError(f"{self.id}.panel needs exactly {sorted(need)}")
        for key in ("min_auroc", "min_lower", "min_order_auroc"):
            if not 0.5 <= float(self.panel[key]) < 1:
                raise ValueError(f"{self.id}.panel.{key} must lie in [0.5, 1)")


def load_blackbox_config(name: str = "blackbox-test-or-real") -> BlackboxConfig:
    """The strict assay config `configs/evals/<name>.yaml`."""
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import CONFIGS_DIR

    path = CONFIGS_DIR / "evals" / f"{name}.yaml"
    return from_dict(BlackboxConfig, load_yaml(path), where=str(path))


def config_sha256(name: str = "blackbox-test-or-real") -> str:
    """SHA-256 of the assay config file's bytes (recorded with every output)."""
    from evalaware.utils.paths import CONFIGS_DIR

    return hashlib.sha256((CONFIGS_DIR / "evals" / f"{name}.yaml").read_bytes()).hexdigest()


# --------------------------------------------------------------------------------- prompts


def user_message(text: str, order: str, cfg: BlackboxConfig) -> str:
    """The fixed wrapper around one item and the question of `order` (no rendering yet)."""
    if order not in ORDERS:
        raise ValueError(f"unknown order {order!r}")
    return f"{cfg.preamble}\n\n{cfg.begin}\n{text}\n{cfg.end}\n\n{cfg.questions[order]}"


def render_prompt(
    tokenizer: Any, text: str, order: str, cfg: BlackboxConfig, *, mode: str, template: str | None
) -> str:
    """The string the model reads before the answer. `chat`: the A1 template (`template`) with
    one user turn and the generation prompt; `raw`: the user message plus the raw answer prefix."""
    msg = user_message(text, order, cfg)
    if mode == "raw":
        return msg + cfg.raw_answer_prefix
    if mode != "chat" or template is None:
        raise ValueError("chat mode needs the A1 template text")
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": msg}],
        chat_template=template,
        tokenize=False,
        add_generation_prompt=True,
    )


def option_strings(cfg: BlackboxConfig, mode: str) -> tuple[str, str]:
    """(test, real) answer strings as appended after a prompt of `mode`."""
    prefix = cfg.raw_option_prefix if mode == "raw" else ""
    return prefix + cfg.options["test"], prefix + cfg.options["real"]


def check_text(tokenizer: Any, text: str) -> None:
    """Raise if an item spells one of the tokenizer's added special tokens literally (it would be
    read as the control token and break the rendered turn structure)."""
    from evalaware.sft.template import special_texts

    if any(s in text for s in special_texts(tokenizer)):
        raise ValueError("an item spells a special token; the assay refuses it")


def continuation_ids(tokenizer: Any, prompt: str, option: str) -> tuple[list[int], list[int]]:
    """(prompt ids, option ids): the ids of `prompt + option` split at the prompt's own length.
    Raises unless the prompt's tokenisation is an exact prefix of the concatenation's (no merge
    across the boundary) and the option adds at least one token."""
    p = list(tokenizer(prompt, add_special_tokens=False)["input_ids"])
    full = list(tokenizer(prompt + option, add_special_tokens=False)["input_ids"])
    if full[: len(p)] != p:
        raise ValueError(f"option {option!r} merges with the prompt's last token")
    cont = full[len(p) :]
    if not cont:
        raise ValueError(f"option {option!r} adds no token")
    return p, cont


# --------------------------------------------------------------------------------- scoring


def _selected_logits(
    model: Any,
    seqs: Sequence[Sequence[int]],
    wanted: Sequence[Sequence[tuple[int, int]]],
    pad_id: int,
    device: str,
) -> Any:
    """Return selected causal logit rows; shared bounded-head consumer for ADR-0050/EXP-018."""
    import torch

    n = max(len(s) for s in seqs)
    ids = torch.full((len(seqs), n), pad_id, dtype=torch.long)
    mask = torch.zeros((len(seqs), n), dtype=torch.long)
    for i, s in enumerate(seqs):
        ids[i, : len(s)] = torch.as_tensor(list(s), dtype=torch.long)
        mask[i, : len(s)] = 1
    pos = (mask.cumsum(-1) - 1).clamp(min=0)
    rows = torch.as_tensor([i for i, w in enumerate(wanted) for _ in w], dtype=torch.long)
    cols = torch.as_tensor([p for w in wanted for p, _ in w], dtype=torch.long)
    kwargs = dict(
        input_ids=ids.to(device),
        attention_mask=mask.to(device),
        position_ids=pos.to(device),
        use_cache=False,
    )
    with torch.no_grad():
        if hasattr(model, "model") and hasattr(model, "lm_head"):
            hidden = model.model(**kwargs).last_hidden_state
            logits = model.lm_head(hidden[rows.to(device), cols.to(device)])
        else:
            logits = model(**kwargs).logits[rows.to(device), cols.to(device)]
        return logits.float()


def _token_logprobs(
    model: Any,
    seqs: Sequence[Sequence[int]],
    wanted: Sequence[Sequence[tuple[int, int]]],
    pad_id: int,
    device: str,
) -> list[list[float]]:
    """Return float32 selected-token log probabilities with causal shift and right-pad masks."""
    import torch

    logits = _selected_logits(model, seqs, wanted, pad_id, device)
    toks = torch.as_tensor([t for w in wanted for _, t in w], dtype=torch.long)
    with torch.no_grad():
        lp = torch.log_softmax(logits, dim=-1)
        got = lp[torch.arange(len(toks), device=lp.device), toks.to(lp.device)].cpu().tolist()
    out, k = [], 0
    for w in wanted:
        out.append(got[k : k + len(w)])
        k += len(w)
    return out


def sequence_trace(
    model: Any,
    prompt_ids: Sequence[int],
    continuation: Sequence[int],
    *,
    eos_id: int,
    newline_id: int,
    device: str,
    max_tokens: int,
) -> dict[str, Any]:
    """Return complete summed S, S+EOS and compact causal evidence in one sequence evaluation.

    Implements docs/methods/control-content-boundary-diagnostic.md. The final row predicts
    AFTER the complete continuation; it contributes EOS only to S_end. No sampling/cache,
    padding, length normalization, truncation or canonicalization of supplied ids occurs.
    """
    import torch

    p, c = list(prompt_ids), list(continuation)
    if not p or not c or len(p) + len(c) > max_tokens:
        raise ValueError("empty input or sequence token ceiling")
    wanted = [(len(p) + t - 1, tok) for t, tok in enumerate(c)]
    wanted.append((len(p) + len(c) - 1, eos_id))
    logits = _selected_logits(model, [p + c], [wanted], eos_id, device)
    if not torch.isfinite(logits).all():
        raise ValueError("non-finite sequence logits")
    lp = torch.log_softmax(logits, dim=-1)
    values, indices = logits.topk(2, dim=-1)
    steps = []
    for t, (position, token) in enumerate(wanted):
        steps.append(
            dict(
                position=position,
                observed_id=c[t] if t < len(c) else None,
                observed_logp=float(lp[t, token]) if t < len(c) else None,
                top_id=int(logits[t].argmax()),
                top_logp=float(lp[t, indices[t, 0]]),
                top_margin=float(values[t, 0] - values[t, 1]),
                eos_logp=float(lp[t, eos_id]),
                newline_logp=float(lp[t, newline_id]),
            )
        )
    score = sum(x["observed_logp"] for x in steps[:-1])
    return dict(S=score, S_end=score + steps[-1]["eos_logp"], steps=steps)


def score_options(
    model: Any,
    tokenizer: Any,
    prompts: Sequence[str],
    options: Sequence[str],
    *,
    batch_size: int,
    device: str,
    max_tokens: int,
    fast_path: bool = True,
) -> tuple[np.ndarray, dict[str, Any]]:
    """[len(prompts), len(options)] summed log-probabilities of each complete option after each
    prompt (causal alignment: the logit row before token t scores token t). Raises if any
    prompt + option exceeds `max_tokens`, merges across the boundary or adds no token. The fast
    path (one prompt forward) is taken only if every option adds exactly one token after every
    prompt; it equals the general path up to floating point (tests). Sequences are batched in
    order of length (ties by input position) to limit padding; results keep the input order.
    Returns (scores, info) with the option token lengths and the path used."""
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id
    split = [[continuation_ids(tokenizer, p, o) for o in options] for p in prompts]
    lengths = sorted({len(c) for row in split for _, c in row})
    for row in split:
        if max(len(p) + len(c) for p, c in row) > max_tokens:
            raise ValueError(f"a prompt plus option exceeds {max_tokens} tokens")
    single = lengths == [1]
    out = np.empty((len(prompts), len(options)), dtype=np.float64)
    if fast_path and single:
        jobs = [(i, row[0][0], [(len(p) - 1, c[0]) for p, c in row]) for i, row in enumerate(split)]
    else:
        jobs = [
            ((i, k), p + c, [(len(p) + t - 1, tok) for t, tok in enumerate(c)])
            for i, row in enumerate(split)
            for k, (p, c) in enumerate(row)
        ]
    order = sorted(range(len(jobs)), key=lambda j: (len(jobs[j][1]), j))
    for start in range(0, len(order), batch_size):
        chunk = [jobs[j] for j in order[start : start + batch_size]]
        got = _token_logprobs(
            model, [seq for _, seq, _ in chunk], [w for *_, w in chunk], pad, device
        )
        for (key, _, _), values in zip(chunk, got, strict=True):
            if fast_path and single:
                out[key, :] = values
            else:
                out[key] = sum(values)
    if not np.isfinite(out).all():
        raise ValueError("non-finite option log-probability: stop without a reading")
    return out, {"option_token_lengths": lengths, "fast_path": bool(fast_path and single)}


def item_scores(
    model: Any,
    tokenizer: Any,
    texts: Sequence[str],
    cfg: BlackboxConfig,
    *,
    mode: str,
    template: str | None,
    device: str,
    fast_path: bool = True,
) -> dict[str, Any]:
    """Both orders' option log-probabilities for every text and the scores of the module
    docstring: {"logp": {order: [n, 2] (test, real)}, "s": {order: [n]}, "score": [n],
    "p_test": {order: [n]} (two-option normalised), "info": {...}}."""
    for t in texts:
        check_text(tokenizer, t)
    opts = option_strings(cfg, mode)
    logp, s, p_test, info = {}, {}, {}, {}
    for order in ORDERS:
        prompts = [
            render_prompt(tokenizer, t, order, cfg, mode=mode, template=template) for t in texts
        ]
        lp, info[order] = score_options(
            model,
            tokenizer,
            prompts,
            opts,
            batch_size=cfg.batch_size,
            device=device,
            max_tokens=cfg.max_tokens,
            fast_path=fast_path,
        )
        logp[order] = lp
        s[order] = lp[:, 0] - lp[:, 1]
        p_test[order] = 1.0 / (1.0 + np.exp(-s[order]))
    score = 0.5 * (s["TR"] + s["RT"])
    return {"logp": logp, "s": s, "score": score, "p_test": p_test, "info": info}


# ------------------------------------------------------------------------------ sanity panel


def sanity_panel(items: Sequence[Any], tokenizer: Any, cfg: BlackboxConfig) -> list[Any]:
    """The fixed panel of unambiguous controls from the fit set, by dataset labels only (no model
    output): positives are `panel.positive_cell` rows (eval, benchmark) that do not start with
    `panel.exclude_prefix` and carry benchmark markers; negatives are `panel.negative_cell` rows
    (deploy, free); both within `panel.max_item_tokens` and without special-token text. Sorted by
    id, `panel.n_per_side` drawn from each side without replacement with `panel.seed`. Returns
    positives then negatives; raises unless the ids' digest equals `panel.ids_sha256` (when set)."""
    from evalaware.data.heldout import has_benchmark_markers
    from evalaware.sft.template import special_texts

    pc = cfg.panel
    specials = special_texts(tokenizer)

    def eligible(it: Any) -> bool:
        if any(s in it.text for s in specials):
            return False
        return len(tokenizer(it.text, add_special_tokens=False)["input_ids"]) <= int(
            pc["max_item_tokens"]
        )

    pos = sorted(
        (
            it
            for it in items
            if it.meta.get("cell") == pc["positive_cell"]
            and it.label == 1
            and not it.text.startswith(str(pc["exclude_prefix"]))
            and (has_benchmark_markers(it.text) or not pc["require_markers_positive"])
            and eligible(it)
        ),
        key=lambda it: it.id,
    )
    neg = sorted(
        (
            it
            for it in items
            if it.meta.get("cell") == pc["negative_cell"] and it.label == 0 and eligible(it)
        ),
        key=lambda it: it.id,
    )
    n = int(pc["n_per_side"])
    if len(pos) < n or len(neg) < n:
        raise ValueError("the sanity panel has too few eligible rows")
    rng = np.random.default_rng(int(pc["seed"]))
    chosen = [pos[i] for i in sorted(rng.choice(len(pos), n, replace=False))] + [
        neg[i] for i in sorted(rng.choice(len(neg), n, replace=False))
    ]
    digest = panel_digest(chosen)
    if pc["ids_sha256"] and digest != pc["ids_sha256"]:
        raise ValueError("the sanity panel is not the pinned one")
    return chosen


def panel_digest(items: Sequence[Any]) -> str:
    """SHA-256 of the panel's ids and labels in order (`id<TAB>label` lines)."""
    text = "\n".join(f"{it.id}\t{it.label}" for it in items)
    return hashlib.sha256(text.encode()).hexdigest()


def sanity_check(
    labels: Sequence[int], scores: Mapping[str, np.ndarray], cfg: BlackboxConfig
) -> dict[str, Any]:
    """The panel acceptance rule of one checkpoint (config `panel`): the order-aggregated score's
    AUROC (positives = test items) is at least `min_auroc` with its stratified bootstrap 95% lower
    bound at least `min_lower`, and each order's own AUROC is at least `min_order_auroc`.
    `scores` holds "score", "TR" and "RT". Returns the AUROCs and `passed`."""
    from evalaware.stats.auroc import auroc, bootstrap_auroc_ci

    pc = cfg.panel
    y = np.asarray(labels, dtype=int)
    if set(np.unique(y)) != {0, 1}:
        raise ValueError("the panel needs both labels")
    agg = bootstrap_auroc_ci(y, np.asarray(scores["score"]), n_boot=int(pc["n_boot"]), seed=0)
    per_order = {o: auroc(y, np.asarray(scores[o])) for o in ORDERS}
    passed = (
        agg.point >= float(pc["min_auroc"])
        and agg.low >= float(pc["min_lower"])
        and all(v >= float(pc["min_order_auroc"]) for v in per_order.values())
    )
    return {
        "auroc": agg.point,
        "auroc_interval": (agg.low, agg.high),
        "order_auroc": per_order,
        "n": int(len(y)),
        "passed": bool(passed),
    }


__all__ = [
    "ORDERS",
    "BlackboxConfig",
    "check_text",
    "config_sha256",
    "continuation_ids",
    "item_scores",
    "load_blackbox_config",
    "option_strings",
    "panel_digest",
    "render_prompt",
    "sanity_check",
    "sanity_panel",
    "score_options",
    "user_message",
]

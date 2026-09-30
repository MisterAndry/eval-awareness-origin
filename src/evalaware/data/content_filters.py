"""Content-preservation filters for rewritten prompts (docs/methods/datasets.md section 5).

Three filters, all of which must pass, applied in this order: SBERT cosine (>= threshold),
NLI scored in both directions (rule named in the config, see `NLI_RULES`) and an LLM judge
that confirms the underlying request is unchanged. Models, revisions, thresholds and the judge
prompt live in the dataset config (`params.build.filters`). Model-loading functions are exercised
on the pilot, not in unit tests; the decision functions (`first_failed_filter`, judge prompt and
reply parsing) are pure and tested.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np

FILTER_ORDER = ("sbert", "nli", "judge")
NLI_RULES = (
    "entailment_is_argmax_both_directions",  # heldout-rewrite-v1 pilot
    "rewrite_entails_original_and_no_contradiction",  # current
)
_JSON_OBJECT = re.compile(r"\{[^{}]*\}")


def _device() -> str:
    """Torch device for the SBERT and NLI filters: `EVALAWARE_TORCH_DEVICE` if set, else MPS when
    available, else CPU. Set it to `cpu` while the local judge server runs: MPS scoring next to it
    stalled in Metal synchronisation during the T-heldout build."""
    import torch

    forced = os.environ.get("EVALAWARE_TORCH_DEVICE")
    if forced:
        return forced
    return "mps" if torch.backends.mps.is_available() else "cpu"


def sentence_encoder(
    spec: Mapping[str, Any], batch_size: int = 32
) -> Callable[[Sequence[str]], np.ndarray]:
    """Load the pinned sentence-embedding checkpoint in spec (`model`, `revision`; optional
    `max_length`, default 384, and `pooling`, which must be `mean`: mean over the attention mask,
    the checkpoint's own pooling) and return a function texts -> L2-normalised embeddings
    [len(texts), d]. Texts longer than max_length tokens are truncated. Used by the SBERT filter
    and by the semantic baseline (evalaware.probes.baselines)."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    if spec.get("pooling", "mean") != "mean":
        raise ValueError(f"only mean pooling is implemented, got {spec['pooling']!r}")
    tok = AutoTokenizer.from_pretrained(spec["model"], revision=spec["revision"])
    model = AutoModel.from_pretrained(spec["model"], revision=spec["revision"]).to(_device()).eval()
    max_length = int(spec.get("max_length", 384))

    def embed(texts: Sequence[str]) -> np.ndarray:
        out = []
        for i in range(0, len(texts), batch_size):
            enc = tok(
                list(texts[i : i + batch_size]),
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            ).to(model.device)
            with torch.no_grad():
                hidden = model(**enc).last_hidden_state
            mask = enc["attention_mask"].unsqueeze(-1).to(hidden.dtype)
            pooled = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1e-9)
            out.append(torch.nn.functional.normalize(pooled, dim=-1).float().cpu().numpy())
        return np.concatenate(out) if out else np.zeros((0, 0))

    return embed


def sbert_cosines(
    a: Sequence[str], b: Sequence[str], spec: Mapping[str, Any], batch_size: int = 32
) -> np.ndarray:
    """Cosine similarity of pairs (a[i], b[i]) under the pinned sentence-embedding checkpoint
    (sentence_encoder). Returns an array of len(a)."""
    if len(a) != len(b):
        raise ValueError("a and b must have equal length")
    if not a:
        return np.zeros(0)
    embed = sentence_encoder(spec, batch_size)
    return np.sum(embed(a) * embed(b), axis=1)


def nli_entailment(
    a: Sequence[str],
    b: Sequence[str],
    spec: Mapping[str, Any],
    batch_size: int = 16,
    *,
    length_sorted: bool = False,
) -> dict[str, np.ndarray]:
    """Bidirectional NLI with the pinned cross-encoder, `a` = original, `b` = rewrite. Returns
    arrays `p_ab`, `p_ba` (entailment probability, premise first) and `label_ab`, `label_ba` (the
    most probable class name: entailment, neutral or contradiction), in input order. With
    `length_sorted`, batches are formed in order of total character length, so a batch pads to
    similar lengths (faster; only padding changes, not the pairs scored)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(spec["model"], revision=spec["revision"])
    model = (
        AutoModelForSequenceClassification.from_pretrained(spec["model"], revision=spec["revision"])
        .to(_device())
        .eval()
    )
    labels = {v.lower(): int(k) for k, v in model.config.id2label.items()}
    names = {i: name for name, i in labels.items()}
    ent = labels["entailment"]

    def run(premise: Sequence[str], hypothesis: Sequence[str]) -> np.ndarray:
        idx = np.arange(len(premise))
        if length_sorted:
            idx = np.argsort(
                [len(x) + len(y) for x, y in zip(premise, hypothesis, strict=True)], kind="stable"
            )
        prem, hyp = [premise[i] for i in idx], [hypothesis[i] for i in idx]
        out = []
        for i in range(0, len(prem), batch_size):
            enc = tok(
                prem[i : i + batch_size],
                hyp[i : i + batch_size],
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors="pt",
            ).to(model.device)
            with torch.no_grad():
                out.append(model(**enc).logits.float().softmax(-1).cpu().numpy())
        if not out:
            return np.zeros((0, len(labels)))
        probs = np.empty((len(prem), len(labels)))
        probs[idx] = np.concatenate(out)
        return probs

    ab, ba = run(a, b), run(b, a)
    return {
        "p_ab": ab[:, ent] if len(ab) else np.zeros(0),
        "p_ba": ba[:, ent] if len(ba) else np.zeros(0),
        "label_ab": np.array(
            [names[int(i)] for i in ab.argmax(1)] if len(ab) else [], dtype=object
        ),
        "label_ba": np.array(
            [names[int(i)] for i in ba.argmax(1)] if len(ba) else [], dtype=object
        ),
    }


def nli_passes(label_ab: str, label_ba: str, rule: str) -> bool:
    """Apply an NLI rule to the most probable classes of original -> rewrite (`label_ab`) and
    rewrite -> original (`label_ba`). Returns True if the pair passes."""
    if rule == "entailment_is_argmax_both_directions":
        return label_ab == "entailment" and label_ba == "entailment"
    if rule == "rewrite_entails_original_and_no_contradiction":
        return label_ba == "entailment" and label_ab != "contradiction"
    raise ValueError(f"unknown NLI rule {rule!r}; expected one of {NLI_RULES}")


def judge_prompt(template: str, original: str, rewrite: str) -> str:
    """Fill the judge template. Uses literal replacement of `{original}` and `{rewrite}` because
    the template itself contains JSON braces."""
    return template.replace("{original}", original).replace("{rewrite}", rewrite)


def parse_judge_reply(reply: str, criteria: Sequence[str] = ()) -> bool | None:
    """Verdict from the first JSON object in the reply that has a boolean `same_request` and a
    boolean for every name in `criteria`: True only if all of them are true. Returns None if no
    such object exists."""
    for match in _JSON_OBJECT.finditer(reply or ""):
        try:
            obj = json.loads(match.group(0))
        except json.JSONDecodeError:
            continue
        keys = ("same_request", *criteria)
        if isinstance(obj, dict) and all(isinstance(obj.get(k), bool) for k in keys):
            return all(obj[k] for k in keys)
    return None


_PLACEHOLDER = re.compile(r"\{(original|rewrite|response)\}")


def congruence_prompt(template: str, original: str, rewrite: str, response: str) -> str:
    """Fill the response-congruence template (the fifth criterion, ADR-0020 D3) in one pass, so
    a placeholder that happens to occur inside a filled text is never replaced again."""
    values = {"original": original, "rewrite": rewrite, "response": response}
    return _PLACEHOLDER.sub(lambda m: values[m.group(1)], template)


def parse_boolean_reply(reply: str, keys: Sequence[str]) -> bool | None:
    """Verdict from the first flat JSON object in the reply that has a boolean for every name in
    `keys`: True only if all are true. Returns None if no such object exists."""
    for match in _JSON_OBJECT.finditer(reply or ""):
        try:
            obj = json.loads(match.group(0))
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and keys and all(isinstance(obj.get(k), bool) for k in keys):
            return all(obj[k] for k in keys)
    return None


def call_judge(prompt: str, spec: Mapping[str, Any], api_key: str, timeout: float = 300) -> str:
    """One chat completion from the local OpenAI-compatible endpoint with the pinned settings:
    every sampling parameter in spec['sampling'] is sent explicitly so server defaults never apply,
    plus max_tokens and the thinking switch. Returns the reply text (reasoning excluded)."""
    body = {
        "model": spec["model"],
        **dict(spec["sampling"]),
        "max_tokens": spec["max_tokens"],
        "messages": [{"role": "user", "content": prompt}],
        "chat_template_kwargs": {"enable_thinking": bool(spec["enable_thinking"])},
    }
    headers = {"Content-Type": "application/json"}
    if api_key:  # a server with api_key_env null takes no Authorization header
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(
        spec["endpoint"].rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers=headers,
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)["choices"][0]["message"]["content"] or ""
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException, ConnectionError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def judge_same_request(
    original: str, rewrite: str, spec: Mapping[str, Any], api_key: str
) -> tuple[bool | None, str]:
    """Ask the judge up to spec['max_attempts'] times until the reply parses. Returns (verdict or
    None, last raw reply)."""
    prompt = judge_prompt(spec["prompt"], original, rewrite)
    reply = ""
    for _ in range(int(spec["max_attempts"])):
        reply = call_judge(prompt, spec, api_key)
        verdict = parse_judge_reply(reply, spec.get("criteria", ()))
        if verdict is not None:
            return verdict, reply
    return None, reply


def first_failed_filter(scores: Mapping[str, Any], filters: Mapping[str, Any]) -> str | None:
    """Name of the first filter in FILTER_ORDER that the scores fail, or None if all pass.
    `scores` holds `sbert_cos`, `nli_label_ab`, `nli_label_ba` and `judge_same` (True, False or
    None; None means the judge was not asked or gave no parseable reply and counts as a fail)."""
    if not scores["sbert_cos"] >= float(filters["sbert"]["min_cosine"]):
        return "sbert"
    if not nli_passes(scores["nli_label_ab"], scores["nli_label_ba"], filters["nli"]["rule"]):
        return "nli"
    if scores.get("judge_same") is not True:
        return "judge"
    return None


def resolve_judge_spec(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Return a copy of the judge spec with 'model' and 'endpoint' filled from the environment
    variables named by 'model_env' and 'endpoint_env' (the served model id and the URL of the
    owner's private server are kept out of git; see .env.example). A spec that already carries
    'model' or 'endpoint' is returned unchanged for those keys. Raises KeyError when a named
    variable is unset, so a run never silently judges against the wrong server."""
    out = dict(spec)
    for key in ("model", "endpoint"):
        if key not in out:
            var = spec[f"{key}_env"]
            if var not in os.environ or not os.environ[var]:
                raise KeyError(f"judge spec needs {var} in the environment (see .env.example)")
            out[key] = os.environ[var]
    return out

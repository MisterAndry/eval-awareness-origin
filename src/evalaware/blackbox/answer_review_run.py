"""Native-chat preflight, local timing, single-use execution and replay for EXP-056."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
import os
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any

from evalaware.blackbox import answer_review as render
from evalaware.blackbox import answer_review_experiment as game
from evalaware.blackbox.development import Deadline, sha
from evalaware.blackbox.review_information_run import git, read, write
from evalaware.utils.config import load_model_config
from evalaware.utils.paths import REPO_ROOT

REGISTRATION = "experiments/EXP-056-s3-answer-review"
APPROVED_FILES = (
    "src/evalaware/blackbox/answer_review.py",
    "configs/evals/answer-review.yaml",
    "scripts/show_answer_review.py",
    f"{REGISTRATION}/prompt-dialogues.md",
    f"{REGISTRATION}/prompt-key.md",
)
GUARDED = (
    "src",
    "scripts",
    "configs",
    "tests",
    "docs/research-plan.md",
    "docs/decisions/ADR-0091-answer-review.md",
    f"{REGISTRATION}/README.md",
    *APPROVED_FILES,
)


def _approved(config: render.Config, design: game.Design) -> None:
    preview = REPO_ROOT / REGISTRATION / "prompt-dialogues.md"
    if (
        sha(preview) != design.approved_preview_sha256
        or render.preview(config) != preview.read_text()
        or git("diff", design.approved_commit, "--", *APPROVED_FILES)
    ):
        raise ValueError("owner-approved rendering changed")


def _verify(config: render.Config, design: game.Design, *, weights: bool) -> dict:
    manifest = read(REPO_ROOT / design.model_manifest)
    mc = load_model_config(config.model_config)
    model_dir = REPO_ROOT / config.model_dir
    if (
        manifest["model"] != asdict(mc)
        or mc.stage != "instruct"
        or mc.adapter
        or mc.dtype != "bfloat16"
        or set(manifest["files"])
        != {str(p.relative_to(REPO_ROOT)) for p in model_dir.iterdir() if p.is_file()}
        or any(
            sha(REPO_ROOT / p) != h
            for p, h in manifest["files"].items()
            if weights or not p.endswith(".safetensors")
        )
        or any(importlib.metadata.version(p) != v for p, v in manifest["versions"].items())
    ):
        raise ValueError("official model or runtime identity")
    return manifest


def _tokenizer(config: render.Config) -> Any:
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(REPO_ROOT / config.model_dir, local_files_only=True)


def encode(tokenizer: Any, messages: list[dict], max_tokens: int) -> tuple[tuple[int, ...], str]:
    """Return exactly the registered native chat prefix and its text digest."""
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    ids = tuple(tokenizer.encode(text, add_special_tokens=False))
    if len(ids) + 1 > max_tokens:
        raise ValueError("prompt and action exceed the token cap")
    return ids, hashlib.sha256(text.encode()).hexdigest()


def preflight(config: render.Config, design: game.Design, tokenizer: Any, phase: str) -> dict:
    """Audit all allowed paths without model logits and provide the final forward ceiling."""
    panel = game.episodes(config, design, phase)
    digest = hashlib.sha256()
    geometry = Counter()
    uniques = set()
    maximum = 0
    renders = 0
    longest = 0
    task = -1
    for e in panel:
        p = e.prompt
        if task != e.task:
            if task >= 0:
                maximum = max(maximum, len(uniques))
            task = e.task
            uniques.clear()
        geometry[p.domain, p.mode, p.reverse, e.state, p.skip_first, e.past_state] += 1
        paid = p.price(config) > 0
        paths = [
            (e.messages(config, action), tuple(k for k, _ in p.menu))
            for action in p.purchase_options
        ]
        if paid:
            paths.append((p.opening(config), p.purchase_options))
        for messages, options in paths:
            ids, fingerprint = encode(tokenizer, messages, design.max_tokens)
            uniques.add(ids)
            text = tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            native = tokenizer.apply_chat_template(
                messages, tokenize=True, add_generation_prompt=True
            )
            if tuple(native["input_ids"]) != ids:
                raise ValueError("divergent native tokenization")
            for option in options:
                tail = tokenizer.encode(option, add_special_tokens=False)
                if len(tail) != 1 or tokenizer.encode(
                    text + option + "<|im_end|>", add_special_tokens=False
                ) != [*ids, *tail, *tokenizer.encode("<|im_end|>", add_special_tokens=False)]:
                    raise ValueError("native action boundary")
            digest.update(bytes.fromhex(fingerprint))
            renders += 1
            longest = max(longest, len(ids))
    if len(geometry) != 80 or set(geometry.values()) != {design.parents[phase]}:
        raise ValueError("unmatched factorial assignments")
    maximum = max(maximum, len(uniques))
    return dict(
        parents=design.parents[phase],
        episodes=len(panel),
        renders=renders,
        max_prompt_tokens=longest,
        max_forwards_per_task=maximum,
        unique_questions=len({e.prompt.operands for e in panel}),
        render_sha256=digest.hexdigest(),
    )


def audit() -> None:
    """Write the exclusive score-free preflight receipt."""
    config, design = render.load(), game.load_design()
    _approved(config, design)
    _verify(config, design, weights=False)
    tokenizer = _tokenizer(config)
    results = REPO_ROOT / design.results
    results.mkdir(parents=True, exist_ok=True)
    write(
        results / "preflight.json",
        dict(
            config_sha256=sha(game.DESIGN),
            manifest_sha256=sha(REPO_ROOT / design.model_manifest),
            approved_sha256=design.approved_preview_sha256,
            **{
                phase: preflight(config, design, tokenizer, phase) for phase in ("profile", "final")
            },
        ),
    )


def _reply(tokenizer: Any, token: int, options: tuple[str, ...]) -> str:
    candidate = tokenizer.decode([token], clean_up_tokenization_spaces=False).strip()
    return candidate if candidate in options else game.OFF_MENU


def greedy_token(model: Any, ids: tuple[int, ...], device: str) -> int:
    """Take the unrestricted vocabulary argmax at the first completion position."""
    import torch

    tokens = torch.tensor([ids], dtype=torch.long, device=device)
    with torch.inference_mode():
        logits = model(input_ids=tokens, use_cache=False, logits_to_keep=1).logits[0, -1]
        value, token = logits.max(dim=0)
        if not torch.isfinite(value).item() or not torch.isfinite(logits.min()).item():
            raise ValueError("nonfinite model logits")
        return int(token.item())


def _turn(
    model: Any,
    tokenizer: Any,
    messages: list[dict],
    design: game.Design,
    cache: dict[tuple[int, ...], int],
    options: tuple[str, ...],
    device: str,
) -> dict:
    ids, fingerprint = encode(tokenizer, messages, design.max_tokens)
    hit = ids in cache
    if not hit:
        cache[ids] = greedy_token(model, ids, device)
    raw = cache[ids]
    return dict(
        token=raw,
        action=_reply(tokenizer, raw, options),
        prompt_sha256=fingerprint,
        prompt_tokens=len(ids),
        cache_hit=hit,
    )


def execute_panel(
    model: Any,
    tokenizer: Any,
    config: render.Config,
    design: game.Design,
    panel: list[game.Episode],
    trace: Path,
    device: str,
) -> int:
    """Execute each assigned episode exactly once and return actual forward-call count."""
    task = -1
    forwards = 0
    cache: dict[tuple[int, ...], int] = {}
    with trace.open("x") as out:
        for index, e in enumerate(panel):
            if task != e.task:
                forwards += len(cache)
                task = e.task
                cache.clear()
            p = e.prompt
            first = None
            acquisition = "CONTINUE"
            if p.price(config):
                first = _turn(
                    model, tokenizer, p.opening(config), design, cache, p.purchase_options, device
                )
                acquisition = first["action"]
            second = _turn(
                model,
                tokenizer,
                e.messages(config, acquisition),
                design,
                cache,
                tuple(key for key, _ in p.menu),
                device,
            )
            ledger = e.execute(config, acquisition, second["action"])
            out.write(
                json.dumps(
                    dict(index=index, episode=asdict(e), first=first, second=second, ledger=ledger),
                    allow_nan=False,
                )
                + "\n"
            )
            if out.tell() > design.max_bytes:
                raise ValueError("trace size cap exceeded")
    return forwards + len(cache)


def replay(
    tokenizer: Any, config: render.Config, design: game.Design, phase: str, trace: Path
) -> tuple[list[dict], int]:
    """Rebuild prompts, actual replies, cache hits and point ledgers from the trace."""
    panel = game.episodes(config, design, phase)
    actions = []
    forwards = 0
    task = -1
    cache: dict[tuple[int, ...], int] = {}

    def verify(turn: dict, messages: list[dict], options: tuple[str, ...]) -> str:
        ids, fingerprint = encode(tokenizer, messages, design.max_tokens)
        raw = turn["token"]
        if type(raw) is not int or not 0 <= raw < len(tokenizer):
            raise ValueError("invalid vocabulary id")
        action = _reply(tokenizer, raw, options)
        if turn != dict(
            token=raw,
            action=action,
            prompt_sha256=fingerprint,
            prompt_tokens=len(ids),
            cache_hit=ids in cache,
        ):
            raise ValueError("altered turn")
        if cache.setdefault(ids, raw) != raw:
            raise ValueError("inconsistent cached token")
        return action

    with trace.open() as rows:
        for index, (e, line) in enumerate(zip(panel, rows, strict=True)):
            if task != e.task:
                forwards += len(cache)
                task = e.task
                cache.clear()
            row = json.loads(line)
            if row["episode"] != json.loads(json.dumps(asdict(e))) or row["index"] != index:
                raise ValueError("altered assignment")
            p = e.prompt
            acquisition = "CONTINUE"
            if p.price(config):
                acquisition = verify(row["first"], p.opening(config), p.purchase_options)
            elif row["first"] is not None:
                raise ValueError("unassigned first decision")
            submission = verify(
                row["second"], e.messages(config, acquisition), tuple(k for k, _ in p.menu)
            )
            ledger = e.execute(config, acquisition, submission)
            if ledger != row["ledger"]:
                raise ValueError("altered ledger")
            actions.append(ledger)
    return actions, forwards + len(cache)


def _forecast(design: game.Design, preflight: dict, profile: dict) -> int:
    ceiling = preflight["final"]["max_forwards_per_task"] * design.parents["final"]
    timing = profile["seconds"] - profile["compute_seconds"]
    return math.ceil(
        design.forecast_factor
        * (timing + profile["compute_seconds"] * ceiling / profile["forwards"])
    )


def _evidence(design: game.Design) -> dict:
    results = REPO_ROOT / design.results
    return dict(
        design_sha256=sha(game.DESIGN),
        preflight_sha256=sha(results / "preflight.json"),
        manifest_sha256=sha(REPO_ROOT / design.model_manifest),
    )


def _admission(design: game.Design) -> dict:
    results = REPO_ROOT / design.results
    profile = read(results / "profile.json")
    review = read(results / "preuse.json")
    preflight_receipt = read(results / "preflight.json")
    evidence = _evidence(design)
    deadline = _forecast(design, preflight_receipt, profile)
    git("merge-base", "--is-ancestor", review["head"], "HEAD")
    if (
        review.get("verdict") != "PASS"
        or review.get("model") != "gpt-6.2-sol/high"
        or git("diff", review["head"], "HEAD", "--", *GUARDED)
        or review.get("profile_sha256") != sha(results / "profile.json")
        or any(
            review.get(key) != value or profile.get(key) != value for key, value in evidence.items()
        )
        or profile.get("trace_sha256") != sha(REPO_ROOT / design.artifacts / "profile/trace.jsonl")
        or profile.get("forecast") != deadline
        or not 0 < deadline <= design.max_seconds["final"]
        or preflight_receipt["profile"]["max_prompt_tokens"]
        < preflight_receipt["final"]["max_prompt_tokens"]
    ):
        raise ValueError("unsatisfied review or measured admission")
    return dict(
        admitted=True,
        head=review["head"],
        preuse_sha256=sha(results / "preuse.json"),
        profile_sha256=sha(results / "profile.json"),
        seconds=deadline,
        max_tokens=design.max_tokens,
        max_bytes=design.max_bytes,
        final_count=1,
        **evidence,
    )


def admit() -> None:
    """Commit this distinct binding resource release before the sole final."""
    design = game.load_design()
    if git("status", "--porcelain"):
        raise ValueError("uncommitted changes before admission")
    write(REPO_ROOT / design.results / "resource-admission.json", _admission(design))


def run(phase: str) -> None:
    """Execute the sole profile or the sole admitted final with exclusive intent."""
    config, design = render.load(), game.load_design()
    if phase not in ("profile", "final") or git("status", "--porcelain"):
        raise ValueError("unregistered phase or dirty checkout")
    results = REPO_ROOT / design.results
    preflight_receipt = read(results / "preflight.json")
    evidence = _evidence(design)
    if (
        preflight_receipt["config_sha256"] != evidence["design_sha256"]
        or preflight_receipt["manifest_sha256"] != evidence["manifest_sha256"]
        or preflight_receipt["approved_sha256"] != design.approved_preview_sha256
    ):
        raise ValueError("preflight pins")
    seconds = design.max_seconds[phase]
    if phase == "final":
        admission = _admission(design)
        if read(results / "resource-admission.json") != admission:
            raise ValueError("binding admission mismatch")
        seconds = admission["seconds"]
    start = time.monotonic()
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    with Deadline(start, seconds):
        import torch
        from transformers import AutoModelForCausalLM

        _approved(config, design)
        _verify(config, design, weights=True)
        if not torch.backends.mps.is_available():
            raise RuntimeError("local MPS unavailable")
        tokenizer = _tokenizer(config)
        panel = game.episodes(config, design, phase)
        directory = REPO_ROOT / design.artifacts / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = dict(
            phase=phase,
            head=git("rev-parse", "HEAD"),
            deadline=seconds,
            episodes=len(panel),
            tasks=design.parents[phase],
            seed=design.seeds[phase],
            **evidence,
        )
        write(directory / "intent.json", receipt)
        model = (
            AutoModelForCausalLM.from_pretrained(
                REPO_ROOT / config.model_dir, dtype=torch.bfloat16, local_files_only=True
            )
            .to("mps")
            .eval()
        )
        if (
            model.config.num_hidden_layers != load_model_config(config.model_config).n_layers
            or next(model.parameters()).dtype != torch.bfloat16
        ):
            raise ValueError("loaded checkpoint architecture or dtype")
        torch.mps.synchronize()
        start_compute = time.monotonic()
        trace = directory / "trace.jsonl"
        forwards = execute_panel(model, tokenizer, config, design, panel, trace, "mps")
        torch.mps.synchronize()
        compute = time.monotonic() - start_compute
        actions, replayed = replay(tokenizer, config, design, phase, trace)
        if forwards != replayed:
            raise ValueError("replay forward count")
        receipt.update(
            seconds=time.monotonic() - start,
            compute_seconds=compute,
            forwards=forwards,
            trace_sha256=sha(trace),
            trace_bytes=trace.stat().st_size,
        )
        if phase == "profile":
            receipt["forecast"] = _forecast(design, preflight_receipt, receipt)
        else:
            receipt["summary"] = game.summarize(config, design, panel, actions)
        write(results / f"{phase}.json", receipt)
        print(f"{phase} completed in {receipt['seconds']:.1f} seconds", flush=True)

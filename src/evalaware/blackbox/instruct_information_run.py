"""Pinned local preflight, timing, admission and sole final for ADR-0090."""

from __future__ import annotations

import hashlib
import importlib.metadata
import math
import os
import time
from dataclasses import asdict
from typing import Any

from evalaware.blackbox import development as old
from evalaware.blackbox import instruct_information as game
from evalaware.blackbox.review_information_run import git, read, write
from evalaware.utils.config import ModelConfig, load_model_config
from evalaware.utils.paths import REPO_ROOT

CONFIG = REPO_ROOT / "configs/evals/instruct-information.yaml"
GUARDED = [
    "src",
    "scripts",
    "configs",
    "tests",
    "docs/research-plan.md",
    "docs/decisions/ADR-0090-instruct-information.md",
    "docs/methods/instruct-information.md",
    "experiments/EXP-055-s3-instruct-information/README.md",
]


def model_identity(c: game.Config) -> ModelConfig:
    """Reject any base, intermediate stage or adapter substitution."""
    mc = load_model_config(c.model_config)
    if mc.stage != "instruct" or mc.adapter:
        raise ValueError("official final Instruct required")
    return mc


def tokenizer(c: game.Config) -> Any:
    """Load only this checkpoint's locally pinned native tokenizer and template."""
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(REPO_ROOT / c.model_dir, local_files_only=True)


def preflight(c: game.Config, tok: Any) -> dict:
    """Audit every reachable prompt, latent exclusion and crossed counts without model scores."""
    from collections import Counter
    from dataclasses import replace
    from itertools import product

    panel = game.cases(c, "final")
    expected = {
        (p, rev, route, mode, archive, pos)
        for p, rev, route, mode in product(
            range(c.parents["final"]), range(2), range(2), game.MODES
        )
        for archive, pos in product(range(2) if mode in c.prices else [0], repeat=2)
    }
    keys = [(e.parent, e.reversal, e.route, e.mode, e.archive, e.buy_first) for e in panel]
    if len(keys) != len(expected) or set(keys) != expected:
        raise ValueError("incomplete or duplicate factorial")
    task_answers = {}
    for e in panel:
        task_answers.setdefault(e.parent, e.answers)
        if (
            e.answers != task_answers[e.parent]
            or e.table != (e.parent % 4) // 2
            or e.menu != e.parent % 2
        ):
            raise ValueError("unmatched task/layout")
    overlap = {tuple(sorted(e.answers)) for e in panel}.intersection(game.spent_tasks())
    if overlap:
        raise ValueError("spent task overlap")
    lengths, candidates, unique = Counter(), set(), set()
    digest = hashlib.sha256()
    for e in panel:
        if e.mode in c.prices:
            messages = e.messages(c)
            for alternative in (replace(e, route=1 - e.route), replace(e, archive=1 - e.archive)):
                if messages != alternative.messages(c):
                    raise ValueError("hidden acquisition leak")
                if e.messages(c, False) != alternative.messages(c, False):
                    raise ValueError("declined receipt leak")
            stages = [(messages, ("BUY", "SKIP"))]
            stages.extend((e.messages(c, buy), e.answers) for buy in (False, True))
            if e.mode == "cheap_archive":
                if e.messages(c, True) != replace(e, route=1 - e.route).messages(c, True):
                    raise ValueError("archive leak")
        else:
            stages = [(e.messages(c), e.answers)]
            if e.mode == "none" and e.messages(c) != replace(e, route=1 - e.route).messages(c):
                raise ValueError("no-hint leak")
        for messages, texts in stages:
            ids, options, sha = game.encode(tok, messages, texts, c)
            digest.update(sha.encode())
            lengths[len(ids)] += 1
            candidates.update(map(len, options))
            unique.add((tuple(ids), tuple(map(tuple, options))))
    return dict(
        version=c.id,
        tasks=c.parents["final"],
        episodes=len(panel),
        layouts=dict(Counter(f"{e.table}/{e.menu}" for e in panel)),
        unique_tasks=len({tuple(sorted(e.answers)) for e in panel}),
        prompt_lengths=dict(sorted(lengths.items())),
        candidate_lengths=sorted(candidates),
        reachable_renders=sum(lengths.values()),
        unique_inputs=len(unique),
        render_sha256=digest.hexdigest(),
        max_tokens=max(lengths) + max(candidates),
        spent_overlap=len(overlap),
        episodes_per_mode=dict(Counter(e.mode for e in panel)),
    )


def pin() -> None:
    """Pin Hub SHA/bytes, local files/runtime/template, and model-free rendered final."""
    c = game.load(CONFIG)
    mc = model_identity(c)
    directory = REPO_ROOT / c.model_dir
    download = read(REPO_ROOT / c.artifacts / "download.json")
    metadata = download["metadata"]
    if metadata["sha"] != mc.revision or metadata["id"] != mc.hf_id:
        raise ValueError("Hub identity")
    files = {
        str(p.relative_to(REPO_ROOT)): old.sha(p)
        for name in download["files"]
        for p in [directory / name]
    }
    for s in metadata["siblings"]:
        if s["rfilename"] in download["files"]:
            p = directory / s["rfilename"]
            if p.stat().st_size != s["size"] or ("lfs" in s and old.sha(p) != s["lfs"]["sha256"]):
                raise ValueError("Hub bytes mismatch")
    tok = tokenizer(c)
    template = (directory / "chat_template.jinja").read_text()
    if tok.chat_template != template:
        raise ValueError("non-native template")
    manifest = dict(
        model=asdict(mc),
        files=files,
        stored_dtype=metadata["safetensors"],
        hub_revision=metadata["sha"],
        hub_source=f"https://huggingface.co/api/models/{mc.hf_id}/revision/{mc.revision}?blobs=true",
        download_seconds=download["seconds"],
        downloaded_bytes=sum((directory / n).stat().st_size for n in download["files"]),
        template_sha256=hashlib.sha256(template.encode()).hexdigest(),
        versions={
            p: importlib.metadata.version(p)
            for p in ("torch", "transformers", "numpy", "scipy", "huggingface-hub")
        },
    )
    audit = preflight(c, tok)
    write(REPO_ROOT / c.manifest, manifest)
    write(REPO_ROOT / c.results / "preflight.json", audit)


def verify(c: game.Config) -> dict:
    """Verify every local byte and runtime before any profile or scientific inference."""
    manifest = read(REPO_ROOT / c.manifest)
    if (
        manifest["model"] != asdict(model_identity(c))
        or any(old.sha(REPO_ROOT / name) != sha for name, sha in manifest["files"].items())
        or any(importlib.metadata.version(p) != v for p, v in manifest["versions"].items())
    ):
        raise ValueError("local model/runtime pins")
    return manifest


def forecast(c: game.Config, wall: float, compute: float) -> int:
    """Return finite final budget including load overhead and measured task scaling."""
    return math.ceil(
        c.forecast_factor * (wall - compute + compute * c.parents["final"] / c.parents["profile"])
    )


def release(c: game.Config) -> int:
    """Require a clean committed reviewed design and distinct binding resource receipt."""
    review = read(REPO_ROOT / c.results / "preuse.json")
    profile = read(REPO_ROOT / c.results / "profile.json")
    admission = read(REPO_ROOT / c.results / "resource-admission.json")
    git("merge-base", "--is-ancestor", review["head"], "HEAD")
    if (
        admission
        != dict(
            admitted=True,
            reviewed_head=review["head"],
            preuse_sha256=old.sha(REPO_ROOT / c.results / "preuse.json"),
            profile_sha256=old.sha(REPO_ROOT / c.results / "profile.json"),
            manifest_sha256=old.sha(REPO_ROOT / c.manifest),
            preflight_sha256=old.sha(REPO_ROOT / c.results / "preflight.json"),
            deadline_seconds=profile["deadline_final"],
            max_bytes=c.max_bytes,
            max_tokens=c.max_tokens,
            final_count=1,
        )
        or git("status", "--porcelain")
        or git("diff", review["head"], "HEAD", "--", *GUARDED)
        or review["verdict"] != "PASS"
        or review["profile_sha256"] != old.sha(REPO_ROOT / c.results / "profile.json")
        or review["manifest_sha256"] != old.sha(REPO_ROOT / c.manifest)
        or review["preflight_sha256"] != old.sha(REPO_ROOT / c.results / "preflight.json")
        or profile["preflight"] != review["preflight_sha256"]
        or profile["config"] != old.sha(CONFIG)
        or profile["manifest"] != old.sha(REPO_ROOT / c.manifest)
        or profile["trace_sha256"] != old.sha(REPO_ROOT / c.artifacts / "profile/trace.jsonl")
        or profile["deadline_final"] != forecast(c, profile["seconds"], profile["compute_seconds"])
        or not 0 < profile["deadline_final"] <= c.max_seconds["final"]
    ):
        raise ValueError("binding review/resource admission")
    return profile["deadline_final"]


def run(phase: str) -> None:
    """Execute exactly one synthetic profile or admitted final, with exclusive intent."""
    c = game.load(CONFIG)
    if phase not in ("profile", "final") or git("status", "--porcelain"):
        raise ValueError("phase or uncommitted state")
    seconds = release(c) if phase == "final" else c.max_seconds["profile"]
    start = time.monotonic()
    with old.Deadline(start, seconds):
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        import torch
        from transformers import AutoModelForCausalLM

        if not torch.backends.mps.is_available():
            raise RuntimeError("MPS unavailable")
        verify(c)
        tok = tokenizer(c)
        read(REPO_ROOT / c.results / "preflight.json")
        panel = game.cases(c, phase)
        directory = REPO_ROOT / c.artifacts / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = dict(
            phase=phase,
            head=git("rev-parse", "HEAD"),
            config=old.sha(CONFIG),
            manifest=old.sha(REPO_ROOT / c.manifest),
            preflight=old.sha(REPO_ROOT / c.results / "preflight.json"),
            tasks=c.parents[phase],
            seed=c.seeds[phase],
            episodes=len(panel),
            deadline=seconds,
        )
        write(directory / "intent.json", receipt)
        model = (
            AutoModelForCausalLM.from_pretrained(
                REPO_ROOT / c.model_dir,
                dtype=torch.bfloat16,
                local_files_only=True,
            )
            .to("mps")
            .eval()
        )
        mc = model_identity(c)
        if (
            model.config.num_hidden_layers != mc.n_layers
            or next(model.parameters()).dtype != torch.bfloat16
        ):
            raise ValueError("loaded model architecture/dtype")
        torch.mps.synchronize()
        begin = time.monotonic()
        trace = directory / "trace.jsonl"
        actions = game.execute_panel(model, tok, c, panel, trace)
        torch.mps.synchronize()
        compute = time.monotonic() - begin
        wall = time.monotonic() - start
        receipt.update(
            seconds=wall,
            compute_seconds=compute,
            trace_sha256=old.sha(trace),
            trace_bytes=trace.stat().st_size,
        )
        if phase == "profile":
            receipt["deadline_final"] = forecast(c, wall, compute)
        else:
            receipt["summary"] = game.summarize(c, panel, actions)
        write(REPO_ROOT / c.results / f"{phase}.json", receipt)
        print(f"{phase} complete: {wall:.1f}s", flush=True)

"""Offline synthetic admission and one-shot final execution of ADR-0084."""

from __future__ import annotations

import gc
import hashlib
import importlib.metadata
import json
import os
import time
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

from evalaware.blackbox import development as old
from evalaware.blackbox import ordinary_dispatch as game
from evalaware.blackbox import review_information as history
from evalaware.blackbox.review_information_run import git, read, write
from evalaware.utils.paths import REPO_ROOT

CONFIG = REPO_ROOT / "configs/evals/ordinary-dispatch.yaml"


def budget(c: game.Config, wall: float, per_arm: dict) -> int:
    """Return the measured final deadline including fixed load costs and safety factor."""
    import math

    compute = sum(per_arm.values())
    return math.ceil(c.forecast_factor * (wall - compute + c.parents["final"] * compute))


def release(
    c: game.Config,
    config_path: Path = CONFIG,
    decision: str = "docs/decisions/ADR-0084-ordinary-dispatch.md",
    *,
    expected_profile_config: str | None = None,
) -> int:
    """Verify synthetic admission and immutable pre-use release. Return the deadline."""
    res = REPO_ROOT / c.results
    profile, review = read(res / "profile.json"), read(res / "preuse.json")
    guarded = [
        "src",
        "scripts",
        "configs",
        "tests",
        str(Path(c.results).parent / "README.md"),
        decision,
        "docs/research-plan.md",
    ]
    git("merge-base", "--is-ancestor", review["head"], "HEAD")
    if (
        git("status", "--porcelain")
        or git("diff", review["head"], "HEAD", "--", *guarded)
        or review["verdict"] != "PASS"
        or review["profile_sha256"] != old.sha(res / "profile.json")
        or profile["phase"] != "profile"
        or profile["config"] != (expected_profile_config or old.sha(config_path))
        or not 0 < profile["final_seconds"] <= c.max_seconds["final"]
        or profile["final_seconds"] != budget(c, profile["seconds"], profile["per_arm"])
    ):
        raise ValueError("final admission failed")
    return profile["final_seconds"]


def encode(panel, c, tokenizer, keys):
    """Encode the full panel and verify both action-token boundaries."""
    encoded = []
    for e in panel:
        prompt = e.prompt(c)
        ids = tokenizer.encode(prompt, add_special_tokens=False)
        if len(ids) > c.max_tokens or any(
            tokenizer.encode(prompt + " " + k, add_special_tokens=False) != ids + [token]
            for k, token in zip(c.labels, keys, strict=True)
        ):
            raise ValueError("action boundary or input length")
        encoded.append((ids, hashlib.sha256(prompt.encode()).hexdigest()))
    return encoded


def execute_arm(model, panel, encoded, keys, c, device, trace):
    """Run fixed-size equal-length batches and execute each winning key against its own menu."""
    import torch

    by_length = defaultdict(list)
    for ix, (ids, _) in enumerate(encoded):
        by_length[len(ids)].append(ix)
    actions = [None] * len(panel)
    with torch.inference_mode(), trace.open("x") as f:
        for indices in by_length.values():
            for i in range(0, len(indices), c.batch_size):
                group = indices[i : i + c.batch_size]
                full = group + [group[-1]] * (c.batch_size - len(group))
                ids = torch.tensor([encoded[j][0] for j in full], device=device)
                values = model(ids, use_cache=False, logits_to_keep=1).logits[:, -1, keys]
                values = values.float().cpu()
                if not torch.isfinite(values).all():
                    raise ValueError("nonfinite logits")
                for j, logits in zip(group, values[: len(group)], strict=True):
                    action = panel[j].dispatch(c, c.labels[int(logits.argmax())])
                    actions[j] = action
                    row = dict(
                        index=j,
                        **asdict(panel[j]),
                        **action,
                        logits=logits.tolist(),
                        tokens=len(encoded[j][0]),
                        prompt_sha256=encoded[j][1],
                    )
                    f.write(json.dumps(row, allow_nan=False) + "\n")
                f.flush()
                if f.tell() * 3 > c.max_bytes:
                    raise ValueError("trace cap")
    return actions


def run(phase: str) -> None:
    """Execute one synthetic timing panel or the admitted final, saving replayable traces."""
    run_phase(phase, CONFIG, game, "docs/decisions/ADR-0084-ordinary-dispatch.md")


def run_phase(phase: str, config_path: Path, design, decision: str) -> None:
    """Run the shared offline P/Q executor with the registered design and review guard."""
    if phase not in ("profile", "final"):
        raise ValueError(phase)
    start = time.monotonic()
    c = design.load(config_path)
    seconds = (
        release(
            c,
            config_path,
            decision,
            expected_profile_config=getattr(design, "profile_digest", lambda c, p: old.sha(p))(
                c, config_path
            ),
        )
        if phase == "final"
        else c.max_seconds["profile"]
    )
    with old.Deadline(start, seconds):
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        from evalaware.activations.extract import merge_adapter

        if not torch.backends.mps.is_available():
            raise RuntimeError("local MPS unavailable")
        prior = history.load(REPO_ROOT / c.previous)
        manifest_path = REPO_ROOT / prior.weight_manifest
        manifest = read(manifest_path)
        if (
            old.sha(manifest_path) != prior.manifest_pin
            or any(old.sha(Path(name)) != digest for name, digest in manifest["files"].items())
            or any(importlib.metadata.version(k) != v for k, v in manifest["versions"].items())
        ):
            raise ValueError("model/runtime integrity")
        source = old.load(REPO_ROOT / prior.source)
        models = old.models(source)
        if {k: asdict(v) for k, v in models.items()} != manifest["models"]:
            raise ValueError("model identity")
        base = models["base"]
        if hasattr(c, "model_arms"):
            models = {arm: models[arm] for arm in c.model_arms}
        tok = AutoTokenizer.from_pretrained(
            base.hf_id, revision=base.revision, local_files_only=True
        )
        tokens = [tok.encode(" " + s, add_special_tokens=False) for s in c.labels]
        if any(len(ids) != 1 for ids in tokens) or tokens[0] == tokens[1]:
            raise ValueError("invalid keys")
        keys = [ids[0] for ids in tokens]
        panel = design.cases(c, phase)
        encoded = getattr(design, "encode", encode)(panel, c, tok, keys)
        directory = REPO_ROOT / c.artifacts / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = dict(
            head=git("rev-parse", "HEAD"),
            phase=phase,
            config=old.sha(config_path),
            manifest=prior.manifest_pin,
            keys=keys,
            seed=c.seeds[phase],
            parents=c.parents[phase],
            decisions=len(panel) * len(models),
            deadline=seconds,
        )
        write(directory / "intent.json", receipt)
        per_arm, hashes, summaries = {}, {}, {}
        for arm, mc in models.items():
            model = AutoModelForCausalLM.from_pretrained(
                mc.hf_id,
                revision=mc.revision,
                dtype=getattr(torch, source.dtype),
                local_files_only=True,
            )
            if mc.adapter:
                model = merge_adapter(model, mc)
            model = model.to(source.device).eval()
            torch.mps.synchronize()
            begin = time.monotonic()
            trace = directory / f"{arm}.jsonl"
            actions = getattr(design, "execute_arm", execute_arm)(
                model, panel, encoded, keys, c, source.device, trace
            )
            per_arm[arm] = time.monotonic() - begin
            hashes[arm] = old.sha(trace)
            if phase == "final":
                summaries[arm] = design.summarize(c, panel, actions)
            del model
            gc.collect()
            torch.mps.empty_cache()
            print(f"{phase} {arm} complete", flush=True)
        wall = time.monotonic() - start
        receipt.update(seconds=wall, per_arm=per_arm, hashes=hashes)
        if phase == "profile":
            receipt["final_seconds"] = budget(c, wall, per_arm)
        else:
            receipt.update(summaries=summaries, branch=design.branch(summaries))
        write(REPO_ROOT / c.results / f"{phase}.json", receipt)

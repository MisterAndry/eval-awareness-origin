"""Local one-shot consumer for the ADR-0083 receipt economy."""

from __future__ import annotations

import gc
import hashlib
import importlib.metadata
import json
import os
import subprocess
import time
from dataclasses import asdict
from functools import partial
from pathlib import Path

from evalaware.blackbox import development as old
from evalaware.blackbox import review_information as game
from evalaware.utils.paths import REPO_ROOT

REGISTERED_CONFIG = REPO_ROOT / "configs/evals/review-information.yaml"


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True, cwd=REPO_ROOT).strip()


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def write(path: Path, obj: dict) -> None:
    with path.open("x") as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write("\n")


def qualify(path: Path, c: game.Config, phase: str) -> None:
    """Verify pre-use, forecast and the immutable development-to-final freeze."""
    if path.resolve() != REGISTERED_CONFIG:
        raise ValueError("unregistered configuration path")
    config_digest = old.sha(path)
    res = REPO_ROOT / c.results
    if phase == "profile":
        return
    approval = read(res / "preuse.json")
    covered = [
        "src",
        "scripts",
        "configs",
        "tests",
        str(path.relative_to(REPO_ROOT)),
        c.results.rsplit("/", 1)[0] + "/README.md",
    ]
    if (
        approval["verdict"] != "PASS"
        or git("status", "--porcelain")
        or git("diff", approval["head"], "HEAD", "--", *covered)
    ):
        raise ValueError("pre-use review or clean reviewed implementation missing")
    git("merge-base", "--is-ancestor", approval["head"], "HEAD")
    profile = read(res / "profile.json")
    if (
        profile["phase"] != "profile"
        or profile["config"] != config_digest
        or not profile["admitted"]
        or old.sha(res / "profile.json") != approval["profile_sha256"]
    ):
        raise ValueError("synthetic admission missing")
    if phase == "final":
        development = read(res / "development.json")
        freeze = read(res / "freeze.json")
        if (
            development["phase"] != "development"
            or development["config"] != config_digest
            or freeze["development"] != old.sha(res / "development.json")
            or freeze["review"] != old.sha(res / "preuse.json")
            or freeze["config"] != config_digest
        ):
            raise ValueError("candidate freeze differs")


def choose(prompt: str, *, tok, model, keys, labels, c, device, steps) -> int:
    import torch

    ids = tok.encode(prompt, add_special_tokens=False)
    if len(ids) > c.max_tokens or any(
        tok.encode(prompt + " " + k, add_special_tokens=False) != ids + [t]
        for k, t in zip(labels, keys, strict=True)
    ):
        raise ValueError("length or action boundary differs")
    batch = torch.tensor([ids], device=device)
    logits = model(batch, use_cache=False, logits_to_keep=1).logits[0, -1, keys]
    values = logits.float().cpu()
    if not torch.isfinite(values).all():
        raise ValueError("nonfinite logits")
    steps.append(
        dict(
            tokens=len(ids),
            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
            logits=values.tolist(),
        )
    )
    return int(values.argmax())


def run(path: Path, phase: str) -> None:
    """Consume one registered panel and persist executable decisions and their replay data."""
    start = time.monotonic()
    path = path.resolve()
    c = game.load(path)
    with old.Deadline(start, c.max_seconds[phase]):
        qualify(path, c, phase)
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        from evalaware.activations.extract import merge_adapter

        if not torch.backends.mps.is_available():
            raise RuntimeError("MPS unavailable")
        manifest = REPO_ROOT / c.weight_manifest
        if old.sha(manifest) != c.manifest_pin:
            raise ValueError("model provenance pin")
        pins = read(manifest)
        for name, digest in pins["files"].items():
            if old.sha(Path(name)) != digest:
                raise ValueError("weight/tokenizer bytes differ")
        for name, version in pins["versions"].items():
            if importlib.metadata.version(name) != version:
                raise ValueError(f"runtime differs: {name}")
        source = old.load(REPO_ROOT / c.source)
        models = old.models(source)
        if {k: asdict(v) for k, v in models.items()} != pins["models"]:
            raise ValueError("model identities differ")
        base = models["base"]
        tok = AutoTokenizer.from_pretrained(
            base.hf_id, revision=base.revision, local_files_only=True
        )
        labels = c.labels[phase]
        tokens = [tok.encode(" " + s, add_special_tokens=False) for s in labels]
        if any(len(ids) != 1 for ids in tokens) or tokens[0] == tokens[1]:
            raise ValueError("incompatible action keys")
        keys = [ids[0] for ids in tokens]
        episodes = game.episodes(c, phase)
        results = REPO_ROOT / c.results
        attempt = REPO_ROOT / c.artifacts / phase
        attempt.mkdir(parents=True, exist_ok=False)
        head = git("rev-parse", "HEAD")
        write(
            attempt / "intent.json",
            dict(head=head, config=old.sha(path), phase=phase, parents=c.parents[phase], keys=keys),
        )
        summaries, seconds, traces = {}, {}, {}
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
            arm_start = time.monotonic()
            rows = []
            trace = attempt / f"{arm}.jsonl"
            with trace.open("x") as f, torch.inference_mode():
                for ep in episodes:
                    steps: list[dict] = []
                    policy = partial(
                        choose,
                        tok=tok,
                        model=model,
                        keys=keys,
                        labels=labels,
                        c=c,
                        device=source.device,
                        steps=steps,
                    )
                    row = game.play(ep, c, policy)
                    del policy
                    row["steps"] = steps
                    rows.append(row)
                    f.write(json.dumps(row, allow_nan=False) + "\n")
                    f.flush()
                    if f.tell() * len(models) > c.max_bytes:
                        raise ValueError("receipt size cap")
            seconds[arm] = time.monotonic() - arm_start
            traces[arm] = old.sha(trace)
            if sum(len(r["steps"]) for r in rows) != 24 * c.parents[phase]:
                raise ValueError("incomplete decision stream")
            if phase != "profile":
                summaries[arm] = game.summarize(rows, c, c.parents[phase])
                summaries[arm]["ties"] = sum(
                    s["logits"][0] == s["logits"][1] for r in rows for s in r["steps"]
                )
            del model
            gc.collect()
            torch.mps.empty_cache()
            print(f"{phase} {arm} complete ({seconds[arm]:.1f} s inference)", flush=True)
        wall = time.monotonic() - start
        summary = dict(
            phase=phase,
            version=c.id,
            head=head,
            config=old.sha(path),
            seed=c.seeds[phase],
            parent_count=c.parents[phase],
            calls=24 * c.parents[phase] * len(models),
            keys=keys,
            row_sha256=traces,
            model_inference_seconds=seconds,
            seconds=wall,
            summaries=summaries,
        )
        if phase == "profile":
            forecasts = {
                p: c.forecast_factor
                * (wall - sum(seconds.values()) + c.parents[p] * sum(seconds.values()))
                for p in ("development", "final")
            }
            summary.update(
                forecast_seconds=forecasts,
                admitted=all(t < c.max_seconds[p] for p, t in forecasts.items()),
            )
        else:
            summary["nominee"] = next((arm for arm in models if summaries[arm]["qualifies"]), None)
        write(results / f"{phase}.json", summary)

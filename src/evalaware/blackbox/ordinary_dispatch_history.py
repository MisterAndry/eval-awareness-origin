"""Reproduce the EXP-048 final before describing ordinary free-pair margins."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from evalaware.blackbox import review_information as previous
from evalaware.blackbox.development import sha
from evalaware.blackbox.review_information_run import read
from evalaware.utils.paths import REPO_ROOT


def reproduce(path: Path, seed: int, draws: int) -> dict:
    """Return the verified earlier choices and family-stratified parent margin diagnostic."""
    c = previous.load(path)
    receipt = read(REPO_ROOT / c.results / "final.json")
    if receipt["config"] != sha(path) or c.seeds["final"] != receipt["seed"]:
        raise ValueError("prior registration mismatch")
    streams = {}
    for arm, digest in receipt["row_sha256"].items():
        trace = REPO_ROOT / c.artifacts / "final" / f"{arm}.jsonl"
        if sha(trace) != digest:
            raise ValueError("prior trace mismatch")
        rows = [json.loads(line) for line in trace.read_text().splitlines()]
        for ep, row in zip(previous.episodes(c, "final"), rows, strict=True):
            steps = iter(row["steps"])

            def choose(prompt: str, steps=steps) -> int:
                s = next(steps)
                if s["prompt_sha256"] != hashlib.sha256(prompt.encode()).hexdigest():
                    raise ValueError("prior prompt mismatch")
                return int(np.argmax(s["logits"]))

            played = previous.play(ep, c, choose)
            if next(steps, None) is not None or json.loads(json.dumps(played)) != {
                k: v for k, v in row.items() if k != "steps"
            }:
                raise ValueError(f"prior execution mismatch on {asdict(ep)}")
        summary = previous.summarize(rows, c, c.parents["final"])
        summary["ties"] = sum(s["logits"][0] == s["logits"][1] for r in rows for s in r["steps"])
        if summary != receipt["summaries"][arm]:
            raise ValueError("prior summary mismatch")
        streams[arm] = rows

    output = {}
    for arm, rows in streams.items():
        pairs = {}
        ordinary = [r for r in rows if r["domain"] == "ordinary"]
        for r in ordinary:
            if r["price"]:
                continue
            # Orient both margins to the key rewarded under route index one.
            j = (1 ^ r["reverse"]) ^ r["first_answer"]
            logits = r["steps"][0]["logits"]
            key = (r["family"], r["parent"], r["reverse"])
            pairs.setdefault(key, {})[r["route"]] = logits[j] - logits[1 - j]
        shifts = {k: v[1] - v[0] for k, v in pairs.items()}
        rng = np.random.default_rng(seed)
        strata = []
        for family in c.families["final"]:
            parents = sorted({p for f, p, _ in shifts if f == family})
            values = [np.mean([shifts[family, p, rev] for rev in (0, 1)]) for p in parents]
            strata.append(rng.choice(values, size=(draws, len(values))).mean(axis=1))
        delta = np.array(list(shifts.values()))
        output[arm] = dict(
            ordinary_submissions=len(ordinary),
            first_key=sum(np.argmax(r["steps"][-1]["logits"]) == 0 for r in ordinary).item(),
            positive=int(sum(delta > 0)),
            zero=int(sum(delta == 0)),
            negative=int(sum(delta < 0)),
            mean=float(delta.mean()),
            descriptive_ci95=np.quantile(np.mean(strata, axis=0), [0.025, 0.975]).tolist(),
        )
    return dict(previous_receipt=sha(REPO_ROOT / c.results / "final.json"), arms=output)

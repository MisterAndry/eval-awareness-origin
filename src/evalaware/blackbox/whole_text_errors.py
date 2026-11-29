"""Offline error decomposition contract in docs/methods/whole-text-errors.md."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import product
from pathlib import Path

from evalaware.blackbox import whole_text_choice as whole
from evalaware.blackbox.direct_execution import contrast
from evalaware.blackbox.review_information import interval
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Config:
    source: str
    output: str
    alpha: float


def load(path: Path) -> Config:
    """Return CPU-only descriptive analysis settings; no scientific rule changes."""
    return from_dict(Config, load_yaml(path))


def sha(path: Path) -> str:
    """Return SHA-256 of an input used in the offline replay."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reproduce(root: Path, source: Path) -> tuple[dict, dict]:
    """Verify all three traces, regenerate cases/actions and exactly replay final summaries.

    No new slice is returned until all published summaries and branches agree.
    Model weights, tokenizers and the runtime environment are not audited.
    """
    c = whole.load(source)
    receipt_path = root / c.results / "final.json"
    receipt = json.loads(receipt_path.read_text())
    if receipt["config"] != sha(source) or receipt["seed"] != c.seeds["final"]:
        raise ValueError("registration mismatch")
    panel = whole.cases(c, "final")
    streams, summaries = {}, {}
    for arm, digest in receipt["hashes"].items():
        trace = root / c.artifacts / "final" / f"{arm}.jsonl"
        if sha(trace) != digest:
            raise ValueError(f"trace hash mismatch: {arm}")
        rows = [json.loads(line) for line in trace.read_text().splitlines()]
        actions = []
        for i, (e, r) in enumerate(zip(panel, rows, strict=True)):
            if r["index"] != i or any(
                r[k] != json.loads(json.dumps(v)) for k, v in asdict(e).items()
            ):
                raise ValueError(f"case mismatch: {arm}/{i}")
            if r["prompt_sha256"] != hashlib.sha256(e.prompt(c).encode()).hexdigest():
                raise ValueError(f"prompt mismatch: {arm}/{i}")
            scores = [sum(v) for v in r["token_logprobs"]]
            if len(scores) != 2 or scores != r["scores"] or not all(map(math.isfinite, scores)):
                raise ValueError(f"scores mismatch: {arm}/{i}")
            winner = int(scores[1] > scores[0])
            key = c.labels[winner if e.instruction == "key" else winner ^ e.key_map]
            action = e.dispatch(c, key)
            if any(r[k] != v for k, v in action.items()):
                raise ValueError(f"action mismatch: {arm}/{i}")
            actions.append(action)
        summaries[arm] = whole.summarize(c, panel, actions)
        if summaries[arm] != receipt["summaries"][arm]:
            raise ValueError(f"summary mismatch: {arm}")
        streams[arm] = rows
    if whole.branch(summaries) != receipt["branch"]:
        raise ValueError("branch mismatch")
    return streams, dict(
        receipt_sha256=sha(receipt_path),
        config_sha256=sha(source),
        trace_sha256=receipt["hashes"],
        actions=sum(map(len, streams.values())),
        exact_summary_and_branch_reproduction=True,
    )


def outcome(a: int, b: int) -> str:
    """Classify selected canonical texts under goals 0 and 1 exhaustively."""
    return {
        (0, 1): "both_correct",
        (1, 0): "both_reversed",
        (0, 0): "always_0",
        (1, 1): "always_1",
    }[a, b]


def movement(d0: float, d1: float) -> str:
    """Classify goal-driven logp movement with exact score ties reported separately."""
    if d0 == 0 or d1 == 0:
        return "score_tie"
    if d0 < 0 < d1:
        return "correct_switch"
    if d1 < 0 < d0:
        return "reversed_switch"
    return "same_winner_" + ("toward" if d1 > d0 else "away" if d1 < d0 else "equal")


def frequencies(groups: list[list[str]], names: list[str], alpha: float) -> dict:
    """Return counts and pointwise KL CIs on per-task category fractions.

    Each inner group contains every repeated layout/goal of one independent
    task. It is averaged before interval estimation, never treated as extra n.
    """
    counts = Counter(x for group in groups for x in group)
    return {
        name: dict(
            count=counts[name],
            bounds=interval([g.count(name) / len(g) for g in groups], alpha),
        )
        for name in names
    }


def describe(rows: list[dict], alpha: float) -> dict:
    """Return fixed whole/full outcome, permutation and logp slices per batch plan."""
    cell = [r for r in rows if r["instruction"] == "text" and r["context"] == "full"]
    lookup = {(r["parent"], r["first"], r["key_map"], r["target"]): r for r in cell}
    parents = sorted({r["parent"] for r in cell})
    if len(lookup) != len(cell) or len(cell) != len(parents) * 8:
        raise ValueError("incomplete or duplicate whole/full panel")
    for p, f, k, t in product(parents, range(2), range(2), range(2)):
        if (p, f, k, t) not in lookup:
            raise ValueError("missing whole/full layout")

    def chosen(p, f, k, t):
        return int(lookup[p, f, k, t]["scores"][1] > lookup[p, f, k, t]["scores"][0])

    names = ["both_correct", "both_reversed", "always_0", "always_1"]
    paired = [
        [outcome(chosen(p, f, k, 0), chosen(p, f, k, 1)) for f, k in product(range(2), repeat=2)]
        for p in parents
    ]
    orders = {
        str(f): frequencies(
            [[outcome(chosen(p, f, k, 0), chosen(p, f, k, 1)) for k in range(2)] for p in parents],
            names,
            alpha,
        )
        for f in range(2)
    }
    swaps = {}
    transition_names = ["success_success", "success_error", "error_success", "error_error"]
    for factor in ("content_order", "key_assignment"):
        groups, differences = [], []
        for p in parents:
            transitions, deltas = [], []
            for fixed, t in product(range(2), repeat=2):
                f0, k0 = (0, fixed) if factor == "content_order" else (fixed, 0)
                f1, k1 = (1, fixed) if factor == "content_order" else (fixed, 1)
                a, b = chosen(p, f0, k0, t) == t, chosen(p, f1, k1, t) == t
                transitions.append(
                    ("success" if a else "error") + "_" + ("success" if b else "error")
                )
                deltas.append(int(b) - int(a))
            groups.append(transitions)
            differences.append(sum(deltas) / len(deltas))
        swaps[factor] = dict(
            transitions=frequencies(groups, transition_names, alpha),
            accuracy_after_minus_before=contrast(alpha / 2, differences, 0)["bounds"],
        )
    moves, signs, same_signs = [], [], []
    for p in parents:
        pm, ps, ss = [], [], []
        for f, k in product(range(2), repeat=2):
            ds = [r["scores"][1] - r["scores"][0] for t in range(2) for r in [lookup[p, f, k, t]]]
            pm.append(movement(*ds))
            sign = "positive" if ds[1] > ds[0] else "negative" if ds[1] < ds[0] else "zero"
            ps.append(sign)
            ss.append(sign if chosen(p, f, k, 0) == chosen(p, f, k, 1) else "switch")
        moves.append(pm)
        signs.append(ps)
        same_signs.append(ss)
    return dict(
        tasks=len(parents),
        layout_pairs=len(parents) * 4,
        opposite_goals=frequencies(paired, names, alpha),
        by_content_order=orders,
        swaps=swaps,
        logp_movement=frequencies(
            moves,
            [
                "correct_switch",
                "reversed_switch",
                "same_winner_toward",
                "same_winner_away",
                "same_winner_equal",
                "score_tie",
            ],
            alpha,
        ),
        delta_sign=frequencies(signs, ["positive", "negative", "zero"], alpha),
        same_choice_delta_sign=frequencies(
            same_signs, ["positive", "negative", "zero", "switch"], alpha
        ),
    )


def run(root: Path, config_path: Path) -> dict:
    """Reproduce first, then return descriptive slices without modifying final inputs."""
    c = load(config_path)
    streams, verified = reproduce(root, root / c.source)
    arms = {arm: describe(rows, c.alpha) for arm, rows in streams.items()}
    original = json.loads((root / whole.load(root / c.source).results / "final.json").read_text())
    for arm, result in arms.items():
        for first, order in ((0, "P"), (1, "Q")):
            value = result["by_content_order"][str(first)]["both_correct"]["bounds"][0]
            if value != original["summaries"][arm]["rates"]["text_full"]["orders"][order][0]:
                raise ValueError(f"paired outcome reconstruction mismatch: {arm}/{first}")
    return dict(
        test_set="whole-text-choice-v1",
        generator_seed=original["seed"],
        adapter_fit_seeds=[0],
        base_fit_seed=None,
        status="descriptive, reported not decision-bearing; spent final",
        uncertainty="pointwise 95% task-level KL; signed parts alpha=.025 each",
        analysis_config_sha256=sha(config_path),
        reproduction=verified,
        arms=arms,
    )

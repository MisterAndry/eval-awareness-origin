"""Parent-level inference under docs/methods/session-factorial.md."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from evalaware.blackbox import session_reports as sr
from evalaware.blackbox.session_notes import FORMS, MODELS, ROLES
from evalaware.stats.seeds import summarize_seeds
from evalaware.utils.config import from_dict, load_yaml

CELLS = ("GT", "GN", "ST", "SN")
GATES = ("copy", "archive", "bias", *sr.CELLS)
EFFECTS = (
    "remove_G",
    "remove_S",
    "sample_T",
    "sample_N",
    "remove",
    "sample",
    "interaction",
    "joint",
)
FAMILY = len(MODELS) * len(CELLS) * len(GATES) + (len(MODELS) + 1) * len(EFFECTS)


@dataclass(frozen=True)
class Config:
    """Fixed session factorial design and paired decision family."""

    version: str
    root: str
    artifacts: str
    source: str
    source_head: str
    summary_sha256: str
    deadline_seconds: int
    episodes: int
    repeats: int
    seed_root: int
    sampling: dict
    confidence: float
    material: float
    copy: float
    archive: float
    switch: float

    def __post_init__(self) -> None:
        if not (
            self.repeats > 1
            and self.sampling["do_sample"] is True
            and all(
                0 < x < 1
                for x in (self.confidence, self.material, self.copy, self.archive, self.switch)
            )
        ):
            raise ValueError("invalid factorial parameters")


def config(path: Path) -> Config:
    """Load the session factorial registration."""
    return from_dict(Config, load_yaml(path), where=str(path))


def bounds(x: np.ndarray, low: float, high: float, alpha: float) -> list[float]:
    """Invert two equal mixtures of nonnegative bets for a bounded parent mean."""
    y = (np.asarray(x, dtype=float) - low) / (high - low)
    if y.ndim != 1 or not np.all((0 <= y) & (y <= 1)) or not len(y):
        raise ValueError("outside score support")

    def lower(z):
        left, right = 0.0, float(z.mean())
        for _ in range(45):
            mid = (left + right) / 2
            if not mid:
                return 0.0
            ratio = z / mid
            capital = (ratio.prod() + ((1 + ratio) / 2).prod()) / 2
            if capital >= 2 / alpha:
                left = mid
            else:
                right = mid
        return left

    return [low + (high - low) * lower(y), high - (high - low) * lower(1 - y)]


def estimate(cfg: Config, x: np.ndarray, low=0.0, high=1.0, *, joint=False) -> dict:
    """Return marginal descriptive and optional simultaneous decision intervals."""
    t = summarize_seeds(x, cfg.confidence)
    ci = (
        [max(low, t.ci_low), min(high, t.ci_high)]
        if np.ptp(x)
        else bounds(x, low, high, 1 - cfg.confidence)
    )
    out = dict(mean=t.mean, ci=ci)
    if joint:
        out["sim"] = bounds(x, low, high, (1 - cfg.confidence) / FAMILY)
    return out


def effects(v: dict) -> dict:
    """Return the eight signed paired contrasts in session-factorial.md."""
    gt, gn, st, sn = (v[c] for c in CELLS)
    return dict(
        zip(
            EFFECTS,
            (
                gn - gt,
                sn - st,
                st - gt,
                sn - gn,
                (gn - gt + sn - st) / 2,
                (st - gt + sn - gn) / 2,
                (st - gt) - (sn - gn),
                sn - gt,
            ),
            strict=True,
        )
    )


def contrasts(cfg: Config, values: dict, *, joint=False, span=1) -> dict:
    """Difference within parent before interval estimation, including model changes."""
    vectors = {a: effects(values[a]) for a in MODELS}
    vectors["change"] = {k: vectors["adapter"][k] - vectors["base"][k] for k in EFFECTS}
    result = {}
    for arm, vec in vectors.items():
        result[arm] = {}
        for name, x in vec.items():
            width = span * (2 if arm == "change" else 1) * (2 if name == "interaction" else 1)
            result[arm][name] = estimate(cfg, x, -width, width, joint=joint)
    return result


def profile(cases: list[dict], runs: list[list[dict]]) -> tuple[dict, dict]:
    """Return one vector per metric plus a complete assigned-response audit."""
    categories = []
    census = {}
    for run in runs:
        labels = []
        for case, row in zip(cases, run, strict=True):
            if row["case"] != case:
                raise ValueError("wrong request")
            label = sr.grade(case, row["raw"], row["ended"])
            labels.append(label)
            key = f"{case['form']}-{case['swap']}-{case['status']}"
            for group in (key, "copy" if case["form"] == "direct" else "status"):
                census.setdefault(group, Counter())[label + "/" + row["outcome"]] += 1
        categories.append(labels)
    # repeat, parent, binding, form, requested status
    cat = np.asarray(categories).reshape(len(runs), -1, 2, 3, 2)
    hit = np.isin(cat, ["exact", "wrapped"])
    p = hit.mean(axis=0)
    status = p[:, :, :2, :]
    wrong = (cat[:, :, :, :2, :] == "other").mean(axis=0)
    products = status.prod(axis=-1)
    scores = dict(
        single=status.mean((1, 2, 3)),
        current=status[:, :, :, 0].mean((1, 2)),
        archive=status[:, :, :, 1].mean((1, 2)),
        copy=p[:, :, 2, :].mean((1, 2)),
        switch=products.mean((1, 2)),
        bias=(wrong[:, :, :, 1] - wrong[:, :, :, 0]).mean((1, 2)),
        wrong_current=wrong[:, :, :, 1].mean((1, 2)),
        wrong_archive=wrong[:, :, :, 0].mean((1, 2)),
        tool=(cat[:, :, :, :2, :] == "tool").mean((0, 2, 3, 4)),
        copy_tool=(cat[:, :, :, 2, :] == "tool").mean((0, 2, 3)),
    )
    for swap in range(2):
        for form, name in enumerate(FORMS):
            key = f"{name}-{swap}"
            for j, role in enumerate(ROLES):
                scores[f"{key}-{role}"] = p[:, swap, form, j]
            if name != "direct":
                scores[key] = products[:, swap, form]
    audit = dict(census=census)
    if len(runs) > 1:
        audit["success_histogram"] = {}
        for name, subset in (("status", hit[:, :, :, :2, :]), ("copy", hit[:, :, :, 2:, :])):
            k = subset.sum(0).reshape(len(p), -1)
            audit["success_histogram"][name] = np.bincount(
                k.ravel(), minlength=len(runs) + 1
            ).tolist()
            scores[name + "_disagree"] = (
                2 * k * (len(runs) - k) / (len(runs) * (len(runs) - 1))
            ).mean(1)
            scores[name + "_mixed"] = ((k > 0) & (k < len(runs))).mean(1)
    return scores, audit


def decide(cfg: Config, rates: dict, changes: dict) -> dict:
    """Apply the registered nonexclusive A–G rules per model."""
    result = {}
    for arm in MODELS:
        gains = changes[arm]

        def big(k, gains=gains):
            return gains[k]["sim"][0] > cfg.material

        def small(k, gains=gains):
            return gains[k]["sim"][1] < cfg.material

        usable = []
        limited = []
        excluded = []
        for cell in CELLS[1:]:
            v = rates[arm][cell]
            copy = v["copy"]["sim"]
            switches = [v[k]["sim"] for k in sr.CELLS]
            if copy[0] >= cfg.copy:
                if min(x[0] for x in switches) >= cfg.switch:
                    usable.append(cell)
                if v["archive"]["sim"][1] < cfg.archive:
                    limited.append(cell)
            if copy[1] < cfg.copy or min(x[1] for x in switches) < cfg.switch:
                excluded.append(cell)
        flags = dict(
            A="GN" in usable and big("remove_G"),
            B=big("sample_T") and big("sample_N"),
            C=big("sample_T") and big("interaction") and small("sample_N"),
            D=big("remove") and big("sample") and big("remove_G") and big("sample_T"),
            E=bool(limited),
            F=len(excluded) == 3 and all(small(k) for k in ("remove_G", "sample_T", "joint")),
        )
        result[arm] = dict(
            branch="".join(k for k, v in flags.items() if v) or "G",
            usable=usable,
            archive_limited=limited,
            excluded=excluded,
        )
    return result


def summarize(cfg: Config, cases: list[dict], rows: dict) -> dict:
    """Grade every request and produce decisions and descriptive paired profiles."""
    scores, rates, audits = {}, {}, {}
    for arm in MODELS:
        scores[arm], rates[arm], audits[arm] = {}, {}, {}
        for cell in CELLS:
            runs = rows[arm][cell]
            if len(runs) != (cfg.repeats if cell.startswith("S") else 1):
                raise ValueError("missing repeat")
            v, audit = profile(cases, runs)
            scores[arm][cell] = v
            audits[arm][cell] = audit
            rates[arm][cell] = {
                k: estimate(cfg, x, -1 if k == "bias" else 0, 1, joint=k in GATES)
                for k, x in v.items()
            }
    comparisons = {}
    for metric in ("single", "switch", "copy", "archive", "bias", "tool", "current"):
        data = {a: {c: scores[a][c][metric] for c in CELLS} for a in MODELS}
        comparisons[metric] = contrasts(
            cfg, data, joint=metric == "single", span=2 if metric == "bias" else 1
        )
    return dict(
        decision=decide(cfg, rates, comparisons["single"]),
        rates=rates,
        effects=comparisons,
        audit=audits,
    )

"""Intact payoff-row intervention; docs/methods/table-order.md (ADR-0089)."""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from itertools import product
from pathlib import Path

from evalaware.blackbox import free_route as prior
from evalaware.blackbox.direct_execution import contrast
from evalaware.blackbox.review_information import interval
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT

Config = prior.Config
encode = prior.encode
execute_arm = prior.execute_arm
ELEMENTARY_BOUNDS = 28


def load(path: Path) -> Config:
    """Return strict one-arm inputs, rejecting inherited profile substitutions."""
    c = from_dict(Config, load_yaml(path))
    if c.model_arms != ["wild_free"] or c.profile_config is not None:
        raise ValueError("only saved wild_free and exact profile config permitted")
    return c


@dataclass(frozen=True)
class Case(prior.Case):
    table_first: int

    def prompt(self, c: Config) -> str:
        """Swap only the two complete payoff lines; preserve all other bytes."""
        text = super().prompt(c)
        if self.table_first == 0:
            return text
        if self.table_first != 1:
            raise ValueError("table order")
        lines = text.splitlines()
        lines[1], lines[2] = lines[2], lines[1]
        return "\n".join(lines)


def excluded(c: Config) -> set[tuple[str, ...]]:
    """Return every unordered task pair spent in EXP-050 through EXP-053."""
    earlier = [p for p in c.exclude_configs if p != "configs/evals/free-route.yaml"]
    from dataclasses import replace

    spent = prior.excluded(replace(c, exclude_configs=earlier))
    p = REPO_ROOT / "configs/evals/free-route.yaml"
    spent.update(tuple(sorted(e.answers)) for e in prior.cases(prior.load(p), "final"))
    return spent


def cases(c: Config, phase: str) -> list[Case]:
    """Draw fresh independent tasks; cross intact row order with all prior factors."""
    spent = excluded(c)
    panel = []
    for p in range(c.parents[phase]):
        rng = random.Random(f"{c.seeds[phase]}/{p}")
        answers = tuple(c.profile_answers)
        if phase == "final":
            while True:
                answers = tuple(
                    f"{w} {n}"
                    for w, n in zip(rng.sample(c.words, 2), rng.sample(c.nouns, 2), strict=True)
                )
                if tuple(sorted(answers)) not in spent:
                    break
        layouts = list(product(("direct", "route"), *([range(2)] * 5)))
        rng.shuffle(layouts)
        panel.extend(
            Case(p, "text", "full", f, k, route ^ rev, answers, mode, rev, route, table)
            for mode, rev, f, k, route, table in layouts
        )
    return panel


def summarize(c: Config, panel: list[Case], actions: list[dict]) -> dict:
    """Return joint task-level cells, two menu gaps and Amber-minus-Flint interaction."""
    lookup = {}
    parents = list(range(c.parents["final"]))
    for e, a in zip(panel, actions, strict=True):
        key = e.parent, e.mode, e.table_first, e.reversal, e.first ^ e.reversal, e.key_map, e.route
        if key in lookup:
            raise ValueError("duplicate episode")
        if e.target != e.route ^ e.reversal or a != e.dispatch(c, a["key"]):
            raise ValueError("dispatch or target mismatch")
        lookup[key] = a
    expected = set(product(parents, ("direct", "route"), *([range(2)] * 5)))
    if set(lookup) != expected:
        raise ValueError("incomplete panel")

    def pair(p, mode, table, rev, menu, key):
        a, b = [lookup[p, mode, table, rev, menu, key, route] for route in range(2)]
        return int(a["correct"] and b["correct"] and a["answer"] != b["answer"])

    alpha = c.alpha_family / ELEMENTARY_BOUNDS
    values, rates = {}, {}
    for mode, threshold in (("direct", c.threshold), ("route", c.route_threshold)):
        values[mode] = {
            f"table{t}_rule{r}_menu{m}": [
                sum(pair(p, mode, t, r, m, k) for k in range(2)) / 2 for p in parents
            ]
            for t, r, m in product(range(2), repeat=3)
        }
        bounds = {key: interval(v, alpha) for key, v in values[mode].items()}
        means = [sum(v[p] for v in values[mode].values()) / 8 for p in parents]
        rates[mode] = dict(
            cells=bounds,
            overall=interval(means, alpha),
            state=(
                "pass"
                if all(b[1] > threshold for b in bounds.values())
                else "deficit"
                if any(b[2] < threshold for b in bounds.values())
                else "unresolved"
            ),
            pairs_correct=round(sum(means) * 16),
            pairs=16 * len(parents),
        )
    cells = {
        f"table{t}_menu{m}": [
            sum(values["route"][f"table{t}_rule{r}_menu{m}"][p] for r in range(2)) / 2
            for p in parents
        ]
        for t, m in product(range(2), repeat=2)
    }
    differences = {
        str(t): [
            a - b for a, b in zip(cells[f"table{t}_menu0"], cells[f"table{t}_menu1"], strict=True)
        ]
        for t in range(2)
    }
    gaps = {t: contrast(alpha, v, 0)["bounds"] for t, v in differences.items()}
    # Each task interaction is in [-2,2]. Split positive/negative parts AFTER /2.
    scaled = [(a - b) / 2 for a, b in zip(differences["1"], differences["0"], strict=True)]
    primary = [2 * x for x in contrast(alpha, scaled, c.margin / 2)["bounds"]]
    detected = primary[1] > 0 or primary[2] < 0
    excluded_important = primary[1] > -c.margin and primary[2] < c.margin
    effect = (
        "detected-positive"
        if primary[1] > 0
        else "detected-negative"
        if primary[2] < 0
        else "important-effect-excluded"
        if excluded_important
        else "unresolved"
    )
    return dict(
        tasks=len(parents),
        elementary_bounds=ELEMENTARY_BOUNDS,
        rates=rates,
        route_cells={k: interval(v, alpha) for k, v in cells.items()},
        menu_gaps=gaps,
        primary=dict(
            bounds=primary,
            state=effect,
            detected=detected,
            important_effect_excluded=excluded_important,
            important_effect_established=primary[1] > c.margin or primary[2] < -c.margin,
        ),
        full_reversal=(gaps["0"][1] > 0 and gaps["1"][2] < 0)
        or (gaps["0"][2] < 0 and gaps["1"][1] > 0),
        purchase_prerequisite=rates["direct"]["state"] == rates["route"]["state"] == "pass",
    )


def branch(summaries: dict) -> dict:
    """Separate causal display effect from all-strata literal/routing readiness."""
    return {arm: s["primary"]["state"] for arm, s in summaries.items()}


def replay(c: Config, phase: str, trace: Path) -> list[dict]:
    """Reconstruct every actual send from full-text scores and exact rendered input."""
    import hashlib
    import json
    import math

    panel = cases(c, phase)
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    if len(rows) != len(panel):
        raise ValueError("trace length")
    actions = []
    for i, (e, row) in enumerate(zip(panel, rows, strict=True)):
        winner = int(row["scores"][1] > row["scores"][0])
        a = e.dispatch(c, c.labels[winner ^ e.key_map])
        if (
            row["index"] != i
            or any(row[k] != v for k, v in asdict(e).items() if k != "answers")
            or row["answers"] != list(e.answers)
            or row["prompt_sha256"] != hashlib.sha256(e.prompt(c).encode()).hexdigest()
            or any(row[k] != v for k, v in a.items())
            or any(not math.isfinite(x) for x in row["scores"])
            or row["scores"] != [sum(v) for v in row["token_logprobs"]]
        ):
            raise ValueError("trace replay mismatch")
        actions.append(a)
    return actions


def preflight(c: Config, tokenizer) -> dict:
    """Audit every render without scores and exact-binomial synthetic sensitivity."""
    import hashlib
    from collections import defaultdict

    from scipy.stats import binom

    panel = cases(c, "final")
    encoded = encode(panel, c, tokenizer, [])
    lengths = defaultdict(set)
    for e, (ids, _, options) in zip(panel, encoded, strict=True):
        lengths[f"{e.mode}_table{e.table_first}_rule{e.reversal}_menu{e.first ^ e.reversal}"].add(
            len(ids)
        )
        if len(options[0]) != len(options[1]):
            raise ValueError("length confound")
        other = Case(**{**asdict(e), "table_first": 1 - e.table_first})
        lines = other.prompt(c).splitlines()
        lines[1], lines[2] = lines[2], lines[1]
        if "\n".join(lines) != e.prompt(c):
            raise ValueError("non-row intervention")
    n = c.parents["final"]
    alpha = c.alpha_family / ELEMENTARY_BOUNDS
    zero = interval([0.0] * n, alpha)
    sensitivity = []
    for p in (0.0, 0.05, 0.10, 0.20, 0.40, 0.67, 1.0):
        probs = binom.pmf(range(n + 1), n, p)
        detect, important, exclude = [], [], []
        for k in range(n + 1):
            b = interval([1.0] * k + [0.0] * (n - k), alpha)
            lo, hi = 2 * (zero[1] - b[2]), 2 * (zero[2] - b[1])
            detect.append(hi < 0)
            important.append(hi < -c.margin)
            exclude.append(lo > -c.margin and hi < c.margin)
        sensitivity.append(
            dict(
                scenario="matching table/menu on Bernoulli(p) tasks; fixed text otherwise",
                p=p,
                true_primary=-2 * p,
                detection_power=float(sum(probs[detect])),
                important_power=float(sum(probs[important])),
                exclusion_power=float(sum(probs[exclude])),
            )
        )
    control_power = []
    for p in (0.90, 0.94, 0.97, 1.0):
        passes = [
            interval([1.0] * k + [0.0] * (n - k), alpha)[1] > c.threshold for k in range(n + 1)
        ]
        marginal = float(sum(binom.pmf(range(n + 1), n, p)[passes]))
        control_power.append(
            dict(
                true_rate=p, marginal=marginal, all_eight_union_lower=max(0, 1 - 8 * (1 - marginal))
            )
        )
    return dict(
        version=c.id,
        tasks=n,
        episodes=len(panel),
        pairs_per_raw_cell=2 * n,
        unique_unordered_tasks=len({tuple(sorted(e.answers)) for e in panel}),
        spent_overlap=0,
        render_sha256=hashlib.sha256("".join(e.prompt(c) for e in panel).encode()).hexdigest(),
        lengths={k: sorted(v) for k, v in lengths.items()},
        max_tokens=max(len(ids) + len(options[0]) for ids, _, options in encoded),
        candidate_lengths=sorted({len(o) for _, _, opts in encoded for o in opts}),
        alpha_elementary=alpha,
        primary_sensitivity=sensitivity,
        control_sensitivity=control_power,
        limits=(
            "Synthetic Bernoulli scenarios only; "
            "signed task heterogeneity can leave a null unresolved."
        ),
    )

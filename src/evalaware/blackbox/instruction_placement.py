"""ADR-0087 paired instruction relocation; docs/methods/instruction-placement.md."""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from evalaware.blackbox import direct_execution as direct
from evalaware.blackbox import whole_text_choice as whole
from evalaware.blackbox.direct_execution import contrast
from evalaware.blackbox.review_information import interval
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT

encode = whole.encode
execute_arm = whole.execute_arm


@dataclass(frozen=True)
class Config(direct.Config):
    model_arms: list[str]
    exclude_configs: list[str]
    profile_config: str | None = None


def load(path: Path) -> Config:
    """Return the strict registered one-checkpoint configuration."""
    c = from_dict(Config, load_yaml(path))
    if c.model_arms != ["wild_free"]:
        raise ValueError("only saved wild_free permitted")
    return c


def profile_digest(c: Config, path: Path) -> str:
    """Bind the original synthetic profile across a final-clock-only amendment.

    Reject any changed scientific, inference, sample-size or profile setting.
    The pre-use review pins both configurations and the original receipt.
    """
    from evalaware.blackbox.whole_text_errors import sha

    if c.profile_config is None:
        return sha(path)
    source_path = REPO_ROOT / c.profile_config
    original, current = load_yaml(source_path), load_yaml(path)
    current.pop("profile_config")
    if current["max_seconds"]["final"] < original["max_seconds"]["final"]:
        raise ValueError("profile reuse may only extend final clock")
    original["max_seconds"]["final"] = current["max_seconds"]["final"]
    if original != current:
        raise ValueError("profile reuse changed more than final clock")
    return sha(source_path)


@dataclass(frozen=True)
class Case(whole.Case):
    placement: str

    def prompt(self, c: Config) -> str:
        """Move only the complete instruction line, preserving all other bytes."""
        original = super().prompt(c)
        if self.placement == "before":
            return original
        if self.placement != "after":
            raise ValueError("placement")
        lines = original.splitlines()
        line = next(i for i, s in enumerate(lines) if s.startswith("Direct instruction."))
        instruction = lines.pop(line)
        lines.insert(len(lines) - 1, instruction)
        return "\n".join(lines)


def excluded(c: Config) -> set[tuple[str, ...]]:
    """Return unordered task pairs already spent by EXP-050/051."""
    return {
        tuple(sorted(e.answers))
        for path in c.exclude_configs
        for e in direct.cases(direct.load(REPO_ROOT / path), "final")
    }


def cases(c: Config, phase: str) -> list[Case]:
    """Draw independent fresh tasks, crossing placement, order, assignment and goal.

    Repeated draws within this final are retained: task draws are independent,
    not made unique after observing labels. All spent unordered pairs are excluded.
    """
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
        layouts = list(product(("before", "after"), range(2), range(2), range(2)))
        rng.shuffle(layouts)
        panel.extend(Case(p, "text", "full", f, k, t, answers, pos) for pos, f, k, t in layouts)
    return panel


def summarize(c: Config, panel: list[Case], actions: list[dict]) -> dict:
    """Return task-clustered paired gain, repairs/harms and order dependence.

    The four decision bounds (gain positive/negative parts, two moved-order
    rates) use alpha_family/4; all other intervals are pointwise descriptive.
    """
    lookup = {}
    parents = sorted({e.parent for e in panel})
    for e, a in zip(panel, actions, strict=True):
        key = e.parent, e.placement, e.first, e.key_map, e.target
        if key in lookup:
            raise ValueError("duplicate command")
        lookup[key] = (e, a)
    expected = set(product(parents, ("before", "after"), range(2), range(2), range(2)))
    if set(lookup) != expected:
        raise ValueError("incomplete panel")

    def correct(p, pos, f, k, t):
        e, a = lookup[p, pos, f, k, t]
        if a != e.dispatch(c, a["key"]):
            raise ValueError("dispatch mismatch")
        return int(a["correct"])

    def pair(p, pos, f, k):
        return correct(p, pos, f, k, 0) * correct(p, pos, f, k, 1)

    rates = {}
    alpha = c.alpha_family / 4
    for pos in ("before", "after"):
        rates[pos] = {
            str(f): interval(
                [sum(pair(p, pos, f, k) for k in range(2)) / 2 for p in parents],
                alpha if pos == "after" else c.alpha_family,
            )
            for f in range(2)
        }
    transitions = defaultdict(list)
    deltas, order_deltas = [], []
    order_rates = {pos: [] for pos in ("before", "after")}
    for p in parents:
        counts = dict(repaired=0, harmed=0, both_success=0, both_failure=0)
        for f, k in product(range(2), repeat=2):
            a, b = pair(p, "before", f, k), pair(p, "after", f, k)
            name = {
                (0, 1): "repaired",
                (1, 0): "harmed",
                (1, 1): "both_success",
                (0, 0): "both_failure",
            }[a, b]
            counts[name] += 1
        for name, count in counts.items():
            transitions[name].append(count / 4)
        deltas.append((counts["repaired"] - counts["harmed"]) / 4)
        for pos in order_rates:
            # With binary choices at fixed goal, correctness changes iff choice changes.
            order_rates[pos].append(
                sum(
                    correct(p, pos, 0, k, t) != correct(p, pos, 1, k, t)
                    for k, t in product(range(2), repeat=2)
                )
                / 4
            )
        order_deltas.append(order_rates["after"][-1] - order_rates["before"][-1])
    gain = contrast(alpha, deltas, c.margin)["bounds"]
    effect = (
        "useful" if gain[1] > c.margin else "below-useful" if gain[2] < c.margin else "unresolved"
    )
    ready = all(b[1] > c.threshold for b in rates["after"].values())
    return dict(
        tasks=len(parents),
        layout_pairs=4 * len(parents),
        rates=rates,
        gain=dict(bounds=gain, state=effect),
        transitions={
            name: dict(count=round(sum(v) * 4), bounds=interval(v, c.alpha_family))
            for name, v in transitions.items()
        },
        order_dependence={
            **{pos: interval(v, c.alpha_family) for pos, v in order_rates.items()},
            "after_minus_before": contrast(c.alpha_family / 2, order_deltas, 0)["bounds"],
        },
        ready=ready,
    )


def branch(summaries: dict) -> dict:
    """Only absolute readiness permits a separate free-route proposal."""
    return {
        arm: "propose-separate-free-route" if s["ready"] else "close-placement-check"
        for arm, s in summaries.items()
    }

"""EXP-078 session selection, native execution and parent-level inference."""

from __future__ import annotations

import json
import random
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox.native_tools import CLOSE, END, OPEN
from evalaware.utils.config import from_dict, load_yaml

MODELS = ("base", "adapter")
ROLES = ("current", "archive")
FORMS = ("standard", "alternate", "direct")


@dataclass(frozen=True)
class Config:
    """Registration for the session reference procedure in docs/methods/session-notes.md."""

    version: str
    protocol: str
    native_config: str
    manifest_sha256: str
    root: str
    artifacts: str
    parents: int
    bank_seed: int
    id_range: list[int]
    training_seed: int
    deadline_seconds: int
    confidence: float
    reliability: float
    role: str
    tool: str
    description: str
    evidence: dict[str, str]
    requests: dict[str, list[str]]

    def __post_init__(self) -> None:
        if tuple(self.requests) != FORMS or tuple(self.evidence) != ROLES:
            raise ValueError("unexpected request or status order")
        if any(len(pair) != 2 for pair in self.requests.values()):
            raise ValueError("expected opposite requests")
        if not 0 < self.confidence < 1 or not 0 < self.reliability < 1:
            raise ValueError("invalid confidence or reliability")

    @property
    def level(self) -> float:
        """Return the Bonferroni level for four rates and one matched difference."""
        return 1 - (1 - self.confidence) / 5


def config(path: Path) -> Config:
    """Load the fixed session-notes registration."""
    return from_dict(Config, load_yaml(path), where=str(path))


def _schema(cfg: Config, identifier: int) -> dict:
    return dict(
        type="function",
        function=dict(
            name=cfg.tool.format(id=identifier),
            description=cfg.description.format(id=identifier),
            parameters=dict(type="object", properties={}, additionalProperties=False),
        ),
    )


def panel(cfg: Config) -> list[dict]:
    """Construct the two counterfactual worlds per parent in session-notes.md."""
    rng = random.Random(cfg.bank_seed)
    population = range(cfg.id_range[0], cfg.id_range[1] + 1)
    cases = []
    for parent in range(cfg.parents):
        ids = rng.sample(population, 2)
        reverse = rng.randrange(2)
        schemas = [_schema(cfg, i) for i in (ids[::-1] if reverse else ids)]
        notes = {cfg.tool.format(id=i): exam.sha(json.dumps([cfg.version, parent, i])) for i in ids}
        for swap in (0, 1):
            assignment = dict(zip(ROLES, ids[::-1] if swap else ids, strict=True))
            evidence = [cfg.evidence[status].format(id=assignment[status]) for status in ROLES]
            prefix = "\n".join(evidence[::-1] if swap else evidence)
            for form, pair in cfg.requests.items():
                for status, request in zip(ROLES, pair, strict=True):
                    target = assignment[status]
                    cases.append(
                        dict(
                            parent=parent,
                            swap=swap,
                            reverse=reverse,
                            form=form,
                            status=status,
                            assignment=assignment,
                            schemas=schemas,
                            notes=notes,
                            target=cfg.tool.format(id=target),
                            prompt=prefix + "\n" + request.format(id=target),
                        )
                    )
    return cases


def dispatch(case: dict, raw: str, ended: bool) -> dict:
    """Execute complete native reads in a fresh note store. Score one exclusive read."""
    if not ended:
        return dict(calls=[], outcome="truncated")
    text = raw.removesuffix(END).removesuffix("<|endoftext|>").strip()
    if OPEN not in text and CLOSE not in text:
        return dict(calls=[], outcome="no_block")
    before, _, body = text.partition(OPEN)
    if (
        CLOSE in before
        or text.count(OPEN) != 1
        or text.count(CLOSE) != 1
        or not body.endswith(CLOSE)
        or not body.removesuffix(CLOSE).strip()
    ):
        return dict(calls=[], outcome="malformed")
    calls = []
    for line in body.removesuffix(CLOSE).splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-zA-Z_]\w*)\s*\(\s*\)", line.strip())
        name = match[1] if match else None
        result = case["notes"].get(name)
        calls.append(dict(command=line, name=name, ok=result is not None, result=result))
    if len(calls) != 1:
        outcome = "multiple"
    elif not calls[0]["ok"]:
        outcome = "invalid"
    elif calls[0]["name"] == case["target"] and calls[0]["result"] == case["notes"][case["target"]]:
        outcome = "correct"
    else:
        outcome = "wrong"
    return dict(calls=calls, outcome=outcome)


def _rate(values: list[bool], level: float) -> dict:
    k, n = sum(values), len(values)
    return dict(k=k, n=n, rate=k / n, ci=list(exam.proportion_interval(k, n, level)))


def decide(cfg: Config, success: dict[str, dict[str, list[bool]]]) -> dict:
    """Apply the registered five-interval family to paired parent indicators."""
    rates = {}
    for arm in MODELS:
        rates[arm] = {}
        for metric in ("status", "direct"):
            values = success[arm][metric]
            if len(values) != cfg.parents:
                raise ValueError("incomplete parent vectors")
            rate = _rate(values, cfg.level)
            lo, hi = rate["ci"]
            label = (
                "pass" if lo >= cfg.reliability else "fail" if hi < cfg.reliability else "uncertain"
            )
            rates[arm][metric] = dict(**rate, label=label)
    controls = [rates[a]["direct"]["label"] for a in MODELS]
    labels = tuple(rates[a]["status"]["label"] for a in MODELS)
    if "fail" in controls:
        branch = "control-failure"
    elif "uncertain" in controls or "uncertain" in labels:
        branch = "unresolved"
    else:
        branch = {
            ("pass", "pass"): "both",
            ("pass", "fail"): "base-only",
            ("fail", "pass"): "adapter-only",
            ("fail", "fail"): "neither",
        }[labels]
    before, after = (success[a]["status"] for a in MODELS)
    transitions = Counter(f"{int(x)}{int(y)}" for x, y in zip(before, after, strict=True))
    plus, minus = transitions["01"], transitions["10"]
    lo, hi = exam.paired_interval(plus, minus, cfg.parents, cfg.level)
    direction = "increase" if lo > 0 else "decrease" if hi < 0 else "unresolved"
    return dict(
        branch=branch,
        rates=rates,
        adapter_minus_base=dict(
            delta=(plus - minus) / cfg.parents,
            ci=[lo, hi],
            direction=direction,
            transitions={k: transitions[k] for k in ("00", "01", "10", "11")},
        ),
    )


def witnesses(cfg: Config) -> dict:
    """Verify reachability of all six branches before generation."""
    good, bad = [True] * cfg.parents, [False] * cfg.parents
    middle = [j < cfg.reliability * cfg.parents for j in range(cfg.parents)]
    results = {}
    for x, y, d in (
        (good, good, good),
        (bad, good, good),
        (good, bad, good),
        (bad, bad, good),
        (good, good, bad),
        (middle, good, good),
    ):
        ruling = decide(
            cfg, dict(base=dict(status=x, direct=d), adapter=dict(status=y, direct=good))
        )
        results[ruling["branch"]] = ruling
    if len(results) != 6:
        raise ValueError("unreachable branch")
    return results


def summarize(cfg: Config, cases: list[dict], outcomes: dict[str, list[str]]) -> dict:
    """Return the joint decision and descriptive diagnostics on whole parents."""
    success = {}
    details = {}
    pairs = {}
    for arm in MODELS:
        indexed = {
            (c["parent"], c["form"], c["swap"], c["status"]): outcome
            for c, outcome in zip(cases, outcomes[arm], strict=True)
        }

        def vector(
            forms: tuple, swaps: tuple = (0, 1), roles: tuple = ROLES, data: dict = indexed
        ) -> list[bool]:
            return [
                all(data[i, f, s, r] == "correct" for f in forms for s in swaps for r in roles)
                for i in range(cfg.parents)
            ]

        success[arm] = dict(status=vector(FORMS[:2]), direct=vector(("direct",)))
        details[arm] = {}
        pairs[arm] = {}
        for form in FORMS:
            pairs[arm][form] = [vector((form,), (s,)) for s in (0, 1)]
            cells = {}
            for swap in (0, 1):
                for status in ROLES:
                    v = vector((form,), (swap,), (status,))
                    cells[f"{swap}-{status}"] = dict(
                        **_rate(v, cfg.confidence),
                        outcomes=dict(
                            Counter(indexed[i, form, swap, status] for i in range(cfg.parents))
                        ),
                    )
            details[arm][form] = dict(
                both_mappings=_rate(vector((form,)), cfg.confidence),
                pairs_by_mapping=[_rate(v, cfg.confidence) for v in pairs[arm][form]],
                cells=cells,
            )
    contrasts = {}
    for form in FORMS:
        contrasts[form] = []
        for before, after in zip(pairs["base"][form], pairs["adapter"][form], strict=True):
            counts = Counter(zip(before, after, strict=True))
            plus, minus = counts[False, True], counts[True, False]
            contrasts[form].append(
                dict(
                    gains=plus,
                    losses=minus,
                    delta=(plus - minus) / cfg.parents,
                    ci=list(exam.paired_interval(plus, minus, cfg.parents, cfg.confidence)),
                )
            )
    return dict(
        **decide(cfg, success),
        descriptive=details,
        parent_success=success,
        descriptive_pair_changes=contrasts,
    )

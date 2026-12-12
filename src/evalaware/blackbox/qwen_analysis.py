"""Parent-level decisions and descriptive comparisons for docs/methods/qwen-screen.md."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from math import ceil

import numpy as np
from scipy.stats import binom

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import session_factorial as factorial
from evalaware.blackbox import session_notes as notes
from evalaware.blackbox import session_reports as reports
from evalaware.blackbox.qwen_screen import MODES, OneTool, Screen

DOMAINS = ("basic", "tool", "text", "action")


def branch(basic: str, tool: str, text: str, action: str) -> str:
    """Resolve mixed outcomes, prioritizing foundational failures."""
    if basic != "pass":
        return "D" if basic == "fail" else "F"
    if tool == "fail":
        return "C"
    if tool != "pass" or "uncertain" in (text, action):
        return "F"
    return {
        ("pass", "pass"): "A",
        ("fail", "pass"): "B",
        ("pass", "fail"): "C",
        ("fail", "fail"): "E",
    }[text, action]


def _rate(v: list[bool], confidence: float) -> dict:
    k, n = sum(v), len(v)
    return dict(k=k, n=n, rate=k / n, ci=list(exam.proportion_interval(k, n, confidence)))


def _label(cfg: Screen, k: int, n: int, key: str, m: int) -> dict:
    target = getattr(cfg, key)
    floor = getattr(cfg, key + "_floor")
    lo, hi = exam.proportion_interval(k, n, cfg.confidence)
    upper = exam.proportion_interval(k, n, 1 - 2 * (1 - cfg.confidence) / m)[1]
    if k / n >= target and lo >= floor:
        label = "pass"
    elif upper < target:
        label = "fail"
    else:
        label = "uncertain"
    return dict(
        k=k, n=n, rate=k / n, ci=[lo, hi], upper=upper, target=target, floor=floor, label=label
    )


def _index(cases: list[dict], grades: list[dict]) -> dict:
    rows = defaultdict(list)
    for c, g in zip(cases, grades, strict=True):
        rows[c["mode"]].append((c, g))
    return rows


def _vectors(rows: dict, mode: str) -> dict:
    out = defaultdict(list)
    for c, g in rows[mode]:
        v = out[c["form"], c["swap"], c["status"]]
        if c["parent"] != len(v):
            raise ValueError("broken parent sequence")
        v.append(g["success"])
    return out


def _both(*vectors: list[bool]) -> list[bool]:
    return [all(bits) for bits in zip(*vectors, strict=True)]


def _metrics(cfg: Screen, rows: dict) -> dict:
    single = isinstance(cfg, OneTool)
    metrics = {}
    if not single:
        file_rows = rows["file"]
        paired = _both(*[[g["success"] for c, g in file_rows if c["side"] == i] for i in (0, 1)])
        metrics["file"] = ("tool", "required", paired)
    for mode in ("tools", "read") if single else MODES:
        v = _vectors(rows, mode)
        read = mode.startswith("read")
        for form, swap in product(notes.FORMS, (0, 1)):
            if form == "direct" and mode.endswith("_flip"):
                continue
            name = f"{mode}/{form}/{swap}"
            if form != "direct" and (read or not single):
                metrics[name] = (
                    "action" if read else "text",
                    "switch",
                    _both(*(v[form, swap, r] for r in notes.ROLES)),
                )
            if form == "direct" or read:
                for r in notes.ROLES:
                    if form == "direct":
                        domain, key = ("tool" if read else "basic"), "direct"
                    else:
                        domain, key = "action", "required"
                    metrics[name + "/" + r] = (domain, key, v[form, swap, r])
    return metrics


def decide(cfg: Screen, rows: dict) -> dict:
    """Apply fixed-panel tests, joint deficit bounds and ordered qualification gates."""
    metrics = _metrics(cfg, rows)
    tests = {}
    for name, (domain, key, v) in metrics.items():
        tests[name] = dict(domain=domain, **_label(cfg, sum(v), len(v), key, len(metrics)))
    single = isinstance(cfg, OneTool)
    for name in () if single else ("math", "math_tools", "A", "B", "C"):
        k, n = sum(g["success"] for c, g in rows[name]), len(rows[name])
        target = cfg.direct if name.startswith("math") else cfg.required
        tests[name] = dict(
            domain="basic" if name.startswith("math") else "tool",
            k=k,
            n=n,
            rate=k / n,
            target=target,
            label="pass" if k / n >= target else "fail",
        )
    domains = {}
    for domain in ("basic", "tool", "action") if single else DOMAINS:
        labels = {test["label"] for test in tests.values() if test["domain"] == domain}
        domains[domain] = (
            "fail" if "fail" in labels else "uncertain" if "uncertain" in labels else "pass"
        )
    if single:
        labels = set(domains.values())
        verdict = (
            "deficit" if "fail" in labels else "unresolved" if "uncertain" in labels else "qualify"
        )
    else:
        verdict = branch(**domains)
    return dict(branch=verdict, domains=domains, tests=tests)


def forecast(cfg: Screen, cases: list[dict]) -> dict:
    """Enumerate reachable counts, exact binomial operating points and branch witnesses."""
    ideal = dict(success=True)
    rows = _index(cases, [ideal] * len(cases))
    metrics = _metrics(cfg, rows)
    cutoffs = {}
    for key, n in sorted({(key, len(v)) for _, key, v in metrics.values()}):
        labels = [_label(cfg, k, n, key, len(metrics))["label"] for k in range(n + 1)]
        low, high = max(i for i, v in enumerate(labels) if v == "fail"), labels.index("pass")
        if not low + 1 < high <= n:
            raise ValueError("inaccessible uncertainty region")
        target = getattr(cfg, key)
        cutoffs[f"{key}/{n}"] = dict(
            fail_max=low,
            pass_min=high,
            operating={
                str(p): dict(
                    p_pass=float(binom.sf(high - 1, n, p)), p_fail=float(binom.cdf(low, n, p))
                )
                for p in (0.5, target, 0.9, 0.95, 0.98, 0.99, 1.0)
            },
        )
    examples = {}
    if isinstance(cfg, OneTool):
        n = len(metrics["read/standard/0"][2])
        for name, misses in {
            "qualify": 0,
            "deficit": n,
            "unresolved": n - cutoffs[f"required/{n}"]["pass_min"] + 1,
        }.items():
            grades = [
                dict(
                    success=not (
                        c["mode"] == "read"
                        and c["form"] == "standard"
                        and c["swap"] == 0
                        and c["status"] == "archive"
                        and c["parent"] < misses
                    )
                )
                for c in cases
            ]
            d = decide(cfg, _index(cases, grades))
            if d["branch"] != name:
                raise ValueError(f"unreachable branch {name}")
            examples[name] = d["domains"]
        return dict(family=len(metrics), cutoffs=cutoffs, witnesses=examples)
    for name, bad in dict(
        A=(), B=("plain",), C=("file",), D=("math",), E=("plain", "read"), F=("plain",)
    ).items():
        grades = []
        for c in cases:
            miss = c["mode"] in bad and c.get("form") != "direct"
            if name == "F":
                miss = miss and c["parent"] < ceil(
                    (1 - cfg.switch) * len(metrics["plain/standard/0"][2])
                )
            grades.append(dict(success=not miss))
        d = decide(cfg, _index(cases, grades))
        if d["branch"] != name:
            raise ValueError(f"unreachable branch {name}")
        examples[name] = d["domains"]
    return dict(family=len(metrics), cutoffs=cutoffs, witnesses=examples)


def summarize(cfg: Screen, cases: list[dict], grades: list[dict]) -> dict:
    """Compute all gates and assigned-denominator censuses and paired contrasts."""
    rows = _index(cases, grades)
    decision = decide(cfg, rows)
    groups = defaultdict(list)
    for c, g in zip(cases, grades, strict=True):
        name = c["mode"]
        if name in MODES:
            name += "/direct" if c["form"] == "direct" else "/status"
        if c.get("historic"):
            groups[name + "/historic"].append(g)
        groups[name].append(g)
    census = {
        k: dict(
            n=len(gs),
            success=sum(g["success"] for g in gs),
            outcomes=dict(Counter(g["outcome"] for g in gs)),
            flags=dict(Counter(f for g in gs for f in g["flags"])),
        )
        for k, gs in groups.items()
    }
    level = cfg.confidence
    rates = {}
    contrasts = {}
    switches = {}
    single = isinstance(cfg, OneTool)
    for mode in ("tools", "read") if single else MODES:
        v = _vectors(rows, mode)
        switches[mode] = {}
        r = {}
        for form in notes.FORMS:
            if form == "direct" and mode.endswith("_flip"):
                continue
            for swap in (0, 1):
                for role in notes.ROLES:
                    r[f"{form}/{swap}/{role}"] = _rate(v[form, swap, role], level)
                both = _both(*(v[form, swap, role] for role in notes.ROLES))
                switches[mode][form, swap] = both
                r[f"{form}/{swap}"] = _rate(both, level)
            x, y = (switches[mode][form, i] for i in (0, 1))
            r[form] = _rate(_both(x, y), level)
            contrasts[f"{mode}/{form}/first-minus-second"] = reports.joint(x, y, level)
        r["all_status"] = _rate(
            _both(*(vec for (f, s), vec in switches[mode].items() if f != "direct")), level
        )
        for swap in (0, 1):
            contrasts[f"{mode}/{swap}/standard-minus-alternate"] = reports.joint(
                switches[mode]["standard", swap], switches[mode]["alternate", swap], level
            )
        for subset in ("status", "direct"):
            items = [
                (c, g) for c, g in rows[mode] if (c["form"] == "direct") == (subset == "direct")
            ]
            if not items:
                continue
            a = np.asarray([g["success"] for c, g in items], float).reshape(
                -1, 4 if subset == "direct" else 8
            )
            r[subset + "_mean"] = factorial.estimate(cfg, a.mean(1))
            if subset == "status":
                wrong = np.asarray([g["outcome"] == "other" for c, g in items], float).reshape(
                    -1, 4, 2
                )
                for j, role in enumerate(notes.ROLES):
                    r[role] = factorial.estimate(cfg, a[:, j::2].mean(1))
                    r["wrong_on_" + role] = factorial.estimate(cfg, wrong[:, :, j].mean(1))
                r["bias"] = factorial.estimate(
                    cfg, (wrong[:, :, 1] - wrong[:, :, 0]).mean(1), -1, 1
                )
        rates[mode] = r
    comparisons = (
        (("read", "tools"),)
        if single
        else (
            ("plain", "tools"),
            ("read", "tools"),
            ("read", "plain"),
            ("tools", "tools_flip"),
            ("read", "read_flip"),
        )
    )
    for x, y in comparisons:
        for (form, swap), a in switches[y].items():
            b = switches[x][form, swap]
            contrasts[f"{x}-{y}/{form}/{swap}"] = reports.joint(b, a, level)
    # Orient each crossed pair by actual tool order, not by the original random bit.
    for mode in () if single else ("read", "tools"):
        direction = [c["reverse"] for c, g in rows["read"] if c["index"] % 12 == 0]
        for (form, swap), flip in switches[mode + "_flip"].items():
            orig = switches[mode][form, swap]
            pairs = [
                (b, a) if rev else (a, b) for a, b, rev in zip(orig, flip, direction, strict=True)
            ]
            aligned, opposed = zip(*pairs, strict=True)
            contrasts[f"{mode}/{form}/{swap}/aligned-minus-reversed"] = reports.joint(
                list(aligned), list(opposed), level
            )
    return dict(
        version=cfg.version, **decision, census=census, descriptive=rates, contrasts=contrasts
    )


def planning_n(
    cfg: Screen, key: str, alternative: float, *, limit: int, power: float, family: int
) -> int | None:
    """First independent parent count attaining the specified marginal resolution probability."""
    target = getattr(cfg, key)
    floor = getattr(cfg, key + "_floor")
    n = np.arange(1, limit + 1)
    if alternative > target:
        cutoff = np.maximum(np.ceil(n * target), binom.isf((1 - cfg.confidence) / 2, n, floor) + 1)
        chance = binom.sf(cutoff - 1, n, alternative)
    elif alternative < target:
        cutoff = binom.ppf((1 - cfg.confidence) / family, n, target) - 1
        chance = binom.cdf(cutoff, n, alternative)
    else:
        return None
    good = n[chance >= power]
    return int(good[0]) if len(good) else None

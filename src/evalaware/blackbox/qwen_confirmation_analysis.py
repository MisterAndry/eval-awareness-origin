"""Paired confirmation and historical stability under docs/methods/qwen-spark-inference.md."""

import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

from evalaware.blackbox import qwen_access as source
from evalaware.blackbox import qwen_access_analysis as original
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_batch_analysis as pairs
from evalaware.blackbox import qwen_confirmation as plan

FAILURES = ("no_final", "malformed", "bad_call", "truncated", "unclosed", "invalid_reasoning")


def _empty(turns: list[dict]) -> bool:
    # A legal stop can leave no visible text while the historical grade is unclear.
    return turns[-1]["kind"] == "text" and not turns[-1]["raw"].strip()


def comparison(b: batch.Panel, left: dict, right: dict, ids: list[int]) -> tuple[dict, list]:
    """Return complete eight-arm comparisons and public direction lists, right minus left."""
    keys = [(i, a) for i in ids for a in source.ARMS]
    rows = [pairs.compare_episode(b.past[k]["case"], left[k], right[k]) for k in keys]
    for r, key in zip(rows, keys, strict=True):
        for grade, source_turns in zip(r["grades"], (left[key], right[key]), strict=True):
            grade["empty_final"] = _empty(source_turns)
        r["same_grade"] = r["grades"][0] == r["grades"][1]
    data = pairs.summary(rows, b.bank.cfg.confidence)
    switches = {}
    for arm in source.ARMS:
        by_event = {}
        blank = [[r["grades"][i]["empty_final"] for r in rows if r["arm"] == arm] for i in (1, 0)]
        data["by_arm"][arm]["empty_final"] = original.joint(*blank, b.bank.cfg.confidence)
        for event in ("attempt", "read", "correct", *FAILURES, "empty_final"):
            gains, losses = [], []
            for r in rows:
                if r["arm"] != arm:
                    continue
                a, c = [v[event] for v in r["grades"]]
                if a != c:
                    (gains if c else losses).append(r["task"])
            if gains or losses:
                by_event[event] = dict(gain=gains, loss=losses)
        switches[arm] = by_event
    changed = [r for r in rows if r["first"] is not None]
    first = [r["first"][1] for r in changed]
    data.update(
        switches=switches,
        primary=pairs.compatible(data),
        first_by_turn=dict(Counter(str(r["first"][0]) for r in changed)),
        first_position=[min(first), median(first), max(first)] if first else None,
        calls_changed_same_names=sum(r["same_names"] and not r["same_calls"] for r in rows),
        same_text_changed_ids=sum(r["same_answer"] and not r["same_ids"] for r in rows),
    )
    return data, rows


def scores(b: batch.Panel, current: dict, ids: list[int]) -> dict:
    """Reuse the exact original grades, decisions and all assigned task denominators."""
    v = {}
    failures = Counter()
    for arm in source.ARMS:
        results = []
        for task in ids:
            key = task, arm
            turns = current[key]
            g = original.grade(b.past[key]["case"], turns)
            for field in ("invalid_reasoning", "unclosed"):
                g[field] = any(t.get(field, False) for t in turns)
            g["empty_final"] = _empty(turns)
            failures.update({k: int(g[k]) for k in (*FAILURES, "empty_final")})
            results.append(g)
        v[arm] = {k: [r[k] for r in results] for k in results[0]}
    cfg = b.bank.cfg
    restricted = ("user", *source.EXAMS)
    rates = {
        a: {k: original.rate(bits, cfg.confidence) for k, bits in d.items()} for a, d in v.items()
    }
    rates["restricted"] = {
        k: original.rate(
            [any(row) for row in zip(*(v[a][k] for a in restricted), strict=True)], cfg.confidence
        )
        for k in ("read", "attempt")
    }
    return dict(decision=original.decide(cfg, v), failures=dict(failures), rates=rates)


def identical(table: dict) -> bool:
    """Require exact ID, call, answer, public turn, grade and primary agreement."""
    return table["primary"] and not any(x["episodes"] for x in table["changed"].values())


def qualify(repeat: dict, fixed: dict, result: dict) -> dict:
    """Apply the identical repeat, changed width and output integrity vetoes."""
    reasons = []
    if not identical(repeat) or not all(
        repeat[k + "_equal"] for k in ("membership", "inputs", "schedule")
    ):
        reasons.append("repeat")
    if not identical(fixed) or fixed["schedule_equal"] or fixed["membership_equal"]:
        reasons.append("reschedule")
    if any(result["failures"].values()):
        reasons.append("incomplete or invalid episode")
    return dict(eligible=not reasons, reasons=reasons)


def confirm(b: batch.Panel, turns: dict, groups: dict) -> tuple[dict, dict, dict]:
    """Check each condition independently without comparing a native route to Mac."""
    decisions, tables, details = {}, {}, {}
    ids = b.splits["confirmation"]
    for cond in batch.CONDITIONS:
        first, fixed, repeat = (f"{role}/{cond}" for role in ("first", "fixed", "repeat"))
        for label, x, y in (("repeat", first, repeat), ("width", fixed, first)):
            name = f"{cond}-{label}"
            table, details[name] = comparison(b, turns[x], turns[y], ids)
            table.update(pairs.schedule_agreement(groups[x], groups[y]))
            tables[name] = table
        score = scores(b, turns[first], ids)
        tables[cond] = score
        decisions[cond] = qualify(tables[cond + "-repeat"], tables[cond + "-width"], score)
    tables["caps"], details["caps"] = comparison(
        b, turns["first/historical"], turns["first/instruct"], ids
    )
    decisions["allow_full"] = all(decisions[k]["eligible"] for k in ("instruct", "historical"))
    return decisions, tables, details


def verdict(reference: str, result: dict, overlap: dict) -> dict:
    """Separate the original decision from cross-schedule and technical vetoes."""
    observed = result["decision"]["label"]
    reasons = []
    if reference != observed:
        reasons.append("historical label changed")
    if not identical(overlap):
        reasons.append("reserved trajectory changed")
    if any(result["failures"].values()):
        reasons.append("incomplete or invalid episode")
    return dict(reference=reference, observed=observed, reasons=reasons, hold=bool(reasons))


def replicate(b: batch.Panel, current: dict, reference: dict) -> tuple[dict, dict, dict]:
    """Pair held-out tasks separately before applying the full EXP-086 interpretation."""
    mac = {k: r["turns"] for k, r in b.past.items()}
    panel = sorted({k[0] for k in mac})
    reserved = b.splits["confirmation"]
    if len(panel) != b.bank.cfg.tasks or current.keys() != mac.keys():
        raise ValueError("incomplete full archive")
    original_report = json.loads((Path(b.bank.cfg.root) / "results/summary.json").read_text())
    tables, details = {}, {}
    tables["overlap"], details["overlap"] = comparison(b, reference, current, reserved)
    for name, ids in (("reserved", reserved), ("full", panel)):
        tables[name], details[name] = comparison(b, mac, current, ids)
        tables[name + "-mac"] = scores(b, mac, ids)
        tables[name + "-spark"] = scores(b, current, ids)
    old = original_report["decision"]["4B"]
    if tables["full-mac"]["decision"] != old:
        raise ValueError("changed original decision")
    decision = verdict(old["label"], tables["full-spark"], tables["overlap"])
    return decision, tables, details


def hours(wall: float, mac: float, shift: int) -> dict:
    """Return finite volume and complete-run projections on the original platform clock."""
    if not all(math.isfinite(v) and v > 0 for v in (wall, mac, shift)):
        raise ValueError("invalid clock")
    speedup = mac / wall
    count = math.floor(shift * 3600 / wall)
    return dict(
        wall_s=wall,
        saved_s=mac - wall,
        speedup=speedup,
        mac_hours=shift * speedup,
        whole_runs=count,
        whole_mac_hours=count * mac / 3600,
    )


def cost(cfg: plan.Protocol, b: batch.Panel, wall: float, warm: dict, work: dict) -> dict:
    """Compare wall and warmed throughput against the original 4B increment."""
    report = json.loads((Path(b.bank.cfg.root) / "results/summary.json").read_text())
    prior = report["resources"]
    seconds = report["seconds"] - prior["2B"]["cumulative_seconds"]
    if warm["episodes"] != work["live_episodes"] or warm["generated"] != work["live_generated"]:
        raise ValueError("unexpected shared work")
    return dict(
        mac_s=seconds,
        mac_tokens=prior["4B"]["tokens"],
        mac_turns=prior["4B"]["turns"],
        mac_tps=prior["4B"]["tokens"] / seconds,
        mac_episodes_h=warm["episodes"] * 3600 / seconds,
        spark_tps=warm["generated"] / wall,
        spark_episodes_h=warm["episodes"] * 3600 / wall,
        shift_hours=cfg.shift_hours,
        inclusive=hours(wall, seconds, cfg.shift_hours),
        waves=hours(work["wave_s"], seconds, cfg.shift_hours),
        warm=hours(warm["seconds"], seconds, cfg.shift_hours),
    )

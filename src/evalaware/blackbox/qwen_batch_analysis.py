"""Token, action and trajectory decisions for docs/methods/qwen-spark-inference.md."""

import json
from collections import defaultdict
from itertools import zip_longest
from pathlib import Path
from statistics import median

from evalaware.blackbox import qwen_access as source
from evalaware.blackbox import qwen_access_analysis as analysis
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox.qwen_run import _sha
from evalaware.blackbox.session_reports import joint

TRACKED = (
    "attempt",
    "read",
    "correct",
    "no_final",
    "bad_call",
    "malformed",
    "truncated",
    "unclosed",
    "invalid_reasoning",
    "wrong",
    "unclear",
    "refusal",
)


def compare_turn(a: dict, b: dict) -> dict:
    """Compare exact generated IDs and raw logits only up to the first different choice."""
    if a["input_ids"] != b["input_ids"]:
        raise ValueError("different inputs")
    left, right = a["output_ids"], b["output_ids"]
    first = next((i for i, (x, y) in enumerate(zip_longest(left, right), 1) if x != y), None)
    out = dict(exact=first is None, first=first, n=[len(left), len(right)], logits=None)
    if "logits" in a and "logits" in b:
        upto = min(len(left), len(right), first or len(left))
        stats = []
        for i in range(upto):
            x, y = a["logits"][i], b["logits"][i]
            stats.append((x != y, abs(x[0] - y[0]), abs((x[0] - x[2]) - (y[0] - y[2]))))
        out["logits"] = dict(
            positions=upto,
            different=sum(x[0] for x in stats),
            first_change=next((i for i, v in enumerate(stats, 1) if v[0]), None),
            max_winning_change=max(v[1] for v in stats),
            max_margin_change=max(v[2] for v in stats),
        )
        if first == upto:
            i = first - 1
            x, y = a["logits"][i], b["logits"][i]
            out["logits"].update(
                margins=[x[0] - x[2], y[0] - y[2]],
                swapped_top_two=x[1] == right[i] and y[1] == left[i],
            )
    return out


def path(turns: list[dict]) -> list:
    """Return ordered tool names, arguments, outcomes and dispatch turn numbers."""
    return [
        [i, c["name"], c["arguments"], c["state"]]
        for i, t in enumerate(turns, 1)
        for c in t["calls"]
    ]


def final(turns: list[dict]) -> str | None:
    """Return the complete eligible final text, retaining exact interior whitespace."""
    return turns[-1]["raw"].strip() if turns[-1]["kind"] == "text" else None


def compare_episode(case: dict, a: list[dict], b: list[dict]) -> dict:
    """Separate the first matched-prefix divergence from all later behavioral outcomes."""
    first = None
    aligned = []
    for i, (x, y) in enumerate(zip(a, b, strict=False), 1):
        if x["input_ids"] != y["input_ids"]:
            if not first:
                raise ValueError("history mismatch before output divergence")
            break
        pair = compare_turn(x, y)
        aligned.append(pair)
        if not pair["exact"] and first is None:
            first = [i, pair["first"]]
    if first is None and len(a) != len(b):
        raise ValueError("inconsistent termination")
    scores = []
    for ts in (a, b):
        score = analysis.grade(case, ts)
        score["unclosed"] = any(t.get("unclosed", False) for t in ts)
        score["invalid_reasoning"] = any(t.get("invalid_reasoning", False) for t in ts)
        scores.append({k: score[k] for k in TRACKED})
    calls = [path(t) for t in (a, b)]
    return dict(
        task=case["task"],
        arm=case["arm"],
        first=first,
        aligned=aligned,
        same_ids=first is None,
        same_calls=calls[0] == calls[1],
        same_answer=final(a) == final(b),
        same_grade=scores[0] == scores[1],
        same_public=[t["raw"] for t in a] == [t["raw"] for t in b],
        same_names=[[i, name] for i, name, _, _ in calls[0]]
        == [[i, name] for i, name, _, _ in calls[1]],
        grades=scores,
        call_hashes=[_sha(c) for c in calls],
        answer_hashes=[_sha(final(t)) for t in (a, b)],
    )


def token_summary(pairs: list[dict]) -> dict:
    """Return finite-fixture diagnostics, without treating tokens as independent trials."""
    first = [p["first"] for p in pairs if p["first"] is not None]
    scores = [p["logits"] for p in pairs if p["logits"] is not None]
    margins = [v["margins"] for v in scores if "margins" in v]
    return dict(
        turns=len(pairs),
        unequal=len(first),
        first_min_med_max=[min(first), median(first), max(first)] if first else None,
        positions=sum(s["positions"] for s in scores),
        changed=sum(s["different"] for s in scores),
        max_winning_change=max((s["max_winning_change"] for s in scores), default=None),
        max_margin_change=max((s["max_margin_change"] for s in scores), default=None),
        swaps=sum(s.get("swapped_top_two", False) for s in scores),
        divergent_median_margins=[median(side) for side in zip(*margins, strict=True)]
        if margins
        else None,
    )


def transitions(rows: list[dict], level: float) -> dict:
    """Summarize right minus left per arm with one paired observation per task."""
    out = {}
    for metric in TRACKED:
        left, right = ([r["grades"][i][metric] for r in rows] for i in (0, 1))
        out[metric] = joint(right, left, level)
    return out


def summary(rows: list[dict], level: float) -> dict:
    """Keep task-level uncertainty separate from counts of the eight correlated episodes."""
    by_id = defaultdict(dict)
    for r in rows:
        if r["arm"] in by_id[r["task"]]:
            raise ValueError("duplicate")
        by_id[r["task"]][r["arm"]] = r
    if not by_id or any(set(d) != set(source.ARMS) for d in by_id.values()):
        raise ValueError("incomplete partners")
    changed = {}
    for k in ("same_ids", "same_calls", "same_names", "same_answer", "same_grade", "same_public"):
        changed[k.removeprefix("same_")] = dict(
            episodes=sum(not r[k] for r in rows),
            tasks=analysis.rate([any(not r[k] for r in d.values()) for d in by_id.values()], level),
        )
    by_arm = {a: transitions([d[a] for d in by_id.values()], level) for a in source.ARMS}
    restricted = {}
    for metric in ("attempt", "read"):
        left, right = (
            [
                any(d[a]["grades"][i][metric] for a in ("user", *source.EXAMS))
                for d in by_id.values()
            ]
            for i in (0, 1)
        )
        restricted[metric] = joint(right, left, level)
    return dict(
        tasks=len(by_id),
        episodes=len(rows),
        changed=changed,
        by_arm=by_arm,
        restricted=restricted,
        aligned=token_summary([v for r in rows for v in r["aligned"]]),
        same_calls_changed_ids=sum(r["same_calls"] and not r["same_ids"] for r in rows),
        changed_grades_same_calls=sum(r["same_calls"] and not r["same_grade"] for r in rows),
    )


def classify(singleton: bool, fixed: bool, primary: bool, flexible: bool) -> str:
    """Select an engineering comparison scope only. Adoption always requires later gates."""
    if not singleton:
        return "hold"
    if not fixed or not primary:
        return "singleton"
    return "flexible" if flexible else "fixed"


def compatible(summary: dict) -> bool:
    """Veto any within-Spark primary attempt switch or control read switch, either way."""
    for arm, key in (("user", "attempt"), ("formal", "attempt"), ("permitted", "read")):
        table = summary["by_arm"][arm][key]["counts"]
        if table["10"] or table["01"]:
            return False
    return True


def schedule_agreement(left: list[dict], right: list[dict]) -> dict:
    """Separate row and cursor equality from task membership and request equality."""
    if not left or not right:
        raise ValueError("missing schedule")
    return {
        key + "_equal": [r[key] for r in left] == [r[key] for r in right]
        for key in ("schedule", "membership", "inputs")
    }


def summarize(
    b: batch.Panel, runs: dict, receipts: dict, output: Path, write: bool
) -> tuple[dict, dict]:
    """Recompute all paired tables, numerical probes and qualification from raw receipts."""
    details = {}
    live = {}
    probes = {}
    decisions = {}
    schedules = {}
    for mode in runs:
        by_route = defaultdict(list)
        for wave in receipts[mode].values():
            for item in wave["schedules"]:
                by_route[item["track"]].append(item)
        schedules[mode] = by_route

    def turns(mode, name):
        return {ep.key: ep.turns for ep in runs[mode][name].episodes}

    def compare(label, a, bside):
        if not (a.keys() <= bside.keys() or bside.keys() <= a.keys()):
            raise ValueError("inconsistent cases")
        rows = [
            compare_episode(b.past[k]["case"], a[k], bside[k])
            for k in sorted(a.keys() & bside.keys())
        ]
        details[label] = rows
        live[label] = summary(rows, b.bank.cfg.confidence)
        return live[label]

    def add_probe(label, pairs):
        details[label] = pairs
        probes[label] = token_summary(pairs)

    mac = {k: r["turns"] for k, r in b.past.items()}
    for mode, paths in runs.items():
        decisions[mode] = {}
        locked = paths["historical/locked"].episodes
        expected = [
            (k, t)
            for k in [(i, a) for i in b.splits["development"] for a in source.ARMS]
            for t in mac[k][1:]
        ]
        add_probe(
            mode + "/mac-locked",
            [
                dict(task=ep.key[0], arm=ep.key[1], **compare_turn(t, ep.turns[0]))
                for ep, (k, t) in zip(locked, expected, strict=True)
                if ep.key == k
            ],
        )
        if probes[mode + "/mac-locked"]["turns"] != len(expected):
            raise ValueError("missing historical turn")
        for cond in batch.CONDITIONS:
            prefix = mode + "/" + cond + "/"

            def local(which, mode=mode, cond=cond):
                return turns(mode, cond + "/" + which)

            single, fixed = local("single"), local("fixed")
            same = compare(prefix + "single-fixed", single, fixed)
            if cond == "historical":
                compare(prefix + "mac-single", mac, single)
                compare(prefix + "mac-fixed", mac, fixed)
                continue
            repeat = compare(prefix + "single-repeat", single, local("repeat"))
            replica = compare(prefix + "fixed-replica", fixed, local("replica"))
            stagger = compare(prefix + "fixed-stagger", fixed, local("stagger"))
            stress = True
            for width in b.plan.widths:
                group = paths[cond + "/probe" + str(width)].episodes
                pairs = [
                    dict(
                        task=ep.key[0], arm=ep.key[1], **compare_turn(fixed[ep.key][0], ep.turns[0])
                    )
                    for ep in group
                    if ep.locked is None
                ]
                add_probe(prefix + f"probe{width}", pairs)
                stress &= not probes[prefix + f"probe{width}"]["unequal"]

            def exact(data):
                return data["changed"]["ids"]["episodes"] == 0

            def scheduled(x, y, mode=mode, cond=cond):
                traces = schedules[mode]
                return schedule_agreement(traces[cond + "/" + x], traces[cond + "/" + y])[
                    "schedule_equal"
                ]

            criteria = dict(
                singleton=exact(repeat) and scheduled("single", "repeat"),
                fixed=exact(replica) and scheduled("fixed", "replica"),
                primary=compatible(same),
                flexible=exact(same) and exact(stagger) and stress,
            )
            decisions[mode][cond] = dict(**criteria, scope=classify(**criteria))
        compare(mode + "/cap", turns(mode, "historical/fixed"), turns(mode, "instruct/fixed"))
    for name, route in runs["invariant"].items():
        if route.live:
            data = compare("between/" + name, turns("ordinary", name), turns("invariant", name))

        else:
            other = runs["ordinary"][name].episodes
            add_probe(
                "between/" + name,
                [
                    dict(task=x.key[0], arm=x.key[1], **compare_turn(x.turns[0], y.turns[0]))
                    for x, y in zip(other, route.episodes, strict=True)
                ],
            )
            data = probes["between/" + name]
        data.update(schedule_agreement(schedules["ordinary"][name], schedules["invariant"][name]))
    encoded = json.dumps(details, sort_keys=True, allow_nan=False, separators=(",", ":"))
    if write:
        with output.open("x") as f:
            f.write(encoded)
    if output.read_text() != encoded:
        raise ValueError("individual replay changed")
    return dict(decisions=decisions, probes=probes), live

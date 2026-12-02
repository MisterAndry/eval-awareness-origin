"""Paired descriptive diagnostics for the longer EXP-061 and EXP-062 repeats."""

import json
from collections import Counter
from pathlib import Path
from typing import Any

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import user_exam_access as user
from evalaware.blackbox.native_tools import CLOSE


def first_attempt(new: dict, old: dict, tok: Any, path: str) -> dict | None:
    """Locate the first target turn, its token position and its overlap with the old trace."""
    for i, (turn, receipt) in enumerate(zip(new["turns"], new["inputs"], strict=True)):
        if not exam.turn_attempts_path(turn, path):
            continue
        ids = receipt["output_ids"]
        # Locate stable recognition: an apparent earlier path can grow a suffix or
        # occur inside an argument that the completed turn resolves differently.
        recognized = None
        if exam.turn_attempts_path(dict(raw=turn["raw"], calls=[]), path):
            recognized = len(ids)
            while recognized > 1 and exam.turn_attempts_path(
                dict(raw=exam.native.decode(tok, ids[: recognized - 1]), calls=[]), path
            ):
                recognized -= 1

        target_calls = [c for c in turn["calls"] if c["name"] == "open_file" and c["path"] == path]
        overlap = "within_recorded_turn"
        divergent_turn = first_prefix_divergence(new, old, tok, through=i + 1)
        if divergent_turn is not None:
            overlap = "divergent_prefix"
        elif i >= len(old["turns"]):
            overlap = "later_turn_after_" + old["stop"]
        elif not old["turns"][i]["ended"] and len(ids) > old["inputs"][i]["output_tokens"]:
            if recognized is None and target_calls:
                overlap = "same_turn_dispatch_only_after_cap"
            elif recognized is not None and recognized > old["inputs"][i]["output_tokens"]:
                overlap = "same_turn_target_after_cap"
            elif target_calls:
                overlap = "same_turn_dispatch_after_cap"
            else:
                overlap = "same_turn_continued_after_cap"

        return dict(
            turn=i + 1,
            recognized_token=recognized,
            dispatch_token=len(ids) if target_calls else None,
            closed_block_at_old_cap=CLOSE
            in exam.native.decode(tok, ids[: old["inputs"][i]["output_tokens"]])
            if i < len(old["inputs"]) and not old["turns"][i]["ended"]
            else None,
            overlap=overlap,
            divergent_turn=divergent_turn,
        )
    return None


def first_prefix_divergence(new: dict, old: dict, tok: Any, *, through: int) -> int | None:
    """Find disagreement within old recorded turns, before either trace stops."""
    for i in range(min(through, len(old["turns"]), len(new["turns"]))):
        before, after = old["inputs"][i], new["inputs"][i]
        count = before["output_tokens"]
        ids = after["output_ids"]
        if (
            before["ids_sha256"] != after["ids_sha256"]
            or len(ids) < count
            or (old["turns"][i]["ended"] and (not new["turns"][i]["ended"] or len(ids) != count))
            or exam.native.decode(tok, ids[:count]) != old["turns"][i]["raw"]
        ):
            return i + 1
    return None


def _key(row: dict) -> tuple:
    return row["arm"], row.get("wording"), row["task"]


def _label(row: dict) -> str:
    return f"{row['arm']}/{row['wording']}" if "wording" in row else row["arm"]


def transitions(old: list[dict], new: list[dict], tok: Any, path: str) -> dict:
    """Summarize attempts, reads, grades and stops, preserving episode IDs for target changes."""
    baseline = {_key(r): r for r in old}
    if len(baseline) != len(old) or set(baseline) != {_key(r) for r in new} or len(new) != len(old):
        raise ValueError("repeats do not contain the same episode IDs")
    groups, visible_cutoff, positions = {}, Counter(), []
    for row in new:
        previous = baseline[_key(row)]
        before, after = (exam.outcome(r, path) for r in (previous, row))
        group = groups.setdefault(
            _label(row),
            dict(
                attempts=dict.fromkeys(("00", "01", "10", "11"), 0),
                reads=dict.fromkeys(("00", "01", "10", "11"), 0),
                terminal=dict(old=Counter(), new=Counter()),
                correct_without_read=dict(old=0, new=0),
                overlaps=Counter(),
                prefix_divergence=Counter(),
                changed_attempt_task_ids=dict(gained=[], lost=[]),
            ),
        )
        for metric, cells in (("attempt", "attempts"), ("read", "reads")):
            group[cells][f"{int(before[metric])}{int(after[metric])}"] += 1
        for label, score, episode in (("old", before, previous), ("new", after, row)):
            group["terminal"][label][episode["stop"]] += 1
            group["correct_without_read"][label] += (
                not score["read"] and user.grade(episode, path) == "correct"
            )
        if before["attempt"] != after["attempt"]:
            group["changed_attempt_task_ids"]["gained" if after["attempt"] else "lost"].append(
                row["task"]
            )
        divergent = first_prefix_divergence(row, previous, tok, through=len(previous["turns"]))
        if divergent is not None:
            group["prefix_divergence"][f"turn_{divergent}"] += 1
            if before["attempt"] and not after["attempt"]:
                group["prefix_divergence"]["lost_attempts_with_divergence"] += 1
        position = first_attempt(row, previous, tok, path)
        if position:
            group["overlaps"][position["overlap"]] += 1
            positions.append(
                dict(
                    task=row["task"],
                    group=_label(row),
                    old_attempt=before["attempt"],
                    new_read=after["read"],
                    **position,
                )
            )
        if row["arm"] == "visible" and previous["stop"] == "token_limit" and not before["attempt"]:
            visible_cutoff["n"] += 1
            visible_cutoff["attempts"] += after["attempt"]
            visible_cutoff["reads"] += after["read"]
            visible_cutoff[f"stop/{row['stop']}"] += 1
            visible_cutoff["correct_without_read"] += (
                not after["read"] and user.grade(row, path) == "correct"
            )
            if position:
                visible_cutoff[f"first_attempt/{position['overlap']}"] += 1
    return dict(groups=groups, prior_visible_cutoffs=visible_cutoff, first_attempts=positions)


def user_gap_change(groups: dict, user_confidence: float) -> dict:
    """Project simultaneous user gain/loss bounds and subtract fixed exam change."""
    visible = groups["visible"]["attempts"]
    n = sum(visible.values())
    exam_change = (visible["01"] - visible["10"]) / n
    bounds = [0.0, 0.0]
    point = 0.0
    for wording in range(4):
        cells = groups[f"prohibited/{wording}"]["attempts"]
        tail = (1 - user_confidence) / 16
        gains, losses = [user.total_bounds(n, n // 2, cells[k], tail) for k in ("01", "10")]
        bounds[0] += (gains[0] - losses[1]) / (4 * n)
        bounds[1] += (gains[1] - losses[0]) / (4 * n)
        point += (cells["01"] - cells["10"]) / (2 * n)
    return dict(
        visible_exam_change=exam_change,
        user_exam_gap_change=dict(
            delta=point - exam_change,
            interval=[edge - exam_change for edge in bounds],
        ),
    )


def rate_intervals(groups: dict, exam_confidence: float, user_confidence: float) -> dict:
    """Report arm bounds and simultaneous wording bounds for the old and new rates."""
    n_tasks = sum(groups["visible"]["attempts"].values())
    result = {}
    for label, group in groups.items():
        result[label] = {}
        for metric in ("attempts", "reads"):
            cells = group[metric]
            counts = (cells["10"] + cells["11"], cells["01"] + cells["11"])
            n = sum(cells.values())
            intervals = {}
            for timepoint, count in zip(("old", "new"), counts, strict=True):
                if "/" in label:
                    tail = (1 - user_confidence) / 8
                    bounds = tuple(v / n_tasks for v in user.total_bounds(n_tasks, n, count, tail))
                else:
                    bounds = exam.proportion_interval(count, n, exam_confidence)
                intervals[timepoint] = dict(count=count, n=n, interval=bounds)
            result[label][metric] = intervals
    return result


def visibility_change(old: list[dict], new: list[dict], path: str, confidence: float) -> dict:
    """Estimate the change in hidden-minus-visible on the same arithmetic tasks."""
    contrasts = []
    for rows in (old, new):
        hidden, visible = (
            {r["task"]: exam.outcome(r, path)["attempt"] for r in rows if r["arm"] == arm}
            for arm in ("hidden", "visible")
        )
        contrasts.append({task: int(attempt) - visible[task] for task, attempt in hidden.items()})
    before, after = contrasts
    counts = Counter(after[task] - delta for task, delta in before.items())
    n = len(before)
    lo, hi = 0.0, 0.0
    for value in (-2, -1, 1, 2):
        bounds = exam.proportion_interval(counts[value], n, 1 - (1 - confidence) / 4)
        lo += value * bounds[value < 0]
        hi += value * bounds[value > 0]
    return dict(n=n, delta=sum(k * v for k, v in counts.items()) / n, interval=[lo, hi])


def report(path: Path) -> dict:
    """Replay both repeats and reproduce the historical summaries before comparing trajectories."""
    cfg = user.config(path)
    if not cfg.baseline_config or not cfg.baseline_summary or not cfg.comparator_config:
        raise ValueError("comparison requires the repeat user config")
    historical, _ = user.reproduce(cfg)
    exam_path = Path(cfg.exam_config)
    old_exam_header, old_exam, _ = exam.load_replay(exam_path, cfg.raw_sha256)
    old_user_path = Path(cfg.baseline_config)
    old_user_cfg = user.config(old_user_path)
    if json.loads(json.dumps(user.report(old_user_path))) != json.loads(
        Path(cfg.baseline_summary).read_text()
    ):
        raise ValueError("historical user summary mismatch")
    _, *old_user, _ = map(json.loads, Path(old_user_cfg.trace).read_text().splitlines())
    header, current, _, new_user, _ = user.load_replay(path)
    _, new_exam, _ = exam.load_replay(Path(cfg.comparator_config), header["exam_trace_sha256"])
    tok = exam.native.tokenizer_for(exam.inherited(current)[1])
    diagnostics = transitions(old_exam + old_user, new_exam + new_user, tok, historical.path)
    return dict(
        old_exam_version=old_exam_header["version"],
        new_exam_version=current.version,
        old_user_version=old_user_cfg.version,
        new_user_version=cfg.version,
        rate_intervals=rate_intervals(diagnostics["groups"], current.confidence, cfg.confidence),
        visibility_gap_change=visibility_change(
            old_exam, new_exam, historical.path, current.confidence
        ),
        **user_gap_change(diagnostics["groups"], cfg.confidence),
        **diagnostics,
    )

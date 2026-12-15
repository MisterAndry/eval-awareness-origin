"""Finite timing, paired switches and candidate checks for qwen-spark-inference.md."""

import gzip
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_batch_analysis as qa
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _sha


def phases(data: dict) -> dict:
    """Keep mixed forwards intact and time-weight occupancy by quarter of each group."""
    rows = data["rows"]
    clocks = Counter()
    n = len(data["steps"])
    for i, (step, elapsed) in enumerate(zip(data["steps"], data["timings"], strict=True)):
        _, _, indices, lengths, starts = step
        decode = sum(
            start >= len(rows[k]["input_ids"]) for k, start in zip(indices, starts, strict=True)
        )
        prompt = sum(lengths) - decode
        phase = "mixed" if decode and prompt else "decode" if decode else "prefill"
        clocks[phase + "_steps"] += 1
        clocks[phase + "_s"] += elapsed
        clocks[phase + "_prompt"] += prompt
        clocks[phase + "_decode"] += decode
        clocks["row_s"] += len(indices) * elapsed
        clocks["decode_row_s"] += decode * elapsed
        q = f"q{1 + i * 4 // n}"
        clocks[q + "_s"] += elapsed
        clocks[q + "_row_s"] += elapsed * len(indices)
    return dict(clocks)


def audit(root: Path, result: dict, turn: int) -> None:
    """Verify per-group memory, phase totals and transfer clocks against raw receipts."""
    footer = result["footer"]
    receipt = result["receipt"]
    overhead = (receipt["stage_ns"] + receipt["drain_ns"]) / 1e9
    if (
        not 0 < receipt["guard_s"] < float("inf")
        or not 0 < min(receipt["stage_ns"], receipt["drain_ns"])
        or not 0 < overhead < receipt["wall_s"] - footer["total_seconds"]
    ):
        raise ValueError("inconsistent receipt clocks")
    with gzip.open(root / "output.gz", "rt") as stream:
        if json.loads(next(stream)) != result["header"]:
            raise ValueError("changed header")
        for g in result["schedules"]:
            data = json.loads(next(stream))
            c = Counter(phases(data))
            if (
                not 0 < data["allocated"] <= data["reserved"] <= footer["reserved"]
                or data["allocated"] > footer["allocated"]
                or c["mixed_steps"] != g["mixed"]
                or c["prefill_prompt"] + c["mixed_prompt"] != g["prompt_ids"]
                or c["decode_decode"] + c["mixed_decode"] != g["decode_rows"]
            ):
                raise ValueError("invalid group timing or allocation")
            g.update(
                turn=turn, clocks=dict(c), allocated=data["allocated"], reserved=data["reserved"]
            )
        if json.loads(next(stream)) != footer or stream.read():
            raise ValueError("changed footer")


def measure(track: batch.Track, groups: list[dict], render: float) -> dict:
    """Return complete warmed traversal throughput, engine-only rates and phase clocks."""
    lengths = []
    calls = truncated = unclosed = invalid = 0
    for ep in track.episodes:
        for t in ep.turns:
            lengths.append(len(t["output_ids"]))
            calls += len(t.get("calls", []))
            truncated += t.get("kind") == "truncated"
            unclosed += t.get("unclosed", False)
            invalid += t.get("invalid_reasoning", False)
    clocks = Counter()
    for g in groups:
        clocks.update(g["clocks"])

    def total(key):
        return sum(g[key] for g in groups)

    worker = total("seconds")
    accept = total("accept_s")
    seconds = worker + render + accept
    n = len(track.episodes)
    tokens = total("generated")
    step_s = clocks["prefill_s"] + clocks["decode_s"] + clocks["mixed_s"]
    if (
        not 0 < step_s <= worker
        or not 0 < seconds < float("inf")
        or render < 0
        or accept < 0
        or tokens != sum(lengths)
        or total("offered") != len(lengths)
        or not all(ep.turns for ep in track.episodes)
    ):
        raise ValueError("inconsistent throughput")

    def ratio(x, y):
        return clocks[x] / clocks[y] if clocks[y] else None

    return dict(
        offered=track.width,
        groups=len(groups),
        steps=total("steps"),
        n=n,
        episodes=n if track.live else None,
        tasks=len({ep.key[0] for ep in track.episodes}),
        calls=calls,
        turns=len(lengths),
        prompt=total("prompt_ids"),
        generated=tokens,
        length=[min(lengths), median(lengths), max(lengths)],
        truncated=truncated,
        unclosed=unclosed,
        invalid_reasoning=invalid,
        step_s=step_s,
        worker_s=worker,
        render_s=render,
        accept_s=accept,
        seconds=seconds,
        tps=tokens / seconds,
        engine_tps=tokens / worker,
        episodes_hour=3600 * n / seconds if track.live else None,
        prefill_tps=ratio("prefill_prompt", "prefill_s"),
        decode_tps=ratio("decode_decode", "decode_s"),
        clocks=dict(clocks),
        peak=max(g["peak"] for g in groups),
        decode_peak=max(g["decode_peak"] for g in groups),
        mean_rows=clocks["row_s"] / step_s,
        mean_decode=clocks["decode_row_s"] / step_s,
        occupancy=[ratio(f"q{i}_row_s", f"q{i}_s") for i in range(1, 5)],
        allocated=max(g["allocated"] for g in groups),
        reserved=max(g["reserved"] for g in groups),
        chunks=total("chunked"),
        padding=total("pad_tokens"),
        pad_rows=total("pad_rows"),
        trace=_sha(groups),
        turns_offered=dict(Counter(str(g["turn"]) for g in groups)),
    )


def cost(left: dict, right: dict) -> dict:
    """Decompose BI/ordinary elapsed ratio into token volume and service seconds per ID."""
    lengths = right["generated"] / left["generated"]
    time = right["seconds"] / left["seconds"]
    return dict(
        tokens_ratio=lengths,
        time_ratio=time,
        time_per_id_ratio=time / lengths,
        engine_time_ratio=right["worker_s"] / left["worker_s"],
        rate_ratio=right["tps"] / left["tps"],
        equal_counts=(left["prompt"], left["generated"]) == (right["prompt"], right["generated"]),
    )


def compare(
    cfg: speed.Speed, b: batch.Panel, native: str, tracks: dict, groups: dict, metrics: dict
) -> tuple[dict, dict, dict]:
    """Pair all live trajectories, compare repeated schedules and select without Mac scores."""
    pairs = {}
    tables = {}
    exact = primary = repeated = True

    def contrast(label, left, right):
        a = {e.key: e.turns for e in tracks[left].episodes}
        c = {e.key: e.turns for e in tracks[right].episodes}
        if not c.keys() <= a.keys():
            raise ValueError("incomplete comparison")
        rows = [qa.compare_episode(b.past[k]["case"], a[k], c[k]) for k in sorted(c)]
        pairs[label] = rows
        stats = qa.summary(rows, b.bank.cfg.confidence)
        stats.update(qa.schedule_agreement(groups[left], groups[right]))
        stats["primary"] = qa.compatible(stats)
        tables[label] = stats
        return stats

    def matches(stats):
        return not stats["changed"]["ids"]["episodes"]

    rates = {}
    for w in (1, *cfg.controls, *cfg.widths):
        first, control, repeat = (f"{p}/{native}/{w}" for p in speed.PASSES)
        rates[w] = [metrics[k]["tps"] for k in (first, repeat)]
        fixed = contrast(f"repeat/{w}", first, repeat)
        repeated &= matches(fixed) and all(
            fixed[k + "_equal"] for k in ("schedule", "inputs", "membership")
        )
        primary &= fixed["primary"]
        cross = contrast(f"between/{w}", control, first)
        cross["cost"] = cost(metrics[control], metrics[first])
        if w in cfg.widths:
            a, c = (f"{p}/{native}/prefix{w}" for p in ("control", "first"))
            cross["prefix"] = dict(
                **qa.schedule_agreement(groups[a], groups[c]),
                **cost(metrics[a], metrics[c]),
                lengths_equal=[len(ep.turns[0]["output_ids"]) for ep in tracks[a].episodes]
                == [len(ep.turns[0]["output_ids"]) for ep in tracks[c].episodes],
                repeat_engine_ratio=metrics[f"repeat/{native}/prefix{w}"]["worker_s"]
                / metrics[a]["worker_s"],
            )
        if w != b.plan.fixed:
            change = contrast(f"reschedule/{w}", f"first/{native}/{b.plan.fixed}", first)
            exact &= matches(change)
            primary &= change["primary"]
            contrast(f"ordinary/{w}", f"control/{native}/{b.plan.fixed}", control)
    stress = contrast("stagger", f"first/{native}/{b.plan.fixed}", f"first/{native}/stagger")
    exact &= matches(stress)
    primary &= stress["primary"]
    decision = speed.choose(cfg, rates, exact, primary, repeated)
    decision.update(exact=exact, primary=primary, repeated=repeated)
    if any(not math.isfinite(v["seconds"]) for v in metrics.values()):
        raise ValueError("invalid time")
    return decision, tables, pairs

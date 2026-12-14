"""Descriptive live turn clocks for docs/methods/qwen-spark-inference.md after replay."""

import gzip
import json
import math
from pathlib import Path

from evalaware.blackbox import qwen_confirmation as plan
from evalaware.blackbox.qwen_run import _file


def breakdown(job: dict, rows: list[dict], timers: dict, warm: dict) -> dict:
    """Separate the initial non-live warmup from the actual groups on a verified load."""
    first, *live = rows
    if (
        not live
        or len(rows) != job["groups"]
        or len(rows) != len(timers["accept"])
        or sum(len(x["rows"]) for x in rows) != job["requests"]
        or len(first["rows"]) != warm["turns"]
        or first["seconds"] != warm["worker_s"]
        or timers["receipt"] != job["receipt_sha256"]
    ):
        raise ValueError("unreconciled turn clocks")
    inputs = [len(r["input_ids"]) for g in live for r in g["rows"]]
    lengths = [len(r["output_ids"]) for g in live for r in g["rows"]]
    accept = sum(timers["accept"][1:])
    render = timers["render"]["archive"]
    worker = sum(g["seconds"] for g in live)
    active = worker + render + accept
    warmup = first["seconds"]
    guard = job["receipt"]["guard_s"]
    setup = job["header"]["setup_seconds"]
    other = job["wall"] - active - setup - warmup - guard
    if not all(
        math.isfinite(v) and v > 0 for v in (render, accept, worker, warmup, guard, setup, other)
    ):
        raise ValueError("invalid time budget")
    return dict(
        groups=[len(g["rows"]) for g in live],
        turns=len(inputs),
        max_input=max(inputs),
        max_output=max(lengths),
        prompt=sum(inputs),
        generated=sum(lengths),
        engine_s=worker,
        render_s=render,
        accept_s=accept,
        active_s=active,
        setup_s=setup,
        warmup_s=warmup,
        guard_s=guard,
        other_s=other,
        load_s=job["wall"],
    )


def describe(cfg: plan.Protocol, pin: str) -> dict:
    """Reconcile the nested wall and warm totals by turn and a conditional savings example."""
    folder = Path(cfg.root) / "results/full"
    path = folder / "timing.json"
    if _file(path) != pin:
        raise ValueError("unverified timing")
    timing = json.loads(path.read_text())
    path = folder / "summary.json"
    if _file(path) != timing["summary"]:
        raise ValueError("unverified summary")
    summary = json.loads(path.read_text())

    def read(key):
        path = folder / (key + ".json")
        if _file(path) != summary["files"][key]:
            raise ValueError("changed evidence")
        return json.loads(path.read_text())

    rates = read("rates")
    work = read("resources")
    jobs = read("jobs")
    turns = []
    for i in range(len(jobs)):
        key = f"{cfg.version}-full-{i}"
        job = jobs[key]
        root = Path(cfg.local) / key
        output = root / "output.gz"
        clock = root / "clock.json"
        if _file(output) != job["receipt"]["output"] or _file(clock) != job["clock"]:
            raise ValueError("changed raw records")
        with gzip.open(output, "rt") as src:
            header = json.loads(next(src))
            rows = [json.loads(next(src)) for _ in range(job["groups"])]
            if header != job["header"] or json.loads(next(src)) != job["footer"] or src.read():
                raise ValueError("incomplete load")
        turns.append(breakdown(job, rows, json.loads(clock.read_text()), rates[f"warm{i}"]))

    def total(k):
        return sum(row[k] for row in turns)

    active = total("active_s")
    later = sum(row["active_s"] for row in turns[1:])
    wall = timing["wall_s"]
    if (
        any(total(k) != rates["archive"][k] for k in ("turns", "prompt", "generated"))
        or not math.isclose(active, rates["archive"]["seconds"])
        or not math.isclose(total("load_s"), work["wave_s"])
        or not math.isclose(total("load_s") + timing["outside_waves_s"], wall)
    ):
        raise ValueError("unmatched turn totals")
    return dict(
        timing=pin,
        turns=turns,
        later_warm_share=later / active,
        later_wall_share=later / wall,
        half_time_saved_s=later / 2,
        half_time_wall_s=wall - later / 2,
        half_time_saved_fraction=later / (2 * wall),
        after_preflight_and_loads_s=timing["outside_waves_s"] - timing["preflight_s"],
    )

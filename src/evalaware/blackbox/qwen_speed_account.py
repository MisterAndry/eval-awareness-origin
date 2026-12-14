"""Descriptive cost and length audit after replay under docs/methods/qwen-spark-inference.md."""

import gzip
import json
from pathlib import Path

from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _file


def observed(path: Path, job: dict) -> dict:
    """Count actual input and output IDs in one verified load, including all probes."""
    if _file(path) != job["receipt"]["output"]:
        raise ValueError("changed raw output")
    generated = prompt = requests = longest = history = 0
    with gzip.open(path, "rt") as stream:
        if json.loads(next(stream)) != job["header"]:
            raise ValueError("changed header")
        for _ in range(job["groups"]):
            for row in json.loads(next(stream))["rows"]:
                n, m = len(row["input_ids"]), len(row["output_ids"])
                longest = max(longest, n)
                history = max(history, n + m)
                prompt += n
                generated += m
                requests += 1
        if json.loads(next(stream)) != job["footer"] or stream.read():
            raise ValueError("changed footer")
    if not requests or requests != job["requests"]:
        raise ValueError("incomplete load")
    return dict(prompt=prompt, generated=generated, max_input=longest, max_input_output=history)


def account(root: Path, jobs: dict, rates: dict) -> dict:
    """Sum disjoint loads once, retaining nested timers and live versus diagnostic work."""
    details = {key: observed(root / key / "output.gz", job) for key, job in jobs.items()}
    loads = list(jobs.values())
    tracks = list(rates.values())
    live = [v for v in tracks if v["episodes"] is not None]
    warm = [v for k, v in rates.items() if k.split("/")[-1].startswith("warm")]
    if (
        len(warm) != len(loads)
        or sum(v["turns"] for v in tracks) != sum(v["requests"] for v in loads)
        or sum(v["groups"] for v in tracks) != sum(v["groups"] for v in loads)
        or any(
            sum(v[k] for v in details.values()) != sum(v[k] for v in tracks)
            for k in ("prompt", "generated")
        )
    ):
        raise ValueError("incomplete rate coverage")
    wall = sum(v["wall"] for v in loads)
    client = sum(v["receipt"]["wall_s"] for v in loads)
    guard = sum(v["receipt"]["guard_s"] for v in loads)
    worker = sum(v["footer"]["total_seconds"] for v in loads)
    setup = sum(v["header"]["setup_seconds"] for v in loads)
    render = sum(v["render_s"] for v in tracks)
    accept = sum(v["accept_s"] for v in tracks)
    groups = sum(v["worker_s"] for v in tracks)
    if worker < setup + groups or client < worker or wall < render + accept + guard + client:
        raise ValueError("inconsistent wave clocks")
    episodes = sum(v["episodes"] for v in live)
    live_generated = sum(v["generated"] for v in live)
    return dict(
        details=details,
        groups=sum(v["groups"] for v in loads),
        requests=sum(v["requests"] for v in loads),
        generated=sum(v["generated"] for v in tracks),
        prompt=sum(v["prompt"] for v in tracks),
        live_generated=live_generated,
        live_episodes=episodes,
        live_tps_including_shared_work=live_generated / wall,
        live_episodes_hour_including_shared_work=3600 * episodes / wall,
        wave_s=wall,
        client_s=client,
        guard_s=guard,
        worker_s=worker,
        setup_s=setup,
        warm_group_s=sum(v["worker_s"] for v in warm),
        all_group_s=groups,
        render_s=render,
        accept_s=accept,
        remaining_local_s=wall - client - guard - render - accept,
        stage_s=sum(v["receipt"]["stage_ns"] for v in loads) / 1e9,
        drain_s=sum(v["receipt"]["drain_ns"] for v in loads) / 1e9,
        input_bytes=sum(v["token_job_bytes"] for v in loads),
        output_bytes=sum(v["output_bytes"] for v in loads),
        samples=sum(v["host"]["samples"] for v in loads),
        min_available_kib=min(v["host"]["min_kib"] for v in loads),
        max_gap_s=max(v["host"]["max_gap_s"] for v in loads),
        allocated=max(v["footer"]["allocated"] for v in loads),
        reserved=max(v["footer"]["reserved"] for v in loads),
    )


def describe(path: Path, digest: str) -> str:
    """Return canonical descriptive JSON from the byte-verified registered reports."""
    cfg = speed.load(path)
    folder = Path(cfg.root) / "results"
    summary = folder / "summary.json"
    if _file(summary) != digest:
        raise ValueError("wrong summary")
    pins = json.loads(summary.read_text())["files"]

    def read(label):
        report = folder / (label + ".json")
        if _file(report) != pins[label]:
            raise ValueError("wrong report")
        return json.loads(report.read_text())

    data = account(Path(cfg.local), read("jobs"), read("rates"))
    return json.dumps(dict(summary=digest, **data), sort_keys=True, indent=2)

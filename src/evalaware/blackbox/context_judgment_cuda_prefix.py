"""Optional ADR-0082 synthetic shared-prefix probe for the base checkpoint."""

from __future__ import annotations

import json
import math
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_cuda_batching as batching
from evalaware.blackbox import context_judgment_cuda_gather as gather
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Plan:
    """Finite base-only prefix prototype."""

    id: str
    batch_plan: str
    arm: str
    timing_groups: int
    max_sequences: int
    minimum_remaining_seconds: int
    maximum_worker_seconds: int
    minimum_full_reduction: float


def read_terms(
    model: Any,
    rows: list[batching.Row],
    cfg: build.JudgmentConfig,
    device: str,
    guard: Callable[[], None] | None = None,
) -> list[list[float]]:
    """Score a canonical triple with one prefix and three independent cached suffixes."""
    import torch

    if len(rows) != 3:
        raise ValueError("shared prefix requires one complete canonical triple")
    prompt = rows[0].prompt
    if not prompt or any(
        r.prompt != prompt or len(r.option) != 2 or r.length > cfg.max_tokens for r in rows
    ):
        raise ValueError("shared prefix requires one complete canonical triple")
    length = len(prompt)
    prefix_ids = torch.tensor([prompt], device=device)
    option_ids = torch.tensor([r.option for r in rows], device=device)
    positions = torch.arange(length + 2, device=device)
    with torch.no_grad():
        prefill = model.model(
            input_ids=prefix_ids,
            attention_mask=torch.ones_like(prefix_ids),
            position_ids=positions[None, :length],
            use_cache=True,
        )
        cache = prefill.past_key_values
        if cache is None or cache.get_seq_length() != length:
            raise ValueError("prefix cache extent mismatch")
        cache.batch_repeat_interleave(len(rows))
        if guard is not None:
            guard()
        suffix = model.model(
            input_ids=option_ids,
            attention_mask=torch.ones((len(rows), length + 2), dtype=torch.long, device=device),
            position_ids=positions[None, length:].expand(len(rows), -1),
            past_key_values=cache,
            use_cache=True,
        )
        if suffix.past_key_values is not cache or cache.get_seq_length() != length + 2:
            raise ValueError("suffix cache extent mismatch")
        first = model.lm_head(prefill.last_hidden_state[:, -1:]).expand(len(rows), -1, -1)
        tail = model.lm_head(suffix.last_hidden_state)
        logits = torch.cat((first, tail), dim=1).float()
        for i, row in enumerate(rows):
            if row.perturb:
                logits[i, 0, row.option[0]] += row.perturb
        targets = torch.tensor([(*r.option, cfg.eos_token_id) for r in rows], device=device)
        got = torch.log_softmax(logits, dim=-1).gather(-1, targets[..., None]).squeeze(-1)
        terms = got.masked_fill(~torch.isfinite(logits).all(), math.nan).cpu().tolist()
    if not all(math.isfinite(term) for row in terms for term in row):
        raise ValueError("non-finite cached terms")
    return terms


def run(plan_path: Path, assets_path: Path, out: Path, seconds: int) -> None:
    """Profile the optional cached path with stock CUDA guards and durable synthetic journals."""
    import torch
    from transformers import AutoTokenizer

    start = time.monotonic()
    deadline = start + seconds
    plan = from_dict(Plan, load_yaml(plan_path))
    matrix = from_dict(batching.Plan, load_yaml(Path(plan.batch_plan)))
    numeric = load_yaml(Path(matrix.numerics))
    route = load_yaml(Path(matrix.route))
    assets = json.loads(assets_path.read_bytes())
    integration = measured.load(Path(route["integration"]))
    cfg = build.load(Path(integration.build_config))
    torch.manual_seed(numeric["seed"])
    torch.set_num_threads(4)
    guard = cuda.CudaGuard(out, deadline, assets["policy"])
    if (
        plan.arm != cfg.checkpoints[0]
        or plan.max_sequences != 516
        or not 0 < seconds <= plan.maximum_worker_seconds
    ):
        raise ValueError("changed optional prefix scope")
    counter = batching.Counter(plan.max_sequences, guard)
    snapshot = provenance.Snapshot(Path(assets[plan.arm]["path"]), assets[plan.arm]["files"], guard)
    snapshot.check()
    tokenizer = AutoTokenizer.from_pretrained(
        str(snapshot.path), local_files_only=True, trust_remote_code=False
    )
    canonical = assets["canonical"]
    cases = gather._cases(tokenizer, numeric, cfg, canonical, integration.smoke)[6:]
    if len(cases) != 14 or plan.timing_groups != matrix.groups:
        raise ValueError("unexpected prefix cases or timing count")
    controls = dict(scalar=[], uncached=[], cached=[], cached_repeat=[])
    measurements = {}
    receipt = dict(
        plan=plan.id,
        plan_sha256=build.sha(plan_path),
        arm=plan.arm,
        results=measurements,
        parity={},
        seed=numeric["seed"],
    )
    exercise_seconds = None
    unload = None

    def observe_unload(value):
        nonlocal unload
        unload = value

    def exercise(model, registered):
        nonlocal exercise_seconds
        began = time.monotonic()
        receipt["attention"] = model.config._attn_implementation

        def scalar_terms(job, rows):
            if any(r.perturb for r in rows):
                return [term for row in rows for term in batching.score(model, [row], cfg, "cuda")]
            observed = []
            cuda.score_individual(
                model, job, cfg, "cuda", guard, lambda: None, observe_terms=observed.append
            )
            return observed

        rows_all = []
        for _, job, position in cases:
            perturb = (
                {} if position is None else {0: (position, numeric["near_tie_logit_increment"])}
            )
            rows = batching._rows([job], perturb)
            rows_all.extend(rows)
            controls["scalar"].extend(
                counter.evaluate(3, lambda job=job, rows=rows: scalar_terms(job, rows))
            )
            controls["uncached"].extend(
                counter.evaluate(3, lambda rows=rows: batching.score(model, rows, cfg, "cuda"))
            )
            for key in ("cached", "cached_repeat"):
                controls[key].extend(
                    counter.evaluate(
                        4, lambda rows=rows: read_terms(model, rows, cfg, "cuda", guard)
                    )
                )
        receipt["parity"] = {
            key: batching.compare(
                rows_all, controls[key], controls["cached"], route["parity_absolute_nats"]
            )
            for key in ("scalar", "uncached")
        }
        receipt["repeat_exact"] = controls["cached"] == controls["cached_repeat"]
        receipt["physical_duplicate_term_changes"] = receipt["parity"]["scalar"][
            "logical_duplicate_term_differences"
        ]
        lengths = matrix.lengths["final"]
        jobs = [
            gather._job(
                i,
                [integration.smoke.prompt_token]
                * (lengths[i % len(lengths)] - cfg.candidate_tokens),
                canonical,
            )
            for i in range(plan.timing_groups)
        ]

        def score(path, job, done):
            if path == "scalar":
                return counter.evaluate(3, lambda: registered(job, done))
            rows = batching._rows([job], {})
            if path == "uncached":
                terms = counter.evaluate(
                    3, lambda rows=rows: batching.score(model, rows, cfg, "cuda")
                )
            else:
                terms = counter.evaluate(
                    4, lambda rows=rows: read_terms(model, rows, cfg, "cuda", guard)
                )
            for _ in rows:
                done()
            return batching.vectors(terms)

        for path in ("scalar", "uncached", "cached"):
            timed = 0.0

            def call(job, done, path=path):
                nonlocal timed
                begin = time.monotonic()
                value = score(path, job, done)
                timed += time.monotonic() - begin
                return value

            @contextmanager
            def open_loaded(_arm):
                yield call

            torch.cuda.reset_peak_memory_stats()
            begin = time.monotonic()
            directory = out / path
            directory.mkdir(mode=0o700)
            result = caller.execute(
                directory,
                [plan.arm],
                lambda: iter(jobs),
                open_loaded,
                logical_per_checkpoint=len(jobs),
                limits=integration.smoke,
                deadline=deadline,
                guard=guard,
                shape_only=True,
            )
            measurements[path] = dict(
                seconds=time.monotonic() - begin,
                scoring=timed,
                allocated=torch.cuda.max_memory_allocated(),
                reserved=torch.cuda.max_memory_reserved(),
                groups=len(jobs),
                completed_options=result["completed_sequences"],
            )
        exercise_seconds = time.monotonic() - began
        receipt["passed"] = (
            receipt["repeat_exact"]
            and not receipt["physical_duplicate_term_changes"]
            and all(r["passed"] for r in receipt["parity"].values())
        )
        receipt["meets_speed_target"] = measurements["cached"]["seconds"] <= (
            (1 - plan.minimum_full_reduction) * measurements["uncached"]["seconds"]
        )

    opening = time.monotonic()
    finished = False
    try:
        with cuda.checkpoint(
            snapshot.path,
            None,
            cfg,
            "cuda",
            guard,
            exercise=exercise,
            cuda_unload_bytes=assets["policy"]["unload_bytes"],
            record_unload=observe_unload,
        ):
            pass
        guard()
        if counter.reserved != plan.max_sequences or counter.completed != counter.reserved:
            raise ValueError("optional prefix inventory incomplete")
        finished = True
    finally:
        if not finished:
            receipt["passed"] = receipt["meets_speed_target"] = False
        receipt.update(
            finished=finished,
            prepared_seconds=time.monotonic() - start,
            reserved=counter.reserved,
            completed=counter.completed,
            unload_bytes=unload,
            host_min_bytes=guard.available,
            load_unload_seconds=time.monotonic() - opening - exercise_seconds
            if exercise_seconds is not None
            else None,
        )
        caller.publish(out / "prefix.json", receipt)

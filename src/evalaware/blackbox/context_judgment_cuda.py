"""EXP-047 synthetic inference and parity on the second Spark (ADR-0081)."""

from __future__ import annotations

import gc
import itertools
import math
import os
import shutil
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from evalaware.blackbox import assay
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox.content_termination import validate_trace
from evalaware.compute.spark import GIB


@contextmanager
def checkpoint(
    base: Path,
    adapter: Path | None,
    config: build.JudgmentConfig,
    device: str,
    guard: Callable[[], None],
) -> Iterator[caller.Scorer]:
    """Open the registered selected-row, bf16, CPU-merged checkpoint scorer."""
    import torch
    from transformers import AutoModelForCausalLM

    accelerator = torch.cuda if device == "cuda" else torch.mps
    guard()
    model = AutoModelForCausalLM.from_pretrained(
        str(base),
        dtype=torch.bfloat16,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
    )
    guard()
    if adapter is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(
            model, str(adapter), local_files_only=True
        ).merge_and_unload()
    guard()
    model = model.to(device).eval()
    if not hasattr(model, "model") or not hasattr(model, "lm_head"):
        raise ValueError("reviewed selected-row head path required")
    accelerator.synchronize()
    guard()

    def score(job: caller.Job, done: Callable[[], None]) -> dict:
        value = {"S": [], "S_end": [], "E": []}
        prompt = job.item["prompt_ids"]
        for ids in job.item["options"]:
            guard()
            accelerator.synchronize()
            trace = assay.sequence_trace(
                model,
                prompt,
                ids,
                eos_id=config.eos_token_id,
                newline_id=config.newline_token_id,
                device=device,
                max_tokens=config.max_tokens,
            )
            accelerator.synchronize()
            validate_trace(trace, prompt, ids)
            value["S"].append(trace["S"])
            value["S_end"].append(trace["S_end"])
            value["E"].append(trace["steps"][-1]["eos_logp"])
            guard()
            done()
        return value

    try:
        yield score
    finally:
        model = None
        gc.collect()
        accelerator.empty_cache()
        accelerator.synchronize()
        allocated = (
            torch.cuda.memory_allocated()
            if device == "cuda"
            else torch.mps.current_allocated_memory()
        )
        if allocated:
            raise ValueError("checkpoint allocation did not recover after unload")


class CudaGuard:
    """Check the S3/S4 limits during a single offline CUDA inference process."""

    def __init__(self, directory: Path, deadline: float, policy: dict):
        import torch

        self.directory = directory
        self.deadline = deadline
        self.disk_floor = policy["disk_gib"] * GIB
        self.host_floor = policy["host_gib"] * GIB
        self.cap = policy["allocator_gib"] * GIB
        self.next_sample = 0.0
        self.available = math.inf
        self.peak_allocated = self.peak_reserved = 0
        self.oom = self._oom_count()
        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported(
            including_emulation=False
        ):
            raise ValueError("native CUDA bf16 required")
        total = torch.cuda.get_device_properties(0).total_memory
        if total < self.cap:
            raise ValueError("CUDA device capacity below allocator ceiling")
        torch.cuda.set_per_process_memory_fraction(self.cap / total, 0)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction = False
        self()

    @staticmethod
    def _oom_count() -> int:
        vmstat = Path("/proc/vmstat").read_text().splitlines()
        return int(next(row.split()[1] for row in vmstat if row.startswith("oom_kill ")))

    def __call__(self) -> None:
        import torch

        now = time.monotonic()
        if now >= self.deadline:
            raise TimeoutError("Spark attempt deadline")
        allocated = torch.cuda.max_memory_allocated()
        reserved = torch.cuda.max_memory_reserved()
        self.peak_allocated = max(self.peak_allocated, allocated)
        self.peak_reserved = max(self.peak_reserved, reserved)
        if not 0 <= allocated <= reserved <= self.cap:
            raise ValueError("Spark CUDA allocator ceiling")
        if now >= self.next_sample:
            self.next_sample = now + 1
            rows = Path("/proc/meminfo").read_text().splitlines()
            available = (
                int(next(row.split()[1] for row in rows if row.startswith("MemAvailable:"))) * 1024
            )
            self.available = min(self.available, available)
            if available < self.host_floor or self._oom_count() != self.oom:
                raise ValueError("Spark host memory incident")
            if shutil.disk_usage(self.directory).free < self.disk_floor:
                raise ValueError("Spark disk reserve")


def parity_jobs(options: list[list[int]], smoke: measured.Smoke) -> Iterator[caller.Job]:
    """Yield deterministic, label-free token fixtures with reordered and tied options."""
    lengths = (smoke.min_length, 218, 254, 290, 384, smoke.max_length)
    for i, length in enumerate(lengths):
        prompt = [smoke.prompt_token] * (length - len(options[0]))
        yield caller.Job(0, 0, caller.fixture_identity(i), dict(prompt_ids=prompt, options=options))
    for i, length in enumerate(lengths[1:], start=len(lengths)):
        prompt = [smoke.prompt_token + j % 13 for j in range(length - len(options[0]))]
        arranged = [options[2], options[0], options[1]]
        yield caller.Job(
            0, 0, caller.fixture_identity(i), dict(prompt_ids=prompt, options=arranged)
        )
    yield caller.Job(
        0,
        0,
        caller.fixture_identity(2 * len(lengths) - 1),
        dict(prompt_ids=[smoke.prompt_token] * 216, options=[options[1], options[1], options[2]]),
    )


def compare(reference: list[dict], candidate: list[dict], absolute_nats: float) -> dict:
    """Return absolute errors and weak-order/tie failures on matching synthetic fixtures."""
    maxima = {name: 0.0 for name in ("S", "S_end", "E")}
    order_mismatches = tie_mismatches = 0
    for a, b in zip(reference, candidate, strict=True):
        caller.validate_vectors(a)
        caller.validate_vectors(b)
        for key in maxima:
            maxima[key] = max(
                maxima[key], *(abs(x - y) for x, y in zip(a[key], b[key], strict=True))
            )
        for key in ("S", "S_end"):
            for i, j in itertools.combinations(range(3), 2):
                u, v = a[key][i] - a[key][j], b[key][i] - b[key][j]
                order_mismatches += (u > 0, u < 0) != (v > 0, v < 0)
                tie_mismatches += (u == 0) != (v == 0)
    return dict(
        absolute_max=maxima,
        order_mismatches=order_mismatches,
        tie_mismatches=tie_mismatches,
        passed=bool(reference) and max(maxima.values()) <= absolute_nats and not order_mismatches,
    )


def synthetic(plan: dict, out: Path, device: str) -> dict:
    """Run only synthetic parity and, on CUDA, the full registered timing schedule."""
    import torch
    from transformers import AutoTokenizer

    started = time.monotonic()
    integration = measured.load(Path(plan["integration"]))
    config = build.load(Path(integration.build_config))
    if set(plan["checkpoints"]) != set(config.checkpoints):
        raise ValueError("synthetic checkpoint inventory mismatch")
    options = plan["options"]
    base = Path(plan["checkpoints"]["base"])
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    if (
        tokenizer.eos_token_id != config.eos_token_id
        or tokenizer.encode("\n", add_special_tokens=False) != [config.newline_token_id]
        or any(
            tokenizer.decode(v, skip_special_tokens=False) != k
            for v, k in zip(options, config.codes, strict=True)
        )
    ):
        raise ValueError("canonical synthetic tokenizer mismatch")
    examples = list(parity_jobs(options, integration.smoke))
    if any(
        not 0 <= token < len(tokenizer) or token in tokenizer.all_special_ids
        for job in examples
        for token in job.item["prompt_ids"]
    ):
        raise ValueError("synthetic inputs require ordinary prompt tokens")
    deadline = started + plan["seconds"]
    if device == "cuda":
        guard = CudaGuard(out, deadline, plan["policy"])
    else:
        if not torch.backends.mps.is_available():
            raise ValueError("MPS required")
        recommended = torch.mps.recommended_max_memory()
        cap = min(
            integration.memory.driver_bytes, int(integration.memory.driver_fraction * recommended)
        )
        torch.mps.set_per_process_memory_fraction(cap / recommended)

        def guard() -> None:
            if time.monotonic() >= deadline or torch.mps.driver_allocated_memory() > cap:
                raise ValueError("MPS synthetic resource limit")

    vectors = {}
    parity_seconds = {}
    lengths = measured.smoke_lengths(integration.smoke)

    @contextmanager
    def open_checkpoint(arm: str) -> Iterator[caller.Scorer]:
        adapter = Path(plan["checkpoints"][arm]) if arm != "base" else None
        with checkpoint(base, adapter, config, device, guard) as score:
            yield score
            started_parity = time.monotonic()
            vectors[arm] = [score(job, lambda: None) for job in examples]
            parity_seconds[arm] = time.monotonic() - started_parity

    def jobs() -> Iterator[caller.Job]:
        for i, length in enumerate(lengths):
            prompt = [integration.smoke.prompt_token] * (length - config.candidate_tokens)
            yield caller.Job(
                0, 0, caller.fixture_identity(i), dict(prompt_ids=prompt, options=options)
            )

    info = {}
    if device == "cuda":
        info = caller.execute(
            out,
            config.checkpoints,
            jobs,
            open_checkpoint,
            logical_per_checkpoint=len(lengths),
            limits=integration.smoke,
            deadline=deadline,
            guard=guard,
            shape_only=True,
        )
        info.update(
            peak_allocated_bytes=guard.peak_allocated,
            peak_reserved_bytes=guard.peak_reserved,
            min_host_available_bytes=guard.available,
            stream_hashes=caller.output_hashes(out),
        )
    else:
        for arm in config.checkpoints:
            with open_checkpoint(arm):
                pass
    return dict(
        device=device,
        torch=torch.__version__,
        pid=os.getpid(),
        vectors=vectors,
        seconds=time.monotonic() - started,
        parity_seconds=parity_seconds,
        **info,
    )

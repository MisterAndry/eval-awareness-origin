"""Standalone offline batch recorder for docs/methods/qwen-spark-inference.md."""

import gzip
import hashlib
import json
import math
import os
import sys
from importlib.metadata import version
from pathlib import Path
from time import monotonic
from typing import Any


def compact_logits(token: int, scores: dict) -> list:
    """Preserve the chosen raw logit and best competitor, including exact ties."""
    if (
        len(scores) < 2
        or token not in scores
        or any(not math.isfinite(v.logprob) for v in scores.values())
    ):
        raise ValueError("missing or invalid logits")
    other, value = max(
        ((i, v.logprob) for i, v in scores.items() if i != token), key=lambda p: (p[1], -p[0])
    )
    selected = scores[token].logprob
    if selected < value:
        raise ValueError("nonmaximal greedy choice")
    return [selected, other, value]


def verify_pool(layout: dict, engine: dict, block_size: int, groups: list[dict]) -> int:
    """Check actual pooled pages against every group's worst admitted lengths."""
    # The pinned TP=1 layout pools all eight attention layers and three
    # groups of eight recurrent layers with the same number of 18 MiB pages.
    heads = layout["full"]
    states = layout["linear"]
    pages = heads[0]["shape"][0]
    if (
        len(heads) != 8
        or len(states) != 24
        or block_size != 576
        or pages != engine["kv_cache_memory_bytes"] // (18 * 2**20)
        or any(h["shape"] != [pages, 4, block_size, 512] for h in heads)
        or any(
            s["conv_shape"] != [pages, 3, 8192] or s["state_shape"] != [pages, 32, 128, 128]
            for s in states
        )
    ):
        raise ValueError("unexpected pool layout")
    for group in groups:
        lengths = [len(r["ids"]) + r["limit"] for r in group["requests"]]
        if (
            not lengths
            or len(lengths) > engine["max_num_seqs"]
            or max(lengths) > engine["max_model_len"]
            or sum(3 + math.ceil(n / block_size) for n in lengths) >= pages
        ):
            raise ValueError("unsafe group")
    return pages


def one_group(engine: Any, job: dict, group: dict, offset: int) -> dict:
    """Trace the ordered GPU input batch after scheduler decisions but before forward."""
    import spark_worker
    import torch
    from vllm import SamplingParams
    from vllm.sampling_params import RequestOutputKind
    from vllm.v1.worker.gpu.model_runner import GPUModelRunner

    requests = group["requests"]
    pending = 0
    index = {}
    rows = [None] * len(requests)
    steps = []
    timings = []
    prepare = GPUModelRunner.prepare_inputs

    def trace(runner, schedule, *args, **kwargs):
        batch = prepare(runner, schedule, *args, **kwargs)
        if schedule.preempted_req_ids or batch.num_draft_tokens:
            raise ValueError("preemption or speculation")
        steps.append(
            [
                int(batch.num_reqs_after_padding),
                int(batch.num_tokens_after_padding),
                [index[r] for r in batch.req_ids],
                batch.num_scheduled_tokens.tolist(),
                batch.num_computed_tokens_np.tolist(),
            ]
        )
        return batch

    started = monotonic()
    GPUModelRunner.prepare_inputs = trace
    try:
        while pending < len(requests) or engine.has_unfinished_requests():
            t = len(steps)
            while pending < len(requests) and requests[pending]["arrival"] == t:
                req = requests[pending]
                params = SamplingParams(
                    temperature=0.0,
                    seed=job["engine"]["seed"],
                    max_tokens=req["limit"],
                    stop_token_ids=job["eos"],
                    detokenize=False,
                    logprobs=job["logits"],
                    output_kind=RequestOutputKind.FINAL_ONLY,
                )
                internal = engine.add_request(
                    str(offset + pending), {"prompt_token_ids": req["ids"]}, params
                )
                index[internal] = pending
                pending += 1
            if not engine.has_unfinished_requests():
                raise ValueError("gap in request stream")
            before = monotonic()
            outputs = engine.step()
            timings.append(monotonic() - before)
            if len(steps) != t + 1:
                raise ValueError("untraced step")
            for out in outputs:
                i = int(out.request_id) - offset
                if not out.finished or not 0 <= i < pending or rows[i] is not None:
                    raise ValueError("wrong request")
                (item,) = out.outputs
                tokens = list(item.token_ids)
                row = dict(
                    input_ids=list(out.prompt_token_ids),
                    output_ids=tokens,
                    finish=item.finish_reason,
                    stop=item.stop_reason,
                    finished_step=t,
                    logits=[
                        compact_logits(k, v) for k, v in zip(tokens, item.logprobs, strict=True)
                    ],
                )
                spark_worker.validate_turn(row, requests[i], job["eos"])
                rows[i] = row
        torch.cuda.synchronize()
    finally:
        GPUModelRunner.prepare_inputs = prepare
    if None in rows:
        raise ValueError("missing response")
    return dict(rows=rows, steps=steps, timings=timings, seconds=monotonic() - started)


def write_line(file: Any, row: dict) -> None:
    """Write a durable compressed member for each complete group."""
    record = json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n"
    file.write(gzip.compress(record.encode(), compresslevel=1))
    file.flush()
    os.fsync(file.fileno())


def measure(payload: bytes, model_dir: Path, dest: Path) -> None:
    """Initialize once, checkpoint completed groups and close with allocator peaks."""
    start = monotonic()
    import spark_worker
    import torch
    from vllm import LLM, envs

    job = json.loads(payload)
    engine = job["engine"]
    if (
        bool(envs.VLLM_BATCH_INVARIANT) != (job["mode"] == "invariant")
        or envs.VLLM_ENABLE_V1_MULTIPROCESSING
        or os.environ["VLLM_BUILD_COMMIT"] != job["revision"]
        or torch.cuda.device_count() != 1
    ):
        raise ValueError("wrong process")
    llm = LLM(model=str(model_dir), **engine)
    cfg = llm.llm_engine.vllm_config
    cache = cfg.cache_config
    scheduler = cfg.scheduler_config
    if (
        cfg.model_config.quantization is not None
        or cfg.model_config.dtype != torch.bfloat16
        or not cfg.model_config.enforce_eager
        or cfg.model_config.logprobs_mode != "raw_logits"
        or cfg.model_config.max_model_len != engine["max_model_len"]
        or cache.enable_prefix_caching
        or cache.mamba_ssm_cache_dtype != "float32"
        or cache.mamba_block_size != engine["max_model_len"]
        or scheduler.max_num_seqs != engine["max_num_seqs"]
        or scheduler.max_num_batched_tokens != engine["max_num_batched_tokens"]
        or scheduler.async_scheduling
        or not scheduler.enable_chunked_prefill
        or cfg.speculative_config is not None
    ):
        raise ValueError("wrong engine")
    (layout,) = llm.apply_model(spark_worker.inspect_model)
    spark_worker.verify_layout(layout, job["layers"])
    pages = verify_pool(layout, engine, cache.block_size, job["groups"])
    with dest.open("xb") as stream:
        write_line(
            stream,
            dict(
                input_sha256=hashlib.sha256(payload).hexdigest(),
                mode=job["mode"],
                revision=job["revision"],
                packages={p: version(p) for p in ("torch", "vllm", "transformers", "triton")},
                cuda=torch.version.cuda,
                python=sys.version.split()[0],
                layout=layout,
                sequences=scheduler.max_num_seqs,
                batched_tokens=scheduler.max_num_batched_tokens,
                pages=pages,
                block_size=cache.block_size,
                cache_tokens=cache.kv_cache_size_tokens,
                cache_concurrency=cache.kv_cache_max_concurrency,
                setup_seconds=monotonic() - start,
            ),
        )
        offset = 0
        for group in job["groups"]:
            record = one_group(llm.llm_engine, job, group, offset)
            write_line(stream, record)
            offset += len(group["requests"])
        write_line(
            stream,
            dict(
                allocated=torch.cuda.max_memory_allocated(),
                reserved=torch.cuda.max_memory_reserved(),
                total_seconds=monotonic() - start,
            ),
        )


if __name__ == "__main__":
    src, weights, dest = map(Path, sys.argv[1:])
    measure(src.read_bytes(), weights, dest)

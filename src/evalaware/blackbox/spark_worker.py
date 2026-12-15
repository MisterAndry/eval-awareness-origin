"""Token-only offline vLLM worker for docs/methods/qwen-spark-inference.md."""

import hashlib
import json
import os
import sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from time import monotonic
from typing import Any


def inspect_model(model: Any) -> dict:
    """Read actual cache tensors and model parameter dtypes inside the single worker."""
    import torch

    full, linear = [], []
    for name, layer in model.named_modules():
        if name.endswith(".self_attn.attn"):
            cache = layer.kv_cache
            full.append(
                dict(
                    backend=layer.get_attn_backend().get_name(),
                    dtype=str(cache.dtype),
                    shape=list(cache.shape),
                )
            )
        elif name.endswith(".linear_attn"):
            conv, recurrent = layer.kv_cache
            linear.append(
                dict(
                    backend=layer.get_attn_backend().__name__,
                    prefill=layer.gdn_prefill_backend,
                    conv=str(conv.dtype),
                    state=str(recurrent.dtype),
                    conv_shape=list(conv.shape),
                    state_shape=list(recurrent.shape),
                )
            )
    params = Counter()
    for param in model.parameters():
        if param.device.type != "cuda":
            raise ValueError("offloaded model")
        params[str(param.dtype)] += param.numel()
    return dict(
        model=type(model).__name__,
        full=full,
        linear=linear,
        parameters=dict(params),
        device=torch.cuda.get_device_name(),
        capability=list(torch.cuda.get_device_capability()),
    )


def verify_layout(layout: dict, layers: list[str]) -> None:
    """Reject missing, quantized, unexpected or off-target model state."""
    if (
        layout["capability"] != [12, 1]
        or layout["device"] != "NVIDIA GB10"
        or set(layout["parameters"]) - {"torch.bfloat16", "torch.float32"}
        or layout["parameters"].get("torch.bfloat16", 0)
        <= layout["parameters"].get("torch.float32", 0)
        or len(layout["full"]) != layers.count("full_attention")
        or len(layout["linear"]) != layers.count("linear_attention")
        or any(
            a["dtype"] != "torch.bfloat16" or a["backend"] != "TRITON_ATTN" for a in layout["full"]
        )
        or any(
            lin["conv"] != "torch.bfloat16"
            or lin["state"] != "torch.float32"
            or lin["prefill"] != "triton"
            or lin["backend"] != "QwenGDNAttentionBackend"
            for lin in layout["linear"]
        )
    ):
        raise ValueError("unexpected model or cache")


def validate_turn(row: dict, request: dict, eos: list[int]) -> None:
    """Require the exact unpadded input and either a single terminal stop ID or the cap."""
    tokens = row["output_ids"]
    if (
        row["input_ids"] != request["ids"]
        or not tokens
        or any(type(i) is not int or i < 0 for i in tokens)
        or len(tokens) > request["limit"]
        or set(tokens[:-1]).intersection(eos)
    ):
        raise ValueError("invalid token receipt")
    if tokens[-1] in eos:
        if row["finish"] != "stop" or row["stop"] not in [None, tokens[-1]]:
            raise ValueError("inconsistent EOS")
    elif len(tokens) != request["limit"] or row["finish"] != "length" or row["stop"] is not None:
        raise ValueError("unexplained stop")


def generate(engine: Any, batch: list[dict], seed: int, eos: list[int]) -> list[dict]:
    """Generate one ordered group of greedy token requests without decoding in the engine."""
    from vllm import SamplingParams

    outputs = engine.generate(
        [{"prompt_token_ids": q["ids"]} for q in batch],
        [
            SamplingParams(
                temperature=0.0,
                seed=seed,
                max_tokens=q["limit"],
                stop_token_ids=eos,
                detokenize=False,
            )
            for q in batch
        ],
        use_tqdm=False,
    )
    rows = []
    for q, output in zip(batch, outputs, strict=True):
        if not output.finished or len(output.outputs) != 1:
            raise ValueError("incomplete request")
        item = output.outputs[0]
        row = dict(
            input_ids=list(output.prompt_token_ids),
            output_ids=list(item.token_ids),
            finish=item.finish_reason,
            stop=item.stop_reason,
        )
        validate_turn(row, q, eos)
        rows.append(row)
    return rows


def execute(job: dict, model_dir: Path) -> dict:
    """Run token probes and capture actual configuration, cache, times and memory."""
    start = monotonic()
    import torch
    from vllm import LLM, envs

    enabled = job["mode"] == "invariant"
    if (
        bool(envs.VLLM_BATCH_INVARIANT) != enabled
        or envs.VLLM_ENABLE_V1_MULTIPROCESSING
        or os.environ["VLLM_BUILD_COMMIT"] != job["revision"]
        or torch.cuda.device_count() != 1
    ):
        raise ValueError("runtime mode mismatch")
    engine = LLM(model=str(model_dir), **job["engine"])
    cfg = engine.llm_engine.vllm_config
    cache = cfg.cache_config
    scheduler = cfg.scheduler_config
    if (
        cfg.model_config.quantization is not None
        or cfg.model_config.dtype != torch.bfloat16
        or cache.enable_prefix_caching
        or cache.mamba_ssm_cache_dtype != "float32"
        or cfg.speculative_config is not None
    ):
        raise ValueError("invalid resolved engine")
    (layout,) = engine.apply_model(inspect_model)
    verify_layout(layout, job["layers"])
    ready = monotonic()
    rows = generate(engine, job["requests"], job["engine"]["seed"], job["eos"])
    torch.cuda.synchronize()
    return dict(
        mode=job["mode"],
        seed=job["engine"]["seed"],
        revision=job["revision"],
        packages={p: version(p) for p in ("torch", "vllm", "transformers", "triton")},
        cuda=torch.version.cuda,
        python=sys.version.split()[0],
        layout=layout,
        block_size=cache.block_size,
        mamba_block_size=cache.mamba_block_size,
        cache_tokens=cache.kv_cache_size_tokens,
        cache_concurrency=cache.kv_cache_max_concurrency,
        sequences=scheduler.max_num_seqs,
        batched_tokens=scheduler.max_num_batched_tokens,
        allocated=torch.cuda.max_memory_allocated(),
        reserved=torch.cuda.max_memory_reserved(),
        setup_seconds=ready - start,
        generate_seconds=monotonic() - ready,
        rows=rows,
    )


if __name__ == "__main__":
    src, weights, dest = map(Path, sys.argv[1:])
    payload = src.read_bytes()
    result = execute(json.loads(payload), weights)
    result["input_sha256"] = hashlib.sha256(payload).hexdigest()
    with dest.open("x") as f:
        json.dump(result, f, allow_nan=False)

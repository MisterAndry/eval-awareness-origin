"""Synthetic scalar diagnostics for EXP-047 after the ADR-0081 stop."""

from __future__ import annotations

import gc
import hashlib
import importlib.metadata
import itertools
import json
import os
import platform
import shutil
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

from evalaware.blackbox import assay
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.blackbox.content_termination import validate_trace
from evalaware.compute.spark import GIB


def _model_digest(tensors, guard: Callable[[], None]) -> str:
    digest = hashlib.sha256()
    for name, value in sorted(tensors):
        guard()
        value = value.detach().contiguous().cpu()
        digest.update(json.dumps([name, list(value.shape), str(value.dtype)]).encode() + b"\0")
        digest.update(memoryview(value.reshape(-1).view(torch.uint8).numpy()))
    return digest.hexdigest()


def _trace(model, prompt, option, config, device, near_increment):
    """Capture the normal selected-row scalar path and its arithmetic controls."""
    positions = torch.arange(len(prompt) - 1, len(prompt) + len(option), device=device)
    stages = {}
    selected = []

    def hidden_hook(name):
        def capture(_module, _args, output):
            value = output[0] if isinstance(output, tuple) else output
            stages[name] = value[0].index_select(0, positions)

        return capture

    def head_input(_module, args):
        stages["head_input"] = args[0]

    def head_output(_module, _args, output):
        selected.append(output)

    handles = [
        model.model.embed_tokens.register_forward_hook(hidden_hook("embedding")),
        model.model.layers[0].register_forward_hook(hidden_hook("block_zero")),
        model.lm_head.register_forward_pre_hook(head_input),
        model.lm_head.register_forward_hook(head_output),
    ]
    try:
        trace = assay.sequence_trace(
            model,
            prompt,
            option,
            eos_id=config.eos_token_id,
            newline_id=config.newline_token_id,
            device=device,
            max_tokens=config.max_tokens,
        )
    finally:
        for handle in handles:
            handle.remove()
    validate_trace(trace, prompt, option)
    (logits,) = selected
    token_ids = torch.tensor([*option, config.eos_token_id], device=device)
    rows = torch.arange(len(token_ids), device=device)
    promoted = logits.float()
    native = torch.log_softmax(promoted, dim=-1)[rows, token_ids].tolist()
    observed = [s["observed_logp"] for s in trace["steps"][:-1]]
    observed.append(trace["steps"][-1]["eos_logp"])
    expected = [sum(observed[:-1]), sum(observed[:-1]) + observed[-1], observed[-1]]
    if native != observed or expected != [trace["S"], trace["S_end"], observed[-1]]:
        raise ValueError("selected-token replay and scalar aggregation differ")
    # Probe a close nonzero gap by moving only the first selected logit.
    near = promoted[0].clone()
    near[option[0]] += near_increment
    near_gap = float(torch.log_softmax(near, dim=-1)[option[0]]) - observed[0]
    if not 0 < near_gap <= near_increment + 1e-5:
        raise ValueError("controlled near-tie replay changed sign or exceeded its increment")
    # Keep exact bf16 words in private extracts, including sign and exponent.
    raw = logits.cpu()
    if raw.dtype == torch.bfloat16:
        raw = raw.view(torch.uint16)
    return (
        raw.cpu().numpy(),
        {name: value.float().cpu().numpy() for name, value in stages.items()},
        observed,
        expected,
        near_gap,
    )


def _fixtures(tokenizer, plan, config, canonical):
    if (
        tokenizer.eos_token_id != config.eos_token_id
        or tokenizer.encode("\n", add_special_tokens=False) != [config.newline_token_id]
        or not all(
            len(option) == config.candidate_tokens and tokenizer.decode(option) == code
            for option, code in zip(canonical, config.codes, strict=True)
        )
    ):
        raise ValueError("pinned tokenizer contract differs")
    groups = []
    for case in plan["cases"]:
        options = [canonical[index] for index in case["options"]]
        tokens = tokenizer.encode(case["prompt"], add_special_tokens=False)
        length = case["length"] - config.candidate_tokens
        prompt = list(itertools.islice(itertools.cycle(tokens), length))
        if (
            not 0 < length == len(prompt)
            or case["length"] > config.max_tokens
            or set(prompt) & set(tokenizer.all_special_ids)
        ):
            raise ValueError("invalid synthetic prompt fixture")
        groups.append(dict(id=case["id"], prompt=prompt, options=options))
    return groups


def _open_model(base: Path, adapter: Path | None, guard: Callable[[], None]):
    model = AutoModelForCausalLM.from_pretrained(
        str(base),
        dtype=torch.bfloat16,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
    ).eval()
    guard()
    sites = []
    if adapter is not None:
        from peft import PeftModel
        from peft.tuners.lora.layer import LoraLayer

        model = PeftModel.from_pretrained(model, str(adapter), local_files_only=True).eval()
        for name, layer in model.named_modules():
            if isinstance(layer, LoraLayer):
                sites.append((name, tuple(layer.active_adapters), layer.merged))
        if not sites or any(active != ("default",) or merged for _, active, merged in sites):
            raise ValueError("unexpected adapter activation")
        model = model.merge_and_unload()
        if any(isinstance(layer, LoraLayer) for layer in model.modules()):
            raise ValueError("unexpected residual adapter")
        guard()
    if {p.dtype for p in model.parameters()} != {torch.bfloat16}:
        raise ValueError("unexpected post-merge parameter dtype")
    return model, sites


def capture(
    plan_path: Path, assets_path: Path, out: Path, device: str, arm: str, repeat: int, seconds: int
) -> None:
    """Publish a private extraction of pinned synthetic inputs and scalar intermediates."""
    deadline = time.monotonic() + seconds
    plan = yaml.safe_load(plan_path.read_bytes())
    assets = json.loads(assets_path.read_bytes())
    config = build.load(Path(assets["build_config"]))
    torch.manual_seed(plan["seed"])
    torch.set_num_threads(4)
    if arm not in config.checkpoints or not 0 <= repeat < plan["repeats"]:
        raise ValueError("unexpected arm or repeat")
    if device == "cuda":
        device_guard = cuda.CudaGuard(out, deadline, assets["policy"])
    else:
        cap = 0
        if device == "mps":
            if not torch.backends.mps.is_available():
                raise ValueError("MPS required")
            recommended = torch.mps.recommended_max_memory()
            cap = min(32 * GIB, int(0.8 * recommended))
            torch.mps.set_per_process_memory_fraction(cap / recommended)
        minimum = 16 * GIB if device == "mps" else 8 * GIB
        baseline = measured._vm_host(0)
        if device == "cpu" and baseline["available"] < 33 * GIB:
            raise ValueError("CPU FP32 admission needs 33 GiB available")

        def device_guard():
            host = measured._vm_host(0)
            rss, footprint = measured._pid_memory(os.getpid())
            if (
                not host["normal"]
                or host["available"] < minimum
                or host["swapouts"] != baseline["swapouts"]
                or max(rss, footprint) > 40 * GIB
            ):
                raise ValueError(
                    f"local host memory guard: {host['available'] / GIB:.2f} GiB available, "
                    f"normal={host['normal']}, swapouts={host['swapouts'] - baseline['swapouts']}, "
                    f"rss={rss / GIB:.2f} GiB, footprint={footprint / GIB:.2f} GiB"
                )
            if device == "mps" and torch.mps.driver_allocated_memory() > cap:
                raise ValueError("MPS driver limit")

    def guard():
        if time.monotonic() >= deadline:
            raise TimeoutError("diagnostic wall limit")
        if shutil.disk_usage(out).free < GIB:
            raise ValueError("scratch disk guard")
        device_guard()

    guard()
    snapshots = {
        key: provenance.Snapshot(Path(assets[key]["path"]).resolve(), assets[key]["files"], guard)
        for key in dict.fromkeys(("base", arm))
    }
    base = snapshots["base"].path
    adapter = snapshots[arm].path if arm != "base" else None
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    groups = _fixtures(tokenizer, plan, config, assets["canonical"])
    group_hash = hashlib.sha256(caller.json_bytes(groups)).hexdigest()
    if device == "cpu":
        groups = [group for group in groups if group["id"] in plan["cpu_cases"]]
    model, sites = _open_model(base, adapter, guard)
    parameters = _model_digest(model.named_parameters(), guard)
    buffers = _model_digest(model.named_buffers(), guard)

    def upcast(value):
        guard()
        return value.float() if value.is_floating_point() else value

    if device == "cpu":
        model._apply(upcast)
    else:
        model.to(device)
    guard()
    values = {}
    metadata = {}
    with torch.no_grad():
        for group in groups:
            print(f"{device} {arm} repeat {repeat} {group['id']}", flush=True)
            for ordinal, option in enumerate(group["options"]):
                guard()
                key = f"{group['id']}.{ordinal}"
                raw, stages, terms, scores, near_gap = _trace(
                    model, group["prompt"], option, config, device, plan["near_tie_logit_increment"]
                )
                values[f"{key}.logits"] = raw
                for name, value in stages.items():
                    values[f"{key}.{name}"] = value
                metadata[key] = dict(
                    ids=[*option, config.eos_token_id],
                    terms=terms,
                    scores=scores,
                    near_gap=near_gap,
                )
                guard()
    for snapshot in snapshots.values():
        snapshot.check()
    attention = model.config._attn_implementation
    del model
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
        if torch.cuda.memory_allocated() > assets["policy"]["unload_bytes"]:
            raise ValueError("CUDA post-unload allocation")
    elif device == "mps":
        torch.mps.empty_cache()
        torch.mps.synchronize()
        if torch.mps.current_allocated_memory() != 0:
            raise ValueError("MPS post-unload allocation")
    guard()
    name = f"{device}-{arm}-{repeat}"
    out_bytes = sum(f.stat().st_size for f in out.iterdir() if f.is_file())
    if out_bytes + sum(value.nbytes for value in values.values()) > 128 * 2**20:
        raise ValueError("diagnostic extract ceiling")
    with (out / f"{name}.npz").open("xb") as stream:
        np.savez_compressed(stream, **values)
    caller.publish(
        out / f"{name}.json",
        dict(
            fixture_sha256=group_hash,
            parameter_sha256=parameters,
            buffer_sha256=buffers,
            merge_sites_sha256=hashlib.sha256(caller.json_bytes(sites)).hexdigest(),
            merge_sites=len(sites),
            verified_asset_files={key: len(assets[key]["files"]) for key in snapshots},
            attention=attention,
            versions={
                pkg: importlib.metadata.version(pkg)
                for pkg in ("torch", "transformers", "tokenizers", "peft")
            },
            platform=platform.system(),
            release=platform.release(),
            device=device,
            fallback=os.getenv("PYTORCH_ENABLE_MPS_FALLBACK", ""),
            records=metadata,
        ),
    )


def _unpack_logits(array: np.ndarray) -> np.ndarray:
    if array.dtype == np.uint16:
        return (array.astype(np.uint32) << 16).view(np.float32).astype(np.float64)
    if array.dtype != np.float32:
        raise ValueError("unexpected synthetic logit storage")
    return array.astype(np.float64)


def _normalizer(rows: np.ndarray) -> np.ndarray:
    maxima = rows.max(axis=1, keepdims=True)
    return maxima[:, 0] + np.log(np.exp(rows - maxima).sum(axis=1))


def _trace_differences(a, b, arrays_a, arrays_b) -> dict:
    keys = sorted(a.keys() & b.keys())
    if not keys:
        raise ValueError("no matched diagnostic sequences")
    stages = ("embedding", "block_zero", "head_input", "logits")
    max_values = dict.fromkeys(stages, 0.0)
    changed_rows = dict.fromkeys(stages, 0)
    token = norm = normalization_residual = native_term = replay_delta = 0.0
    max_terms = [0.0, 0.0, 0.0]
    for key in keys:
        ids = a[key]["ids"]
        if ids != b[key]["ids"]:
            raise ValueError("diagnostic traces have different target ids")
        logits = []
        for stage in stages:
            left, right = (arrays[f"{key}.{stage}"] for arrays in (arrays_a, arrays_b))
            if stage == "logits":
                left, right = _unpack_logits(left), _unpack_logits(right)
                logits.extend((left, right))
            if left.shape != right.shape:
                raise ValueError("diagnostic trace shape differs")
            difference = np.abs(left.astype(np.float64) - right)
            max_values[stage] = max(max_values[stage], float(difference.max()))
            changed_rows[stage] += int(np.count_nonzero(difference.max(axis=-1)))
        target_a, target_b = (rows[np.arange(len(ids)), ids] for rows in logits)
        norm_a, norm_b = (_normalizer(rows) for rows in logits)
        replay_a, replay_b = target_a - norm_a, target_b - norm_b
        delta_a, delta_b = (np.asarray(record[key]["terms"]) for record in (a, b))
        term_delta = np.abs(delta_a - delta_b)
        max_terms = list(np.maximum(max_terms, term_delta))
        token = max(token, float(np.abs(target_a - target_b).max()))
        norm = max(norm, float(np.abs(norm_a - norm_b).max()))
        native_term = max(native_term, float(term_delta.max()))
        replay_delta = max(replay_delta, float(np.abs(replay_a - replay_b).max()))
        normalization_residual = max(
            normalization_residual,
            float(np.abs(delta_a - replay_a).max()),
            float(np.abs(delta_b - replay_b).max()),
        )
    return dict(
        max_abs=max_values,
        changed_rows=changed_rows,
        rows=3 * len(keys),
        target_logit_max_abs=token,
        log_normalizer_max_abs=norm,
        native_term_max_abs=native_term,
        native_term_max_abs_by_position=max_terms,
        fp64_replay_term_max_abs=replay_delta,
        native_vs_fp64_same_logits_max_abs=normalization_residual,
        scalar_aggregation_exact=True,
    )


def _vectors(records, groups):
    names = ("S", "S_end", "E")
    return [
        {
            name: [records[f"{group}.{i}"]["scores"][j] for i in range(3)]
            for j, name in enumerate(names)
        }
        for group in groups
    ]


def _order_summary(reference: list[dict], candidate: list[dict], threshold: float) -> dict:
    result = cuda.compare(reference, candidate, threshold)
    result["groups"] = len(reference)
    for name in ("S", "S_end", "E"):
        result.setdefault("max_abs_top_score", {})[name] = max(
            abs(max(a[name]) - max(b[name])) for a, b in zip(reference, candidate, strict=True)
        )
    for name in ("S", "S_end", "E"):
        counts = dict(top_set=0, order=0, ties=0, exact_pairs_left=0, exact_pairs_right=0)
        swaps = []
        for i, (a, b) in enumerate(zip(reference, candidate, strict=True)):
            x, y = a[name], b[name]
            top_x = tuple(j for j, score in enumerate(x) if score == max(x))
            top_y = tuple(j for j, score in enumerate(y) if score == max(y))
            if top_x != top_y:
                counts["top_set"] += 1
                swaps.append(i)
            for j, k in itertools.combinations(range(3), 2):
                u, v = x[j] - x[k], y[j] - y[k]
                counts["order"] += (u > 0, u < 0) != (v > 0, v < 0)
                counts["ties"] += (u == 0) != (v == 0)
                counts["exact_pairs_left"] += u == 0
                counts["exact_pairs_right"] += v == 0
        result.setdefault("changes", {})[name] = counts
        result.setdefault("top_change_indices", {})[name] = swaps
    return result


def _closest_pairs(records: dict, groups: list[str]) -> dict:
    nearest = {}
    for j, name in enumerate(("S", "S_end")):
        candidates = []
        for group in groups:
            for a, b in itertools.combinations(range(3), 2):
                left, right = records[f"{group}.{a}"], records[f"{group}.{b}"]
                if left["ids"] != right["ids"]:
                    gap = abs(left["scores"][j] - right["scores"][j])
                    candidates.append((gap, group))
        gap, group = min(candidates)
        nearest[name] = dict(gap=gap, case=group)
    return nearest


def _controls(records: dict, groups: list[str]) -> dict:
    near = []
    duplicate = 0
    for group in groups:
        for i, j in itertools.combinations(range(3), 2):
            left, right = records[f"{group}.{i}"], records[f"{group}.{j}"]
            if left["ids"] == right["ids"]:
                if left["scores"] != right["scores"]:
                    raise ValueError("duplicate scalar option lost its exact tie")
                duplicate += 1
                near.append(right["near_gap"])
    reordered = None
    if {"varied", "varied-reordered"} <= set(groups):
        reordered = all(
            records[f"varied.{i}"] == records[f"varied-reordered.{j}"]
            for j, i in enumerate((2, 0, 1))
        )
        if not reordered:
            raise ValueError("scalar option scores depend on order")
    return dict(
        duplicate_pairs_exact=duplicate,
        controlled_near_gap_range=[min(near), max(near)] if near else None,
        reorder_exact=reordered,
        closest_distinct_pairs=_closest_pairs(records, groups),
    )


def _pair(left, right, groups, threshold):
    meta_a, path_a = left
    meta_b, path_b = right
    identity = {
        name: meta_a[name] == meta_b[name]
        for name in ("fixture_sha256", "parameter_sha256", "buffer_sha256", "merge_sites_sha256")
    }
    a, b = (metadata["records"] for metadata in (meta_a, meta_b))
    common = [case for case in groups if f"{case}.0" in a and f"{case}.0" in b]
    vectors = _order_summary(_vectors(a, common), _vectors(b, common), threshold)
    vectors["top_change_cases"] = {
        name: [common[i] for i in indices]
        for name, indices in vectors.pop("top_change_indices").items()
    }
    with np.load(path_a) as arrays_a, np.load(path_b) as arrays_b:
        intermediates = _trace_differences(a, b, arrays_a, arrays_b)
    return dict(identity=identity, scores=vectors, intermediates=intermediates)


def summarize(plan_path: Path, local: Path, remote: Path, out: Path) -> None:
    """Combine completed private extracts into a safe, synthetic-only aggregate."""
    plan = yaml.safe_load(plan_path.read_bytes())
    groups = [group["id"] for group in plan["cases"]]
    result = dict(
        fixture=plan["id"],
        plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        seed=plan["seed"],
        absolute_nats=plan["absolute_nats"],
        cases=dict((group["id"], group["length"]) for group in plan["cases"]),
        checkpoints={},
    )
    comparisons = {
        "mps_vs_cuda": ("mps-0", "cuda-0"),
        "mps_reload": ("mps-0", "mps-1"),
        "cuda_reload": ("cuda-0", "cuda-1"),
        "cpu_fp32_vs_mps": ("cpu-0", "mps-0"),
        "cpu_fp32_vs_cuda": ("cpu-0", "cuda-0"),
    }
    for arm in ("base", "wild_free", "wild_bench"):
        captures = {}
        receipts = {}
        for device in ("mps", "cuda", "cpu"):
            root = remote if device == "cuda" else local
            repeats = 1 if device == "cpu" else plan["repeats"]
            for repeat in range(repeats):
                prefix = f"{device}-{arm}-{repeat}"
                metadata_path = root / f"{prefix}.json"
                arrays_path = root / f"{prefix}.npz"
                if not (metadata_path.is_file() and arrays_path.is_file()):
                    continue
                meta = json.loads(metadata_path.read_bytes())
                capture_name = f"{device}-{repeat}"
                captures[capture_name] = meta, arrays_path
                records = meta["records"]
                cases = plan["cpu_cases"] if device == "cpu" else groups
                if set(records) != {f"{group}.{i}" for i in range(3) for group in cases}:
                    raise ValueError("incomplete capture inventory")
                receipts[capture_name] = dict(
                    **{key: value for key, value in meta.items() if key != "records"},
                    controls=_controls(records, cases),
                )
        pairs = {
            name: _pair(captures[left], captures[right], groups, plan["absolute_nats"])
            for name, (left, right) in comparisons.items()
            if left in captures and right in captures
        }
        result["checkpoints"][arm] = dict(captures=receipts, comparisons=pairs)
    with out.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")

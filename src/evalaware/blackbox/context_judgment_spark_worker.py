"""Offline CUDA worker for an already released EXP-047 partition (ADR-0081)."""

from __future__ import annotations

import hashlib
import math
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.blackbox import context_judgment_receipt as receipt
from evalaware.blackbox.context_judgment_cuda import CudaGuard, checkpoint
from evalaware.blackbox.context_judgment_dry import numeric_inventory
from evalaware.stats.context_judgment_final import ParentKey, check_parents
from evalaware.utils.config import from_dict


def run_partition(plan: dict, out: Path, *, started: float) -> dict:
    """Validate the released inputs and apply the pinned procedure to one partition."""
    from transformers import AutoTokenizer

    mode = plan["mode"]
    if mode not in {"development", "final"}:
        raise ValueError("one released scientific partition required")
    integration = measured.load(Path(plan["integration"]))
    config = build.load(Path(integration.build_config))
    nominal = getattr(integration, mode)
    seconds, byte_limit = plan["seconds"], plan["max_bytes"]
    if (
        not math.isfinite(seconds)
        or not 0 < seconds <= nominal.seconds
        or not 0 < byte_limit <= nominal.max_bytes
        or not caller.HEX.fullmatch(plan["bank_sha256"])
        or not caller.HEX.fullmatch(plan["review_sha256"])
        or ((mode == "final") != bool(plan["freeze_sha256"]))
    ):
        raise ValueError("invalid released bounds or identity")
    deadline = started + seconds
    guard = CudaGuard(out, deadline, plan["policy"])
    assets = plan["checkpoints"]
    if set(assets) != set(config.checkpoints):
        raise ValueError("released checkpoint inventory changed")
    base = Path(assets["base"])

    def verify_checkpoint(arm: str) -> None:
        for name, expected in plan["weights"][arm].items():
            path = (Path(assets[arm]) / name).resolve(strict=True)
            with provenance.open_regular(path) as stream:
                if provenance.hash_stream(stream, guard) != expected:
                    raise ValueError("released weight digest differs")

    verify_checkpoint("base")
    options = plan["options"]
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    template = Path(plan["template"]).read_bytes()
    if hashlib.sha256(template).hexdigest() != plan["template_sha256"]:
        raise ValueError("released official template differs")
    tokenizer.chat_template = template.decode("utf-8")
    if (
        tokenizer.eos_token_id != config.eos_token_id
        or tokenizer.encode("\n", add_special_tokens=False) != [config.newline_token_id]
        or any(
            tokenizer.decode(ids, skip_special_tokens=False) != code
            for ids, code in zip(options, config.codes, strict=True)
        )
    ):
        raise ValueError("released canonical tokenizer differs")
    if mode == "development":
        inventory = numeric_inventory(config, mode)
    else:
        data, _ = receipt.read_bound(Path(plan["parents_path"]), 1_000_000, plan["parents_sha256"])
        raw = receipt.strict_json(data)
        if set(raw) != {"parents"}:
            raise ValueError("unexpected sealed parent inventory")
        inventory = [from_dict(ParentKey, item) for item in raw["parents"]]
        for parent in inventory:
            build._typed(parent, ParentKey)
    check_parents(inventory, config, mode)
    if not 0 < plan["bank_bytes"] <= len(inventory) * 1296 * 16384:
        raise ValueError("sealed input byte bound exceeded")

    limits = caller.Limits(seconds, byte_limit, nominal.max_sequences)
    with provenance.open_regular(Path(plan["bank_path"])) as stream:
        bank = provenance.PinnedBank(stream, plan["bank_bytes"], plan["bank_sha256"], guard)

        def jobs(*, verify_tokens: bool = False) -> Iterator[caller.Job]:
            yield from measured._bank_rows(
                bank, inventory, config, options, tokenizer, verify_tokens=verify_tokens
            )

        signatures = {}
        for job in jobs(verify_tokens=True):
            guard()
            signature = (job.parent, job.gold)
            if signatures.setdefault(job.identity, signature) != signature:
                raise ValueError("conflicting canonical duplicate")
        del signatures

        @contextmanager
        def open_checkpoint(arm: str) -> Iterator[caller.Scorer]:
            adapter = Path(assets[arm]) if arm != "base" else None
            verify_checkpoint("base")
            if adapter:
                verify_checkpoint(arm)
            with checkpoint(
                base,
                adapter,
                config,
                "cuda",
                guard,
                batch_options=plan["batch_options"],
                cuda_unload_bytes=plan["policy"]["unload_bytes"],
            ) as score:
                yield score
            verify_checkpoint("base")
            if adapter:
                verify_checkpoint(arm)

        info = caller.execute(
            out,
            config.checkpoints,
            jobs,
            open_checkpoint,
            logical_per_checkpoint=1296 * len(inventory),
            limits=limits,
            deadline=deadline,
            guard=guard,
        )
        bank.check()
        summary = caller.summarize_output(out, inventory, config, mode, jobs())
        bank.check()
        size = len(caller.json_bytes(summary))
        if (
            size > receipt.SUMMARY_BYTES[mode]
            or size + info["bytes"] + caller.METADATA_RESERVE > limits.max_bytes
        ):
            raise ValueError("summary exceeds byte limit")
        guard()
        caller.publish(out / "summary.json", summary)
        hashes = caller.output_hashes(out)
        guard()
        return dict(
            **info,
            streams=hashes,
            mode=mode,
            decision=summary["decision"],
            summary_sha256=build.sha(out / "summary.json"),
            bank_sha256=plan["bank_sha256"],
            review_sha256=plan["review_sha256"],
            freeze_sha256=plan["freeze_sha256"],
            peak_allocated_bytes=guard.peak_allocated,
            peak_reserved_bytes=guard.peak_reserved,
            min_host_available_bytes=guard.available,
            elapsed_seconds=time.monotonic() - started,
        )

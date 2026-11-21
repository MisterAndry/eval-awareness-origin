"""Synthetic-only fixed-Spark batching smoke under ADR-0082."""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evalaware.blackbox import assay
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_cuda_gather as gather
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.stats.context_judgment import rank
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Plan:
    """Finite matrix with a single candidate scorer and predeclared batch sizes."""

    id: str
    route: str
    numerics: str
    sizes: list[int]
    lengths: dict[str, list[int]]
    groups: int
    repeats: int
    max_sequences: list[int]
    max_bytes: int
    minimum_full_reduction: float


@dataclass(frozen=True)
class Row:
    """One causal evaluation, optionally with the registered synthetic perturbation."""

    prompt: tuple[int, ...]
    option: tuple[int, ...]
    perturb: float = 0.0

    @property
    def length(self) -> int:
        """Return the real input length, excluding EOS as a target."""
        return len(self.prompt) + len(self.option)


def score(
    model: Any,
    rows: Sequence[Row],
    cfg: build.JudgmentConfig,
    device: str,
    observe: Callable | None = None,
) -> list[list[float]]:
    """Return content and EOS terms in input order, using the shared causal row selector."""
    import torch

    if not rows or any(not r.prompt or not r.option or r.length > cfg.max_tokens for r in rows):
        raise ValueError("empty input or sequence token ceiling")
    wanted = [list(enumerate((*r.option, cfg.eos_token_id), start=len(r.prompt) - 1)) for r in rows]
    logits = assay._selected_logits(
        model, [r.prompt + r.option for r in rows], wanted, cfg.eos_token_id, device
    )
    starts = list(itertools.accumulate((len(w) for w in wanted), initial=0))
    for row, start in zip(rows, starts[:-1], strict=True):
        if row.perturb:
            logits[start, row.option[0]] += row.perturb
    targets = torch.tensor([t for w in wanted for _, t in w], device=device)
    got = torch.log_softmax(logits, dim=-1).gather(1, targets[:, None]).flatten()
    got = got.masked_fill(~torch.isfinite(logits).all(), math.nan)
    selected = got.cpu().tolist()
    if not all(math.isfinite(term) for term in selected):
        raise ValueError("non-finite sequence logits or selected terms")
    if observe is not None:
        observe(logits.detach().cpu(), targets.cpu())
    return [selected[a:b] for a, b in itertools.pairwise(starts)]


def vectors(terms: Sequence[Sequence[float]]) -> dict[str, list[float]]:
    """Fold selected terms in the same order as the registered scientific consumer."""
    s = [sum(row[:-1]) for row in terms]
    e = [row[-1] for row in terms]
    value = dict(S=s, S_end=[a + b for a, b in zip(s, e, strict=True)], E=e)
    caller.validate_vectors(value)
    return value


def compare(rows: Sequence[Row], scalar: list, batch: list, tolerance: float) -> dict:
    """Report exact consumer differences and near-tie controls without changing classification."""
    report = {}
    max_term_error = max(
        abs(a - b)
        for left, right in zip(scalar, batch, strict=True)
        for a, b in zip(left, right, strict=True)
    )
    duplicate_splits, injected_failures = 0, 0
    for offset in range(0, len(rows), 3):
        for i, j in itertools.combinations(range(offset, offset + 3), 2):
            a, b = rows[i], rows[j]
            if (a.prompt, a.option) != (b.prompt, b.option):
                continue
            if a == b:
                duplicate_splits += batch[i] != batch[j]
            elif not a.perturb or not b.perturb:
                if a.perturb:
                    i, j = j, i
                s, t = batch[i], batch[j]
                content = sum(t[:-1]) - sum(s[:-1])
                end = (sum(t[:-1]) + t[-1]) - (sum(s[:-1]) + s[-1])
                injected_failures += not (
                    0 < content <= rows[j].perturb + 1e-5
                    and 0 < end <= rows[j].perturb + 1e-5
                    and t[-1] == s[-1]
                )
    pairs = [
        (vectors(scalar[i : i + 3]), vectors(batch[i : i + 3])) for i in range(0, len(rows), 3)
    ]
    for key in ("S", "S_end", "E"):
        abs_error = max(abs(x - y) for a, b in pairs for x, y in zip(a[key], b[key], strict=True))
        orders = ties = winners = misses = uncertain = 0
        minimum_gap = math.inf
        changes = []
        for index, (a, b) in enumerate(pairs):
            left, right = a[key], b[key]
            tops = lambda v: [i for i, x in enumerate(v) if x == max(v)]  # noqa: E731
            changed = tops(left) != tops(right)
            winners += changed
            if changed:
                changes.append(dict(group=index, scalar=tops(left), batch=tops(right)))
            misses += sum(rank(left, g)["correct"] != rank(right, g)["correct"] for g in range(3))
            for i, j in itertools.combinations(range(3), 2):
                x, y = left[i] - left[j], right[i] - right[j]
                orders += (x < 0, x > 0) != (y < 0, y > 0)
                ties += (x == 0) != (y == 0)
            hi, second, _ = sorted(right, reverse=True)
            gap = hi - second
            minimum_gap = min(minimum_gap, gap)
            uncertain += gap <= 2 * tolerance
        report[key] = dict(
            absolute=abs_error,
            weak_order=orders,
            exact_tie_changes=ties,
            top_set_changes=winners,
            correctness_changes_over_all_gold=misses,
            minimum_batch_top_gap=minimum_gap,
            within_stress_gap=uncertain,
            changes=changes,
        )
    return dict(
        scores=report,
        logical_duplicate_term_differences=duplicate_splits,
        injected_failures=injected_failures,
        max_term_error=max_term_error,
        passed=(
            not injected_failures
            and max(m["absolute"] for m in report.values()) <= tolerance
            and not any(report[key]["top_set_changes"] for key in ("S", "S_end"))
        ),
    )


def _rows(jobs: Sequence[caller.Job], perturbed: dict[int, tuple[int, float]]) -> list[Row]:
    out = []
    for index, job in enumerate(jobs):
        option_index, increment = perturbed.get(index, (-1, 0.0))
        out.extend(
            Row(tuple(job.item["prompt_ids"]), tuple(option), increment if i == option_index else 0)
            for i, option in enumerate(job.item["options"])
        )
    return out


def _layouts(rows: Sequence[Row]) -> dict[str, list[int]]:
    indices = list(range(len(rows)))
    ordered = sorted(indices, key=lambda i: rows[i].length)
    return dict(original=indices, reverse=indices[::-1], shifted_sorted=ordered[1:] + ordered[:1])


class Counter:
    """Reserve every synthetic sequence before its forward and enforce the deadline."""

    def __init__(self, limit: int, guard: Callable[[], None]) -> None:
        self.limit = limit
        self.guard = guard
        self.reserved = 0
        self.completed = 0

    def evaluate(self, size: int, call: Callable[[], Any]) -> Any:
        self.guard()
        if self.reserved + size > self.limit:
            raise ValueError("synthetic sequence cap")
        self.reserved += size
        value = call()
        self.completed += size
        self.guard()
        return value


def _digest(value: Any) -> str:
    return hashlib.sha256(caller.json_bytes(value)).hexdigest()


def _capture(model, scalar, rows, config, counter, size):
    import torch

    def trace(selected):
        hidden = []
        raw = []
        hook = model.lm_head.register_forward_pre_hook(
            lambda _module, inputs: hidden.append(inputs[0].detach().cpu())
        )
        try:
            terms = counter.evaluate(
                len(selected),
                lambda: score(model, selected, config, "cuda", lambda a, b: raw.append((a, b))),
            )
        finally:
            hook.remove()
        logits, targets = raw[0]
        precise = torch.log_softmax(logits.double(), dim=-1).gather(1, targets[:, None])
        return hidden[0], logits, [t for one in terms for t in one], precise.flatten()

    # Exercise short, historical duplicate and maximum-length padded neighbors.
    left = [trace([row]) for row in rows]
    right = []
    for start in range(0, len(rows), size):
        selected = rows[start : start + size]
        observed = trace(selected)
        width = len(selected[0].option) + 1
        for offset in range(0, len(selected) * width, width):
            right.append(tuple(value[offset : offset + width] for value in observed))
    names = ("prehead", "logit", "float32_term", "float64_term")
    result = {name: 0.0 for name in names}
    for a, b in zip(left, right, strict=True):
        for name, x, y in zip(names, a, b, strict=True):
            result[name] = max(
                result[name],
                float(
                    (
                        torch.as_tensor(x, dtype=torch.float64)
                        - torch.as_tensor(y, dtype=torch.float64)
                    )
                    .abs()
                    .max()
                ),
            )
    result["historical_duplicate_within_batch"] = {
        name: float(
            (torch.as_tensor(x, dtype=torch.float64) - torch.as_tensor(y, dtype=torch.float64))
            .abs()
            .max()
        )
        for name, x, y in zip(names, right[3], right[4], strict=True)
    }
    result["candidate_scalar_terms_exact"] = all(
        a[2] == t for a, t in zip(left, scalar, strict=True)
    )
    return result


def _inspect(model, rows, scalar, config, size, counter, tolerance, partial):
    import torch

    torch.cuda.reset_peak_memory_stats()
    reports, digests, tails = {}, {}, {}
    partial.update(layouts=reports, digests=digests, tails=tails, passed=False)
    for name, indices in _layouts(rows).items():
        restored = [None] * len(rows)
        duplicate_splits = 0
        real = padded = 0
        for start in range(0, len(rows), size):
            ids = indices[start : start + size]
            batch = [rows[i] for i in ids]
            t = counter.evaluate(
                len(batch), lambda batch=batch: score(model, batch, config, "cuda")
            )
            for i, terms in zip(ids, t, strict=True):
                restored[i] = terms
            duplicate_splits += sum(
                a == b and x != y
                for (a, x), (b, y) in itertools.combinations(zip(batch, t, strict=True), 2)
            )
            real += sum(r.length for r in batch)
            padded += len(batch) * max(r.length for r in batch)
        reports[name] = compare(rows, scalar, restored, tolerance)
        reports[name].update(batch_duplicate_splits=duplicate_splits, real=real, padded=padded)
        reports[name]["passed"] &= not duplicate_splits
        digests[name] = _digest(restored)
    extreme_index = next(i for i, r in enumerate(rows) if r.length == config.max_tokens)
    extreme = rows[extreme_index]
    for width in sorted({size, max(1, size - 1)}):
        got = counter.evaluate(
            width, lambda width=width: score(model, [extreme] * width, config, "cuda")
        )
        reference = scalar[extreme_index]
        a, b = sum(reference[:-1]), sum(got[0][:-1])
        score_error = max(
            abs(a - b), abs(reference[-1] - got[0][-1]), abs(a + reference[-1] - b - got[0][-1])
        )
        tails[width] = dict(
            exact=all(g == got[0] for g in got),
            sha256=_digest(got),
            absolute=score_error,
            passed=all(g == got[0] for g in got) and score_error <= tolerance,
        )
    partial.update(
        passed=all(r["passed"] for r in reports.values())
        and all(x["passed"] for x in tails.values()),
        allocated=torch.cuda.max_memory_allocated(),
        reserved=torch.cuda.max_memory_reserved(),
    )


def _time_size(model, baseline, rows, config, plan, size, counter, path, deadline, bucket):
    import torch

    order = (
        sorted(range(len(rows)), key=lambda i: rows[i].length) if bucket else list(range(len(rows)))
    )
    torch.cuda.reset_peak_memory_stats()
    wall = time.monotonic()
    budget = caller.Budget(deadline, plan.max_bytes, counter.guard)
    path.mkdir(mode=0o700)
    terms = {}
    pending = {}
    actual = padded = 0
    scoring = 0.0
    blocks = []
    with (
        (path / "intents.jsonl").open("xb") as intents,
        (path / "vectors.jsonl").open("xb") as saved,
        (path / "references.jsonl").open("xb") as refs,
    ):
        # All rows of a request share a length and are adjacent under stable sorting.
        stride = 3 if size == 1 else size
        for start in range(0, len(rows), stride):
            started = time.monotonic()
            ids = order[start : start + stride]
            groups = sorted({i // 3 for i in ids})
            for g in groups:
                if g not in pending:
                    budget.write(intents, dict(i=g, reserved=3), caller.INTENT_BYTES, durable=True)
                    pending[g] = 0
            batch = [rows[i] for i in ids]
            t = time.monotonic()
            values = counter.evaluate(
                len(batch),
                lambda batch=batch, size=size: (
                    baseline(batch) if size == 1 else score(model, batch, config, "cuda")
                ),
            )
            scoring += time.monotonic() - t
            for i, value in zip(ids, values, strict=True):
                terms[i] = value
                g = i // 3
                pending[g] += 1
                if pending[g] == 3:
                    completed = vectors([terms.pop(3 * g + j) for j in range(3)])
                    budget.write(saved, dict(i=g, **completed), caller.VECTOR_BYTES, durable=True)
                    budget.write(refs, dict(i=g), caller.REFERENCE_BYTES)
            actual += sum(r.length for r in batch)
            padded += (
                sum(r.length for r in batch)
                if size == 1
                else len(batch) * max(r.length for r in batch)
            )
            blocks.append(dict(seconds=time.monotonic() - started, sequences=len(ids)))
        for stream in (intents, saved, refs):
            stream.flush()
            os.fsync(stream.fileno())
    if terms or any(count != 3 for count in pending.values()) or len(pending) != len(rows) // 3:
        raise ValueError("incomplete synthetic journal")
    return dict(
        sequences=len(rows),
        bytes=budget.written,
        wall=time.monotonic() - wall,
        scoring=scoring,
        actual_tokens=actual,
        padded_tokens=padded,
        batch_seconds=blocks,
        allocated=torch.cuda.max_memory_allocated(),
        reserved=torch.cuda.max_memory_reserved(),
    )


def run(plan_path: Path, assets_path: Path, out: Path, repeat: int, seconds: int) -> None:
    """Run one private, bounded synthetic worker process with model-only assets."""
    import torch
    from transformers import AutoTokenizer

    started = time.monotonic()
    deadline = started + seconds
    plan = from_dict(Plan, load_yaml(plan_path))
    if not 0 <= repeat < plan.repeats:
        raise ValueError("unexpected process repeat")
    numeric = load_yaml(Path(plan.numerics))
    route = load_yaml(Path(plan.route))
    assets = json.loads(assets_path.read_bytes())
    integration = measured.load(Path(route["integration"]))
    config = build.load(Path(integration.build_config))
    torch.manual_seed(numeric["seed"])
    torch.set_num_threads(4)
    guard = cuda.CudaGuard(out, deadline, assets["policy"])
    counter = Counter(plan.max_sequences[repeat], guard)
    snapshots = {
        arm: provenance.Snapshot(Path(assets[arm]["path"]), assets[arm]["files"], guard)
        for arm in config.checkpoints
    }
    base = snapshots["base"].path
    canonical = assets["canonical"]
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    cases = gather._cases(tokenizer, numeric, config, canonical, integration.smoke)
    jobs = [job for _, job, _ in cases]
    jobs.extend([jobs[0]] * (plan.groups - len(jobs)))
    rows = _rows(
        jobs,
        {
            i: (target, numeric["near_tie_logit_increment"])
            for i, (_, _, target) in enumerate(cases)
            if target is not None
        },
    )
    if (
        len(cases) != 20
        or len(rows) != plan.groups * 3
        or any(len(rows) % size for size in plan.sizes)
    ):
        raise ValueError("invalid registered fixture count")
    tolerance = route["parity_absolute_nats"]
    finished = False
    try:
        for arm_index, arm in enumerate(config.checkpoints):
            snapshots["base"].check()
            snapshots[arm].check()
            receipt = dict(
                arm=arm,
                repeat=repeat,
                cases=[name for name, _, _ in cases],
                fixture_sha256=_digest([(r.prompt, r.option, r.perturb) for r in rows]),
                sizes={},
                timing={},
            )
            exercise_seconds = unload = 0.0

            def observe_unload(value):
                nonlocal unload
                unload = value

            def exercise(model, _registered, receipt=receipt, arm=arm, arm_index=arm_index):
                nonlocal exercise_seconds
                begin = time.monotonic()
                receipt["attention_backend"] = model.config._attn_implementation
                receipt["timed_phase_complete"] = False

                def scalar_group(batch):
                    prompt = batch[0].prompt
                    if any(row.prompt != prompt or row.perturb for row in batch):
                        raise ValueError("invalid historical scalar group")
                    job = caller.Job(
                        0,
                        0,
                        caller.fixture_identity(0),
                        dict(prompt_ids=list(prompt), options=[list(row.option) for row in batch]),
                    )
                    selected_terms = []
                    cuda.score_individual(
                        model,
                        job,
                        config,
                        "cuda",
                        guard,
                        lambda: None,
                        observe_terms=selected_terms.append,
                    )
                    return selected_terms

                reference = []
                for row in rows:
                    if row.perturb:
                        terms = counter.evaluate(
                            1, lambda row=row: score(model, [row], config, "cuda")
                        )
                    else:
                        terms = counter.evaluate(1, lambda row=row: scalar_group([row]))
                    reference.extend(terms)
                receipt["scalar_sha256"] = _digest(reference)
                for size in plan.sizes:
                    partial = {}
                    receipt["sizes"][size] = partial
                    try:
                        _inspect(model, rows, reference, config, size, counter, tolerance, partial)
                    except torch.cuda.OutOfMemoryError:
                        guard()
                        partial.update(stopped="allocator OOM", passed=False)
                if repeat == 0:
                    selected = [0, 15, 16, 51, 52, 53]
                    receipt["stage_replay"] = {}
                    for size in (1, 3):
                        if "stopped" in receipt["sizes"][size]:
                            continue
                        try:
                            receipt["stage_replay"][size] = _capture(
                                model,
                                [reference[i] for i in selected],
                                [rows[i] for i in selected],
                                config,
                                counter,
                                size,
                            )
                        except torch.cuda.OutOfMemoryError:
                            guard()
                            receipt["stage_replay"][size] = dict(stopped="allocator OOM")
                            receipt["sizes"][size].update(
                                stopped="stage replay allocator OOM", passed=False
                            )
                    available = [s for s in plan.sizes if "stopped" not in receipt["sizes"][s]]
                    stride = arm_index % max(1, len(available))
                    order = available[stride:] + available[:stride]
                    for stage, lengths in plan.lengths.items():
                        timing_rows = [
                            Row(
                                (integration.smoke.prompt_token,)
                                * (lengths[i % len(lengths)] - len(option)),
                                tuple(option),
                            )
                            for i in range(plan.groups)
                            for option in canonical
                        ]
                        for bucket in (False, True) if stage == "final" else (True,):
                            key = stage + ("_bucketed" if bucket else "")
                            directory = out / f"{arm}-{key}"
                            directory.mkdir(mode=0o700)
                            report = {}
                            receipt["timing"][key] = report
                            for size in order:
                                if "stopped" in receipt["sizes"][size]:
                                    continue
                                try:
                                    report[size] = _time_size(
                                        model,
                                        scalar_group,
                                        timing_rows,
                                        config,
                                        plan,
                                        size,
                                        counter,
                                        directory / str(size),
                                        deadline,
                                        bucket,
                                    )
                                except torch.cuda.OutOfMemoryError:
                                    guard()
                                    report[size] = dict(stopped="allocator OOM")
                                    receipt["sizes"][size].update(
                                        stopped="timing allocator OOM", passed=False
                                    )
                            order = order[::-1]
                receipt["timed_phase_complete"] = repeat == 0
                exercise_seconds = time.monotonic() - begin

            opening = time.monotonic()
            try:
                with cuda.checkpoint(
                    base,
                    snapshots[arm].path if arm != "base" else None,
                    config,
                    "cuda",
                    guard,
                    exercise=exercise,
                    cuda_unload_bytes=assets["policy"]["unload_bytes"],
                    record_unload=observe_unload,
                ):
                    pass
            finally:
                receipt.update(
                    load_unload_seconds=time.monotonic() - opening - exercise_seconds
                    if exercise_seconds
                    else None,
                    unload_bytes=unload,
                    sequences_reserved=counter.reserved,
                    sequences_completed=counter.completed,
                )
                caller.publish(out / f"matrix-{repeat}-{arm}.json", receipt)
        finished = True
    finally:
        caller.publish(
            out / f"worker-{repeat}.json",
            dict(
                seconds=time.monotonic() - started,
                finished=finished,
                repeat=repeat,
                reserved=counter.reserved,
                completed=counter.completed,
                min_host_available=guard.available,
                torch=torch.__version__,
                gpu=torch.cuda.get_device_name(),
                capability=torch.cuda.get_device_capability(),
                plan_sha256=build.sha(plan_path),
                seed=numeric["seed"],
            ),
        )


def summarize(plan_path: Path, source: Path) -> dict:
    """Reduce verified worker receipts to engineering eligibility and timing comparisons."""
    plan = from_dict(Plan, load_yaml(plan_path))
    integration = measured.load(Path(load_yaml(Path(plan.route))["integration"]))
    arms = build.load(Path(integration.build_config)).checkpoints

    def load(name):
        path = source / (name + ".json")
        return json.loads(path.read_bytes()) if path.is_file() else {}

    def positive(value):
        return type(value) in (int, float) and math.isfinite(value) and value > 0

    def integer(value):
        return type(value) is int and value >= 0

    def sha(value):
        return isinstance(value, str) and bool(caller.HEX.fullmatch(value))

    def valid_timing(cell, size):
        width = 3 if size == 1 else size
        total = plan.groups * 3
        blocks = cell.get("batch_seconds", [])
        return (
            cell.get("sequences") == total
            and positive(cell.get("wall"))
            and positive(cell.get("scoring"))
            and cell["scoring"] <= cell["wall"]
            and len(blocks) == math.ceil(total / width)
            and all(
                b.get("sequences") == min(width, total - i * width) and positive(b.get("seconds"))
                for i, b in enumerate(blocks)
            )
            and all(
                integer(cell.get(k))
                for k in ("actual_tokens", "padded_tokens", "allocated", "reserved")
            )
            and 0 < cell["actual_tokens"] <= cell["padded_tokens"]
            and 0 < cell["allocated"] <= cell["reserved"]
        )

    def valid_size(cell, size):
        layouts = {"original", "reverse", "shifted_sorted"}
        tails = {str(size), str(max(1, size - 1))}
        return (
            cell.get("passed") is True
            and set(cell.get("digests", {})) == set(cell.get("layouts", {})) == layouts
            and all(sha(digest) for digest in cell["digests"].values())
            and all(row.get("passed") is True for row in cell["layouts"].values())
            and set(cell.get("tails", {})) == tails
            and all(
                r.get("passed") is True and sha(r.get("sha256")) for r in cell["tails"].values()
            )
        )

    scenarios = ("development_bucketed", "final", "final_bucketed")

    def disclosed_completions(row):
        total = plan.groups * 3
        count = total  # Scalar fixture, present before any matrix cell starts.
        for size in plan.sizes:
            key = str(size)
            cell = row.get("sizes", {}).get(key, {})
            count += total * len(cell.get("digests", {}))
            count += sum(int(width) for width in cell.get("tails", {}))
            for scenario in scenarios:
                timed = row.get("timing", {}).get(scenario, {}).get(key, {})
                if valid_timing(timed, size):
                    count += total
        count += 12 * sum(
            key in ("1", "3") and "stopped" not in replay
            for key, replay in row.get("stage_replay", {}).items()
        )
        return count

    workers = [load(f"worker-{i}") for i in range(plan.repeats)]
    matrix = {arm: [load(f"matrix-{i}-{arm}") for i in range(plan.repeats)] for arm in arms}
    plan_sha = build.sha(plan_path)
    seed = load_yaml(Path(plan.numerics))["seed"]
    unload_limit = load_yaml(Path(plan.route))["cuda_unload_bytes"]
    complete = True
    for i, w in enumerate(workers):
        valid = (
            w.get("finished") is True
            and w.get("repeat") == i
            and w.get("plan_sha256") == plan_sha
            and w.get("seed") == seed
            and positive(w.get("seconds"))
            and positive(w.get("min_host_available"))
            and all(w.get(key) for key in ("torch", "gpu", "capability"))
            and integer(w.get("reserved"))
            and integer(w.get("completed"))
            and 0 < w["completed"] <= w["reserved"] <= plan.max_sequences[i]
        )
        reserved = completed = 0
        for arm in arms:
            row = matrix[arm][i]
            r, c = row.get("sequences_reserved"), row.get("sequences_completed")
            valid &= (
                row.get("arm") == arm
                and row.get("repeat") == i
                and sha(row.get("fixture_sha256"))
                and sha(row.get("scalar_sha256"))
                and bool(row.get("attention_backend"))
                and positive(row.get("load_unload_seconds"))
                and integer(row.get("unload_bytes"))
                and row["unload_bytes"] <= unload_limit
                and integer(r)
                and integer(c)
                and c > completed
                and r > reserved
                and disclosed_completions(row) <= c - completed <= r - reserved
            )
            if not valid:
                break
            reserved, completed = r, c
        complete &= valid and reserved == w.get("reserved") and completed == w.get("completed")
    identity_keys = ("torch", "gpu", "capability")
    same_environment = complete and all(workers[0][key] == workers[1][key] for key in identity_keys)
    sizes = {}
    for size in plan.sizes:
        key = str(size)
        details = {}
        for arm, (first, second) in matrix.items():
            a, b = (x.get("sizes", {}).get(key, {}) for x in (first, second))
            repeat_exact = (
                valid_size(a, size)
                and valid_size(b, size)
                and all(a.get(field) == b.get(field) for field in ("digests", "tails"))
            )
            inputs_match = (
                sha(first.get("fixture_sha256"))
                and sha(first.get("scalar_sha256"))
                and all(
                    first.get(field) == second.get(field)
                    for field in ("fixture_sha256", "scalar_sha256", "attention_backend")
                )
            )
            timing = {}
            for scenario in scenarios:
                cells = first.get("timing", {}).get(scenario, {})
                cell, baseline = cells.get(key, {}), cells.get("1", {})
                if valid_timing(cell, size) and valid_timing(baseline, 1):
                    timing[scenario] = dict(
                        wall=cell["wall"],
                        baseline_wall=baseline["wall"],
                        scoring=cell["scoring"],
                        sequences_per_second=cell["sequences"] / cell["wall"],
                        padded_slots=cell["padded_tokens"],
                        real_tokens=cell["actual_tokens"],
                        peak_allocated=cell["allocated"],
                        peak_reserved=cell["reserved"],
                        max_amortized_group_seconds=max(
                            3 * block["seconds"] / block["sequences"]
                            for block in cell["batch_seconds"]
                        ),
                    )
            wall = sum(t["wall"] for t in timing.values())
            scalar = sum(t["baseline_wall"] for t in timing.values())
            numeric_pass = (
                inputs_match
                and repeat_exact
                and first.get("stage_replay", {}).get("1", {}).get("candidate_scalar_terms_exact")
                is True
            )
            details[arm] = dict(
                repeat_exact=repeat_exact,
                numeric_pass=numeric_pass,
                layouts=a.get("layouts"),
                tails=a.get("tails"),
                stops=[x.get("stopped") for x in (a, b)],
                timing=timing,
                wall=wall,
                baseline_wall=scalar,
                full_reduction=1 - wall / scalar if scalar else None,
                faster=len(timing) == len(scenarios)
                and wall <= (1 - plan.minimum_full_reduction) * scalar,
            )
        wall = sum(x["wall"] for x in details.values())
        scalar = sum(x["baseline_wall"] for x in details.values())
        eligible = same_environment and all(
            x["numeric_pass"] and x["faster"] for x in details.values()
        )
        eligible &= bool(scalar and wall <= (1 - plan.minimum_full_reduction) * scalar)
        sizes[size] = dict(eligible=eligible, arms=details, wall=wall, baseline_wall=scalar)
    selected = min(
        (s for s in sizes if sizes[s]["eligible"]),
        key=lambda s: (sizes[s]["wall"], s),
        default=None,
    )
    return dict(
        engineering_only=True, complete=complete, selected=selected, sizes=sizes, workers=workers
    )

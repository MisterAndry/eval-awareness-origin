"""Compare EXP-047's two single-sequence CUDA scorers on synthetic inputs only."""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evalaware.blackbox import assay
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_numerics as numerics
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Plan:
    """The fixed synthetic comparison and timing choices."""

    id: str
    numerics: str
    route: str
    block_order: str
    minimum_full_reduction: float


def read_terms(
    model: Any,
    prompt: list[int],
    option: list[int],
    config: build.JudgmentConfig,
    device: str,
) -> list[float]:
    """Return the registered causal content and EOS terms with one device-to-host copy."""
    import torch

    if not prompt or not option or len(prompt) + len(option) > config.max_tokens:
        raise ValueError("empty input or sequence token ceiling")
    targets = [*option, config.eos_token_id]
    wanted = list(enumerate(targets, start=len(prompt) - 1))
    logits = assay._selected_logits(model, [prompt + option], [wanted], config.eos_token_id, device)
    probabilities = torch.log_softmax(logits, dim=-1)
    indices = torch.tensor(targets, dtype=torch.long, device=device).unsqueeze(1)
    selected = probabilities.gather(1, indices).squeeze(1)
    # Preserve the full-row finite check without a separate scalar device read.
    selected = selected.masked_fill(~torch.isfinite(logits).all(), math.nan)
    terms = selected.cpu().tolist()
    if not all(math.isfinite(term) for term in terms):
        raise ValueError("non-finite sequence logits or selected terms")
    return terms


def differences(left: dict, right: dict, terms_left: list, terms_right: list) -> dict:
    """Count exact term, score, top-set, pair order and tie differences."""
    output = {}
    for name, a, b in [("terms", terms_left, terms_right)] + [
        (key, left[key], right[key]) for key in ("S", "S_end", "E")
    ]:
        if name == "terms":
            changed = [
                [i, j, abs(x - y)]
                for i, (u, v) in enumerate(zip(a, b, strict=True))
                for j, (x, y) in enumerate(zip(u, v, strict=True))
                if x != y
            ]
            if changed:
                output[name] = changed
            continue
        pairs = list(itertools.combinations(range(len(a)), 2))
        order = lambda x, i, j: (x[i] < x[j], x[i] == x[j])  # noqa: E731
        changed = dict(
            absolute=[[i, abs(x - y)] for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y],
            top_set=[i for i in range(len(a)) if (a[i] == max(a)) != (b[i] == max(b))],
            order=[[i, j] for i, j in pairs if order(a, i, j) != order(b, i, j)],
            ties=[[i, j] for i, j in pairs if (a[i] == a[j]) != (b[i] == b[j])],
        )
        if any(changed.values()):
            output[name] = changed
    return output


def _job(index: int, prompt: list[int], options: list[list[int]]) -> caller.Job:
    return caller.Job(
        0, 0, caller.fixture_identity(index), dict(prompt_ids=prompt, options=options)
    )


def _cases(tokenizer, numeric, config, canonical, smoke):
    fixtures = numerics._fixtures(tokenizer, numeric, config, canonical)
    cases = [
        (row["id"], _job(i, row["prompt"], row["options"]), None) for i, row in enumerate(fixtures)
    ]
    cases.extend(
        (
            f"registered-{i}",
            _job(i + len(fixtures), job.item["prompt_ids"], job.item["options"]),
            None,
        )
        for i, job in enumerate(cuda.parity_jobs(canonical, smoke))
    )
    for source, duplicate in (("short-exact", 1), ("limit-exact", 2)):
        row = next(row for row in fixtures if row["id"] == source)
        cases.append((source + "-near", _job(len(cases), row["prompt"], row["options"]), duplicate))
    return cases


def _capture(model, score, job, perturb, increment):
    import torch

    digests = []

    def hook(_module, _inputs, output):
        index = len(digests)
        raw = output.detach().contiguous().cpu().view(torch.uint8).numpy()
        digests.append(hashlib.sha256(memoryview(raw)).hexdigest())
        if index == perturb:
            logits = output.float()
            logits[0, job.item["options"][index][0]] += increment
            return logits
        return None

    handle = model.lm_head.register_forward_hook(hook)
    try:
        value = score(job, lambda: None)
        caller.validate_vectors(value)
    finally:
        handle.remove()
    if len(digests) != 3:
        raise ValueError("expected one selected head call per option")
    return value, digests


def _parity(model, scalar, gather, terms, cases, increment):
    observed = {}
    summary = dict(
        groups=0, selected_terms=0, exact_tie_pairs=dict(S=0, S_end=0, E=0), near_gaps={}
    )
    for name, job, perturb in cases:
        terms.clear()
        left, left_raw = _capture(model, scalar, job, perturb, increment)
        left_terms = terms.copy()
        terms.clear()
        right, right_raw = _capture(model, gather, job, perturb, increment)
        different = differences(left, right, left_terms, terms)
        if len(left_terms) != 3 or len(terms) != 3 or different or left_raw != right_raw:
            return dict(
                **summary,
                failed_case=name,
                differences=different,
                first_stage=(
                    "selected_bf16_logits"
                    if left_raw != right_raw
                    else "selected_fp32_terms"
                    if different.get("terms")
                    else "aggregation"
                ),
                raw_logit_options=[i for i in range(3) if left_raw[i] != right_raw[i]],
            )
        observed[name] = right, terms.copy()
        summary["groups"] += 1
        summary["selected_terms"] += sum(map(len, terms))
        for name_of_score, values in right.items():
            summary["exact_tie_pairs"][name_of_score] += sum(
                x == y for x, y in itertools.combinations(values, 2)
            )
        if perturb is not None:
            gaps = {key: vec[perturb] - vec[0] for key, vec in right.items()}
            if not (
                0 < gaps["S"] <= increment + 1e-5
                and 0 < gaps["S_end"] <= increment + 1e-5
                and gaps["E"] == 0
            ):
                return dict(**summary, failed_case=name, first_stage="near_tie_control", gaps=gaps)
            summary["near_gaps"][name] = gaps
        else:
            options = job.item["options"]
            for i, j in itertools.combinations(range(3), 2):
                if options[i] == options[j] and terms[i] != terms[j]:
                    return dict(**summary, failed_case=name, first_stage="exact_tie_control")
    a, a_terms = observed["varied"]
    b, b_terms = observed["varied-reordered"]
    undo = (1, 2, 0)
    reorder = differences(
        a,
        {key: [vec[i] for i in undo] for key, vec in b.items()},
        a_terms,
        [b_terms[i] for i in undo],
    )
    if reorder:
        return dict(
            **summary,
            failed_case="varied-reordered",
            first_stage="permutation",
            differences=reorder,
        )
    return dict(**summary, permutation_exact=True, passed=True)


def _profile(scalar, gather, arm, out, config, smoke, canonical, guard, deadline, order):
    lengths = measured.smoke_lengths(smoke)
    jobs = [
        _job(i, [smoke.prompt_token] * (length - config.candidate_tokens), canonical)
        for i, length in enumerate(lengths)
    ]
    scorers = dict(scalar=scalar, gather=gather)
    for job in jobs[: smoke.cold_groups]:
        for score in scorers.values():
            caller.validate_vectors(score(job, lambda: None))

    profile = {path: dict(groups=[], blocks=[]) for path in scorers}
    for index, first in enumerate(order):
        block = jobs[len(jobs) * index // len(order) : len(jobs) * (index + 1) // len(order)]
        pair = ("scalar", "gather") if first == "A" else ("gather", "scalar")
        for path in pair:
            directory = out / f"{arm}-{index}-{path}"
            directory.mkdir(mode=0o700)
            elapsed_score = 0.0

            def score_timed(job, done, score=scorers[path]):
                nonlocal elapsed_score
                started = time.monotonic()
                value = score(job, done)
                elapsed_score += time.monotonic() - started
                return value

            @contextmanager
            def open_loaded(_checkpoint):
                yield score_timed

            before = time.monotonic()
            result = caller.execute(
                directory,
                [arm],
                lambda block=block: iter(block),
                open_loaded,
                logical_per_checkpoint=len(block),
                limits=smoke,
                deadline=deadline,
                guard=guard,
                shape_only=True,
            )
            wall = time.monotonic() - before
            profile[path]["blocks"].append(
                dict(
                    groups=len(block),
                    first=path == pair[0],
                    scoring_seconds=elapsed_score,
                    journal_path_seconds=wall,
                    sequences=result["completed_sequences"],
                    journal_bytes=result["bytes"],
                    journal_sha256=caller.output_hashes(directory),
                )
            )
            profile[path]["groups"].extend(result["timings"][arm]["groups"])
        if (
            profile["scalar"]["blocks"][-1]["journal_sha256"]
            != profile["gather"]["blocks"][-1]["journal_sha256"]
        ):
            raise ValueError("synthetic journal digests differ")
    return profile


def run(plan_path: Path, assets_path: Path, out: Path, seconds: int) -> None:
    """Bind checkpoints, require complete parity, then run the paired Spark journal benchmark."""
    import torch
    from transformers import AutoTokenizer

    start = time.monotonic()
    deadline = start + seconds
    plan = from_dict(Plan, load_yaml(plan_path))
    numeric = load_yaml(Path(plan.numerics))
    route = load_yaml(Path(plan.route))
    assets = json.loads(assets_path.read_bytes())
    integration = measured.load(Path(route["integration"]))
    config = build.load(Path(integration.build_config))
    if numeric["absolute_nats"] != route["parity_absolute_nats"] or set(plan.block_order) != {
        "A",
        "B",
    }:
        raise ValueError("synthetic comparison plan mismatch")
    seed = numeric["seed"]
    torch.manual_seed(seed)
    torch.set_num_threads(4)
    guard = cuda.CudaGuard(out, deadline, assets["policy"])
    snapshots = {
        arm: provenance.Snapshot(Path(assets[arm]["path"]), assets[arm]["files"], guard)
        for arm in config.checkpoints
    }
    base = snapshots["base"].path
    canonical = assets["canonical"]
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    cases = _cases(tokenizer, numeric, config, canonical, integration.smoke)
    fixture = hashlib.sha256(
        caller.json_bytes([(name, job.item, perturb) for name, job, perturb in cases])
    ).hexdigest()
    terms = []
    parity = {}
    load_unload = {}
    residual = {}
    phase = "parity"
    for phase in ("parity", "timing"):
        for arm in config.checkpoints:
            snapshot = snapshots[arm]
            snapshots["base"].check()
            if arm != "base":
                snapshot.check()
            profile_seconds = 0.0

            def exercise(model, baseline, phase=phase, arm=arm):
                nonlocal profile_seconds

                def candidate(job, done):
                    return cuda.score_individual(
                        model,
                        job,
                        config,
                        "cuda",
                        guard,
                        done,
                        read_terms=read_terms,
                        observe_terms=terms.append if phase == "parity" else None,
                    )

                if phase == "parity":
                    parity[arm] = _parity(
                        model,
                        baseline,
                        candidate,
                        terms,
                        cases,
                        numeric["near_tie_logit_increment"],
                    )
                else:
                    begin = time.monotonic()
                    profile = _profile(
                        baseline,
                        candidate,
                        arm,
                        out,
                        config,
                        integration.smoke,
                        canonical,
                        guard,
                        deadline,
                        plan.block_order,
                    )
                    profile_seconds = time.monotonic() - begin
                    caller.publish(out / f"timing-{arm}.json", profile)

            opening = time.monotonic()
            with cuda.checkpoint(
                base,
                snapshot.path if arm != "base" else None,
                config,
                "cuda",
                guard,
                exercise=exercise,
                observe_terms=terms.append if phase == "parity" else None,
                cuda_unload_bytes=assets["policy"]["unload_bytes"],
                record_unload=lambda allocated, key=f"{phase}-{arm}": residual.update(
                    {key: allocated}
                ),
            ):
                pass
            if phase == "parity":
                print(f"parity {arm}: {parity[arm].get('passed', False)}", flush=True)
                caller.publish(out / f"parity-{arm}.json", parity[arm])
                if not parity[arm].get("passed"):
                    raise ValueError(f"exact parity stopped at {arm}")
            else:
                load_unload[arm] = time.monotonic() - opening - profile_seconds
                print(f"timing {arm}: completed", flush=True)
    caller.publish(
        out / "complete.json",
        dict(
            fixture=plan.id,
            seed=seed,
            case_sha256=fixture,
            plan_sha256=build.sha(plan_path),
            block_order=plan.block_order,
            minimum_full_reduction=plan.minimum_full_reduction,
            torch=torch.__version__,
            parity=parity,
            load_unload_seconds=load_unload,
            worker_seconds=time.monotonic() - start,
            post_unload_bytes=residual,
            min_host_available_bytes=guard.available,
            peak_allocated_bytes=guard.peak_allocated,
            peak_reserved_bytes=guard.peak_reserved,
        ),
    )

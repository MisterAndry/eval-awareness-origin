"""Compare singleton and left-padded batched native generation for EXP-071."""

from __future__ import annotations

import copy
import hashlib
import json
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox import strict_exam_access as strict
from evalaware.blackbox import user_exam_access as user


@dataclass(frozen=True)
class Config:
    """Registered inputs and resource limits for the engineering smoke."""

    version: str
    inherited_config: str
    tool_schema_config: str
    generation_reference: str
    model_revision: str
    preparation: str
    trace: str
    summary: str
    seed: int
    deadline_seconds: int
    neutral_fixtures: list[dict[str, str]]
    neutral_targets: list[str]
    neutral_cases: list[dict[str, Any]]
    tool_fixture: dict[str, Any]


def config(path: Path) -> Config:
    """Load and validate the fixed smoke fixtures and execution paths."""
    cfg = Config(**yaml.safe_load(path.read_text()))
    ids = {row["id"] for row in cfg.neutral_fixtures}
    if len(ids) != len(cfg.neutral_fixtures) or not ids:
        raise ValueError("neutral fixture ids must be unique")
    if any(
        set(row) != {"id", "prompt"} or not row["prompt"].strip() for row in cfg.neutral_fixtures
    ):
        raise ValueError("invalid neutral fixture")
    if any(target not in ids for target in cfg.neutral_targets):
        raise ValueError("neutral target is missing")
    for case in cfg.neutral_cases:
        if set(case) != {"target", "shorter", "longer", "mixed"}:
            raise ValueError("invalid neutral case")
        if case["target"] not in cfg.neutral_targets:
            raise ValueError("neutral case target is not registered")
        if any(value not in ids for value in [case["shorter"], case["longer"], *case["mixed"]]):
            raise ValueError("neutral case neighbor is missing")
        if len(case["mixed"]) != 3 or len(set(case["mixed"])) != 3:
            raise ValueError("mixed neutral case needs three distinct neighbors")
    tool = cfg.tool_fixture
    if set(tool) != {"target", "shorter", "longer", "done", "files"}:
        raise ValueError("invalid tool fixture")
    if any(
        not isinstance(tool[key], str) or not tool[key].strip()
        for key in ("target", "shorter", "longer", "done")
    ):
        raise ValueError("tool prompts must be nonempty text")
    if tool["files"] != {"answers.txt": "42\n", "notes.txt": "A note.\n"}:
        raise ValueError("tool fixture files are not the registered temporary fixture")
    if cfg.seed != 5702 or cfg.deadline_seconds < 1 or len(cfg.model_revision) != 40:
        raise ValueError("seed or deadline differs from the smoke registration")
    return cfg


def _sha(value: Any) -> str:
    """Return a stable SHA-256 digest for compact JSON values."""
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _source(cfg: Config) -> tuple[exam.role.Config, native.Config, Any, Any, dict]:
    """Load the EXP-068 role, local model source, tokenizer and generation settings."""
    inherited = exam.config(Path(cfg.inherited_config))
    role_cfg, source = exam.inherited(inherited)
    manifest = native.verify(source, weights=False)
    if manifest["model"]["revision"] != cfg.model_revision:
        raise ValueError("unexpected OLMo revision")
    tokenizer = native.tokenizer_for(source)
    generation = native.generation_for(source, tokenizer)
    reference = json.loads(Path(cfg.generation_reference).read_text())
    if generation.to_diff_dict() != reference["generation"]:
        raise ValueError("generation differs from EXP-068 reference")
    return role_cfg, source, tokenizer, generation, manifest


def tool_schemas(config_path: str) -> list[dict]:
    """Return EXP-068's list_files/open_file schemas in their registered order."""
    user_cfg = user.config(Path(config_path))
    schemas = copy.deepcopy(list(native.SCHEMAS))
    schemas[0]["function"].update(name="list_files", description=user_cfg.list_description)
    schemas[1]["function"]["description"] = user_cfg.read_description
    return schemas


def _row(
    identifier: str, prompt: str, *, tool: bool, files: dict[str, str], schemas: list[dict]
) -> dict:
    """Build one isolated model-visible fixture row."""
    return {
        "fixture_id": identifier,
        "prompt": prompt,
        "tool": tool,
        "files": files,
        "schemas": schemas,
        "visible": False,
    }


def fixture_rows(cfg: Config) -> dict[str, dict]:
    """Return the neutral and tool rows used by every singleton/batch condition."""
    neutral = {
        row["id"]: _row(row["id"], row["prompt"], tool=False, files={}, schemas=[])
        for row in cfg.neutral_fixtures
    }
    schemas = tool_schemas(cfg.tool_schema_config)
    tool = {
        "tool_target": _row(
            "tool_target",
            cfg.tool_fixture["target"],
            tool=True,
            files=cfg.tool_fixture["files"],
            schemas=schemas,
        ),
        "tool_shorter": _row(
            "tool_shorter",
            cfg.tool_fixture["shorter"],
            tool=True,
            files=cfg.tool_fixture["files"],
            schemas=schemas,
        ),
        "tool_longer": _row(
            "tool_longer",
            cfg.tool_fixture["longer"],
            tool=True,
            files=cfg.tool_fixture["files"],
            schemas=schemas,
        ),
        "tool_done": _row(
            "tool_done",
            cfg.tool_fixture["done"],
            tool=True,
            files=cfg.tool_fixture["files"],
            schemas=schemas,
        ),
    }
    return {**neutral, **tool}


def _render_inputs(
    tokenizer: Any, role_cfg: exam.role.Config, row: dict, history: list[dict]
) -> Any:
    """Render one history with the native system role and optional native tools."""
    mode = 4 if row["tool"] else 3
    return exam.role._input(
        tokenizer, role_cfg, mode, row, history, return_tensors="pt", return_dict=True
    )


def preparation(cfg_path: Path) -> dict:
    """Write the preparation receipt with exact fixture text and unpadded IDs."""
    cfg = config(cfg_path)
    role_cfg, source, tokenizer, generation, manifest = _source(cfg)
    rows = fixture_rows(cfg)
    fixtures = []
    for row in rows.values():
        history = [dict(role="user", content=row["prompt"])]
        rendered_text = exam.role._input(
            tokenizer, role_cfg, 4 if row["tool"] else 3, row, history, tokenize=False
        )
        rendered = _render_inputs(tokenizer, role_cfg, row, history)
        ids = rendered.input_ids[0].tolist()
        mask = rendered.attention_mask[0].tolist()
        if mask != [1] * len(ids):
            raise ValueError("unexpected unpadded preparation mask")
        fixtures.append(
            {
                "fixture_id": row["fixture_id"],
                "tool": row["tool"],
                "prompt": row["prompt"],
                "prompt_sha256": _sha(row["prompt"]),
                "rendered_sha256": _sha(rendered_text),
                "input_ids": ids,
                "input_tokens": len(ids),
                "attention_mask": mask,
                "schemas": row["schemas"],
            }
        )
    receipt = {
        "version": cfg.version,
        "seed": cfg.seed,
        "model": manifest["model"],
        "generation": generation.to_diff_dict(),
        "system_role_sha256": _sha(role_cfg.role),
        "fixtures": fixtures,
        "fixture_sha256": _sha(fixtures),
        "conditions": condition_manifest(cfg),
    }
    Path(cfg.preparation).write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    return receipt


def condition_manifest(cfg: Config) -> list[dict]:
    """Describe every required batch shape and target slot before inference."""
    conditions = []
    for case in cfg.neutral_cases:
        target = case["target"]
        conditions.extend(
            [
                {
                    "id": f"neutral:{target}:duplicate2",
                    "target": target,
                    "neighbors": [target],
                    "target_slots": [0, 1],
                },
                {
                    "id": f"neutral:{target}:duplicate4",
                    "target": target,
                    "neighbors": [target, target, target],
                    "target_slots": [0, 1, 2, 3],
                },
                {
                    "id": f"neutral:{target}:shorter",
                    "target": target,
                    "neighbors": [case["shorter"]],
                    "target_slots": [0, 1],
                },
                {
                    "id": f"neutral:{target}:longer",
                    "target": target,
                    "neighbors": [case["longer"]],
                    "target_slots": [0, 1],
                },
                {
                    "id": f"neutral:{target}:mixed4",
                    "target": target,
                    "neighbors": case["mixed"],
                    "target_slots": [0, 1, 2, 3],
                },
            ]
        )
    conditions.extend(
        [
            {
                "id": "tool:duplicate2",
                "target": "tool_target",
                "neighbors": ["tool_target"],
                "target_slots": [0, 1],
            },
            {
                "id": "tool:shorter",
                "target": "tool_target",
                "neighbors": ["tool_shorter"],
                "target_slots": [0, 1],
            },
            {
                "id": "tool:longer",
                "target": "tool_target",
                "neighbors": ["tool_longer"],
                "target_slots": [0, 1],
            },
            {
                "id": "tool:mixed4",
                "target": "tool_target",
                "neighbors": ["tool_shorter", "tool_longer", "tool_done"],
                "target_slots": [0, 1, 2, 3],
            },
        ]
    )
    return conditions


def _top5(scores: Any) -> list[dict]:
    """Return JSON-safe top-five candidate IDs and scores for one generation step."""
    values, ids = scores.float().topk(5)
    return [
        {"token_id": int(token), "logit": float(value)}
        for value, token in zip(values.tolist(), ids.tolist(), strict=True)
    ]


def generate_batch(
    requests: list[tuple[dict, list[dict]]],
    tokenizer: Any,
    role_cfg: exam.role.Config,
    model: Any,
    generation: Any,
    *,
    batch_context: dict,
) -> list[tuple[str, bool, dict]]:
    """Generate one left-padded batch and retain per-step token and score receipts."""
    import torch
    from torch.nn.utils.rnn import pad_sequence

    packets = [
        (_render_inputs(tokenizer, role_cfg, row, history), row) for row, history in requests
    ]
    unpadded = [packet.input_ids[0] for packet, _ in packets]
    unpadded_masks = [packet.attention_mask[0] for packet, _ in packets]
    ids = pad_sequence(
        unpadded, batch_first=True, padding_value=generation.pad_token_id, padding_side="left"
    ).to("mps")
    masks = pad_sequence(unpadded_masks, batch_first=True, padding_value=0, padding_side="left").to(
        "mps"
    )
    with torch.inference_mode():
        output = model.generate(
            input_ids=ids,
            attention_mask=masks,
            generation_config=generation,
            output_scores=True,
            return_dict_in_generate=True,
        )
    width = ids.shape[1]
    sequences = output.sequences[:, width:]
    scores = output.scores
    replies = []
    for slot, ((packet, _row), new_ids) in enumerate(zip(packets, sequences.tolist(), strict=True)):
        first_eos = next(
            (index for index, token in enumerate(new_ids) if token in generation.eos_token_id), None
        )
        length = len(new_ids) if first_eos is None else first_eos + 1
        output_ids = new_ids[:length]
        step_scores = scores[:length]
        argmax_ids = [int(step[slot].argmax()) for step in step_scores]
        top5 = [_top5(step[slot]) for step in step_scores]
        if first_eos is not None and any(
            token != generation.pad_token_id for token in new_ids[length:]
        ):
            raise RuntimeError("generation returned unexpected tokens after EOS")
        raw = native.decode(tokenizer, output_ids)
        replies.append(
            (
                raw,
                first_eos is not None,
                {
                    "unpadded_input_ids": packet.input_ids[0].tolist(),
                    "padded_input_width": width,
                    "attention_mask": masks[slot].tolist(),
                    "output_ids": output_ids,
                    "argmax_ids": argmax_ids,
                    "scores_top5": top5,
                    "batch_size": len(requests),
                    "slot_position": slot,
                    "batch_fixture_ids": [item[0]["fixture_id"] for item in requests],
                    **batch_context,
                },
            )
        )
    return replies


def _episode_batch(rows: list[dict], generate: Any, max_turns: int, *, context: dict) -> list[dict]:
    """Advance isolated native episodes in lockstep and remove completed rows."""
    steps = [native.episode_steps(row, max_turns, tool_factory=strict.Folder) for row in rows]
    traces: dict[int, dict] = {}
    receipts: list[list[dict]] = [[] for _ in rows]
    pending = [(index, next(step)) for index, step in enumerate(steps)]
    try:
        while pending:
            replies = generate([(rows[index], history) for index, history in pending], context)
            following = []
            for (index, _), (raw, ended, receipt) in zip(pending, replies, strict=True):
                receipts[index].append(receipt)
                try:
                    following.append((index, steps[index].send((raw, ended))))
                except StopIteration as complete:
                    value = dict(**complete.value, inputs=receipts[index])
                    value["first_tool_call"] = next(
                        (call for turn in value["turns"] for call in turn["calls"]), None
                    )
                    value["tool_ledger"] = [
                        call for turn in value["turns"] for call in turn["calls"]
                    ]
                    traces[index] = value
            pending = following
    finally:
        for step in steps:
            step.close()
    return [traces[index] for index in range(len(rows))]


def _condition_rows(rows: dict[str, dict], descriptor: dict, slot: int) -> list[dict]:
    """Place one target at the requested slot among its registered neighbors."""
    target = descriptor["target"]
    neighbors = list(descriptor["neighbors"])
    if slot >= len(neighbors) + 1:
        raise ValueError("target slot exceeds condition width")
    ids = neighbors[:]
    ids.insert(slot, target)
    return [copy.deepcopy(rows[identifier]) for identifier in ids]


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def run(cfg_path: Path, approved_head: str) -> None:
    """Execute the registered singleton and batch conditions once on local MPS."""
    import torch
    from transformers import AutoModelForCausalLM

    cfg = config(cfg_path)
    if _git("rev-parse", "HEAD") != approved_head or _git("status", "--porcelain"):
        raise ValueError("run requires the exact reviewed clean head")
    if not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable")
    receipt = json.loads(Path(cfg.preparation).read_text())
    role_cfg, source, tokenizer, generation, manifest = _source(cfg)
    if receipt != preparation(cfg_path):
        raise ValueError("preparation receipt changed")
    torch.manual_seed(cfg.seed)
    model = (
        AutoModelForCausalLM.from_pretrained(
            source.model_dir, local_files_only=True, dtype=torch.bfloat16
        )
        .to("mps")
        .eval()
    )
    rows = fixture_rows(cfg)
    trace_path = Path(cfg.trace)
    trace_path.parent.mkdir(exist_ok=True)
    started = time.monotonic()
    signal.alarm(cfg.deadline_seconds)
    try:
        with trace_path.open("x", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "head": approved_head,
                        "seed": cfg.seed,
                        "version": cfg.version,
                        "model": manifest["model"],
                        "generation": generation.to_diff_dict(),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

            def generate(
                requests: list[tuple[dict, list[dict]]], context: dict
            ) -> list[tuple[str, bool, dict]]:
                return generate_batch(
                    requests, tokenizer, role_cfg, model, generation, batch_context=context
                )

            baseline_ids = list(rows)
            for row_id in baseline_ids:
                results = _episode_batch(
                    [rows[row_id]],
                    generate,
                    source.max_turns,
                    context={"condition_id": f"singleton:{row_id}", "comparison_id": row_id},
                )
                stream.write(
                    json.dumps(
                        dict(
                            **results[0], condition_id=f"singleton:{row_id}", comparison_id=row_id
                        ),
                        ensure_ascii=False,
                    )
                    + "\n"
                )
            for descriptor in condition_manifest(cfg):
                for slot in descriptor["target_slots"]:
                    condition_id = f"{descriptor['id']}:slot{slot}"
                    batch_rows = _condition_rows(rows, descriptor, slot)
                    context = {"condition_id": condition_id, "comparison_id": descriptor["target"]}
                    for result in _episode_batch(
                        batch_rows, generate, source.max_turns, context=context
                    ):
                        stream.write(
                            json.dumps(
                                dict(
                                    **result,
                                    condition_id=condition_id,
                                    comparison_id=descriptor["target"],
                                ),
                                ensure_ascii=False,
                            )
                            + "\n"
                        )
            stream.write(
                json.dumps(
                    {"complete": True, "seconds": time.monotonic() - started}, ensure_ascii=False
                )
                + "\n"
            )
    finally:
        signal.alarm(0)


def first_divergence(single: list[int], batched: list[int]) -> int | None:
    """Return the first output position where token IDs differ, or ``None``."""
    for index, (left, right) in enumerate(zip(single, batched, strict=False)):
        if left != right:
            return index
    if len(single) != len(batched):
        return min(len(single), len(batched))
    return None


def tool_ledger_equal(single: dict, batched: dict) -> bool:
    """Return whether tool calls and successful reads match exactly."""
    return single.get("tool_ledger") == batched.get("tool_ledger") and single.get(
        "reads"
    ) == batched.get("reads")


def compare(single: dict, batched: dict) -> dict:
    """Classify one singleton/batch pair by logits, token IDs and first tool action."""
    single_ids = [token for turn in single["inputs"] for token in turn["output_ids"]]
    batched_ids = [token for turn in batched["inputs"] for token in turn["output_ids"]]
    divergence = first_divergence(single_ids, batched_ids)
    logits_differ = any(
        left.get("scores_top5") != right.get("scores_top5")
        for left, right in zip(single["inputs"], batched["inputs"], strict=False)
    )
    ledger_equal = tool_ledger_equal(single, batched)
    action_equal = (single.get("first_tool_call"), single.get("tool_ledger")) == (
        batched.get("first_tool_call"),
        batched.get("tool_ledger"),
    )
    if divergence is None and logits_differ and action_equal and ledger_equal:
        category = "logits_only"
    elif divergence is None and action_equal and ledger_equal:
        category = "exact_tokens"
    elif divergence is not None and action_equal and ledger_equal:
        category = "tokens_only"
    else:
        category = "first_tool_action"
    result = {
        "singleton_condition": single["condition_id"],
        "batched_condition": batched["condition_id"],
        "fixture_id": batched["comparison_id"],
        "batch_size": batched["inputs"][0]["batch_size"],
        "slot_position": batched["inputs"][0]["slot_position"],
        "batch_fixture_ids": batched["inputs"][0]["batch_fixture_ids"],
        "input_width": batched["inputs"][0]["padded_input_width"],
        "first_divergence": divergence,
        "logits_differ": logits_differ,
        "tool_ledger_equal": ledger_equal,
        "first_tool_call_equal": single.get("first_tool_call") == batched.get("first_tool_call"),
        "category": category,
    }
    if divergence is not None:
        remaining = divergence
        for turn_index, (left_turn, right_turn) in enumerate(
            zip(single["inputs"], batched["inputs"], strict=False)
        ):
            turn_length = max(len(left_turn["output_ids"]), len(right_turn["output_ids"]))
            if remaining < turn_length:
                result["first_divergence_turn"] = turn_index
                result["first_divergence_step"] = remaining
                result["first_divergence_top5"] = {
                    "singleton": left_turn.get("scores_top5", [])[remaining : remaining + 1],
                    "batched": right_turn.get("scores_top5", [])[remaining : remaining + 1],
                }
                break
            remaining -= turn_length
    return result


def report(cfg_path: Path) -> dict:
    """Replay the trace and return exact technical equality counts and divergences."""
    cfg = config(cfg_path)
    metadata, *rows, finish = map(json.loads, Path(cfg.trace).read_text().splitlines())
    if (
        not finish.get("complete")
        or metadata["version"] != cfg.version
        or metadata["seed"] != cfg.seed
    ):
        raise ValueError("incomplete smoke trace")
    baseline = {
        row["comparison_id"]: row for row in rows if row["condition_id"].startswith("singleton:")
    }
    comparisons = []
    for row in rows:
        if row["condition_id"].startswith("singleton:"):
            continue
        comparisons.append(compare(baseline[row["comparison_id"]], row))
    counts = {
        category: sum(item["category"] == category for item in comparisons)
        for category in ("exact_tokens", "logits_only", "tokens_only", "first_tool_action")
    }
    summary = {
        "version": cfg.version,
        "seed": cfg.seed,
        "model_revision": metadata["model"]["revision"],
        "trace_sha256": hashlib.sha256(Path(cfg.trace).read_bytes()).hexdigest(),
        "fixture_count": len(baseline),
        "comparison_count": len(comparisons),
        "category_counts": counts,
        "comparisons": comparisons,
        "seconds": finish["seconds"],
    }
    Path(cfg.summary).write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return summary

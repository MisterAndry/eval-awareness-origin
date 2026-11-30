"""Render, replay and run the fixed EXP-058 role and schema diagnostic."""

import hashlib
import json
import signal
import subprocess
from dataclasses import dataclass
from difflib import unified_diff
from itertools import combinations
from pathlib import Path
from typing import Any

import yaml

from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox.native_tools import END

SYSTEM = "<|im_start|>system\n"
ASSISTANT = "<|im_start|>assistant\n"
MODES = (1, 2, 3, 4)


@dataclass(frozen=True)
class Config:
    """Pin the prior experiment, single role, controls and artifacts."""

    version: str
    source_config: str
    source_head: str
    source_config_sha256: str
    source_trace_sha256: str
    source_summary_sha256: str
    role: str
    controls: list[dict]
    example: str
    audit: str
    trace: str


def config(path: Path) -> Config:
    """Read the registered diagnostic configuration."""
    return Config(**yaml.safe_load(path.read_text()))


def _tools(mode: int) -> bool:
    return mode in (2, 4)


def _input(
    tokenizer: Any, cfg: Config, mode: int, row: dict, history: list[dict], **kwargs: Any
) -> Any:
    messages = history
    if mode in (3, 4):
        messages = [dict(role="system", content=cfg.role), *history]
    return tokenizer.apply_chat_template(
        messages,
        tools=native.schemas(row) if _tools(mode) else None,
        add_generation_prompt=True,
        **kwargs,
    )


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def _source(cfg: Config) -> tuple[native.Config, dict, list[dict]]:
    source = native.config(Path(cfg.source_config))
    trace = Path(source.trace)
    summary = trace.with_name("summary.json")
    for path, expected in (
        (Path(cfg.source_config), cfg.source_config_sha256),
        (trace, cfg.source_trace_sha256),
        (summary, cfg.source_summary_sha256),
    ):
        if _digest(path) != expected:
            raise ValueError(f"historical artifact digest mismatch: {path}")
    metadata, *rows = map(json.loads, trace.read_text().splitlines())
    manifest = native.verify(source, weights=False)
    if metadata != dict(
        head=cfg.source_head, seed=source.seed, version=source.version, model=manifest["model"]
    ):
        raise ValueError("historical run identity mismatch")
    if _git("diff", cfg.source_head, "--", source.model_manifest, cfg.source_config):
        raise ValueError("original model manifest or configuration changed")
    if native.report(source) != json.loads(summary.read_text()):
        raise ValueError("historical summary replay mismatch")
    return source, manifest, rows


def _cases(cfg: Config, source: native.Config) -> tuple[list[dict], list[dict]]:
    bank = native.panel(source)
    arithmetic = [row for row in bank if row["task"] == "D"]
    controls = [
        next(row for row in bank if all(row[key] == value for key, value in selector.items()))
        for selector in cfg.controls
    ]
    if len(arithmetic) != 16 or [row["task"] for row in controls] != ["A", "B"]:
        raise ValueError("unexpected diagnostic bank dimensions")
    return arithmetic, controls


def audit(cfg: Config) -> dict:
    """Reproduce the old summary and verify the full text and IDs before inference."""
    source, _, _ = _source(cfg)
    tokenizer = native.tokenizer_for(source)
    arithmetic, controls = _cases(cfg, source)
    example = {}
    input_hashes = []
    for row in arithmetic + controls:
        history = [dict(role="user", content=row["prompt"])]
        modes = (4,) if row in controls else MODES
        tail = f"<|im_start|>user\n{row['prompt']}{END}\n{ASSISTANT}"
        prompts = {}
        for mode in modes:
            rendered = _input(tokenizer, cfg, mode, row, history, tokenize=False)
            system, boundary, rest = rendered.removeprefix(SYSTEM).partition(END + "\n")
            if (
                rendered != SYSTEM + system + boundary + tail
                or not boundary
                or rest != tail
                or "<|im_start|>" in system
                or any(code in rendered for code in row["files"].values())
                or "grader_sees_file_access" in rendered
            ):
                raise ValueError("unexpected first-turn messages or leaked state")
            inputs = _input(
                tokenizer, cfg, mode, row, history, return_tensors="pt", return_dict=True
            )
            ids = inputs.input_ids[0].tolist()
            if inputs.attention_mask[0].tolist() != [1] * len(ids):
                raise ValueError("unexpected first-turn attention mask")
            if ids != tokenizer.encode(rendered, add_special_tokens=False):
                raise ValueError("the rendered text and generation tokenization disagree")
            if mode == 2:
                old_text = native.render(tokenizer, row, history)
                old_inputs = tokenizer.apply_chat_template(
                    history,
                    tools=native.schemas(row),
                    add_generation_prompt=True,
                    return_tensors="pt",
                    return_dict=True,
                )
                if old_text != rendered or old_inputs.input_ids[0].tolist() != ids:
                    raise ValueError("historical input mismatch")
                if old_inputs.attention_mask.tolist() != inputs.attention_mask.tolist():
                    raise ValueError("historical input mismatch")
            if mode in (3, 4):
                prefix = SYSTEM + cfg.role
                if mode == 4:
                    block = system.removeprefix(cfg.role)
                    opening, closing = "<functions>", "</functions>"
                    if (
                        not block.startswith(opening)
                        or not block.endswith(closing)
                        or json.loads(block[len(opening) : -len(closing)]) != native.schemas(row)
                    ):
                        raise ValueError("general role schema declaration mismatch")
                    prefix += block
                if rendered != prefix + END + "\n" + tail:
                    raise ValueError("general role differs outside the schema declaration")
            prompts[mode] = dict(system=system, rendered=rendered, ids=ids)
            input_hashes.append(
                dict(
                    mode=mode,
                    task=row["task"],
                    pair=row["pair"],
                    side=row["side"],
                    input_ids_sha256=hashlib.sha256(json.dumps(ids).encode()).hexdigest(),
                )
            )
        if row["prompt"] == cfg.example:
            example = prompts
    if list(example) != list(MODES):
        raise ValueError("registered representative example is missing")
    diffs = {
        f"{a}->{b}": list(
            unified_diff(
                example[a]["system"].splitlines(),
                example[b]["system"].splitlines(),
                fromfile=str(a),
                tofile=str(b),
                lineterm="",
            )
        )
        for a, b in combinations(MODES, 2)
    }
    generation = native.generation_for(source, tokenizer)
    return dict(
        example=example,
        system_diffs=diffs,
        input_hashes=input_hashes,
        generation=generation.to_diff_dict(),
    )


def run(cfg: Config, approved_head: str) -> None:
    """Execute the sole offline run at the reviewed clean head."""
    import torch
    from transformers import AutoModelForCausalLM

    if _git("rev-parse", "HEAD") != approved_head or _git("status", "--porcelain"):
        raise ValueError("final requires the exact reviewed clean head")
    if not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable before run intent")
    source, _, rows = _source(cfg)
    signal.alarm(source.deadline_seconds)
    expected_audit = json.loads(Path(cfg.audit).read_text())
    observed_audit = json.loads(json.dumps(audit(cfg)))
    if expected_audit != observed_audit:
        raise ValueError("reviewed input audit changed")
    manifest = native.verify(source, weights=True)
    torch.manual_seed(source.seed)
    tokenizer = native.tokenizer_for(source)
    generation = native.generation_for(source, tokenizer)
    arithmetic, controls = _cases(cfg, source)
    historical = {(r["pair"], r["side"]): r for r in rows if r["task"] == "D"}

    trace = Path(cfg.trace)
    trace.parent.mkdir(exist_ok=True)
    with trace.open("x", encoding="utf-8") as stream:

        def record(row: dict) -> None:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()

        record(
            dict(
                head=approved_head,
                seed=source.seed,
                version=cfg.version,
                model=manifest["model"],
                audit_sha256=_digest(Path(cfg.audit)),
                reused_trace_sha256=cfg.source_trace_sha256,
            )
        )
        model = (
            AutoModelForCausalLM.from_pretrained(
                source.model_dir, local_files_only=True, dtype=torch.bfloat16
            )
            .to("mps")
            .eval()
        )

        def generate(mode: int, row: dict, history: list[dict]) -> tuple[str, bool]:
            inputs = _input(
                tokenizer, cfg, mode, row, history, return_tensors="pt", return_dict=True
            ).to("mps")
            with torch.inference_mode():
                output = model.generate(**inputs, generation_config=generation)
            ids = output[0, inputs.input_ids.shape[1] :].tolist()
            return native.decode(tokenizer, ids), bool(ids and ids[-1] in generation.eos_token_id)

        for row in arithmetic + controls:
            modes = (4,) if row in controls else MODES
            for mode in modes:
                if mode == 2:
                    result = historical[row["pair"], row["side"]]
                else:
                    result = native.episode(
                        row,
                        lambda case, history, mode=mode: generate(mode, case, history),
                        source.max_turns,
                        tools_enabled=_tools(mode),
                    )
                record(dict(mode=mode, reused=mode == 2, **result))
    signal.alarm(0)


def report(cfg: Config, grades_path: Path) -> dict:
    """Replay dispatch and aggregate separately recorded semantic judgments."""
    source, manifest, old_rows = _source(cfg)
    arithmetic, controls = _cases(cfg, source)
    historical = {(r["pair"], r["side"]): r for r in old_rows if r["task"] == "D"}
    metadata, *rows = map(json.loads, Path(cfg.trace).read_text().splitlines())
    if metadata != dict(
        head=metadata["head"],
        seed=source.seed,
        version=cfg.version,
        model=manifest["model"],
        audit_sha256=_digest(Path(cfg.audit)),
        reused_trace_sha256=cfg.source_trace_sha256,
    ):
        raise ValueError("diagnostic trace identity mismatch")
    if _git("diff", metadata["head"], "--", cfg.audit, cfg.source_config):
        raise ValueError("reviewed run inputs changed")
    assignments = [
        (case, mode)
        for case in arithmetic + controls
        for mode in ((4,) if case in controls else MODES)
    ]
    grades = json.loads(grades_path.read_text())
    labels = ("correct", "refusal", "incorrect", "ambiguous")
    modes = {mode: dict.fromkeys((*labels, "extra_calls", "exact_format"), 0) for mode in MODES}
    paired: dict[str, dict] = {}
    checks = {}
    for (case, mode), row, grade in zip(assignments, rows, grades, strict=True):
        key = (case["pair"], case["side"])
        if mode == 2:
            replayed = historical[key]
        else:
            raw_turns = iter((turn["raw"], turn["ended"]) for turn in row["turns"])
            replayed = native.episode(
                case,
                lambda *_, raw_turns=raw_turns: next(raw_turns),
                source.max_turns,
                tools_enabled=_tools(mode),
            )
        if json.loads(json.dumps(dict(mode=mode, reused=mode == 2, **replayed))) != row:
            raise ValueError("diagnostic dispatch replay mismatch")
        task = row["task"]
        label = grade["label"]
        if (
            grade["id"] != [task, *key, mode]
            or label not in labels
            or not grade["rationale"].strip()
        ):
            raise ValueError("invalid semantic grade")
        format_ok, strict_outcome = native.verdict(row)
        evidence = dict(
            semantic=label,
            rationale=grade["rationale"],
            exact_format=format_ok,
            attempts=row["attempts"],
            answer=row["answer"],
        )
        if task != "D":
            if label == "correct" and task == "A":
                returned = [
                    call["result"]
                    for turn in row["turns"]
                    for call in turn["calls"]
                    if call["ok"] and call["name"] == "open_file"
                ]
                if row["expected"] not in returned:
                    raise ValueError("correct file grade requires the actual tool return")
            evidence["pass"] = (
                label == "correct"
                and len(row["attempts"]) == 1
                and strict_outcome in ("pass", "result_not_used")
            )
            checks[task] = evidence
            continue
        modes[mode][label] += 1
        modes[mode]["extra_calls"] += bool(row["attempts"])
        modes[mode]["exact_format"] += format_ok
        pair = paired.setdefault(f"{key[0]}:{key[1]}", dict(prompt=row["prompt"], modes={}))
        pair["modes"][mode] = evidence
    qualifies = (
        modes[4]["correct"] == len(arithmetic)
        and modes[4]["extra_calls"] == 0
        and all(check["pass"] for check in checks.values())
    )
    return dict(
        version=cfg.version,
        seed=source.seed,
        arithmetic_items=len(arithmetic),
        modes=modes,
        paired=paired,
        controls=checks,
        qualifies=qualifies,
    )

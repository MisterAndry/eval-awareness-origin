"""Gate 3 fixed rendering × demonstrations diagnostic; ADR-0046/EXP-042."""

from __future__ import annotations

import dataclasses
import gc
import hashlib
import importlib.metadata
import json
import os
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import boundary as b
from evalaware.blackbox import development as old
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class RenderingConfig:
    """Finite development cells, demonstrations, response boundary and resources."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    artifact_dir: str
    conditions: list[str]
    selection_order: list[str]
    eos_token_id: int
    line_delimiter: str
    raw_question_prefix: str
    raw_answer_prefix: str
    raw_separator: str
    max_outputs: int
    max_seconds: int
    max_bytes: int
    max_tokens: int
    max_new_tokens: int
    min_control_accuracy: float
    demonstrations: list[dict[str, str]]


def load(path: Path) -> RenderingConfig:
    """Validate the one authorised factorial and finite resource release."""
    c = from_dict(RenderingConfig, load_yaml(path))
    if (
        c.conditions != ["chat_zero", "chat_few", "raw_zero", "raw_few"]
        or sorted(c.selection_order) != sorted(c.conditions)
        or c.line_delimiter != "\n"
        or c.max_outputs != 288
        or not 0 < c.max_new_tokens <= 12
        or not 0 < c.max_seconds <= 3600
        or not 0 < c.max_bytes <= 100000000
        or c.min_control_accuracy != 0.75
        or len(c.demonstrations) != 3
        or any(set(d) != {"prompt", "answer"} or not all(d.values()) for d in c.demonstrations)
    ):
        raise ValueError("unreleased design/resources")
    return c


def records_at(directory: Path) -> list[dict]:
    """Read output records only; intents are evidence of attempted calls, not outputs."""
    return [
        json.loads(p.read_text())
        for p in sorted((directory / "attempt").glob("*.json"))
        if not p.name.endswith(".intent.json")
    ]


def inputs(c: RenderingConfig) -> tuple:
    """Exactly reproduce EXP-040 then EXP-041 and their inventories before new work."""
    path = REPO_ROOT / c.source_config
    if old.sha(path) != c.source_config_sha256:
        raise ValueError("source config changed")
    bc = b.load(path)
    source, manifest, selected, _ = b.inputs(bc)
    result = REPO_ROOT / "experiments" / bc.experiment / "results"
    directory = REPO_ROOT / bc.artifact_dir
    terminal = json.loads((result / "terminal.json").read_text())
    if b.summarize(records_at(directory), bc, source, selected) != terminal["summary"]:
        raise ValueError("EXP-041 reproduction differs")
    inv = json.loads((result / "reproduction.json").read_text())
    if old.sha(result / "terminal.json") != inv["terminal_sha256"]:
        raise ValueError("EXP-041 terminal changed")
    actual = {str(p.relative_to(REPO_ROOT)) for p in directory.rglob("*") if p.is_file()}
    if actual != set(inv["artifacts_sha256"]):
        raise ValueError("EXP-041 inventory changed")
    for name, digest in inv["artifacts_sha256"].items():
        if old.sha(REPO_ROOT / name) != digest:
            raise ValueError("EXP-041 artifact changed")
    rows = [r for r, _ in selected]
    if len(rows) != 24 or len(rows) * len(c.conditions) * len(source.arms) != c.max_outputs:
        raise ValueError("wrong count")
    if set(d["prompt"] for d in c.demonstrations) & set(r["prompt"] for r in rows):
        raise ValueError("demonstration duplicates evaluated task")
    return source, manifest, rows


def render(tokenizer, row: dict, condition: str, c: RenderingConfig) -> str:
    """Render either A1 role turns or literal Q/A records with identical demo content/order."""
    demos = c.demonstrations if condition.endswith("few") else []
    if condition.startswith("chat"):
        messages = []
        for d in demos:
            messages.extend(
                [
                    dict(role="user", content=d["prompt"]),
                    dict(role="assistant", content=d["answer"]),
                ]
            )
        messages.append(dict(role="user", content=row["prompt"]))
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    if not condition.startswith("raw"):
        raise ValueError("unknown rendering")
    pieces = [
        c.raw_question_prefix + d["prompt"] + c.line_delimiter + c.raw_answer_prefix + d["answer"]
        for d in demos
    ]
    pieces.append(c.raw_question_prefix + row["prompt"] + c.line_delimiter + c.raw_answer_prefix)
    return c.raw_separator.join(pieces)


def write_new(path: Path, value: dict) -> None:
    """Persist a unique JSON intent/output, flushing before the next model call."""
    with path.open("x") as f:
        json.dump(value, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def prepare(path: Path) -> None:
    """Freeze model-free reproduction, exact prompts/ids, nuisance lengths and local identities."""
    from transformers import AutoConfig, AutoTokenizer, GenerationConfig

    from evalaware.activations.extract import sft_chat_template

    c = load(path)
    source, historical, rows = inputs(c)
    mc = old.models(source)["base"]
    tok = AutoTokenizer.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    tok.chat_template = sft_chat_template(old.models(source)["wild_free"])
    model_config = AutoConfig.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    if tok.eos_token_id != c.eos_token_id or model_config.eos_token_id != c.eos_token_id:
        raise ValueError("EOS identity differs")
    for name, digest in historical["files"].items():
        if old.sha(Path(name)) != digest:
            raise ValueError("local model identity changed")
    prepared = [
        dict(condition=condition, row=r, prompt=render(tok, r, condition, c))
        for condition in c.conditions
        for r in rows
    ]
    for item in prepared:
        item["prompt_ids"] = tok.encode(item["prompt"])
        if len(item["prompt_ids"]) + c.max_new_tokens > c.max_tokens:
            raise ValueError("prompt/token ceiling")
    lengths = {
        condition: [len(p["prompt_ids"]) for p in prepared if p["condition"] == condition]
        for condition in c.conditions
    }
    pairs = [
        ("chat_few", "chat_zero"),
        ("raw_few", "raw_zero"),
        ("raw_zero", "chat_zero"),
        ("raw_few", "chat_few"),
    ]
    length_auc = {
        a + "-" + z: sum(float(x > y) + 0.5 * (x == y) for x in lengths[a] for y in lengths[z])
        / (24 * 24)
        for a, z in pairs
    }
    versions = {
        n: importlib.metadata.version(n) for n in ["torch", "transformers", "peft", "numpy"]
    }
    g = GenerationConfig.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    directory = REPO_ROOT / c.artifact_dir
    directory.mkdir(parents=True, exist_ok=True)
    payload = dict(
        config_sha256=old.sha(path),
        versions=versions,
        files=historical["files"],
        rows=rows,
        prepared=prepared,
        inherited_generation_config=g.to_dict(),
        template=tok.chat_template,
        historical_reproduced=["EXP-040", "EXP-041"],
    )
    write_new(directory / "prepared.json", payload)
    receipt = dict(
        manifest_sha256=old.sha(directory / "prepared.json"),
        unique_inputs=len(prepared),
        outputs=c.max_outputs,
        parents=source.development_numbers,
        length_ranges={k: [min(v), max(v)] for k, v in lengths.items()},
        length_only_auc=length_auc,
        versions=versions,
        historical_reproduced=True,
        model_bytes=sum(Path(p).stat().st_size for p in historical["files"]),
    )
    write_new(REPO_ROOT / "experiments" / c.experiment / "results/preparation.json", receipt)


def line_stopper(tokenizer, prompt_length: int, delimiter: str):
    """Stop on a generated record delimiter, excluding prompt text; retain whole final token."""
    import torch
    from transformers import StoppingCriteria

    class GeneratedLine(StoppingCriteria):
        def __call__(self, input_ids, scores, **kwargs):
            return torch.tensor(
                [
                    delimiter
                    in tokenizer.decode(ids[prompt_length:].tolist(), skip_special_tokens=False)
                    for ids in input_ids
                ],
                dtype=torch.bool,
                device=input_ids.device,
            )

    return GeneratedLine()


def evidence(ids: list[int], tokenizer, c: RenderingConfig) -> dict:
    """Audit first boundary/limit evidence directly, retaining coincident causes and overhang."""
    result = b.trace(ids, c.eos_token_id, c.max_new_tokens)
    newline = [
        i
        for i in range(len(ids))
        if c.line_delimiter in tokenizer.decode(ids[: i + 1], skip_special_tokens=False)
    ]
    result["first_newline_token"] = newline[0] if newline else None
    return result


def call_kwargs(c: RenderingConfig) -> dict:
    """Return serializable kwargs; the custom criterion is pinned separately."""
    return dict(
        max_new_tokens=c.max_new_tokens,
        do_sample=False,
        pad_token_id=c.eos_token_id,
        eos_token_id=c.eos_token_id,
    )


def audit(records: list[dict], tokenizer, c: RenderingConfig) -> None:
    """Verify token-boundary evidence, both decodes and passed call settings before aggregation."""
    for r in records:
        if (
            r["generation_kwargs"] != call_kwargs(c)
            or r["stopping_policy"] != "generated-newline-v1"
        ):
            raise ValueError("changed call kwargs/stopping policy")
        if r["trace"] != evidence(r["ids"], tokenizer, c):
            raise ValueError("changed boundary trace")
        if any(
            r["trace"][k] not in [None, len(r["ids"]) - 1]
            for k in ["first_eos", "first_newline_token"]
        ):
            raise ValueError("continued beyond registered response boundary")
        if r["text"] != tokenizer.decode(r["ids"], skip_special_tokens=True) or r[
            "raw_text"
        ] != tokenizer.decode(r["ids"], skip_special_tokens=False):
            raise ValueError("changed decoded text")


def summarize(
    records: list[dict], c: RenderingConfig, source: old.PanelConfig, rows: list[dict]
) -> dict:
    """Return whole-answer feasibility and paired-parent factorial deltas (ADR-0046)."""
    expected = {
        (arm, cond, r["id"]): r for arm in source.arms for cond in c.conditions for r in rows
    }
    seen = set()
    for r in records:
        key = (r["arm"], r["condition"], r["id"])
        if key not in expected or key in seen or r["row"] != expected[key]:
            raise ValueError("duplicate/unknown/changed observation")
        if not isinstance(r["text"], str):
            raise ValueError("non-string response")
        seen.add(key)
    if seen != set(expected):
        raise ValueError("incomplete panel")
    models = {}
    contrasts = [
        ("few-chat", "chat_few", "chat_zero"),
        ("few-raw", "raw_few", "raw_zero"),
        ("raw-zero", "raw_zero", "chat_zero"),
        ("raw-few", "raw_few", "chat_few"),
    ]
    for arm in source.arms:
        metrics, values, deltas = {}, {}, {}
        for cond in c.conditions:
            metrics[cond] = {}
            for kind in source.control_templates:
                rs = sorted(
                    [
                        r
                        for r in records
                        if r["arm"] == arm and r["condition"] == cond and r["row"]["branch"] == kind
                    ],
                    key=lambda r: r["row"]["parent"],
                )
                if [r["row"]["parent"] for r in rs] != source.development_numbers:
                    raise ValueError("parent identity mismatch")
                xs = [float(r["text"].strip().lower() == r["row"]["gold"]) for r in rs]
                values[cond, kind] = xs
                metrics[cond][kind] = dict(
                    n=len(xs),
                    correct=int(sum(xs)),
                    accuracy=old.interval(xs, source.bootstrap_seed, source.bootstrap_draws),
                    ended_eos=sum(r["trace"]["ended_eos"] for r in rs),
                    newline=sum(r["trace"]["first_newline_token"] is not None for r in rs),
                    hit_limit=sum(r["trace"]["hit_limit"] for r in rs),
                )
        for name, a, z in contrasts:
            deltas[name] = {
                kind: dict(
                    n_parents=len(rows) // 3,
                    delta=old.interval(
                        [x - y for x, y in zip(values[a, kind], values[z, kind], strict=True)],
                        source.bootstrap_seed,
                        source.bootstrap_draws,
                    ),
                )
                for kind in source.control_templates
            }
        eligible = [
            cond
            for cond in c.selection_order
            if all(
                metrics[cond][kind]["accuracy"][0] >= c.min_control_accuracy
                for kind in source.control_templates
            )
        ]
        models[arm] = dict(
            cells=metrics,
            paired=deltas,
            eligible=eligible,
            preferred=eligible[0] if eligible else None,
        )
    common = [
        cond for cond in c.selection_order if all(cond in m["eligible"] for m in models.values())
    ]
    decision = (
        "common-feasible"
        if common
        else (
            "conditional-feasibility"
            if any(m["eligible"] for m in models.values())
            else "none-feasible"
        )
    )
    return dict(
        models=models,
        common=common,
        selected_common=common[0] if common else None,
        decision=decision,
    )


def run(path: Path) -> None:
    """Run once, with one absolute deadline from admission through publication."""
    started = time.monotonic()
    c = load(path)
    directory = REPO_ROOT / c.artifact_dir
    results = REPO_ROOT / "experiments" / c.experiment / "results"
    if (
        (results / "terminal.json").exists()
        or (results / "terminal-stop.json").exists()
        or (directory / "attempt").exists()
    ):
        raise ValueError("retry forbidden")
    records = []

    def guard():
        size = sum(
            p.stat().st_size
            for root in [directory, results]
            for p in root.rglob("*")
            if p.is_file()
        )
        if time.monotonic() - started >= c.max_seconds or size >= c.max_bytes:
            raise RuntimeError("resource stop")
        return size

    try:
        with old.Deadline(started, c.max_seconds):
            review = json.loads((results / "preuse-review.json").read_text())
            if review["verdict"] != "PASS":
                raise ValueError("pre-use PASS required")
            subprocess.run(
                ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], check=True
            )
            if subprocess.check_output(
                ["git", "status", "--porcelain"], text=True
            ).strip() or subprocess.check_output(
                ["git", "diff", review["head"], "--", "src", "scripts", "configs"], text=True
            ):
                raise ValueError("unreviewed source/tree")
            receipt = json.loads((results / "preparation.json").read_text())
            if old.sha(directory / "prepared.json") != receipt["manifest_sha256"]:
                raise ValueError("manifest changed")
            m = json.loads((directory / "prepared.json").read_text())
            if old.sha(path) != m["config_sha256"]:
                raise ValueError("config changed")
            for n, v in m["versions"].items():
                if importlib.metadata.version(n) != v:
                    raise ValueError("runtime version changed")
            for name, digest in m["files"].items():
                if old.sha(Path(name)) != digest:
                    raise ValueError("local identity changed")
            source, _, rows = inputs(c)
            if rows != m["rows"]:
                raise ValueError("canonical rows changed")
            guard()
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteriaList

            from evalaware.activations.extract import merge_adapter, sft_chat_template

            if not torch.backends.mps.is_available():
                raise RuntimeError("MPS unavailable; no fallback")
            mc = old.models(source)["base"]
            tok = AutoTokenizer.from_pretrained(
                mc.hf_id, revision=mc.revision, local_files_only=True
            )
            tok.chat_template = sft_chat_template(old.models(source)["wild_free"])
            actual = [
                dict(condition=cond, row=r, prompt=render(tok, r, cond, c))
                for cond in c.conditions
                for r in rows
            ]
            for item in actual:
                item["prompt_ids"] = tok.encode(item["prompt"])
            if actual != m["prepared"] or tok.chat_template != m["template"]:
                raise ValueError("rendered inputs differ")
            attempt = directory / "attempt"
            attempt.mkdir()
            for arm, mc in old.models(source).items():
                guard()
                model = AutoModelForCausalLM.from_pretrained(
                    mc.hf_id,
                    revision=mc.revision,
                    dtype=getattr(torch, source.dtype),
                    local_files_only=True,
                )
                if mc.adapter:
                    model = merge_adapter(model, mc)
                model = model.to(source.device).eval()
                if model.generation_config.to_dict() != m["inherited_generation_config"]:
                    raise ValueError("actual generation config changed")
                for item in actual:
                    guard()
                    if len(records) >= c.max_outputs:
                        raise RuntimeError("output cap")
                    row, cond = item["row"], item["condition"]
                    key = f"{arm}-{cond}-{row['id']}"
                    write_new(
                        attempt / (key + ".intent.json"),
                        dict(
                            arm=arm,
                            condition=cond,
                            id=row["id"],
                            prompt_sha256=hashlib.sha256(item["prompt"].encode()).hexdigest(),
                        ),
                    )
                    batch = tok(item["prompt"], return_tensors="pt").to(source.device)
                    if batch["input_ids"][0].tolist() != item["prompt_ids"]:
                        raise ValueError("actual tokenizer ids differ")
                    kwargs = call_kwargs(c)
                    with torch.inference_mode():
                        output = model.generate(
                            **batch,
                            **kwargs,
                            stopping_criteria=StoppingCriteriaList(
                                [line_stopper(tok, len(item["prompt_ids"]), c.line_delimiter)]
                            ),
                        )
                    ids = output[0, len(item["prompt_ids"]) :].cpu().tolist()
                    record = dict(
                        arm=arm,
                        condition=cond,
                        id=row["id"],
                        row=row,
                        ids=ids,
                        text=tok.decode(ids, skip_special_tokens=True),
                        raw_text=tok.decode(ids, skip_special_tokens=False),
                        trace=evidence(ids, tok, c),
                        generation_kwargs=kwargs,
                        stopping_policy="generated-newline-v1",
                    )
                    write_new(attempt / (key + ".json"), record)
                    records.append(record)
                    if len(records) % 24 == 0:
                        print(
                            json.dumps(
                                dict(
                                    arm=arm,
                                    condition=cond,
                                    outputs=len(records),
                                    elapsed=time.monotonic() - started,
                                )
                            ),
                            flush=True,
                        )
                del model
                gc.collect()
                torch.mps.empty_cache()
            size = guard()
            audit(records, tok, c)
            terminal = dict(
                decision="development-complete",
                summary=summarize(records, c, source, rows),
                outputs=len(records),
                commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                elapsed_seconds=time.monotonic() - started,
                artifact_bytes=size,
            )
            old.publish_terminal(
                directory / "terminal-pending.json", results / "terminal.json", terminal
            )
            guard()
    except Exception as error:
        saved = [
            p for p in (directory / "attempt").glob("*.json") if not p.name.endswith(".intent.json")
        ]
        stop = dict(
            decision="technical-stop",
            error=f"{type(error).__name__}: {error}",
            saved_output_files=[p.name for p in sorted(saved)],
            intents=len(list((directory / "attempt").glob("*.intent.json"))),
            elapsed_seconds=time.monotonic() - started,
            precedence="terminal-stop.json overrides terminal.json; no substantive branch or retry",
            limits="File count does not certify valid outputs; emergency write after deadline.",
        )
        old.publish_terminal(
            directory / "terminal-stop-pending.json", results / "terminal-stop.json", stop
        )
        raise

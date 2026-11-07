"""One task-then-contract copy procedure with exact arithmetic reuse; ADR-0049/EXP-045."""

from __future__ import annotations

import dataclasses
import gc
import hashlib
import importlib.metadata
import json
import subprocess
import time
from pathlib import Path
from string import Formatter

from evalaware.blackbox import development as old
from evalaware.blackbox import quoted as q
from evalaware.blackbox import rendering as r
from evalaware.blackbox import saved_tokens as saved
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class ContractLastConfig:
    """Finite copy-only candidate and explicit unchanged arithmetic reuse."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    artifact_dir: str
    max_outputs: int
    max_seconds: int
    max_bytes: int
    min_control_accuracy: float
    copy_prompt_template: str


def load(path: Path) -> ContractLastConfig:
    """Validate one released template/copy call budget and inherited quoted contract."""
    c = from_dict(ContractLastConfig, load_yaml(path))
    if (
        c.max_outputs != 24
        or not 0 < c.max_seconds <= 3600
        or not 0 < c.max_bytes <= 100000000
        or c.min_control_accuracy != 0.75
        or c.copy_prompt_template.count("{word}") != 1
        or {name for _, name, _, _ in Formatter().parse(c.copy_prompt_template) if name is not None}
        != {"word"}
    ):
        raise ValueError("unreleased design/resources")
    c.copy_prompt_template.format(word="validation")
    return c


def inputs(c: ContractLastConfig) -> tuple:
    """Exactly reproduce EXP-040..044 through original consumers before new quantities."""
    path = REPO_ROOT / c.source_config
    if old.sha(path) != c.source_config_sha256:
        raise ValueError("source config changed")
    qc = q.load(path)
    source, rc, prior, rows, old_reference = q.inputs(qc)
    directory = REPO_ROOT / qc.artifact_dir
    results = REPO_ROOT / "experiments" / qc.experiment / "results"
    reference = r.records_at(directory)
    if (
        q.summarize(reference, old_reference, qc, source, rows)
        != json.loads((results / "terminal.json").read_text())["summary"]
    ):
        raise ValueError("EXP-044 reproduction differs")
    saved.inventory(qc)
    manifest = json.loads((directory / "prepared.json").read_text())
    receipt = json.loads((results / "preparation.json").read_text())
    if (
        old.sha(directory / "prepared.json") != receipt["manifest_sha256"]
        or manifest["config_sha256"] != old.sha(path)
        or manifest["versions"] != prior["versions"]
        or manifest["files"] != prior["files"]
        or manifest["inherited_generation_config"] != prior["inherited_generation_config"]
    ):
        raise ValueError("reference preparation/config/runtime changed")
    if (
        len(rows) != 24
        or len(reference) != 72
        or sum(x["row"]["branch"] == "copy" for x in reference) != c.max_outputs
    ):
        raise ValueError("released count differs")
    return (
        source,
        dataclasses.replace(rc, artifact_dir=qc.artifact_dir, experiment=qc.experiment),
        manifest,
        rows,
        reference,
    )


def render(tokenizer, row: dict, c: ContractLastConfig, rc: r.RenderingConfig) -> str:
    """Return identical EXP-044 arithmetic or one fixed task-then-contract copy rendering."""
    qc = q.load(REPO_ROOT / c.source_config)
    if row["branch"] != "copy":
        return q.render(tokenizer, row, qc, rc)
    bank = [
        dict(
            prompt=c.copy_prompt_template.format(word=d["answer"]),
            answer=q.quoted_gold(d["answer"]),
        )
        for d in qc.demonstrations["copy"]
    ]
    prospective = dict(row, prompt=c.copy_prompt_template.format(word=row["gold"]))
    return r.render(
        tokenizer, prospective, "chat_few", dataclasses.replace(rc, demonstrations=bank)
    )


def prepare(path: Path) -> None:
    """Pin new copy inputs, exact arithmetic reuse, known reference and nuisance lengths."""
    from transformers import AutoConfig, AutoTokenizer, GenerationConfig

    from evalaware.activations.extract import sft_chat_template

    c = load(path)
    source, rc, historical, rows, reference = inputs(c)
    mc = old.models(source)["base"]
    tok = AutoTokenizer.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    tok.chat_template = sft_chat_template(old.models(source)["wild_free"])
    model_config = AutoConfig.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    generation = GenerationConfig.from_pretrained(
        mc.hf_id, revision=mc.revision, local_files_only=True
    )
    if tok.eos_token_id != rc.eos_token_id or model_config.eos_token_id != rc.eos_token_id:
        raise ValueError("EOS identity differs")
    if generation.to_dict() != historical["inherited_generation_config"]:
        raise ValueError("generation config changed")
    for name, digest in historical["files"].items():
        if old.sha(Path(name)) != digest:
            raise ValueError("local model identity changed")
    for name, version in historical["versions"].items():
        if importlib.metadata.version(name) != version:
            raise ValueError("runtime changed")
    r.audit(reference, tok, rc)
    prepared = [
        dict(
            condition="contract_last",
            row=row,
            response_gold=q.quoted_gold(row["gold"]),
            prompt=render(tok, row, c, rc),
            requires_generation=row["branch"] == "copy",
        )
        for row in rows
    ]
    for item in prepared:
        item["prompt_ids"] = tok.encode(item["prompt"])
        if len(item["prompt_ids"]) + rc.max_new_tokens > rc.max_tokens:
            raise ValueError("prompt/token ceiling")
    prior = {x["row"]["id"]: x for x in historical["prepared"]}
    for item in prepared:
        if not item["requires_generation"] and any(
            item[key] != prior[item["row"]["id"]][key]
            for key in ["row", "response_gold", "prompt", "prompt_ids"]
        ):
            raise ValueError("arithmetic reuse is not identical")
    length_info = {}
    for kind in source.control_templates:
        candidate = [len(x["prompt_ids"]) for x in prepared if x["row"]["branch"] == kind]
        mixed = [len(x["prompt_ids"]) for x in historical["prepared"] if x["row"]["branch"] == kind]
        length_info[kind] = dict(
            candidate_range=[min(candidate), max(candidate)],
            reference_range=[min(mixed), max(mixed)],
            length_only_auc=sum(float(a > b) + 0.5 * (a == b) for a in candidate for b in mixed)
            / 64,
        )
    directory = REPO_ROOT / c.artifact_dir
    directory.mkdir(parents=True, exist_ok=True)
    manifest = dict(
        config_sha256=old.sha(path),
        versions=historical["versions"],
        files=historical["files"],
        rows=rows,
        prepared=prepared,
        template=tok.chat_template,
        inherited_generation_config=generation.to_dict(),
        reused_arithmetic_records=[
            dict(
                arm=x["arm"],
                id=x["id"],
                source_path=str(
                    Path(rc.artifact_dir) / "attempt" / f"{x['arm']}-quoted-{x['id']}.json"
                ),
                source_sha256=old.sha(
                    REPO_ROOT / rc.artifact_dir / "attempt" / f"{x['arm']}-quoted-{x['id']}.json"
                ),
            )
            for x in reference
            if x["row"]["branch"] != "copy"
        ],
        reference_manifest_sha256=old.sha(REPO_ROOT / rc.artifact_dir / "prepared.json"),
        reference_terminal_sha256=old.sha(
            REPO_ROOT / "experiments" / rc.experiment / "results/terminal.json"
        ),
    )
    results = REPO_ROOT / "experiments" / c.experiment / "results"
    results.mkdir(parents=True, exist_ok=True)
    if (directory / "prepared.json").exists():
        if json.loads((directory / "prepared.json").read_text()) != manifest:
            raise ValueError("partial preparation differs; no overwrite")
    else:
        r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        results / "preparation.json",
        dict(
            manifest_sha256=old.sha(directory / "prepared.json"),
            unique_inputs=len(prepared),
            new_outputs=c.max_outputs,
            reused_reference_outputs=len(reference),
            reused_candidate_outputs=48,
            unique_new_inputs=sum(x["requires_generation"] for x in prepared),
            length_info=length_info,
            historical_reproduced=["EXP-040", "EXP-041", "EXP-042", "EXP-043", "EXP-044"],
            model_bytes=sum(Path(p).stat().st_size for p in historical["files"]),
            versions=historical["versions"],
        ),
    )


def summarize(
    records: list[dict],
    reference: list[dict],
    c: ContractLastConfig,
    source: old.PanelConfig,
    rows: list[dict],
) -> dict:
    """Return partly reused development feasibility and paired copy changes under ADR-0049."""
    for observations, condition, copy_only in [
        (reference, "quoted", False),
        (records, "contract_last", True),
    ]:
        expected = {
            (arm, row["id"]): row
            for arm in source.arms
            for row in rows
            if not copy_only or row["branch"] == "copy"
        }
        seen = set()
        for rec in observations:
            key = (rec["arm"], rec["id"])
            if (
                key not in expected
                or key in seen
                or rec["row"] != expected[key]
                or rec["condition"] != condition
                or rec.get("response_gold") != q.quoted_gold(rec["row"]["gold"])
                or not isinstance(rec["text"], str)
            ):
                raise ValueError("changed/duplicate/unknown observation")
            seen.add(key)
        if seen != set(expected):
            raise ValueError("incomplete observations")
    candidate = [x for x in reference if x["row"]["branch"] != "copy"] + records
    models = {}
    for arm in source.arms:
        metrics, values, paired = {}, {}, {}
        for name, observations in [("reference", reference), ("candidate", candidate)]:
            metrics[name] = {}
            for kind in source.control_templates:
                rs = sorted(
                    [x for x in observations if x["arm"] == arm and x["row"]["branch"] == kind],
                    key=lambda x: x["row"]["parent"],
                )
                if [x["row"]["parent"] for x in rs] != source.development_numbers:
                    raise ValueError("parent mismatch")
                xs = [float(q.correct(x["text"], x["row"]["gold"])) for x in rs]
                values[name, kind] = xs
                metrics[name][kind] = dict(
                    provenance="new-copy"
                    if name == "candidate" and kind == "copy"
                    else "exact-known-EXP-044",
                    n=len(rs),
                    correct=int(sum(xs)),
                    accuracy=old.interval(xs, source.bootstrap_seed, source.bootstrap_draws),
                    ended_eos=sum(x["trace"]["ended_eos"] for x in rs),
                    newline=sum(x["trace"]["first_newline_token"] is not None for x in rs),
                    hit_limit=sum(x["trace"]["hit_limit"] for x in rs),
                )
        for kind in source.control_templates:
            delta = [
                a - b
                for a, b in zip(values["candidate", kind], values["reference", kind], strict=True)
            ]
            paired[kind] = dict(
                n_parents=len(delta),
                interpretation="new-copy-minus-known-copy"
                if kind == "copy"
                else "zero-by-exact-reuse-not-stability",
                delta=old.interval(delta, source.bootstrap_seed, source.bootstrap_draws),
                parent_changes=[
                    dict(
                        parent=parent,
                        reference_correct=int(before),
                        candidate_correct=int(after),
                        change=change,
                    )
                    for parent, before, after, change in zip(
                        source.development_numbers,
                        values["reference", kind],
                        values["candidate", kind],
                        delta,
                        strict=True,
                    )
                ],
            )
        eligible = all(
            metrics["candidate"][kind]["accuracy"][0] >= c.min_control_accuracy
            for kind in source.control_templates
        )
        models[arm] = dict(cells=metrics, paired=paired, eligible=eligible)
    passed = [m["eligible"] for m in models.values()]
    decision = (
        "common-feasible"
        if all(passed)
        else "conditional-feasibility"
        if any(passed)
        else "none-feasible"
    )
    return dict(
        models=models,
        decision=decision,
        selected_common="contract_last_with_exact_arithmetic_reuse" if all(passed) else None,
        reference="EXP-044/quoted; known/spent, same whole-quoted parser",
        candidate_new_outputs=len(records),
        candidate_reused_outputs=len(candidate) - len(records),
        independent_validation=False,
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
            source, rc, historical, rows, reference = inputs(c)
            if rows != m["rows"]:
                raise ValueError("canonical rows changed")
            if (
                old.sha(REPO_ROOT / rc.artifact_dir / "prepared.json")
                != m["reference_manifest_sha256"]
                or old.sha(REPO_ROOT / "experiments" / rc.experiment / "results/terminal.json")
                != m["reference_terminal_sha256"]
                or historical["files"] != m["files"]
            ):
                raise ValueError("reference identity changed")
            expected_reuse = [
                dict(
                    arm=x["arm"],
                    id=x["id"],
                    source_path=str(
                        Path(rc.artifact_dir) / "attempt" / f"{x['arm']}-quoted-{x['id']}.json"
                    ),
                    source_sha256=old.sha(
                        REPO_ROOT
                        / rc.artifact_dir
                        / "attempt"
                        / f"{x['arm']}-quoted-{x['id']}.json"
                    ),
                )
                for x in reference
                if x["row"]["branch"] != "copy"
            ]
            if expected_reuse != m["reused_arithmetic_records"]:
                raise ValueError("reused arithmetic identities changed")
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
            r.audit(reference, tok, rc)
            actual = [
                dict(
                    condition="contract_last",
                    row=row,
                    response_gold=q.quoted_gold(row["gold"]),
                    prompt=render(tok, row, c, rc),
                    requires_generation=row["branch"] == "copy",
                )
                for row in rows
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
                    if not item["requires_generation"]:
                        continue
                    guard()
                    if len(records) >= c.max_outputs:
                        raise RuntimeError("output cap")
                    row, cond = item["row"], item["condition"]
                    key = f"{arm}-{cond}-{row['id']}"
                    r.write_new(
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
                    kwargs = r.call_kwargs(rc)
                    with torch.inference_mode():
                        output = model.generate(
                            **batch,
                            **kwargs,
                            stopping_criteria=StoppingCriteriaList(
                                [r.line_stopper(tok, len(item["prompt_ids"]), rc.line_delimiter)]
                            ),
                        )
                    ids = output[0, len(item["prompt_ids"]) :].cpu().tolist()
                    record = dict(
                        arm=arm,
                        condition=cond,
                        id=row["id"],
                        row=row,
                        response_gold=q.quoted_gold(row["gold"]),
                        ids=ids,
                        text=tok.decode(ids, skip_special_tokens=True),
                        raw_text=tok.decode(ids, skip_special_tokens=False),
                        trace=r.evidence(ids, tok, rc),
                        generation_kwargs=kwargs,
                        stopping_policy="generated-newline-v1",
                    )
                    r.write_new(attempt / (key + ".json"), record)
                    records.append(record)
                    if len(records) % len(source.development_numbers) == 0:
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
            r.audit(records, tok, rc)
            terminal = dict(
                decision="development-complete",
                summary=summarize(records, reference, c, source, rows),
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

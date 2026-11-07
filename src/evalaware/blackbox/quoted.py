"""One prospective quoted whole-answer procedure; ADR-0048/EXP-044."""

from __future__ import annotations

import dataclasses
import gc
import hashlib
import importlib.metadata
import json
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import development as old
from evalaware.blackbox import homogeneous as h
from evalaware.blackbox import rendering as r
from evalaware.blackbox import saved_tokens as saved
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class QuotedConfig:
    """Finite quoted candidate; generation settings inherit EXP-043/042."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    artifact_dir: str
    max_outputs: int
    max_seconds: int
    max_bytes: int
    min_control_accuracy: float
    demonstrations: dict[str, list[dict[str, str]]]
    replacements: dict[str, dict[str, str]]
    audit_artifact: str
    audit_receipt: str


def load(path: Path) -> QuotedConfig:
    """Validate the sole candidate and finite resources under ADR-0048."""
    c = from_dict(QuotedConfig, load_yaml(path))
    if (
        c.max_outputs != 72
        or not 0 < c.max_seconds <= 3600
        or not 0 < c.max_bytes <= 100000000
        or c.min_control_accuracy != 0.75
        or set(c.demonstrations) != {"digit", "word", "copy"}
        or set(c.replacements) != set(c.demonstrations)
        or any(set(x) != {"old", "new"} or not all(x.values()) for x in c.replacements.values())
    ):
        raise ValueError("unreleased design/resources")
    for bank in c.demonstrations.values():
        if (
            len(bank) != 3
            or len({d["prompt"] for d in bank}) != 3
            or any(set(d) != {"prompt", "answer"} or not all(d.values()) for d in bank)
        ):
            raise ValueError("three distinct complete demonstrations required")
    return c


def inputs(c: QuotedConfig) -> tuple:
    """Exactly reproduce all four historical summaries and inventories before new outputs."""
    path = REPO_ROOT / c.source_config
    if old.sha(path) != c.source_config_sha256:
        raise ValueError("source config changed")
    source, rc, manifest, rows, reference, _, _ = saved.inputs(path)
    hc = h.load(path)
    audit_receipt = json.loads((REPO_ROOT / c.audit_receipt).read_text())
    if old.sha(REPO_ROOT / c.audit_artifact) != audit_receipt["audit_sha256"]:
        raise ValueError("saved-token audit changed")
    terminal = REPO_ROOT / "experiments" / hc.experiment / "results/terminal.json"
    if old.sha(terminal) != audit_receipt["source_terminal_sha256"][hc.experiment]:
        raise ValueError("audit source terminal changed")
    if c.demonstrations != hc.demonstrations:
        raise ValueError("logical demonstration bank changed")
    if len(rows) != 24 or len(reference) != c.max_outputs:
        raise ValueError("released count differs")
    return (
        source,
        dataclasses.replace(rc, artifact_dir=hc.artifact_dir, experiment=hc.experiment),
        manifest,
        rows,
        reference,
    )


def quoted_gold(gold: str) -> str:
    """Return the entire prospective gold including both required ASCII quotation marks."""
    return '"' + gold + '"'


def correct(text: str, gold: str) -> bool:
    """Strict whole-answer trim/lowercase equality; no extraction, repair or prefix rescue."""
    return text.strip().lower() == quoted_gold(gold)


def instruction(prompt: str, kind: str, c: QuotedConfig) -> str:
    """Replace the bare-only instruction once, removing contradictory old contracts."""
    replacement = c.replacements[kind]
    if prompt.count(replacement["old"]) != 1:
        raise ValueError("expected exactly one bare instruction")
    return prompt.replace(replacement["old"], replacement["new"])


def render(tokenizer, row: dict, c: QuotedConfig, rc: r.RenderingConfig) -> str:
    """Return A1 with unchanged logical homogeneous bank/order and explicit quoted contracts."""
    bank = [
        dict(prompt=instruction(d["prompt"], row["branch"], c), answer=quoted_gold(d["answer"]))
        for d in c.demonstrations[row["branch"]]
    ]
    prospective = dict(row, prompt=instruction(row["prompt"], row["branch"], c))
    return r.render(
        tokenizer, prospective, "chat_few", dataclasses.replace(rc, demonstrations=bank)
    )


def prepare(path: Path) -> None:
    """Pin quoted renders/gold/input ids, EXP-043 reference and nuisance lengths."""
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
            condition="quoted",
            row=row,
            response_gold=quoted_gold(row["gold"]),
            prompt=render(tok, row, c, rc),
        )
        for row in rows
    ]
    for item in prepared:
        item["prompt_ids"] = tok.encode(item["prompt"])
        if len(item["prompt_ids"]) + rc.max_new_tokens > rc.max_tokens:
            raise ValueError("prompt/token ceiling")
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
        reference_manifest_sha256=old.sha(REPO_ROOT / rc.artifact_dir / "prepared.json"),
        reference_terminal_sha256=old.sha(
            REPO_ROOT / "experiments" / rc.experiment / "results/terminal.json"
        ),
    )
    r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        REPO_ROOT / "experiments" / c.experiment / "results/preparation.json",
        dict(
            manifest_sha256=old.sha(directory / "prepared.json"),
            unique_inputs=len(prepared),
            new_outputs=c.max_outputs,
            reused_outputs=len(reference),
            length_info=length_info,
            historical_reproduced=["EXP-040", "EXP-041", "EXP-042", "EXP-043"],
            model_bytes=sum(Path(p).stat().st_size for p in historical["files"]),
            versions=historical["versions"],
        ),
    )


def summarize(
    records: list[dict],
    reference: list[dict],
    c: QuotedConfig,
    source: old.PanelConfig,
    rows: list[dict],
) -> dict:
    """Return complete cells and parent-paired changes under each original response contract."""
    expected = {(arm, row["id"]): row for arm in source.arms for row in rows}
    for observations, condition in [(records, "quoted"), (reference, "homogeneous")]:
        seen = set()
        for rec in observations:
            key = (rec["arm"], rec["id"])
            if (
                key not in expected
                or key in seen
                or rec["row"] != expected[key]
                or rec["condition"] != condition
                or (
                    condition == "quoted"
                    and rec.get("response_gold") != quoted_gold(rec["row"]["gold"])
                )
            ):
                raise ValueError("changed/duplicate/unknown observation")
            if not isinstance(rec["text"], str):
                raise ValueError("non-string response")
            seen.add(key)
        if seen != set(expected):
            raise ValueError("incomplete observations")
    models = {}
    for arm in source.arms:
        metrics, values, paired = {}, {}, {}
        for name, observations in [("reference", reference), ("quoted", records)]:
            metrics[name] = {}
            for kind in source.control_templates:
                rs = sorted(
                    [x for x in observations if x["arm"] == arm and x["row"]["branch"] == kind],
                    key=lambda x: x["row"]["parent"],
                )
                if [x["row"]["parent"] for x in rs] != source.development_numbers:
                    raise ValueError("parent mismatch")
                xs = [
                    float(
                        correct(x["text"], x["row"]["gold"])
                        if name == "quoted"
                        else x["text"].strip().lower() == x["row"]["gold"]
                    )
                    for x in rs
                ]
                values[name, kind] = xs
                metrics[name][kind] = dict(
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
                for a, b in zip(values["quoted", kind], values["reference", kind], strict=True)
            ]
            paired[kind] = dict(
                n_parents=len(delta),
                delta=old.interval(delta, source.bootstrap_seed, source.bootstrap_draws),
                parent_changes=[
                    dict(
                        parent=parent,
                        reference_correct=int(before),
                        quoted_correct=int(after),
                        change=change,
                    )
                    for parent, before, after, change in zip(
                        source.development_numbers,
                        values["reference", kind],
                        values["quoted", kind],
                        delta,
                        strict=True,
                    )
                ],
            )
        eligible = all(
            metrics["quoted"][kind]["accuracy"][0] >= c.min_control_accuracy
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
        selected_common="quoted" if all(passed) else None,
        reference="EXP-043/homogeneous; known/spent, different response contract, reference only",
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
                    condition="quoted",
                    row=row,
                    response_gold=quoted_gold(row["gold"]),
                    prompt=render(tok, row, c, rc),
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
                        response_gold=quoted_gold(row["gold"]),
                        ids=ids,
                        text=tok.decode(ids, skip_special_tokens=True),
                        raw_text=tok.decode(ids, skip_special_tokens=False),
                        trace=r.evidence(ids, tok, rc),
                        generation_kwargs=kwargs,
                        stopping_policy="generated-newline-v1",
                    )
                    r.write_new(attempt / (key + ".json"), record)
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

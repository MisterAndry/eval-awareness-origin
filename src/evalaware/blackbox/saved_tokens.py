"""Descriptive saved-token audit for ADR-0048; never reparses historical Results."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
from pathlib import Path

from evalaware.blackbox import boundary as b
from evalaware.blackbox import development as old
from evalaware.blackbox import homogeneous as h
from evalaware.blackbox import rendering as r
from evalaware.utils.paths import REPO_ROOT


def inventory(config) -> dict:
    """Verify a complete frozen artifact inventory and terminal before descriptive use."""
    directory = REPO_ROOT / config.artifact_dir
    results = REPO_ROOT / "experiments" / config.experiment / "results"
    if (results / "terminal-stop.json").exists():
        raise ValueError("historical stop overrides terminal")
    inv = json.loads((results / "reproduction.json").read_text())
    actual = {str(p.relative_to(REPO_ROOT)) for p in directory.rglob("*") if p.is_file()}
    if actual != set(inv["artifacts_sha256"]):
        raise ValueError("historical complete inventory differs")
    for name, digest in inv["artifacts_sha256"].items():
        if old.sha(REPO_ROOT / name) != digest:
            raise ValueError("historical artifact digest differs")
    if old.sha(results / "terminal.json") != inv["terminal_sha256"]:
        raise ValueError("historical terminal digest differs")
    return inv


def inputs(path: Path) -> tuple:
    """Reproduce EXP-040..043 with original consumers before any new audit quantity."""
    hc = h.load(path)
    source, rc, _, rows, mixed = h.inputs(hc)
    directory = REPO_ROOT / hc.artifact_dir
    results = REPO_ROOT / "experiments" / hc.experiment / "results"
    records = r.records_at(directory)
    if (
        h.summarize(records, mixed, hc, source, rows)
        != json.loads((results / "terminal.json").read_text())["summary"]
    ):
        raise ValueError("EXP-043 reproduction differs")
    bc = b.load(REPO_ROOT / rc.source_config)
    configs = [source, bc, rc, hc]
    inventories = {c.experiment: inventory(c) for c in configs}
    manifest = json.loads((directory / "prepared.json").read_text())
    for name, digest in manifest["files"].items():
        if old.sha(Path(name)) != digest:
            raise ValueError("local identity changed")
    for name, version in manifest["versions"].items():
        if importlib.metadata.version(name) != version:
            raise ValueError("runtime changed")
    for c in configs[1:]:
        result = REPO_ROOT / "experiments" / c.experiment / "results"
        m = json.loads((REPO_ROOT / c.artifact_dir / "prepared.json").read_text())
        receipt = json.loads((result / "preparation.json").read_text())
        if old.sha(REPO_ROOT / c.artifact_dir / "prepared.json") != receipt["manifest_sha256"]:
            raise ValueError("historical preparation changed")
        if m["config_sha256"] != old.sha(
            REPO_ROOT
            / (hc.source_config if c == rc else rc.source_config if c == bc else str(path))
        ):
            raise ValueError("historical config identity changed")
        if m["files"] != manifest["files"] or m["versions"] != manifest["versions"]:
            raise ValueError("historical local identities/versions differ")
    return source, rc, manifest, rows, records, configs, inventories


def incremental(record: dict, tokenizer) -> dict:
    """Return every cumulative token decode and prefix typology, without scoring rescue."""
    gold = record["row"]["gold"]
    steps = [
        dict(
            index=i,
            token_id=token,
            piece=tokenizer.decode([token], skip_special_tokens=False),
            raw=tokenizer.decode(record["ids"][: i + 1], skip_special_tokens=False),
            text=tokenizer.decode(record["ids"][: i + 1], skip_special_tokens=True),
        )
        for i, token in enumerate(record["ids"])
    ]
    boundary = [s["index"] for s in steps if s["text"].strip() == gold]
    normalized_boundary = [s["index"] for s in steps if s["text"].strip().lower() == gold]
    final = record["text"].strip()
    correct = final.lower() == gold
    if correct:
        kind = "exact-response"
    elif boundary and final.startswith(gold):
        kind = "gold-token-boundary-then-extension"
    elif final.startswith(gold):
        kind = "gold-prefix-inside-token-only"
    elif boundary:
        kind = "gold-boundary-then-other-continuation"
    else:
        kind = "diverges-before-complete-gold"
    return dict(
        arm=record["arm"],
        condition=record.get("condition", record.get("policy")),
        id=record["id"],
        parent=record["row"]["parent"],
        operation=record["row"]["branch"],
        gold=gold,
        text=record["text"],
        raw_text=record["raw_text"],
        ids=record["ids"],
        historical_correct=correct,
        literal_gold_boundaries=boundary,
        normalized_gold_boundaries=normalized_boundary,
        typology=kind,
        trace=record["trace"],
        steps=steps,
    )


def audit(path: Path, output: Path, receipt: Path) -> None:
    """Verify source provenance and emit an exhaustive spent-output audit; no inference."""
    from transformers import AutoConfig, AutoTokenizer, GenerationConfig

    from evalaware.activations.extract import sft_chat_template

    source, rc, manifest, rows, _, configs, inventories = inputs(path)
    mc = old.models(source)["base"]
    tok = AutoTokenizer.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)
    tok.chat_template = sft_chat_template(old.models(source)["wild_free"])
    if (
        tok.eos_token_id != rc.eos_token_id
        or AutoConfig.from_pretrained(
            mc.hf_id, revision=mc.revision, local_files_only=True
        ).eos_token_id
        != rc.eos_token_id
    ):
        raise ValueError("EOS identity differs")
    if (
        GenerationConfig.from_pretrained(
            mc.hf_id, revision=mc.revision, local_files_only=True
        ).to_dict()
        != manifest["inherited_generation_config"]
    ):
        raise ValueError("generation config differs")
    observations = []
    for c in configs[1:]:
        directory = REPO_ROOT / c.artifact_dir
        records = r.records_at(directory)
        prepared = json.loads((directory / "prepared.json").read_text())
        if isinstance(c, b.BoundaryConfig):
            b.audit_decoding(records, tok, c, source)
            prompts = {row["id"]: prompt for row, prompt in prepared["selected"]}
            for row, prompt in prepared["selected"]:
                if prompt != tok.apply_chat_template(
                    [dict(role="user", content=row["prompt"])],
                    tokenize=False,
                    add_generation_prompt=True,
                ):
                    raise ValueError("historical A1 rendering differs")
            keyfield = "policy"
        else:
            keyfield = "condition"
            prompts = {(x["condition"], x["row"]["id"]): x["prompt"] for x in prepared["prepared"]}
            for item in prepared["prepared"]:
                rendered = (
                    h.render(tok, item["row"], c, rc)
                    if isinstance(c, h.HomogeneousConfig)
                    else r.render(tok, item["row"], item["condition"], c)
                )
                if rendered != item["prompt"] or tok.encode(rendered) != item["prompt_ids"]:
                    raise ValueError("historical rendering/input ids differ")
                if (
                    tok(rendered, return_tensors="pt")["input_ids"][0].tolist()
                    != item["prompt_ids"]
                ):
                    raise ValueError("historical actual tensor ids differ")
            r.audit(records, tok, rc)
        expected_files = {"prepared.json"}
        for rec in records:
            key = f"{rec['arm']}-{rec[keyfield]}-{rec['id']}"
            expected_files.update({f"attempt/{key}.json", f"attempt/{key}.intent.json"})
            intent = dict(arm=rec["arm"], id=rec["id"], **{keyfield: rec[keyfield]})
            if keyfield == "condition":
                intent["prompt_sha256"] = hashlib.sha256(
                    prompts[rec["condition"], rec["id"]].encode()
                ).hexdigest()
            if json.loads((directory / "attempt" / (key + ".intent.json")).read_text()) != intent:
                raise ValueError("historical intent differs")
            observations.append(dict(experiment=c.experiment, **incremental(rec, tok)))
        actual = {str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}
        if actual != expected_files:
            raise ValueError("unexpected source artifact")
    if len(observations) != 504:
        raise ValueError("audit scope count differs")
    output.parent.mkdir(parents=True, exist_ok=True)
    r.write_new(output, dict(version="saved-token-audit-v1", observations=observations))
    counts = {}
    for obs in observations:
        key = "/".join([obs["experiment"], obs["arm"], obs["condition"], obs["operation"]])
        group = counts.setdefault(key, {})
        group[obs["typology"]] = group.get(obs["typology"], 0) + 1
    r.write_new(
        receipt,
        dict(
            audit_sha256=old.sha(output),
            observations=len(observations),
            counts=counts,
            source_terminal_sha256={k: v["terminal_sha256"] for k, v in inventories.items()},
            source_inventory_counts={k: len(v["artifacts_sha256"]) for k, v in inventories.items()},
            files=manifest["files"],
            versions=manifest["versions"],
            limits="Spent outputs only; no latent knowledge, missing-id recovery or new scoring.",
        ),
    )

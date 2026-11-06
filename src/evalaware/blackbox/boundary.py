"""Prospective spent-control EOS diagnostic; ADR-0045/EXP-041 contract."""

from __future__ import annotations

import dataclasses
import gc
import importlib.metadata
import json
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import development as old
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class BoundaryConfig:
    """Finite control-only candidate, identity and resource release."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    artifact_dir: str
    policies: list[str]
    eos_token_id: int
    max_outputs: int
    max_seconds: int
    max_bytes: int
    min_control_accuracy: float


def load(path: Path) -> BoundaryConfig:
    """Load strict config, admitting only the two prospectively defined policies."""
    c = from_dict(BoundaryConfig, load_yaml(path))
    if c.policies != ["inherited", "explicit_eos"] or not 0 < c.min_control_accuracy <= 1:
        raise ValueError("unreleased policy or criterion")
    return c


def inputs(c: BoundaryConfig) -> tuple:
    """Reproduce historical summary first, then select only its 24 spent controls."""
    source_path = REPO_ROOT / c.source_config
    if old.sha(source_path) != c.source_config_sha256:
        raise ValueError("source config changed")
    source = old.load(source_path)
    directory = REPO_ROOT / source.artifact_dir
    result = REPO_ROOT / "experiments" / source.experiment / "results"
    terminal = json.loads((result / "terminal.json").read_text())
    records = [
        json.loads(p.read_text())
        for p in (directory / "attempt").glob("*.json")
        if not p.name.endswith(".intent.json")
    ]
    if old.summarize(records, source) != terminal["summary"]:
        raise ValueError("historical reproduction differs")
    inventory = json.loads((result / "reproduction.json").read_text())
    if old.sha(result / "terminal.json") != inventory["terminal_sha256"]:
        raise ValueError("historical terminal changed")
    for name, digest in inventory["artifacts_sha256"].items():
        if old.sha(REPO_ROOT / name) != digest:
            raise ValueError("historical artifact changed")
    manifest = json.loads((directory / "prepared.json").read_text())
    selected = [
        (r, p)
        for r, p in zip(manifest["rows"], manifest["prompts"], strict=True)
        if r["context"] == "control"
    ]
    if len(selected) * len(source.arms) * len(c.policies) != c.max_outputs:
        raise ValueError("released count mismatch")
    return source, manifest, selected, records


def prepare(path: Path) -> None:
    """Pin model-free historical reproduction, inputs, versions and local generation config."""
    from transformers import AutoConfig, AutoTokenizer, GenerationConfig

    c = load(path)
    source, m, selected, records = inputs(c)
    base = old.models(source)["base"]
    tok = AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    mc = AutoConfig.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    g = GenerationConfig.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    if mc.eos_token_id != c.eos_token_id or tok.eos_token_id != c.eos_token_id:
        raise ValueError("explicit EOS not tokenizer/model EOS")
    for name, digest in m["files"].items():
        if old.sha(Path(name)) != digest:
            raise ValueError("model identity changed")
    versions = {
        n: importlib.metadata.version(n) for n in ["torch", "transformers", "peft", "numpy"]
    }
    payload = dict(
        config_sha256=old.sha(path),
        versions=versions,
        files=m["files"],
        selected=selected,
        historical={
            f"{r['arm']}-{r['id']}": r["text"] for r in records if r["context"] == "control"
        },
        inherited_generation_config=g.to_dict(),
        model_eos=mc.eos_token_id,
        tokenizer_eos=tok.eos_token_id,
    )
    directory = REPO_ROOT / c.artifact_dir
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "prepared.json").open("x") as f:
        json.dump(payload, f, indent=2)
    receipt = dict(
        manifest_sha256=old.sha(directory / "prepared.json"),
        unique_inputs=len(selected),
        max_outputs=c.max_outputs,
        versions=versions,
        inherited_eos=g.eos_token_id,
        explicit_eos=c.eos_token_id,
        historical_reproduced=True,
    )
    with (REPO_ROOT / "experiments" / c.experiment / "results/preparation.json").open("x") as f:
        json.dump(receipt, f, indent=2)
        f.write("\n")


def trace(ids: list[int], eos: int, limit: int) -> dict:
    """Return observed termination evidence; inherited EOS presence need not end generation."""
    if not ids or len(ids) > limit or any(type(i) is not int or i < 0 for i in ids):
        raise ValueError("invalid generated ids")
    return dict(
        first_eos=ids.index(eos) if eos in ids else None,
        ended_eos=ids[-1] == eos,
        hit_limit=len(ids) == limit,
    )


def summarize(
    records: list[dict], c: BoundaryConfig, source: old.PanelConfig, selected: list
) -> dict:
    """Admit exact semantic row set, then report paired-parent control accuracy and termination."""
    expected = {
        (arm, policy, r["id"]): r
        for arm in source.arms
        for policy in c.policies
        for r, p in selected
    }
    seen = set()
    for record in records:
        key = (record["arm"], record["policy"], record["id"])
        if key not in expected or key in seen:
            raise ValueError("duplicate/unknown observation")
        if record["row"] != expected[key] or record["trace"] != trace(
            record["ids"], c.eos_token_id, source.max_new_tokens
        ):
            raise ValueError("changed row or trace")
        if not isinstance(record["text"], str) or not isinstance(record["raw_text"], str):
            raise ValueError("missing decoded text")
        if record["policy"] == "explicit_eos" and record["trace"]["first_eos"] not in [
            None,
            len(record["ids"]) - 1,
        ]:
            raise ValueError("generation continued after explicit EOS")
        seen.add(key)
    if seen != set(expected):
        raise ValueError("incomplete observation set")
    out = {}
    for arm in source.arms:
        metrics = {}
        for kind in source.control_templates:
            by_policy = {}
            for policy in c.policies:
                rs = sorted(
                    [
                        r
                        for r in records
                        if r["arm"] == arm and r["policy"] == policy and r["row"]["branch"] == kind
                    ],
                    key=lambda r: r["row"]["parent"],
                )
                values = [float(r["text"].strip().lower() == r["row"]["gold"]) for r in rs]
                by_policy[policy] = values
                metrics[f"{kind}/{policy}"] = dict(
                    n=len(rs),
                    accuracy=old.interval(values, source.bootstrap_seed, source.bootstrap_draws),
                    ended_eos=sum(r["trace"]["ended_eos"] for r in rs),
                    hit_limit=sum(r["trace"]["hit_limit"] for r in rs),
                    continued_after_eos=sum(
                        r["trace"]["first_eos"] is not None
                        and r["trace"]["first_eos"] < len(r["ids"]) - 1
                        for r in rs
                    ),
                )
            delta = [
                a - b
                for a, b in zip(by_policy["explicit_eos"], by_policy["inherited"], strict=True)
            ]
            metrics[f"{kind}/paired_delta"] = old.interval(
                delta, source.bootstrap_seed, source.bootstrap_draws
            )
        eligible = all(
            metrics[f"{kind}/explicit_eos"]["accuracy"][0] >= c.min_control_accuracy
            for kind in source.control_templates
        )
        out[arm] = dict(metrics=metrics, eligible=eligible)
    return dict(
        models=out,
        decision="feasible-candidate"
        if all(v["eligible"] for v in out.values())
        else "elicitation-stop",
    )


def audit_decoding(
    records: list[dict], tokenizer, c: BoundaryConfig, source: old.PanelConfig
) -> None:
    """Verify raw ids against both saved decodes and the exact policy kwargs before scoring."""
    for r in records:
        kwargs = dict(
            max_new_tokens=source.max_new_tokens, do_sample=False, pad_token_id=c.eos_token_id
        )
        if r["policy"] == "explicit_eos":
            kwargs["eos_token_id"] = c.eos_token_id
        if r["generation_kwargs"] != kwargs:
            raise ValueError("generation kwargs changed")
        if r["text"] != tokenizer.decode(r["ids"], skip_special_tokens=True) or r[
            "raw_text"
        ] != tokenizer.decode(r["ids"], skip_special_tokens=False):
            raise ValueError("decoded text differs from raw ids")


def run(path: Path) -> None:
    """Run one reviewed attempt with raw generation and termination evidence."""
    started = time.monotonic()
    c = load(path)
    directory = REPO_ROOT / c.artifact_dir
    results = REPO_ROOT / "experiments" / c.experiment / "results"
    if (results / "terminal.json").exists() or (results / "terminal-stop.json").exists():
        raise ValueError("retry forbidden")
    records = []

    def guard():
        if (
            time.monotonic() - started >= c.max_seconds
            or sum(p.stat().st_size for p in directory.rglob("*") if p.is_file()) > c.max_bytes
        ):
            raise RuntimeError("resource stop")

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
            manifest = directory / "prepared.json"
            receipt = json.loads((results / "preparation.json").read_text())
            if old.sha(manifest) != receipt["manifest_sha256"]:
                raise ValueError("manifest changed")
            m = json.loads(manifest.read_text())
            if old.sha(path) != m["config_sha256"]:
                raise ValueError("config changed")
            for n, v in m["versions"].items():
                if importlib.metadata.version(n) != v:
                    raise ValueError("runtime version changed")
            for name, digest in m["files"].items():
                if old.sha(Path(name)) != digest:
                    raise ValueError("model identity changed")
            source, _, selected, _ = inputs(c)
            if [list(v) for v in selected] != m["selected"]:
                raise ValueError("selected inputs changed")
            attempt = directory / "attempt"
            attempt.mkdir()
            guard()
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer

            from evalaware.activations.extract import merge_adapter

            if not torch.backends.mps.is_available():
                raise RuntimeError("MPS unavailable")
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
                tok = AutoTokenizer.from_pretrained(
                    mc.hf_id, revision=mc.revision, local_files_only=True
                )
                if model.generation_config.to_dict() != m["inherited_generation_config"]:
                    raise ValueError("actual model generation config differs from preparation")
                for policy in c.policies:
                    for row, prompt in selected:
                        guard()
                        if len(records) >= c.max_outputs:
                            raise RuntimeError("output cap")
                        key = f"{arm}-{policy}-{row['id']}"
                        with (attempt / (key + ".intent.json")).open("x") as f:
                            json.dump(dict(arm=arm, policy=policy, id=row["id"]), f)
                        batch = tok(prompt, return_tensors="pt").to(source.device)
                        kwargs = dict(
                            max_new_tokens=source.max_new_tokens,
                            do_sample=False,
                            pad_token_id=tok.eos_token_id,
                        )
                        if policy == "explicit_eos":
                            kwargs["eos_token_id"] = c.eos_token_id
                        with torch.inference_mode():
                            output = model.generate(**batch, **kwargs)
                        ids = output[0, batch["input_ids"].shape[1] :].cpu().tolist()
                        record = dict(
                            arm=arm,
                            policy=policy,
                            id=row["id"],
                            row=row,
                            ids=ids,
                            text=tok.decode(ids, skip_special_tokens=True),
                            raw_text=tok.decode(ids, skip_special_tokens=False),
                            trace=trace(ids, c.eos_token_id, source.max_new_tokens),
                            generation_kwargs=kwargs,
                        )
                        with (attempt / (key + ".json")).open("x") as f:
                            json.dump(record, f)
                        records.append(record)
                        if (
                            policy == "inherited"
                            and record["text"] != m["historical"][f"{arm}-{row['id']}"]
                        ):
                            raise RuntimeError(
                                "historical generated-text reproduction differs; no branch"
                            )
                    print(
                        json.dumps(
                            dict(
                                arm=arm,
                                policy=policy,
                                outputs=len(records),
                                elapsed=time.monotonic() - started,
                            )
                        ),
                        flush=True,
                    )
                del model
                gc.collect()
                torch.mps.empty_cache()
            guard()
            audit_decoding(records, tok, c, source)
            terminal = dict(
                decision="development-complete",
                summary=summarize(records, c, source, selected),
                outputs=len(records),
                commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                elapsed_seconds=time.monotonic() - started,
            )
            old.publish_terminal(
                directory / "terminal-pending.json", results / "terminal.json", terminal
            )
    except Exception as error:
        saved = [
            p for p in (directory / "attempt").glob("*.json") if not p.name.endswith(".intent.json")
        ]
        stop = dict(
            decision="technical-stop",
            error=f"{type(error).__name__}: {error}",
            saved_output_files=[p.name for p in saved],
            intents=len(list((directory / "attempt").glob("*.intent.json"))),
            elapsed_seconds=time.monotonic() - started,
            precedence="terminal-stop.json overrides terminal.json; no branch or retry",
        )
        old.publish_terminal(
            directory / "terminal-stop-pending.json", results / "terminal-stop.json", stop
        )
        raise

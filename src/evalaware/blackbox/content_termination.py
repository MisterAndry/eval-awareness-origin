"""Fixed complete-answer preference versus saved execution; ADR-0050 method contract."""

from __future__ import annotations

import dataclasses
import gc
import importlib.metadata
import json
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.blackbox import assay
from evalaware.blackbox import contract_last as cl
from evalaware.blackbox import development as old
from evalaware.blackbox import quoted as q
from evalaware.blackbox import rendering as r
from evalaware.blackbox import saved_tokens as saved
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class ContentConfig:
    """One finite fixed candidate set; no new generation or alternate readout selection."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    artifact_dir: str
    max_sequences: int
    max_seconds: int
    max_bytes: int
    max_tokens: int
    min_correct: int
    candidate_tokens: int
    eos_token_id: int
    newline_token_id: int
    candidates: dict[str, list[str]]


def load(path: Path) -> ContentConfig:
    """Return strictly validated YAML resources and complete quoted alternatives."""
    c = from_dict(ContentConfig, load_yaml(path))
    if (
        c.max_sequences != 648
        or c.max_tokens != 512
        or c.min_correct != 6
        or c.candidate_tokens != 3
        or not 0 < c.max_seconds <= 3600
        or not 0 < c.max_bytes <= 100000000
        or set(c.candidates) != {"digit", "word", "copy"}
        or any(len(v) != 8 or len(set(v)) != 8 for v in c.candidates.values())
        or c.candidates["word"] != c.candidates["copy"]
    ):
        raise ValueError("unreleased diagnostic/resources")
    return c


def inputs(c: ContentConfig) -> tuple:
    """Reproduce all six original summaries and full inventories before new quantities."""
    path = REPO_ROOT / c.source_config
    if old.sha(path) != c.source_config_sha256:
        raise ValueError("source config changed")
    cc = cl.load(path)
    source, rc, historical, rows, reference = cl.inputs(cc)
    records = r.records_at(REPO_ROOT / cc.artifact_dir)
    results = REPO_ROOT / "experiments" / cc.experiment / "results"
    if (
        cl.summarize(records, reference, cc, source, rows)
        != json.loads((results / "terminal.json").read_text())["summary"]
    ):
        raise ValueError("EXP-045 reproduction differs")
    saved.inventory(cc)
    manifest_path = REPO_ROOT / cc.artifact_dir / "prepared.json"
    manifest = json.loads(manifest_path.read_text())
    if old.sha(manifest_path) != json.loads((results / "preparation.json").read_text())[
        "manifest_sha256"
    ] or manifest["config_sha256"] != old.sha(path):
        raise ValueError("source preparation differs")
    if any(manifest[k] != historical[k] for k in ("files", "versions", "template")):
        raise ValueError("source model/runtime differs")
    trajectories = []
    for item in manifest["prepared"]:
        row = item["row"]
        root, condition = (
            (cc.artifact_dir, "contract_last")
            if row["branch"] == "copy"
            else (rc.artifact_dir, "quoted")
        )
        for arm in source.arms:
            p = Path(root) / "attempt" / f"{arm}-{condition}-{row['id']}.json"
            record = json.loads((REPO_ROOT / p).read_text())
            if record["row"] != row:
                raise ValueError("trajectory row changed")
            trajectories.append(
                dict(
                    arm=arm,
                    id=row["id"],
                    path=str(p),
                    sha256=old.sha(REPO_ROOT / p),
                    ids=record["ids"],
                )
            )
    return source, rc, manifest, trajectories


def tokenizer(source: old.PanelConfig) -> Any:
    """Load only the existing pinned tokenizer, without any model or download."""
    from transformers import AutoTokenizer

    mc = old.models(source)["base"]
    return AutoTokenizer.from_pretrained(mc.hf_id, revision=mc.revision, local_files_only=True)


def build_manifest(path: Path, c: ContentConfig) -> dict:
    """Return deterministic model-free exact token boundaries, resource and provenance pins."""
    source, rc, m, trajectories = inputs(c)
    if (
        source.arms != ["base", "wild_free", "wild_bench"]
        or source.device != "mps"
        or (source.dtype != "bfloat16" or source.adapter_seed != 0)
    ):
        raise ValueError("registered family/device changed")
    for name, digest in m["files"].items():
        if old.sha(Path(name)) != digest:
            raise ValueError("local identity changed")
    for name, version in m["versions"].items():
        if importlib.metadata.version(name) != version:
            raise ValueError("runtime changed")
    tok = tokenizer(source)
    if (
        tok.eos_token_id != c.eos_token_id
        or tok.encode("\n", add_special_tokens=False) != [c.newline_token_id]
        or rc.eos_token_id != c.eos_token_id
    ):
        raise ValueError("EOS/newline differs")
    expected = dict(
        digit=[q.quoted_gold(str(n)) for n in source.development_numbers],
        word=[q.quoted_gold(w) for w in source.words],
        copy=[q.quoted_gold(w) for w in source.words],
    )
    if c.candidates != expected:
        raise ValueError("fixed complete alternatives changed")
    prepared = []
    for item in m["prepared"]:
        row = item["row"]
        options = []
        for text in c.candidates[row["branch"]]:
            p, ids = assay.continuation_ids(tok, item["prompt"], text)
            if (
                p != item["prompt_ids"]
                or len(ids) != c.candidate_tokens
                or (len(p) + len(ids) > c.max_tokens)
            ):
                raise ValueError("infeasible canonical boundary/length")
            options.append(dict(text=text, ids=ids))
        prepared.append(
            dict(row=row, prompt=item["prompt"], prompt_ids=item["prompt_ids"], options=options)
        )
    if len(prepared) != 24 or len(trajectories) != 72:
        raise ValueError("fixed schedule differs")
    for t in trajectories:
        record = json.loads((REPO_ROOT / t["path"]).read_text())
        r.audit([record], tok, rc)
        item = next(x for x in prepared if x["row"]["id"] == t["id"])
        if not t["ids"] or len(item["prompt_ids"]) + len(t["ids"]) > c.max_tokens:
            raise ValueError("saved trajectory token ceiling")
        gold = q.quoted_gold(item["row"]["gold"])
        t["closed_gold_boundaries"] = [
            i
            for i in range(1, len(t["ids"]) + 1)
            if tok.decode(t["ids"][:i], skip_special_tokens=False) == gold
        ]
    cc = cl.load(REPO_ROOT / c.source_config)
    source_path = REPO_ROOT / cc.artifact_dir / "prepared.json"
    return dict(
        config_sha256=old.sha(path),
        source_manifest_sha256=old.sha(source_path),
        prepared=prepared,
        trajectories=trajectories,
        files=m["files"],
        versions=m["versions"],
        sequences=648,
        models={a: dataclasses.asdict(mc) for a, mc in old.models(source).items()},
        source_terminal_sha256=old.sha(
            REPO_ROOT / "experiments" / cc.experiment / "results/terminal.json"
        ),
    )


def prepare(path: Path) -> None:
    """Pin one model-free manifest and compact preflight before review and neural scores."""
    c = load(path)
    m = build_manifest(path, c)
    directory = REPO_ROOT / c.artifact_dir
    results = REPO_ROOT / "experiments" / c.experiment / "results"
    directory.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    r.write_new(directory / "prepared.json", m)
    r.write_new(
        results / "preparation.json",
        dict(
            manifest_sha256=old.sha(directory / "prepared.json"),
            historical_reproduced=[f"EXP-{n:03d}" for n in range(40, 46)],
            candidate_sequences=576,
            saved_trajectory_sequences=72,
            total_sequences=648,
            model_bytes=sum(Path(p).stat().st_size for p in m["files"]),
            versions=m["versions"],
            prompt_lengths={
                k: sorted({len(x["prompt_ids"]) for x in m["prepared"] if x["row"]["branch"] == k})
                for k in c.candidates
            },
            canonical_token_lengths=[c.candidate_tokens],
            max_total_tokens=max(
                len(x["prompt_ids"])
                + max(
                    c.candidate_tokens,
                    max(len(t["ids"]) for t in m["trajectories"] if t["id"] == x["row"]["id"]),
                )
                for x in m["prepared"]
            ),
            length_only_gold_vs_wrong_auc=0.5,
            limits="Every canonical answer has three tokens; exact prompts shared by checkpoints.",
        ),
    )


def ranking(scores: list[float], gold: int) -> dict:
    """Return gold-versus-best-wrong margin and unique top correctness; exact ties fail."""
    if len(scores) != 8 or not np.isfinite(scores).all() or not 0 <= gold < 8:
        raise ValueError("invalid eight-candidate score vector")
    margin = scores[gold] - max(x for i, x in enumerate(scores) if i != gold)
    return dict(margin=margin, correct=margin > 0)


def validate_trace(trace: dict, prompt_ids: list[int], ids: list[int]) -> list[int]:
    """Validate saved causal positions/sums/finite evidence; return greedy mismatch positions."""
    steps = trace["steps"]
    if (
        len(steps) != len(ids) + 1
        or steps[-1]["observed_id"] is not None
        or (steps[-1]["observed_logp"] is not None)
    ):
        raise ValueError("invalid trace length/final position")
    for i, step in enumerate(steps):
        if step["position"] != len(prompt_ids) - 1 + i or (
            i < len(ids) and step["observed_id"] != ids[i]
        ):
            raise ValueError("trace causal position/ids differ")
        for key in ("top_logp", "eos_logp", "newline_logp", "observed_logp"):
            if step[key] is not None and (not np.isfinite(step[key]) or step[key] > 0):
                raise ValueError("invalid token log probability")
        if not np.isfinite(step["top_margin"]) or step["top_margin"] < 0:
            raise ValueError("invalid top margin")
    score = sum(x["observed_logp"] for x in steps[:-1])
    if trace["S"] != score or trace["S_end"] != score + steps[-1]["eos_logp"]:
        raise ValueError("sequence sums differ")
    return [i for i, s in enumerate(steps[:-1]) if s["top_id"] != s["observed_id"]]


def summarize(records: list[dict], m: dict, c: ContentConfig, source: old.PanelConfig) -> dict:
    """Reconstruct the entire paired finite-parent profile, requiring every scheduled sequence."""
    expected = {}
    for arm in source.arms:
        for item in m["prepared"]:
            for i in range(8):
                expected[(arm, item["row"]["id"], "candidate", i)] = item["options"][i]["ids"]
            t = next(
                t for t in m["trajectories"] if t["arm"] == arm and t["id"] == item["row"]["id"]
            )
            expected[(arm, item["row"]["id"], "replay", -1)] = t["ids"]
    keyed = {}
    for rec in records:
        key = (rec["arm"], rec["id"], rec["kind"], rec["option"])
        if key not in expected or key in keyed or rec["ids"] != expected[key]:
            raise ValueError("changed/duplicate/unknown sequence identity")
        item = next(x for x in m["prepared"] if x["row"]["id"] == rec["id"])
        mismatch = validate_trace(rec["trace"], item["prompt_ids"], rec["ids"])
        if rec["kind"] == "replay" and mismatch:
            raise ValueError("saved greedy replay discrepancy")
        keyed[key] = rec
    if keyed.keys() != expected.keys():
        raise ValueError("incomplete sequence profile")
    models = {}
    for arm in source.arms:
        cells = {}
        for kind in c.candidates:
            parents = sorted(
                [x for x in m["prepared"] if x["row"]["branch"] == kind],
                key=lambda x: x["row"]["parent"],
            )
            values = {"S": [], "S_end": []}
            detail = []
            for item in parents:
                row = item["row"]
                gold = c.candidates[kind].index(q.quoted_gold(row["gold"]))
                vectors = {
                    metric: [
                        keyed[arm, row["id"], "candidate", i]["trace"][metric] for i in range(8)
                    ]
                    for metric in values
                }
                ranks = {metric: ranking(vector, gold) for metric, vector in vectors.items()}
                for metric in values:
                    values[metric].append(float(ranks[metric]["correct"]))
                detail.append(
                    dict(
                        parent=row["parent"], id=row["id"], gold=gold, vectors=vectors, ranks=ranks
                    )
                )
            if [x["row"]["parent"] for x in parents] != source.development_numbers:
                raise ValueError("paired parent set differs")
            cells[kind] = dict(
                n=8,
                parents=detail,
                metrics={
                    metric: dict(
                        correct=int(sum(v)),
                        accuracy=old.interval(v, source.bootstrap_seed, source.bootstrap_draws),
                    )
                    for metric, v in values.items()
                },
                paired_end_minus_content=old.interval(
                    [b - a for a, b in zip(values["S"], values["S_end"], strict=True)],
                    source.bootstrap_seed,
                    source.bootstrap_draws,
                ),
            )
        models[arm] = cells
    profiles = {}
    for metric in ("S", "S_end"):
        passes = {
            a: all(
                models[a][k]["metrics"][metric]["correct"] >= c.min_correct for k in c.candidates
            )
            for a in source.arms
        }
        profiles[metric] = dict(
            passes=passes,
            decision="common-rank-feasible"
            if all(passes.values())
            else "conditional-rank-feasibility"
            if any(passes.values())
            else "no-rank-feasibility",
        )
    return dict(
        models=models, profiles=profiles, sequences=len(records), independent_validation=False
    )


def _paths(c):
    return REPO_ROOT / c.artifact_dir, REPO_ROOT / "experiments" / c.experiment / "results"


def run(path: Path) -> None:
    """Execute once; admission, durable per-sequence intents, no-retry and absolute deadline."""
    started = time.monotonic()
    c = load(path)
    directory, results = _paths(c)
    if (
        any((results / n).exists() for n in ("terminal.json", "terminal-stop.json"))
        or (directory / "attempt").exists()
    ):
        raise ValueError("retry forbidden")
    records = []
    count = 0

    def guard():
        size = sum(
            p.stat().st_size
            for root in (directory, results)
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
            if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip() or (
                subprocess.check_output(
                    ["git", "diff", review["head"], "--", "src", "scripts", "configs", "tests"],
                    text=True,
                )
            ):
                raise ValueError("unreviewed source/tree")
            receipt = json.loads((results / "preparation.json").read_text())
            if old.sha(directory / "prepared.json") != receipt["manifest_sha256"]:
                raise ValueError("manifest changed")
            m = json.loads((directory / "prepared.json").read_text())
            if build_manifest(path, c) != m:
                raise ValueError("prospective pins differ")
            source, _, _, _ = inputs(c)
            guard()
            import torch
            from transformers import AutoModelForCausalLM

            from evalaware.activations.extract import merge_adapter

            if not torch.backends.mps.is_available():
                raise RuntimeError("MPS unavailable; no fallback")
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
                for item in m["prepared"]:
                    row = item["row"]
                    t = next(
                        t for t in m["trajectories"] if t["arm"] == arm and t["id"] == row["id"]
                    )
                    jobs = [("candidate", i, o["ids"]) for i, o in enumerate(item["options"])]
                    jobs.append(("replay", -1, t["ids"]))
                    for kind, option, ids in jobs:
                        guard()
                        if count >= c.max_sequences:
                            raise RuntimeError("sequence evaluation cap")
                        key = f"{arm}-{row['id']}-{kind}-{option}"
                        intent = dict(
                            arm=arm,
                            id=row["id"],
                            kind=kind,
                            option=option,
                            ids=ids,
                            prompt_ids=item["prompt_ids"],
                        )
                        r.write_new(attempt / (key + ".intent.json"), intent)
                        count += 1
                        trace = assay.sequence_trace(
                            model,
                            item["prompt_ids"],
                            ids,
                            eos_id=c.eos_token_id,
                            newline_id=c.newline_token_id,
                            device=source.device,
                            max_tokens=c.max_tokens,
                        )
                        record = dict(
                            arm=arm, id=row["id"], kind=kind, option=option, ids=ids, trace=trace
                        )
                        if kind == "replay":
                            record["source_path"] = t["path"]
                            record["closed_gold_boundaries"] = t["closed_gold_boundaries"]
                        r.write_new(attempt / (key + ".json"), record)
                        records.append(record)
                        if kind == "replay" and any(
                            s["top_id"] != s["observed_id"] for s in trace["steps"][:-1]
                        ):
                            raise ValueError("saved greedy replay discrepancy")
                    print(
                        json.dumps(
                            dict(
                                arm=arm,
                                parent=row["parent"],
                                operation=row["branch"],
                                sequences=count,
                                elapsed=time.monotonic() - started,
                            )
                        ),
                        flush=True,
                    )
                del model
                gc.collect()
                torch.mps.empty_cache()
            summary = summarize(records, m, c, source)
            size = guard()
            terminal = dict(
                decision=summary["profiles"]["S"]["decision"],
                summary=summary,
                sequences=count,
                elapsed_seconds=time.monotonic() - started,
                artifact_bytes=size,
                commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            )
            old.publish_terminal(
                directory / "terminal-pending.json", results / "terminal.json", terminal
            )
            guard()
    except Exception as error:
        output_paths = sorted(
            p for p in (directory / "attempt").glob("*.json") if not p.name.endswith(".intent.json")
        )
        intent_paths = list((directory / "attempt").glob("*.intent.json"))
        old.publish_terminal(
            directory / "terminal-stop-pending.json",
            results / "terminal-stop.json",
            dict(
                decision="technical-stop",
                error=f"{type(error).__name__}: {error}",
                attempted_sequences=max(count, len(intent_paths)),
                saved_sequences=len(records),
                saved_output_files=[p.name for p in output_paths],
                elapsed_seconds=time.monotonic() - started,
                precedence="Stop overrides complete terminal; no substantive branch or retry.",
                limits="Native calls can delay signals; emergency receipt may follow deadline. "
                "File counts do not certify complete JSON or valid scores.",
            ),
        )
        raise


def reproduce(path: Path) -> dict:
    """Reproduce all historical summaries then the entire saved profile or finite stop; no model."""
    c = load(path)
    directory, results = _paths(c)
    m = json.loads((directory / "prepared.json").read_text())
    if build_manifest(path, c) != m:
        raise ValueError("reproduction pins differ")
    source, _, _, _ = inputs(c)
    stop = results / "terminal-stop.json"
    records, incomplete = [], []
    for p in sorted((directory / "attempt").glob("*.json")):
        if p.name.endswith(".intent.json"):
            continue
        try:
            records.append(json.loads(p.read_text()))
        except (json.JSONDecodeError, UnicodeDecodeError):
            if not stop.exists():
                raise
            incomplete.append(p.name)
    intents = sorted((directory / "attempt").glob("*.intent.json"))
    if len(intents) > c.max_sequences or len(records) > len(intents):
        raise ValueError("attempt budget/inventory differs")
    for rec in records:
        key = f"{rec['arm']}-{rec['id']}-{rec['kind']}-{rec['option']}"
        intent = json.loads((directory / "attempt" / (key + ".intent.json")).read_text())
        item = next(x for x in m["prepared"] if x["row"]["id"] == rec["id"])
        if rec["kind"] == "candidate" and 0 <= rec["option"] < 8:
            expected_ids = item["options"][rec["option"]]["ids"]
        elif rec["kind"] == "replay" and rec["option"] == -1:
            trajectory = next(
                t for t in m["trajectories"] if t["arm"] == rec["arm"] and t["id"] == rec["id"]
            )
            expected_ids = trajectory["ids"]
            if (
                rec["source_path"] != trajectory["path"]
                or rec["closed_gold_boundaries"] != trajectory["closed_gold_boundaries"]
            ):
                raise ValueError("saved trajectory provenance differs")
        else:
            raise ValueError("unregistered sequence kind/option")
        if rec["ids"] != expected_ids:
            raise ValueError("saved sequence ids differ")
        validate_trace(rec["trace"], item["prompt_ids"], rec["ids"])
        if intent != dict(
            arm=rec["arm"],
            id=rec["id"],
            kind=rec["kind"],
            option=rec["option"],
            ids=rec["ids"],
            prompt_ids=item["prompt_ids"],
        ):
            raise ValueError("intent identity differs")
    terminal = json.loads((stop if stop.exists() else results / "terminal.json").read_text())
    if stop.exists():
        output_files = sorted(
            p.name
            for p in (directory / "attempt").glob("*.json")
            if not p.name.endswith(".intent.json")
        )
        if (
            terminal["attempted_sequences"] != len(intents)
            or terminal["saved_output_files"] != output_files
            or terminal["saved_sequences"] > len(records)
        ):
            raise ValueError("stop counts differ")
    elif summarize(records, m, c, source) != terminal["summary"] or len(intents) != 648:
        raise ValueError("complete profile reproduction differs")
    report = dict(
        exact_reconstruction=True,
        decision=terminal["decision"],
        terminal_sha256=old.sha(stop if stop.exists() else results / "terminal.json"),
        artifacts_sha256={
            str(p.relative_to(REPO_ROOT)): old.sha(p)
            for p in sorted(directory.rglob("*"))
            if p.is_file()
        },
        attempted_sequences=len(intents),
        saved_sequences=len(records),
        incomplete_output_files=incomplete,
    )
    r.write_new(results / "reproduction.json", report)
    return report

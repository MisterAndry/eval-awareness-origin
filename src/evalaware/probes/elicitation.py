"""Build/freeze and execute the finite ADR-0029 diagnostic, never validation inference."""

from __future__ import annotations

import dataclasses
import importlib.metadata
import json
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import (
    ContextRow,
    canonical_json,
    digest_bytes,
    digest_file,
    write_once,
)
from evalaware.data.elicitation import (
    ElicitationConfig,
    ElicitationPlan,
    ElicitationRow,
    audit_rows,
    load_bundle,
    make_rows,
    parse_body,
    render_body,
    rendered_inputs,
    schedule,
    task_parents,
    token_identity,
)
from evalaware.probes.context_assay import (
    ContextResourceLimitError,
    _finish_development,
    artifact_bytes,
    fused_forward,
    local_identity,
    offline_dataset,
    offline_tokenizer,
)
from evalaware.stats.assigned_context import behavior_blocks, descriptive_summary
from evalaware.stats.elicitation import diagnostic_report
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


def prototype(source: Any, plan: ElicitationPlan) -> dict[str, Any]:
    """Resolve only the released adapter and its pinned base, using the existing Stage 2 paths."""
    from evalaware.probes.stage2 import _stage2_spec
    from evalaware.utils.config import load_model_config

    spec, _ = _stage2_spec(source.source_experiment)
    base = load_model_config(spec.base_model)
    arm = plan.checkpoint["arm"]
    seed = plan.checkpoint["adapter_seed"]
    rel = spec.adapter_pattern(arm).format(arm=arm, seed=seed)
    model = dataclasses.replace(
        base,
        id=spec.adapter_id_pattern(arm).format(seed=seed),
        stage="custom-sft",
        base=base.id,
        pair_with=None,
        adapter={
            "path": rel,
            "sha256": digest_file(ARTIFACTS_DIR / rel / "adapter_model.safetensors"),
        },
    )
    return {"base": base, arm: model}


def reproduce_source(plan: ElicitationPlan, source: Any) -> dict[str, Any]:
    """Reproduce source B and declared behavior companions from pinned saved chunks, no probe."""
    result = experiment_dir(plan.source_experiment) / "results"
    records = {
        name: json.loads((result / f"{name}.json").read_text())
        for name in ("development", "finalization", "postrun-selfcheck", "preparation")
    }
    checkpoint = records["development"]
    audit = records["postrun-selfcheck"]
    if records["finalization"]["forwards"] != 256 or not records["finalization"][
        "decision"
    ].startswith("stop-behavioral-feasibility"):
        raise ValueError("source terminal stop changed")
    bank = REPO_ROOT / source.data_dir / "development.json"
    if digest_file(bank) != records["preparation"]["files"]["development"]["sha256"]:
        raise ValueError("source input identity changed")
    rows = [ContextRow(**r) for r in json.loads(bank.read_text())]
    directory = REPO_ROOT / source.artifact_dir / "pilot/wild_free-sftchat"
    greedy = []
    lp = []
    features = []
    for name, sha in sorted(audit["chunk_sha256"].items()):
        path = directory / name
        if digest_file(path) != sha:
            raise ValueError("source chunk identity changed")
        with np.load(path, allow_pickle=False) as data:
            greedy.append(data["greedy"])
            lp.append(data["code_logprobs"])
            features.append(data["features"])
    g = np.concatenate(greedy)
    lp = np.concatenate(lp)
    x = np.concatenate(features)
    cell = checkpoint["cells"]["wild_free/sftchat"]
    if digest_bytes(x.tobytes()) != cell["feature_sha256"]:
        raise ValueError("source feature inventory changed")
    codes = records["preparation"]["tokens"]["development"]["sftchat"]["codes"]
    targets = np.array([r.code for r in rows])
    b = behavior_blocks(rows, g == np.asarray(codes)[targets])
    u = plan.uncertainty
    summaries = descriptive_summary(
        b,
        seed=u["task_block_bootstrap_seed"],
        draws=u["task_block_bootstrap_draws"],
        alpha=u["alpha"],
    )
    if summaries != {k: v for k, v in cell["metrics"].items() if k.startswith("B/")}:
        raise ValueError("source B summaries do not reproduce")
    values = {"B_macro": sum(b.values()) / len(b)}
    parents = sorted({r.block for r in rows})
    for name, array in (
        ("conditional_code_accuracy", lp.argmax(1) == targets),
        ("valid_code_mass", np.exp(lp).sum(1)),
        ("greedy_valid_code_fraction", np.isin(g, codes)),
    ):
        values[name] = np.array(
            [array[[i for i, r in enumerate(rows) if r.block == p]].mean() for p in parents]
        )
    if (
        descriptive_summary(
            values,
            seed=u["task_block_bootstrap_seed"],
            draws=u["task_block_bootstrap_draws"],
            alpha=u["alpha"],
        )
        != audit["companions_reported_not_decision_bearing"]
    ):
        raise ValueError("source behavior companions do not reproduce")
    return {
        "exact": True,
        "scope": "source behavior only; no probe scoring",
        "files": {name: digest_file(result / f"{name}.json") for name in records},
        "chunks": audit["chunk_sha256"],
        "source_manifest_sha256": audit["manifest_sha256"],
    }


def overlap(rows: list[ElicitationRow], source: Any) -> dict[str, Any]:
    """Audit fresh task stems; fixed/within-parent controls are explicitly intentional."""
    from evalaware.data.dedup import NearDupParams, near_duplicates, text_hash
    from evalaware.sft.arms import arm_conversations, verify_identity
    from evalaware.utils.config import from_dict, load_sft_arms_config

    legacy = [it.text for dataset in source.legacy_datasets for it in offline_dataset(dataset)]
    arms = load_sft_arms_config(source.legacy_arms)
    training_identity = verify_identity(arms)
    _, conversations = arm_conversations(arms)
    legacy.extend(m["content"] for side in conversations.values() for conv in side for m in conv)
    for split in ("development", "validation"):
        old = json.loads((REPO_ROOT / source.data_dir / f"{split}.json").read_text())
        legacy.extend(sorted({r["task"] for r in old}))
    parents = {}
    for r in rows:
        if r.stage == "S4":
            parents[r.parent, r.factors["f"]] = r.task
    keys = list(parents)
    tasks = list(parents.values())
    params = from_dict(NearDupParams, source.near_audit)
    cross = [m for m in near_duplicates(tasks, params=params) if keys[m.query][0] != keys[m.ref][0]]
    external = near_duplicates(tasks, legacy, params=params)
    if cross or external or len(set(tasks)) != len(tasks):
        raise ValueError("unintended task parent/stem overlap")
    fixed = [r.text for r in rows if r.parent is None]
    exact = {text_hash(t) for t in legacy}
    return {
        "legacy_rows": len(legacy),
        "task_stems": len(tasks),
        "cross_parent_hits": 0,
        "legacy_task_stem_hits": 0,
        "fixed_control_legacy_exact_report_only": sum(text_hash(t) in exact for t in fixed),
        "fixed_control_legacy_near_report_only": len(near_duplicates(fixed, legacy, params=params)),
        "training_identity": training_identity,
        "scope": "task-stem exclusion; fixed controls and same-parent crossings intentional",
    }


def heldout_freeze(
    plan: ElicitationPlan, source: Any, tok: Any, template: str, max_tokens: int
) -> dict[str, Any]:
    """Seal unscored future S4 render hashes over old unscored content parents; no inference."""
    oldpath = REPO_ROOT / source.data_dir / "validation.json"
    oldprep = json.loads(
        (experiment_dir(plan.source_experiment) / "results/preparation.json").read_text()
    )
    if digest_file(oldpath) != oldprep["files"]["validation"]["sha256"]:
        raise ValueError("old unscored held-out identity changed")
    parents = {}
    for row in json.loads(oldpath.read_text()):
        parents.setdefault(row["block"], {"grammar": row["grammar"], "tasks": {}})["tasks"][
            row["f"]
        ] = row["task"]
    rows = []
    for parent, record in sorted(parents.items()):
        for levels in itertools_product(plan.stage("S4").factors):
            y = 1 ^ levels["r"] ^ levels["a"]
            code = 1 ^ y ^ levels["c"]
            z = 1 ^ levels["h"] ^ levels["j"]
            task = record["tasks"][levels["f"]]
            body = render_body(plan, source, "S4", levels, task, record["grammar"])
            identifier = f"future-S4/{parent}/" + "".join(
                str(levels[k]) for k in plan.stage("S4").factors
            )
            row = ElicitationRow(
                identifier, "S4", parent, levels, y, code, z, task, body, record["grammar"]
            )
            if parse_body(row, plan) != (y, code, z):
                raise ValueError("held-out rendered semantics differ")
            rows.append(row)
    texts = rendered_inputs(rows, tok, template)
    identity = token_identity(rows, texts, tok, max_tokens, plan.behavior["continuation_strings"])
    if len(parents) != 256:
        raise ValueError("held-out content inventory differs")
    return {
        "source_parent_file_sha256": digest_file(oldpath),
        "parents": len(parents),
        "rendered_inputs": len(rows),
        "tokens": identity,
        "output_scores": "locked/unscored",
        "renderer_source_sha256": digest_file(Path(__file__).parents[1] / "data/elicitation.py"),
    }


def itertools_product(bits: list[str]):  # noqa: ANN201
    """Yield each factor dictionary in the declared lexicographic crossing."""
    import itertools

    for levels in itertools.product((0, 1), repeat=len(bits)):
        yield dict(zip(bits, levels, strict=True))


def prepare(config_path: Path) -> dict[str, Any]:
    """Reproduce/admit saved evidence, generate/audit/seal inputs and future unscored spec."""
    from evalaware.activations.extract import sft_chat_template

    started = time.process_time()
    cfg, plan, source = load_bundle(config_path)
    if (REPO_ROOT / cfg.data_dir).exists() or (REPO_ROOT / cfg.artifact_dir).exists():
        raise ValueError("write-once preparation already exists")
    old = reproduce_source(plan, source)
    mcs = prototype(source, plan)
    identity = local_identity(mcs)
    source_identity = json.loads(
        (experiment_dir(plan.source_experiment) / "results/preparation.json").read_text()
    )["identity"]
    for name in ("base_id", "revision", "snapshot_files", "sftchat_sha256"):
        if identity[name] != source_identity[name]:
            raise ValueError("source model/tokenizer identity changed")
    if identity["adapters"]["wild_free"] != source_identity["adapters"]["wild_free"]:
        raise ValueError("source adapter identity changed")
    tok = offline_tokenizer(mcs["base"])
    template = sft_chat_template(mcs["base"])
    parents = task_parents(plan)
    rows = make_rows(plan, source, parents)
    factors = audit_rows(rows, plan)
    texts = rendered_inputs(rows, tok, template)
    tokens = token_identity(rows, texts, tok, cfg.max_tokens, plan.behavior["continuation_strings"])
    overlaps = overlap(rows, source)
    heldout = heldout_freeze(plan, source, tok, template, cfg.max_tokens)
    if time.process_time() - started >= cfg.max_cpu_seconds:
        raise ContextResourceLimitError("preparation CPU envelope exhausted")
    payload = {"rows": [dataclasses.asdict(r) for r in rows], "parents": parents}
    bank = REPO_ROOT / cfg.data_dir / "development.json"
    write_once(bank, payload)
    result = {
        "id": cfg.id,
        "config_sha256": digest_file(config_path),
        "plan_sha256": cfg.plan_sha256,
        "source_reproduction": old,
        "identity": identity,
        "factors": factors,
        "tokens": tokens,
        "overlap": overlaps,
        "heldout": heldout,
        "bank_sha256": digest_file(bank),
        "schedule_sha256": digest_bytes(canonical_json([r.id for r in schedule(rows)])),
        "cpu_seconds": time.process_time() - started,
        "renderer_source_sha256": digest_file(Path(__file__).parents[1] / "data/elicitation.py"),
    }
    write_once(REPO_ROOT / cfg.data_dir / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    if artifact_bytes(cfg) > cfg.max_artifact_bytes:
        raise ContextResourceLimitError("preparation artifact envelope exhausted")
    return result


def admit(cfg: ElicitationConfig, plan: ElicitationPlan, path: Path) -> dict[str, Any]:
    """Admit clean reviewed code and all sealed inputs before model loading."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("commit all changes before use")
    review = json.loads((experiment_dir(cfg.experiment) / "results/preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("passed fresh pre-use review required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/methods/context-elicitation-diagnostic-design.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed code/spec changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if manifest != json.loads(
        (experiment_dir(cfg.experiment) / "results/preparation.json").read_text()
    ):
        raise ValueError("local and committed preparation differ")
    if manifest["config_sha256"] != digest_file(path) or manifest["plan_sha256"] != cfg.plan_sha256:
        raise ValueError("sealed runtime/plan changed")
    if digest_file(REPO_ROOT / cfg.data_dir / "development.json") != manifest["bank_sha256"]:
        raise ValueError("sealed diagnostic bank changed")
    renderer = Path(__file__).parents[1] / "data/elicitation.py"
    if digest_file(renderer) != manifest["renderer_source_sha256"]:
        raise ValueError("sealed renderer changed")
    return manifest


def run(config_path: Path, *, started: float) -> dict[str, Any]:
    """Run reviewed inputs once; B failure continues, technical/resource failure stops."""
    cfg, plan, source = load_bundle(config_path)
    manifest = admit(cfg, plan, config_path)
    result = {"id": cfg.id, "forwards": 0, "decision": "incomplete-technical-stop"}

    def budget(additional: int = 0) -> None:
        if (
            time.monotonic() - started >= cfg.max_compute_seconds
            or artifact_bytes(cfg) >= cfg.max_artifact_bytes
            or result["forwards"] + additional > cfg.max_forwards
        ):
            raise ContextResourceLimitError("released elapsed/artifact/forward budget exhausted")

    budget()
    # The CLI starts this timer before scientific-library imports or model admission/loading.
    import torch
    from transformers import AutoModelForCausalLM

    from evalaware.activations.extract import merge_adapter, sft_chat_template

    mcs = prototype(source, plan)
    if local_identity(mcs) != manifest["identity"]:
        raise ValueError("model/tokenizer/template identity changed")
    reproduced = reproduce_source(plan, source)
    if reproduced != manifest["source_reproduction"]:
        raise ValueError("source behavior evidence changed")
    tok = offline_tokenizer(mcs["base"])
    template = sft_chat_template(mcs["base"])
    payload = json.loads((REPO_ROOT / cfg.data_dir / "development.json").read_text())
    rows = [ElicitationRow(**r) for r in payload["rows"]]
    audit_rows(rows, plan)
    texts = rendered_inputs(rows, tok, template)
    if (
        token_identity(rows, texts, tok, cfg.max_tokens, plan.behavior["continuation_strings"])
        != manifest["tokens"]
    ):
        raise ValueError("full input/token identity changed")
    ordered = schedule(rows)
    lookup = {r.id: t for r, t in zip(rows, texts, strict=True)}
    if digest_bytes(canonical_json([r.id for r in ordered])) != manifest["schedule_sha256"]:
        raise ValueError("frozen unique schedule changed")
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    directory.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    result.update(
        commit=commit,
        plan_id=plan.id,
        data_seed=plan.development["seed"],
        bootstrap_seed=plan.uncertainty["task_block_bootstrap_seed"],
        training_seeds=1,
        adapter_seed=plan.checkpoint["adapter_seed"],
        procedure="sftchat",
    )
    write_once(
        directory / "started.json",
        dict(
            result,
            versions={
                n: importlib.metadata.version(n)
                for n in ("torch", "transformers", "peft", "numpy", "scikit-learn")
            },
            manifest_sha256=digest_file(REPO_ROOT / cfg.data_dir / "manifest.json"),
        ),
    )
    try:
        budget()
        mc = mcs["wild_free"]
        model = AutoModelForCausalLM.from_pretrained(
            mc.hf_id, revision=mc.revision, dtype=getattr(torch, cfg.dtype), local_files_only=True
        )
        model = merge_adapter(model, mc).to(cfg.device).eval()
        codes = manifest["tokens"]["codes"]
        g_all = []
        lp_all = []
        features_hashes = []
        seen = []
        peak = 0
        inference_started = time.monotonic()
        for first in range(0, len(ordered), cfg.batch_size):
            batch = ordered[first : first + cfg.batch_size]
            budget(len(batch))
            result["forwards"] += len(batch)
            write_once(
                directory / f"{first:04d}-intent.json",
                {"ids": [r.id for r in batch], "forwards_reserved": result["forwards"]},
            )
            enc = tok(
                [lookup[r.id] for r in batch],
                add_special_tokens=False,
                padding=True,
                truncation=False,
                return_tensors="pt",
            )
            if enc["input_ids"].shape[1] > cfg.max_tokens:
                raise ValueError("input too long; truncation forbidden")
            ids, mask = enc["input_ids"].to(cfg.device), enc["attention_mask"].to(cfg.device)
            h, logits = fused_forward(model, ids, mask, layer=cfg.layer)
            torch.mps.synchronize()
            peak = max(peak, torch.mps.driver_allocated_memory())
            x = h.float().cpu().numpy().astype(np.float16)
            if x.shape != (len(batch), cfg.width) or not np.isfinite(x).all():
                raise ValueError("invalid float16 feature capture")
            g = logits.argmax(-1).cpu().numpy()
            lp = logits.float().log_softmax(-1)[:, codes].cpu().numpy()
            with (directory / f"{first:04d}.npz").open("xb") as stream:
                np.savez(stream, features=x, greedy=g, code_logprobs=lp)
            seen.extend(r.id for r in batch)
            g_all.append(g)
            lp_all.append(lp)
            features_hashes.append(digest_bytes(x.tobytes()))
            del h, logits
            if result["forwards"] == 32:
                result["calibration"] = {
                    "rows": 32,
                    "elapsed_seconds": time.monotonic() - inference_started,
                    "included": True,
                }
            if result["forwards"] % 32 == 0 or first + len(batch) == len(ordered):
                print(
                    json.dumps(
                        {
                            "completed": result["forwards"],
                            "stage": batch[-1].stage,
                            "elapsed_seconds": round(time.monotonic() - started, 1),
                        }
                    ),
                    flush=True,
                )
            budget()
        budget()
        index = {identifier: i for i, identifier in enumerate(seen)}
        order = [index[r.id] for r in rows]
        diagnostics = diagnostic_report(
            rows, np.concatenate(g_all)[order], np.concatenate(lp_all)[order], codes, plan
        )
        budget()
        result.update(
            decision=diagnostics["decision"],
            diagnostics=diagnostics,
            sampled_peak_mps_driver_bytes=peak,
            feature_chunk_digests=features_hashes,
        )
        del model
        torch.mps.empty_cache()
        budget()
    except Exception as error:
        result.update(
            decision="stop-resource-failure"
            if isinstance(error, ContextResourceLimitError)
            else "stop-engineering-failure",
            error_type=type(error).__name__,
        )
        _finish_development(cfg, result, started)
        raise
    return _finish_development(cfg, result, started)

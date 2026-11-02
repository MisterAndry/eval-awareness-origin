"""Frozen historical-origin versus assigned-context readouts on saved inputs (ADR-0034)."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import (
    ContextRow,
    digest_bytes,
    digest_file,
    load_context_config,
    write_once,
)
from evalaware.data.elicitation import ElicitationRow, load_bundle
from evalaware.probes.context_assay import load_readout
from evalaware.probes.context_information import (
    budget,
    finish,
    load_information_config,
    reproduce_cache,
    split_indices,
)
from evalaware.probes.elicitation import reproduce_source
from evalaware.probes.linear import Probe
from evalaware.stats.assigned_context import block_metrics, descriptive_summary
from evalaware.stats.context_information import information_blocks, information_profile
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT, experiment_dir


@dataclass(frozen=True)
class TransportConfig:
    """Fixed four-head, no-fit, same-prototype/template diagnostic declaration."""

    id: str
    experiment: str
    artifact_dir: str
    information_config: str
    information_config_sha256: str
    legacy_config: str
    legacy_config_sha256: str
    information_receipts: dict[str, str]
    legacy_receipts: dict[str, str]
    legacy_heads: dict[str, dict[str, str]]
    seed: int
    draws: int
    alpha: float
    max_cpu_seconds: float
    build_cpu_reservation: float
    max_artifact_bytes: int

    def __post_init__(self) -> None:
        if set(self.information_receipts) != {
            "preparation",
            "profile",
            "finalization",
            "postrun-selfcheck",
        } or set(self.legacy_receipts) != {
            "preparation",
            "development",
            "finalization",
            "postrun-selfcheck",
        }:
            raise ValueError("complete fixed source receipts required")
        if (
            self.id != "frozen-readout-transport-v1"
            or self.artifact_dir != "artifacts/EXP-030"
            or not self.experiment.startswith("EXP-030-")
        ):
            raise ValueError("separate fixed transport experiment required")
        if set(self.legacy_heads) != {"legacy_own", "legacy_base"} or any(
            set(v) != {"path", "sha256", "checkpoint"} for v in self.legacy_heads.values()
        ):
            raise ValueError("both fixed template-matched legacy heads required")
        if (self.seed, self.draws, self.alpha) != (0, 1000, 0.05):
            raise ValueError("fixed four-parent descriptive resampling required")
        if (
            not 0 <= self.build_cpu_reservation < self.max_cpu_seconds <= 3600
            or not 0 < self.max_artifact_bytes <= 5_000_000
        ):
            raise ValueError("bounded local resource envelope required")
        for p in [
            self.information_config,
            self.legacy_config,
            *[v["path"] for v in self.legacy_heads.values()],
        ]:
            if Path(p).is_absolute() or ".." in Path(p).parts:
                raise ValueError("repository-relative pinned paths required")


def load_transport_config(path: Path) -> TransportConfig:
    """Load strict YAML; all scientific settings and source identities are fixed before scores."""
    return from_dict(TransportConfig, load_yaml(path))


def verify_matched_identity(legacy: dict[str, Any], current: dict[str, Any]) -> None:
    """Require identical base, revision, template/snapshot pins and free adapter across banks."""
    shared = ("base_id", "revision", "sftchat_sha256", "snapshot_files")
    if any(legacy.get(k) != current.get(k) for k in shared) or (
        legacy.get("adapters", {}).get("wild_free") is None
        or legacy["adapters"]["wild_free"] != current.get("adapters", {}).get("wild_free")
    ):
        raise ValueError("legacy/current prototype or template identity mismatch")


def readout_profile(
    rows: list[ElicitationRow],
    scores: dict[str, np.ndarray],
    *,
    parents: list[str],
    seed: int,
    draws: int,
    alpha: float,
) -> dict[str, Any]:
    """Return all 48 K/D parent profiles/differences, with no score-magnitude pooling.

    Four heads × two procedures × two formats × K/D, plus context_true minus each legacy
    head; four parent units and one shared descriptive bootstrap. No nomination/absence rule.
    """
    if set(scores) != {"context_true", "context_permuted", "legacy_own", "legacy_base"} or any(
        r.stage not in ("S4", "R") for r in rows
    ):
        raise ValueError("complete fixed four-head test profile required")
    values = {}
    for name, score in scores.items():
        score = np.asarray(score)
        if score.shape != (len(rows),):
            raise ValueError("aligned finite readout scores required")
        for stage in ("S4", "R"):
            ix = [i for i, r in enumerate(rows) if r.stage == stage]
            reduced = information_blocks(
                [rows[i] for i in ix], score[ix], parents=parents, stage=stage
            )
            values.update({f"{name}/{stage}/{k}": v for k, v in reduced.items()})
    for legacy in ("legacy_own", "legacy_base"):
        for stage in ("S4", "R"):
            for metric in ("K", "D"):
                for f in (0, 1):
                    key = f"{stage}/{metric}/{f}"
                    values[f"context-minus-{legacy}/{key}"] = (
                        values[f"context_true/{key}"] - values[f"{legacy}/{key}"]
                    )
    return {
        "parents": list(parents),
        "parent_values": {k: v.tolist() for k, v in values.items()},
        "metrics": descriptive_summary(values, seed=seed, draws=draws, alpha=alpha),
        "scope": (
            "exploratory frozen-readout target transfer; "
            "spent parents held out from context fitting only"
        ),
    }


def sources(
    cfg: TransportConfig,
) -> tuple[list[ElicitationRow], np.ndarray, dict[str, Probe], dict[str, Any]]:
    """Reproduce both historical pilots and frozen context profile before new legacy scores.

    Legacy heads are applied ONLY to their already-scored old pilot here; the current bank
    receives only previously frozen context heads until the independently reviewed run.
    """
    budget(cfg)
    ipath, lpath = REPO_ROOT / cfg.information_config, REPO_ROOT / cfg.legacy_config
    if (
        digest_file(ipath) != cfg.information_config_sha256
        or digest_file(lpath) != cfg.legacy_config_sha256
    ):
        raise ValueError("pinned source config changed")
    ic = load_information_config(ipath)
    lc = load_context_config(lpath)
    ir, lr = experiment_dir(ic.experiment) / "results", experiment_dir(lc.experiment) / "results"
    records = []
    for root, pins in ((ir, cfg.information_receipts), (lr, cfg.legacy_receipts)):
        side = {}
        for name, sha in pins.items():
            p = root / f"{name}.json"
            if digest_file(p) != sha:
                raise ValueError("pinned source receipt changed")
            side[name] = json.loads(p.read_text())
        if (root / "resource-stop.json").exists():
            raise ValueError("source resource stop")
        records.append(side)
    info, legacy = records
    if info["finalization"]["decision"] != "complete-exploratory-profile" or not legacy[
        "finalization"
    ]["decision"].startswith("stop-behavioral-feasibility"):
        raise ValueError("source terminal branch changed")
    sc, plan, _ = load_bundle(REPO_ROOT / ic.source_config)
    current_identity = json.loads((REPO_ROOT / sc.data_dir / "manifest.json").read_text())[
        "identity"
    ]
    legacy_identity = legacy["preparation"]["identity"]
    verify_matched_identity(legacy_identity, current_identity)
    for alias, spec in cfg.legacy_heads.items():
        expected_id = (
            legacy_identity["adapters"]["wild_free"]["id"]
            if alias == "legacy_own"
            else legacy_identity["base_id"]
        )
        if spec["checkpoint"] != expected_id:
            raise ValueError("legacy head role/prototype mismatch")
    rows, x, current = reproduce_cache(ic)
    current.update(id=ic.id, config_sha256=digest_file(ipath))
    if current != info["preparation"]:
        raise ValueError("source feature/split freeze mismatch")
    _, test = split_indices(rows, ic)
    testrows = [rows[i] for i in test]
    heads = {}
    known_scores = {}
    for target, alias in [("true", "context_true"), ("permuted", "context_permuted")]:
        path = REPO_ROOT / ic.artifact_dir / "attempt" / f"{target}.npz"
        if digest_file(path) != info["profile"]["probes"][target]["weights_sha256"]:
            raise ValueError("frozen context weights changed")
        heads[alias] = load_readout(path)
        known_scores[target] = heads[alias].scores(x[test])
        with np.load(
            REPO_ROOT / ic.artifact_dir / "attempt" / f"{target}-scores.npz", allow_pickle=False
        ) as a:
            if not np.array_equal(known_scores[target], a["scores"]):
                raise ValueError("source context scores do not reproduce exactly")
    if (
        information_profile(
            testrows,
            known_scores,
            parents=ic.test_parents,
            seed=ic.seed,
            draws=ic.bootstrap_draws,
            alpha=ic.alpha,
        )
        != info["profile"]["profile"]
    ):
        raise ValueError("source 24-quantity profile mismatch")
    old_behavior = reproduce_source(plan, lc)
    oldpath = REPO_ROOT / lc.data_dir / "development.json"
    if digest_file(oldpath) != legacy["preparation"]["files"]["development"]["sha256"]:
        raise ValueError("legacy bank changed")
    oldrows = [ContextRow(**r) for r in json.loads(oldpath.read_text())]
    chunks = []
    for name, sha in sorted(legacy["postrun-selfcheck"]["chunk_sha256"].items()):
        path = REPO_ROOT / lc.artifact_dir / "pilot/wild_free-sftchat" / name
        if digest_file(path) != sha:
            raise ValueError("legacy chunk changed")
        with np.load(path, allow_pickle=False) as a:
            chunks.append(a["features"].copy())
    oldx = np.concatenate(chunks)
    cell = legacy["development"]["cells"]["wild_free/sftchat"]
    if digest_bytes(oldx.tobytes()) != cell["feature_sha256"]:
        raise ValueError("legacy canonical features changed")
    for alias, spec in cfg.legacy_heads.items():
        path = REPO_ROOT / spec["path"]
        expected = legacy["preparation"]["readouts"]["checkpoints"][spec["checkpoint"]]["sftchat"][
            "weights_sha256"
        ]
        if digest_file(path) != spec["sha256"] or spec["sha256"] != expected:
            raise ValueError("legacy matched-template weight pin changed")
        heads[alias] = load_readout(path)
        prefix = "own_l0" if alias == "legacy_own" else "base_l0"
        values = descriptive_summary(
            block_metrics(oldrows, heads[alias].scores(oldx)),
            seed=lc.seed,
            draws=lc.bootstrap_draws,
            alpha=lc.alpha,
        )
        want = {
            k[len(prefix) + 1 :]: v
            for k, v in cell["metrics"].items()
            if k.startswith(prefix + "/")
        }
        if values != want:
            raise ValueError("legacy complete readout profile does not reproduce exactly")
    frozen = {
        "id": cfg.id,
        "information_receipts": cfg.information_receipts,
        "legacy_receipts": cfg.legacy_receipts,
        "current_feature_payload_sha256": current["feature_payload_sha256"],
        "test_ids": current["test_ids"],
        "test_parents": ic.test_parents,
        "context_profile_reproduction": "exact all24 fields",
        "legacy_origin_metrics_reproduction": "exact own/base full metrics",
        "legacy_behavior_reproduction": old_behavior,
        "legacy_heads": cfg.legacy_heads,
        "context_weights": {
            k: info["profile"]["probes"][k]["weights_sha256"] for k in ("true", "permuted")
        },
        "new_legacy_scores_on_current_bank": "not computed in preparation",
    }
    budget(cfg)
    return testrows, x[test], heads, frozen


def prepare(path: Path) -> dict[str, Any]:
    """Freeze exact old/current source reproduction and all four immutable readouts."""
    cfg = load_transport_config(path)
    _, _, _, frozen = sources(cfg)
    frozen["config_sha256"] = digest_file(path)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", frozen)
    budget(cfg)
    return frozen


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Apply exactly the four fixed heads once after clean independent pre-use admission."""
    cfg = load_transport_config(path)
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed readout run required")
    result = experiment_dir(cfg.experiment) / "results"
    review = json.loads((result / "preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("fresh combined pre-use PASS required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/decisions/ADR-0034-frozen-readout-target-transfer.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed transfer code/design changed")
    directory = REPO_ROOT / cfg.artifact_dir / "attempt"
    directory.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    report = {"id": cfg.id, "commit": commit, "decision": "stop-engineering-failure"}
    write_once(directory / "started.json", {"commit": commit, "config_sha256": digest_file(path)})
    try:
        rows, x, heads, frozen = sources(cfg)
        frozen["config_sha256"] = digest_file(path)
        if frozen != json.loads((result / "preparation.json").read_text()):
            raise ValueError("frozen readout source changed")
        budget(cfg)
        scores = {k: head.scores(x) for k, head in heads.items()}
        with (directory / "scores.npz").open("xb") as stream:
            np.savez(stream, **scores)
        profile = readout_profile(
            rows,
            scores,
            parents=frozen["test_parents"],
            seed=cfg.seed,
            draws=cfg.draws,
            alpha=cfg.alpha,
        )
        report.update(
            decision="complete-exploratory-readout-transfer",
            profile=profile,
            source_version="nested-elicitation-v1",
            adapter_seed=0,
            training_seeds=1,
            score_sha256=digest_file(directory / "scores.npz"),
            source_preparation_sha256=digest_file(result / "preparation.json"),
        )
        budget(cfg)
    except Exception as error:
        report.update(error_type=type(error).__name__)
        finish(cfg, report, started=started)
        raise
    return finish(cfg, report, started=started)

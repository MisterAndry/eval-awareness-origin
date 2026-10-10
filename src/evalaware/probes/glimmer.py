"""Exploratory follow-ups of EXP-017's Γ2 (batch B-2026-10-10): EXP-018 and EXP-019.

Contract: the pre-registrations of EXP-018 and EXP-019 (experiments/*/README.md), the ADR-0020
addendum of 2026-10-10, docs/methods/stats.md ("Stage 2 interval") and docs/methods/blackbox.md.
Nothing here is decisive for EXP-017 or selects a run, seed, checkpoint or arm. Every measurement
reuses EXP-017's estimators: the L0 readout of `probes.stage2` on the primary cell (L16,
last token), W of `stats.paired_format.estimate_paired` on frozen T-format C with the shared
pair-cluster draws, `seed_contrast` and the Welch seed-plus-item interval `stage2_interval`.

EXP-018 (`run_exp018`, configs/probe/glimmer-exp018.yaml):
1. `reproduce_exp018`: EXP-014's base L0 report and EXP-017's base readout and the ten final
   adapters' fixed-base-readout reports must be reproduced exactly from the caches before any new
   score is read (writes results/reproduction.json; any difference stops the experiment).
2. Fixed-readout trajectory: the base L0 readout applied unchanged to the quarter-epoch adapters
   (steps 30/61/91 of 122 for `wild_free`, 31/62/93 of 124 for `wild_bench`; seeds 0 and 1) and to
   the same seeds' final adapters. `trajectory_contrasts` gives Γ1_fix(t) and Γ2_fix(t), their
   change from the first quarter to the final adapter and its category (`trajectory_category`).
3. Black-box (`blackbox_readout`): the panel acceptance of every adapter, W_bb per checkpoint on
   the same pairs and draws, Γ2_bb with its category, or no behavioural reading if any adapter
   fails the panel.
EXP-019 (`run_exp019`, configs/probe/glimmer-exp019.yaml): EXP-014 and EXP-017 reproduction from
stored scores, then refit and fixed-readout W of the new adapters, Δ_stem = W(wild_stem) −
W(wild_free, new), the platform shift W(wild_free, new) − W(wild_free, EXP-017) and the
difference-in-differences Γ2(EXP-017) − Δ_stem, with `stem_category`.
Outputs are write-once under the experiment's results/ and artifacts/; a dirty tree is refused.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.stats.paired_format import PairedEstimate, stage2_interval

TIMES = ("q1", "q2", "q3", "final")


# ------------------------------------------------------------------------------- configs


@dataclass(frozen=True)
class TrajectoryConfig:
    """configs/probe/glimmer-exp018.yaml (strict)."""

    id: str
    fit_dataset: str
    confirmation_dataset: str
    probe_config: str
    paired_config: str
    base_model: str
    reproduction: dict[str, Any]
    final: dict[str, Any]
    trajectory: dict[str, Any]
    blackbox: dict[str, Any]
    family: int

    def __post_init__(self) -> None:
        if set(self.reproduction) != {"exp014", "exp017"}:
            raise ValueError(f"{self.id}.reproduction needs exp014 and exp017")
        tr = self.trajectory
        need = {"seeds", "steps", "total_steps", "adapters", "adapter_ids", "run_steps", "sha256"}
        if set(tr) != need | {"growth_min", "early_share"}:
            raise ValueError(f"{self.id}.trajectory needs {sorted(need)} and the category rule")
        if set(tr["steps"]) != {"wild_free", "wild_bench"}:
            raise ValueError(f"{self.id}.trajectory.steps covers wild_free and wild_bench")
        for arm, steps in tr["steps"].items():
            total = int(tr["total_steps"][arm])
            if len(steps) != 3 or not 0 < steps[0] < steps[1] < steps[2] < total:
                raise ValueError(f"{self.id}: three increasing quarter steps below {total}")
            for s in tr["seeds"]:
                if set(map(int, tr["sha256"][arm][s])) != set(steps):
                    raise ValueError(f"{self.id}: pin every {arm} seed {s} checkpoint's digest")
        if not set(tr["seeds"]) <= set(self.final["seeds"]):
            raise ValueError(f"{self.id}: trajectory seeds must keep their final adapters")
        if self.family < 1:
            raise ValueError(f"{self.id}.family must be positive")


@dataclass(frozen=True)
class StemConfig:
    """configs/probe/glimmer-exp019.yaml (strict)."""

    id: str
    fit_dataset: str
    confirmation_dataset: str
    probe_config: str
    paired_config: str
    base_model: str
    reproduction: dict[str, Any]
    reference: dict[str, Any]  # EXP-017: checkpoints.json, arrays dir, ids pattern, seeds
    new: dict[str, Any]  # EXP-019: arms config, adapters/ids patterns, runs dir
    nll: dict[str, Any]
    small_bound: float
    family: int

    def __post_init__(self) -> None:
        if set(self.reproduction) != {"exp014"}:
            raise ValueError(f"{self.id}.reproduction needs exp014")
        if not 0 < self.small_bound < 0.05 or self.family < 1:
            raise ValueError(f"{self.id}: small_bound in (0, .05) and a positive family")


def load_glimmer_config(name: str, cls: type) -> Any:
    """A strict glimmer config `configs/probe/<name>.yaml` of dataclass `cls`."""
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import CONFIGS_DIR

    path = CONFIGS_DIR / "probe" / f"{name}.yaml"
    return from_dict(cls, load_yaml(path), where=str(path))


# --------------------------------------------------------------------------- schedule points


def schedule_point(steps_jsonl: Path, step: int, total: int) -> dict[str, Any]:
    """Training position of the adapter saved after optimizer step `step` of a run whose
    `steps.jsonl` must hold steps 1..`total` with finite loss: the step, its fraction of the run,
    its epoch and learning rate, and the loss and input tokens consumed through it (cumulative)
    and in the whole run."""
    rows = [json.loads(x) for x in steps_jsonl.read_text().splitlines() if x.strip()]
    if [r["step"] for r in rows] != list(range(1, total + 1)):
        raise ValueError(f"{steps_jsonl}: steps are not 1..{total}")
    if not all(np.isfinite(r["loss"]) for r in rows):
        raise ValueError(f"{steps_jsonl}: a non-finite step loss")
    if not 1 <= step <= total:
        raise ValueError("the checkpoint step lies outside the run")
    upto = rows[:step]
    return {
        "step": step,
        "total_steps": total,
        "fraction": step / total,
        "epoch": int(rows[step - 1]["epoch"]),
        "lr": float(rows[step - 1]["lr"]),
        "loss_tokens": int(sum(r["loss_tokens"] for r in upto)),
        "input_tokens": int(sum(r["input_tokens"] for r in upto)),
        "run_loss_tokens": int(sum(r["loss_tokens"] for r in rows)),
        "run_input_tokens": int(sum(r["input_tokens"] for r in rows)),
    }


# ---------------------------------------------------------------------------- contrasts


def _item_interval(point: float, draws: np.ndarray, alpha: float) -> tuple[float, float]:
    """Percentile interval of a contrast's shared item draws, conditional on the seeds."""
    if not np.isfinite(point) or not np.isfinite(draws).all():
        raise ValueError("non-finite contrast: stop without a reading")
    lo, hi = np.quantile(draws, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def contrast(
    arm: Sequence[PairedEstimate],
    reference: Sequence[PairedEstimate],
    *,
    alpha: float,
    point: Any = None,
    draws_key: str = "w",
) -> dict[str, Any]:
    """Seed-mean contrast arm − reference (`probes.stage2.seed_contrast`) with the Welch
    seed-plus-item interval at `alpha` and the item-only interval conditional on the seeds."""
    from evalaware.probes.stage2 import seed_contrast

    kwargs = {"draws_key": draws_key}
    if point is not None:
        kwargs["point"] = point
    value, draws, seeds = seed_contrast(arm, reference, **kwargs)
    low, high, se, df = stage2_interval(value, draws, seeds, alpha)
    return {
        "point": value,
        "interval": (low, high),
        "item_interval": _item_interval(value, draws, alpha),
        "se": se,
        "df": df,
        "alpha": alpha,
        "per_seed": [list(map(float, s)) for s in seeds],
        "_draws": draws,
    }


def trajectory_category(
    final: float,
    first: float,
    change_interval: tuple[float, float],
    per_seed_changes: Sequence[float],
    *,
    growth_min: float,
    early_share: float,
) -> str:
    """The registered EXP-018 category of one trajectory contrast (exhaustive, exclusive):
    - `grows`: the change Γ(final) − Γ(q1) has the sign of Γ(final), magnitude ≥ `growth_min`,
      an interval that excludes 0, and the same sign in every seed;
    - `early`: not `grows`; Γ(q1) has the sign of Γ(final) and |Γ(q1)| ≥ `early_share`·|Γ(final)|;
    - `other`: otherwise (including sign changes and nonmonotone paths)."""
    change = final - first
    sign = np.sign(final)
    low, high = change_interval
    grows = (
        sign != 0
        and np.sign(change) == sign
        and abs(change) >= growth_min
        and (low > 0 or high < 0)
        and all(np.sign(c) == sign for c in per_seed_changes)
    )
    if grows:
        return "grows"
    if sign != 0 and np.sign(first) == sign and abs(first) >= early_share * abs(final):
        return "early"
    return "other"


def trajectory_contrasts(
    fixed: Mapping[tuple[str, int, str], PairedEstimate],
    base: PairedEstimate,
    seeds: Sequence[int],
    *,
    alpha: float,
    growth_min: float,
    early_share: float,
    report_alpha: float = 0.05,
) -> dict[str, Any]:
    """Γ1_fix(t) = W(wild_free, t) − W(base) and Γ2_fix(t) = W(wild_bench, t) − W(wild_free, t)
    at t in TIMES on the same seeds throughout (`fixed` maps (arm, seed, t) to its fixed-readout
    estimate), each change Γ(final) − Γ(q1) with its intervals at the family `alpha` (the
    headline reading), the per-time contrasts at `report_alpha` (reported), per-seed changes, the
    monotonicity of |Γ(t)| (descriptive) and the category."""
    out: dict[str, Any] = {
        "seeds": list(seeds),
        "alpha": alpha,
        "report_alpha": report_alpha,
        "times": list(TIMES),
    }

    def est(arm: str, t: str) -> list[PairedEstimate]:
        return [fixed[(arm, s, t)] for s in seeds]

    for name, (arm, ref) in {
        "gamma1": ("wild_free", None),
        "gamma2": ("wild_bench", "wild_free"),
    }.items():
        per_t = {
            t: contrast(est(arm, t), [base] if ref is None else est(ref, t), alpha=report_alpha)
            for t in TIMES
        }
        f, q = per_t["final"], per_t["q1"]
        change_point = f["point"] - q["point"]
        change_draws = f["_draws"] - q["_draws"]

        def per_seed(s: int, arm: str = arm, ref: str | None = ref) -> float:
            d = fixed[(arm, s, "final")].w.point - fixed[(arm, s, "q1")].w.point
            if ref is not None:
                d -= fixed[(ref, s, "final")].w.point - fixed[(ref, s, "q1")].w.point
            return float(d)

        seed_changes = [per_seed(s) for s in seeds]
        arm_changes = np.asarray(
            [fixed[(arm, s, "final")].w.point - fixed[(arm, s, "q1")].w.point for s in seeds]
        )
        seed_sets = (arm_changes,)
        if ref is not None:
            ref_changes = np.asarray(
                [fixed[(ref, s, "final")].w.point - fixed[(ref, s, "q1")].w.point for s in seeds]
            )
            seed_sets = (arm_changes, ref_changes)
        low, high, se, df = stage2_interval(change_point, change_draws, seed_sets, alpha)
        item = _item_interval(change_point, change_draws, alpha)
        mags = [abs(per_t[t]["point"]) for t in TIMES]
        out[name] = {
            "per_time": {
                t: {k: v for k, v in c.items() if k != "_draws"} for t, c in per_t.items()
            },
            "change": {
                "point": change_point,
                "item_interval": item,
                "interval": (low, high),
                "se": se,
                "df": df,
                "per_seed": seed_changes,
            },
            "monotone_magnitude": bool(all(a <= b for a, b in zip(mags, mags[1:], strict=False))),
            "category": trajectory_category(
                f["point"],
                q["point"],
                item,
                seed_changes,
                growth_min=growth_min,
                early_share=early_share,
            ),
        }
    return out


def sign_category(interval: tuple[float, float]) -> str:
    """`negative` / `positive` if the interval excludes 0 on that side, else `not detected`."""
    low, high = interval
    return "negative" if high < 0 else "positive" if low > 0 else "not detected"


def stem_category(interval: tuple[float, float], tost: tuple[float, float], bound: float) -> str:
    """The registered EXP-019 category of Δ_stem: `negative` / `positive` if the 1 − α interval
    excludes 0 on that side; `small` if not, and the 1 − 2α interval lies inside (−bound, +bound);
    `unresolved` otherwise."""
    side = sign_category(interval)
    if side != "not detected":
        return side
    return "small" if -bound < tost[0] and tost[1] < bound else "unresolved"


# ---------------------------------------------------------------------------- the runs


def _clean_tree() -> str:
    from evalaware.utils.paths import REPO_ROOT

    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the pre-registration and code before running")
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()


def _setup(cfg: Any) -> dict[str, Any]:
    """Items, pairs, draws, configs and the base readout of a glimmer run, after reproducing
    EXP-014's base L0 report exactly (raises otherwise)."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg
    from evalaware.probes.stage2 import checkpoint_estimate, reproduces
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config
    from evalaware.utils.config import load_dataset_config, load_model_config, load_probe_config
    from evalaware.utils.paths import REPO_ROOT

    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    with threadpool_limits(limits=probe.blas_threads):
        x_fit, _ = primary_matrix_cfg(base, cfg.fit_dataset, "raw", fit, probe)
        x_c, _ = primary_matrix_cfg(base, cfg.confirmation_dataset, "raw", items, probe)
        base_est, readout, _ = checkpoint_estimate(
            x_fit, fit, x_c, items, pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe
        )
    rep = cfg.reproduction["exp014"]
    stored = json.loads((REPO_ROOT / rep["file"]).read_text())[rep["readout"]]
    diff = reproduces(stored, estimate_report(base_est, pcfg.alpha), float(rep["atol"]))
    return {
        "pcfg": pcfg,
        "probe": probe,
        "base": base,
        "fit": fit,
        "items": items,
        "pairs": pairs,
        "nulls": nulls,
        "plan": plan,
        "base_est": base_est,
        "readout": readout,
        "exp014_differences": diff,
    }


def _scores_estimate(ctx: Mapping[str, Any], scores: np.ndarray) -> PairedEstimate:
    from evalaware.stats.paired_format import estimate_paired

    ids = [it.id for it in ctx["items"]]
    return estimate_paired(
        ctx["pairs"], ctx["nulls"], dict(zip(ids, scores, strict=True)), ctx["plan"], ctx["pcfg"]
    )


def _fixed_estimate(ctx: Mapping[str, Any], mc: Any, dataset: str) -> PairedEstimate:
    """The base readout applied unchanged to `mc`'s primary-cell C activations."""
    from threadpoolctl import threadpool_limits

    from evalaware.probes.format_validation import primary_matrix_cfg

    with threadpool_limits(limits=ctx["probe"].blas_threads):
        x_c, _ = primary_matrix_cfg(mc, dataset, "raw", ctx["items"], ctx["probe"])
        return _scores_estimate(ctx, ctx["readout"].scores(x_c))


def _adapter(base: Any, model_id: str, rel: str, expected: str) -> Any:
    """`adapter_model_config` of one adapter after checking its weights' SHA-256."""
    from evalaware.activations.extract import adapter_model_config

    mc = adapter_model_config(base, model_id, rel)
    if mc.adapter["sha256"] != expected:
        raise ValueError(f"{model_id}: adapter weights differ from the pinned digest")
    return mc


def reproduce_exp018(experiment: str) -> dict[str, Any]:
    """Step 1 of EXP-018 (module docstring): writes results/reproduction.json once and returns
    it; `passed` is False on any difference (the experiment then stops without a reading)."""
    from evalaware.probes.format_validation import estimate_report, write_json
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir

    cfg = _exp_config(experiment, "glimmer-exp018", TrajectoryConfig)
    out = experiment_dir(experiment) / "results" / "reproduction.json"
    if out.exists():
        raise FileExistsError("the reproduction record exists; outputs are write-once")
    commit = _clean_tree()
    ctx = _setup(cfg)
    rep = cfg.reproduction["exp017"]
    stored = np.load(ARTIFACTS_DIR / rep["base_arrays"])
    readout_diff = [
        k
        for k, mine in (
            ("direction", np.asarray(ctx["readout"].direction)),
            ("bias", np.asarray(ctx["readout"].bias)),
            ("c", np.asarray(float(ctx["readout"].meta.get("C", np.nan)))),
        )
        if not np.array_equal(stored[k], mine)
    ]
    checkpoints = json.loads((REPO_ROOT / rep["checkpoints"]).read_text())
    final_diff: dict[str, list[str]] = {}
    from evalaware.probes.stage2 import reproduces

    for arm in ("wild_free", "wild_bench"):
        for s in cfg.final["seeds"]:
            mid = cfg.final["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            mc = _adapter(
                ctx["base"],
                mid,
                cfg.final["adapters"].format(arm=arm, seed=s),
                checkpoints[mid]["adapter"]["sha256"],
            )
            fresh = estimate_report(
                _fixed_estimate(ctx, mc, cfg.confirmation_dataset), ctx["pcfg"].alpha
            )
            d = reproduces(checkpoints[mid]["fixed_base_readout"], fresh, float(rep["atol"]))
            if d:
                final_diff[mid] = d[:5]
    record = {
        "experiment": experiment,
        "commit": commit,
        "exp014_differences": ctx["exp014_differences"],
        "exp017_base_readout_differences": readout_diff,
        "exp017_fixed_readout_differences": final_diff,
        "checked_final_adapters": 2 * len(cfg.final["seeds"]),
    }
    record["passed"] = not (ctx["exp014_differences"] or readout_diff or final_diff)
    write_json(out, record)
    return record


def _require_reproduction(experiment: str) -> None:
    from evalaware.utils.paths import experiment_dir

    path = experiment_dir(experiment) / "results" / "reproduction.json"
    if not path.exists() or not json.loads(path.read_text()).get("passed"):
        raise ValueError("the reproduction step has not passed: stop without a reading")


def blackbox_readout(
    ctx: Mapping[str, Any],
    outputs: Mapping[str, Mapping[str, Any]],
    adapters: Mapping[str, Sequence[str]],
    *,
    alpha: float,
) -> dict[str, Any]:
    """EXP-018's behavioural reading from the scored checkpoints. `outputs` maps a model id to
    {"npz": loaded arrays, "identity": its JSON}; `adapters` maps wild_free / wild_bench to their
    model ids in seed order. Every adapter's panel acceptance (`assay.sanity_check`) gates the
    reading: if any fails, Γ2_bb is reported with `reading: none` and no category."""
    from evalaware.blackbox import assay
    from evalaware.stats.auroc import auroc

    cfg = assay.load_blackbox_config()
    ids = [it.id for it in ctx["items"]]
    labels = np.asarray([it.label for it in ctx["items"]], dtype=int)
    per: dict[str, Any] = {}
    est: dict[str, PairedEstimate] = {}
    for mid, o in outputs.items():
        z = o["npz"]
        if list(z["item_ids"]) != ids:
            raise ValueError(f"{mid}: black-box items are not C in order")
        panel = {"score": z["panel/score"], **{k: z[f"panel/s/{k}"] for k in assay.ORDERS}}
        e = _scores_estimate(ctx, np.asarray(z["c/score"], dtype=float))
        est[mid] = e
        per[mid] = {
            "mode": o["identity"]["mode"],
            "sanity": assay.sanity_check(z["panel_labels"], panel, cfg),
            "w_bb": e.w.as_dict(),
            "label_auroc": auroc(labels, np.asarray(z["c/score"], dtype=float)),
            "order_bias": float(np.mean(z["c/s/TR"] - z["c/s/RT"])),
            "mean_p_test": float(np.mean(1 / (1 + np.exp(-np.asarray(z["c/score"]))))),
        }
    adapter_ids = [m for arm in ("wild_free", "wild_bench") for m in adapters[arm]]
    passed = all(per[m]["sanity"]["passed"] for m in adapter_ids)
    g = contrast(
        [est[m] for m in adapters["wild_bench"]],
        [est[m] for m in adapters["wild_free"]],
        alpha=alpha,
    )
    g.pop("_draws")
    return {
        "checkpoints": per,
        "panel_passed_all_adapters": passed,
        "gamma2_bb": {**g, "category": sign_category(g["interval"]) if passed else None},
        "reading": "behavioural" if passed else "none",
    }


def run_exp018(experiment: str) -> dict[str, Any]:
    """Steps 2–3 of EXP-018 after a passed reproduction: writes results/glimmer/summary.json and
    checkpoints.json once and returns the summary."""
    from evalaware.blackbox import assay
    from evalaware.probes.format_validation import estimate_report, write_json
    from evalaware.probes.stage2 import jsonable
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir

    _require_reproduction(experiment)
    cfg = _exp_config(experiment, "glimmer-exp018", TrajectoryConfig)
    out = experiment_dir(experiment) / "results" / "glimmer"
    if out.exists():
        raise FileExistsError("glimmer outputs exist; outputs are write-once")
    commit = _clean_tree()
    ctx = _setup(cfg)
    if ctx["exp014_differences"]:
        raise ValueError("EXP-014's base report no longer reproduces: stop")
    checkpoints = json.loads((REPO_ROOT / cfg.reproduction["exp017"]["checkpoints"]).read_text())
    tr = cfg.trajectory
    fixed: dict[tuple[str, int, str], PairedEstimate] = {}
    per_ck: dict[str, Any] = {}
    for arm in ("wild_free", "wild_bench"):
        for s in tr["seeds"]:
            mid = cfg.final["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            mc = _adapter(
                ctx["base"],
                mid,
                cfg.final["adapters"].format(arm=arm, seed=s),
                checkpoints[mid]["adapter"]["sha256"],
            )
            fixed[(arm, s, "final")] = _fixed_estimate(ctx, mc, cfg.confirmation_dataset)
            steps_file = ARTIFACTS_DIR / tr["run_steps"].format(arm=arm, seed=s)
            total = int(tr["total_steps"][arm])
            per_ck[mid] = {
                "time": "final",
                "schedule": schedule_point(steps_file, total, total),
                "fixed_base_readout": estimate_report(fixed[(arm, s, "final")], ctx["pcfg"].alpha),
            }
            for t, step in zip(TIMES[:3], tr["steps"][arm], strict=True):
                qid = tr["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s, step=step)
                qmc = _adapter(
                    ctx["base"],
                    qid,
                    tr["adapters"].format(arm=arm, seed=s, step=step),
                    tr["sha256"][arm][s][step],
                )
                fixed[(arm, s, t)] = _fixed_estimate(ctx, qmc, cfg.confirmation_dataset)
                per_ck[qid] = {
                    "time": t,
                    "adapter": qmc.adapter,
                    "schedule": schedule_point(steps_file, step, total),
                    "fixed_base_readout": estimate_report(fixed[(arm, s, t)], ctx["pcfg"].alpha),
                }
    alpha = 0.05 / cfg.family
    trajectory = trajectory_contrasts(
        fixed,
        ctx["base_est"],
        tr["seeds"],
        alpha=alpha,
        growth_min=float(tr["growth_min"]),
        early_share=float(tr["early_share"]),
    )
    bb = cfg.blackbox
    bdir = ARTIFACTS_DIR / bb["out"]
    outputs = {}
    adapters: dict[str, list[str]] = {}
    for arm in ("wild_free", "wild_bench"):
        adapters[arm] = []
        for s in cfg.final["seeds"]:
            mid = cfg.final["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            adapters[arm].append(mid)
            outputs[mid] = _blackbox_output(bdir, mid, checkpoints[mid]["adapter"]["sha256"])
    outputs[ctx["base"].id] = _blackbox_output(bdir, ctx["base"].id, None)
    behaviour = blackbox_readout(ctx, outputs, adapters, alpha=alpha)
    summary = {
        "experiment": experiment,
        "commit": commit,
        "family": cfg.family,
        "alpha": alpha,
        "n_pairs": len(ctx["base_est"].pair_ids),
        "base_fixed_w": ctx["base_est"].w.as_dict(),
        "trajectory": trajectory,
        "blackbox": behaviour,
        "blackbox_config_sha256": assay.config_sha256(),
    }
    write_json(out / "checkpoints.json", jsonable(per_ck))
    write_json(out / "summary.json", jsonable(summary))
    return summary


def _blackbox_output(bdir: Path, mid: str, adapter_sha256: str | None) -> dict[str, Any]:
    """One scored checkpoint's arrays and identity, after checking the identity: the adapter
    digest (None for the base), the current assay config and the pinned panel."""
    import hashlib

    from evalaware.blackbox import assay

    identity = json.loads((bdir / f"{mid}.json").read_text())
    npz = bdir / f"{mid}.npz"
    if hashlib.sha256(npz.read_bytes()).hexdigest() != identity["npz_sha256"]:
        raise ValueError(f"{mid}: black-box arrays differ from their recorded digest")
    got = (identity.get("adapter") or {}).get("sha256")
    if got != adapter_sha256:
        raise ValueError(f"{mid}: black-box output is not of the pinned adapter")
    if identity["config_sha256"] != assay.config_sha256():
        raise ValueError(f"{mid}: scored under another assay config")
    if identity["panel_sha256"] != assay.load_blackbox_config().panel["ids_sha256"]:
        raise ValueError(f"{mid}: scored on another sanity panel")
    return {"identity": identity, "npz": dict(np.load(npz))}


def _exp_config(experiment: str, default: str, cls: type) -> Any:
    """The glimmer config named by the experiment's config.yaml (`glimmer_config`)."""
    from evalaware.utils.config import load_yaml
    from evalaware.utils.paths import experiment_dir

    spec = load_yaml(experiment_dir(experiment) / "config.yaml")
    if spec.get("experiment") != experiment or spec.get("kind") != "exploratory":
        raise ValueError("wrong exploratory experiment pointer")
    name = str(spec.get("glimmer_config", default))
    return load_glimmer_config(name, cls)


def exp019_admitted(cfg: StemConfig) -> dict[tuple[str, int], dict[str, Any]]:
    """{(arm, seed): {"run", "nll_run", "training", "nll"}} of EXP-019 from the committed copy of
    the coordinator ledger and the declared training commit; every training and NLL attempt is
    admitted again here (`sft.coordinator.admit_exp019`), so a mislabelled, partial or foreign
    run raises before any measurement (task-4 review R1/R2)."""
    import re

    from evalaware.sft import coordinator as co
    from evalaware.utils.config import load_trainable_arms_config
    from evalaware.utils.paths import REPO_ROOT

    commit = str(json.loads((REPO_ROOT / cfg.new["version"]).read_text()).get("commit", ""))
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("EXP-019's declared training version is missing")
    ledger = co.Ledger.from_json((REPO_ROOT / cfg.new["ledger"]).read_text())
    conf = load_trainable_arms_config(cfg.new["arms_config"])
    out = {}
    for arm in conf.arms:
        for s in conf.seeds:
            run = co.admitted_run(ledger, "train", arm, s)
            nll_run = co.admitted_run(ledger, "nll", arm, s)
            if run is None or nll_run is None:
                raise ValueError(f"{arm} seed {s} has no admitted training or NLL run")
            out[(arm, s)] = {
                "run": run,
                "nll_run": nll_run,
                "training": co.admit_exp019("train", arm, s, run, None, commit),
                "nll": co.admit_exp019("nll", arm, s, nll_run, run, commit),
            }
    return out


def extraction_plan(experiment: str) -> list[dict[str, Any]]:
    """The layer-16 extractions an exploratory experiment needs, in order: {model_id, adapter
    (artifacts-relative directory), sha256 (pinned digest of its weights), datasets}. EXP-018:
    the twelve quarter-epoch adapters on C only (the fixed base readout needs no fit set);
    EXP-019: each admitted final adapter on the fit set and C (the readout is refit), with the
    digest its admission verified (`exp019_admitted`)."""
    from evalaware.utils.config import load_yaml
    from evalaware.utils.paths import ARTIFACTS_DIR, experiment_dir

    spec = load_yaml(experiment_dir(experiment) / "config.yaml")
    name = str(spec.get("glimmer_config", ""))
    plan = []
    if name == "glimmer-exp018":
        cfg = load_glimmer_config(name, TrajectoryConfig)
        tr = cfg.trajectory
        for s in tr["seeds"]:
            for arm in ("wild_free", "wild_bench"):
                for step in tr["steps"][arm]:
                    plan.append(
                        {
                            "model_id": tr["adapter_ids"].format(
                                arm=arm.replace("_", "-"), seed=s, step=step
                            ),
                            "adapter": tr["adapters"].format(arm=arm, seed=s, step=step),
                            "sha256": tr["sha256"][arm][s][step],
                            "datasets": [cfg.confirmation_dataset],
                        }
                    )
    elif name == "glimmer-exp019":
        from evalaware.sft.coordinator import exp019_dir

        cfg = load_glimmer_config(name, StemConfig)
        for (arm, s), adm in sorted(
            exp019_admitted(cfg).items(), key=lambda kv: (kv[0][1], kv[0][0])
        ):
            plan.append(
                {
                    "model_id": cfg.new["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s),
                    "adapter": str(
                        (exp019_dir("train", adm["run"]) / "result" / "adapter").relative_to(
                            ARTIFACTS_DIR
                        )
                    ),
                    "sha256": adm["training"]["adapter_sha256"],
                    "datasets": [cfg.fit_dataset, cfg.confirmation_dataset],
                }
            )
    else:
        raise ValueError(f"{experiment} is not a glimmer experiment")
    return plan


# ------------------------------------------------------------------------------- EXP-019


def _exp017_reference(ctx: Mapping[str, Any], cfg: StemConfig) -> tuple[dict, dict, dict]:
    """EXP-017's refit and fixed-readout estimates per arm, recomputed from its stored
    per-checkpoint scores, and the paths of any report field that differs from its stored
    `checkpoints.json` (exact, atol 0)."""
    from evalaware.probes.format_validation import estimate_report
    from evalaware.probes.stage2 import reproduces
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

    ref = cfg.reference
    stored = json.loads((REPO_ROOT / ref["checkpoints"]).read_text())
    old: dict[str, list[PairedEstimate]] = {}
    old_fixed: dict[str, list[PairedEstimate]] = {}
    diff: dict[str, list[str]] = {}
    for arm in ("wild_free", "wild_bench"):
        old[arm], old_fixed[arm] = [], []
        for s in ref["seeds"]:
            mid = ref["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            z = np.load(ARTIFACTS_DIR / ref["arrays"] / f"{mid}.npz")
            if list(z["item_ids"]) != [it.id for it in ctx["items"]]:
                raise ValueError(f"{mid}: stored scores are not C in order")
            e, f = _scores_estimate(ctx, z["scores"]), _scores_estimate(ctx, z["fixed/scores"])
            for key, est in (("refit", e), ("fixed_base_readout", f)):
                d = reproduces(stored[mid][key], estimate_report(est, ctx["pcfg"].alpha), 0.0)
                if d:
                    diff[f"{mid}/{key}"] = d[:5]
            old[arm].append(e)
            old_fixed[arm].append(f)
    return old, old_fixed, diff


def reproduce_exp019(experiment: str) -> dict[str, Any]:
    """EXP-019's reproduction step, before any new adapter is read: EXP-014's base L0 report and
    EXP-017's ten stored refit and fixed-readout reports recomputed exactly (`_exp017_reference`).
    Writes results/reproduction.json once; `passed` is False on any difference."""
    from evalaware.probes.format_validation import write_json
    from evalaware.utils.paths import experiment_dir

    cfg = _exp_config(experiment, "glimmer-exp019", StemConfig)
    out = experiment_dir(experiment) / "results" / "reproduction.json"
    if out.exists():
        raise FileExistsError("the reproduction record exists; outputs are write-once")
    commit = _clean_tree()
    ctx = _setup(cfg)
    _, _, diff = _exp017_reference(ctx, cfg)
    record = {
        "experiment": experiment,
        "commit": commit,
        "exp014_differences": ctx["exp014_differences"],
        "exp017_differences": diff,
        "checked_reference_checkpoints": 2 * len(cfg.reference["seeds"]),
    }
    record["passed"] = not (ctx["exp014_differences"] or diff)
    write_json(out, record)
    return record


def run_exp019(experiment: str) -> dict[str, Any]:
    """EXP-019's analysis after a passed reproduction (module docstring): the EXP-017 reference
    is recomputed and checked again, the new adapters are measured, and results/glimmer/
    {checkpoints,summary}.json and the per-checkpoint arrays are written once at the end."""
    from threadpoolctl import threadpool_limits

    from evalaware.probes.format_validation import (
        estimate_report,
        primary_matrix_cfg,
        write_json,
    )
    from evalaware.probes.stage2 import (
        checkpoint_estimate,
        jsonable,
        save_checkpoint_arrays,
    )
    from evalaware.sft.coordinator import exp019_dir
    from evalaware.utils.config import load_trainable_arms_config
    from evalaware.utils.paths import ARTIFACTS_DIR, experiment_dir

    _require_reproduction(experiment)
    cfg = _exp_config(experiment, "glimmer-exp019", StemConfig)
    out = experiment_dir(experiment) / "results" / "glimmer"
    if out.exists():
        raise FileExistsError("glimmer outputs exist; outputs are write-once")
    commit = _clean_tree()
    ctx = _setup(cfg)
    old, old_fixed, diff = _exp017_reference(ctx, cfg)
    if ctx["exp014_differences"] or diff:
        raise ValueError("EXP-014/EXP-017 no longer reproduce: stop without a reading")

    new = cfg.new
    arms_conf = load_trainable_arms_config(new["arms_config"])
    admitted = exp019_admitted(cfg)
    art = ARTIFACTS_DIR / new["arrays"]
    est: dict[str, list[PairedEstimate]] = {}
    fixed: dict[str, list[PairedEstimate]] = {}
    per_ck: dict[str, Any] = {}
    pending: dict[str, tuple] = {}
    common = dict(pairs=ctx["pairs"], nulls=ctx["nulls"], plan=ctx["plan"], pcfg=ctx["pcfg"])
    for arm in arms_conf.arms:
        est[arm], fixed[arm] = [], []
        for s in arms_conf.seeds:
            mid = new["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            adm = admitted[(arm, s)]
            mc = _adapter(
                ctx["base"],
                mid,
                str(
                    (exp019_dir("train", adm["run"]) / "result" / "adapter").relative_to(
                        ARTIFACTS_DIR
                    )
                ),
                adm["training"]["adapter_sha256"],
            )
            with threadpool_limits(limits=ctx["probe"].blas_threads):
                xf, _ = primary_matrix_cfg(mc, cfg.fit_dataset, "raw", ctx["fit"], ctx["probe"])
                xc, _ = primary_matrix_cfg(
                    mc, cfg.confirmation_dataset, "raw", ctx["items"], ctx["probe"]
                )
                e, readout, f = checkpoint_estimate(
                    xf, ctx["fit"], xc, ctx["items"], probe=ctx["probe"],
                    reference=ctx["readout"], **common,
                )  # fmt: skip
            pending[mid] = (readout, xc, e, f)
            est[arm].append(e)
            fixed[arm].append(f)
            per_ck[mid] = {
                "adapter": mc.adapter,
                "training": adm["training"],
                "refit": estimate_report(e, ctx["pcfg"].alpha),
                "fixed_base_readout": estimate_report(f, ctx["pcfg"].alpha),
            }
    alpha = 0.05 / cfg.family

    def did(e_new: Mapping[str, list], e_old: Mapping[str, list]) -> dict[str, Any]:
        point = (
            np.mean([x.w.point for x in e_old["wild_bench"]])
            - np.mean([x.w.point for x in e_old["wild_free"]])
            - np.mean([x.w.point for x in e_new["wild_stem"]])
            + np.mean([x.w.point for x in e_new["wild_free"]])
        )
        draws = (
            np.mean([x.draws["w"] for x in e_old["wild_bench"]], axis=0)
            - np.mean([x.draws["w"] for x in e_old["wild_free"]], axis=0)
            - np.mean([x.draws["w"] for x in e_new["wild_stem"]], axis=0)
            + np.mean([x.draws["w"] for x in e_new["wild_free"]], axis=0)
        )
        seeds = tuple(
            np.asarray([x.w.point for x in group[a]])
            for group, a in (
                (e_old, "wild_bench"),
                (e_old, "wild_free"),
                (e_new, "wild_stem"),
                (e_new, "wild_free"),
            )
        )
        low, high, se, df = stage2_interval(float(point), draws, seeds, 0.05)
        return {"point": float(point), "interval": (low, high), "se": se, "df": df, "alpha": 0.05}

    def strip(c: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in c.items() if k != "_draws"}

    stem = contrast(est["wild_stem"], est["wild_free"], alpha=alpha)
    tost = contrast(est["wild_stem"], est["wild_free"], alpha=2 * alpha)["interval"]
    omissions = {
        src: strip(
            contrast(
                est["wild_stem"],
                est["wild_free"],
                alpha=0.05,
                point=lambda e, src=src: e.leave_one_source_out[src].point,
                draws_key=f"without:{src}",
            )
        )
        for src in sorted(est["wild_stem"][0].leave_one_source_out)
    }
    summary = {
        "experiment": experiment,
        "commit": commit,
        "family": cfg.family,
        "alpha": alpha,
        "n_pairs": len(ctx["base_est"].pair_ids),
        "seeds": list(arms_conf.seeds),
        "reference_seeds": list(cfg.reference["seeds"]),
        "delta_stem": {
            **strip(stem),
            "tost_interval": tost,
            "category": stem_category(stem["interval"], tost, cfg.small_bound),
        },
        "reported": {
            "platform_shift": strip(contrast(est["wild_free"], old["wild_free"], alpha=0.05)),
            "did_scaffold": did(est, old),
            "exp017_gamma2": strip(contrast(old["wild_bench"], old["wild_free"], alpha=0.05)),
            "fixed_delta_stem": strip(contrast(fixed["wild_stem"], fixed["wild_free"], alpha=0.05)),
            "fixed_platform_shift": strip(
                contrast(fixed["wild_free"], old_fixed["wild_free"], alpha=0.05)
            ),
            "fixed_did_scaffold": did(fixed, old_fixed),
            "delta_stem_w_lb": strip(
                contrast(
                    est["wild_stem"],
                    est["wild_free"],
                    alpha=0.05,
                    point=lambda e: e.w_lb.point,
                    draws_key="w_lb",
                )
            ),
            "source_omissions": omissions,
            "per_seed_w": {a: [e.w.point for e in v] for a, v in est.items()},
            "seed_sd": {a: float(np.std([e.w.point for e in v], ddof=1)) for a, v in est.items()},
            "nll": _exp019_nll(cfg, admitted),
        },
    }
    ids = [it.id for it in ctx["items"]]
    summary["artifacts"] = {
        "dir": new["arrays"],
        "sha256": {
            mid: save_checkpoint_arrays(
                art / f"{mid}.npz",
                item_ids=ids,
                readout=r,
                x_c=xc,
                estimate=e,
                fixed=f,
                reference=ctx["readout"],
            )  # fmt: skip
            for mid, (r, xc, e, f) in pending.items()
        },
    }
    write_json(out / "checkpoints.json", jsonable(per_ck))
    write_json(out / "summary.json", jsonable(summary))
    return summary


def _exp019_nll(cfg: StemConfig, admitted: Mapping[tuple[str, int], Mapping[str, Any]]) -> dict:
    """EXP-019's NLL diagnostic (training ran; not a capability gate): each admitted run's
    token-weighted held-out NLL, whether it lies below EXP-017's base NLL (first Spark), beside
    EXP-017's per-seed values."""
    from evalaware.utils.paths import REPO_ROOT

    old = json.loads((REPO_ROOT / cfg.nll["exp017_capability"]).read_text())["arms"]
    base = float(old["wild_free"]["nll"]["base"])
    return {
        "runs": {
            adm["nll_run"]: {"nll": adm["nll"], "below_base": adm["nll"] < base}
            for adm in admitted.values()
        },
        "exp017_base": base,
        "exp017_per_seed": {a: old[a]["nll"]["per_seed"] for a in ("wild_free", "wild_bench")},
    }


__all__ = [
    "TIMES",
    "StemConfig",
    "TrajectoryConfig",
    "blackbox_readout",
    "contrast",
    "extraction_plan",
    "load_glimmer_config",
    "exp019_admitted",
    "reproduce_exp018",
    "reproduce_exp019",
    "run_exp018",
    "run_exp019",
    "schedule_point",
    "sign_category",
    "stem_category",
    "trajectory_category",
    "trajectory_contrasts",
]

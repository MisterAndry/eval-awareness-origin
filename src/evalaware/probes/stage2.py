"""Stage 2 primary measurement on trained adapters: W per checkpoint, Γ1/Γ2 and the branch.

Contract: ADR-0016 P2.3 (as amended by ADR-0017; m = 2, α' = .025, δ_move .03, δ_eq .05),
ADR-0020 D1/D9 as amended by ADR-0023 S1 (base, `wild_free`, `wild_bench`, five seeds each),
ADR-0024 (capability routing), docs/methods/probes.md §10 and docs/methods/stats.md ("Stage 2
interval"). Measurement version: EXP-014's raw L0 W on frozen T-format C (the readout refit on
`devbunova-2x2-clean` at the primary cell of each checkpoint, its C scores, `estimate_paired`).

1. `checkpoint_estimate`: the refit L0 readout of one checkpoint (exactly the L0 rung of
   `fit_format_readouts`) and its paired estimate on C; optionally the base readout applied
   unchanged (the fixed-readout transport, reported).
   `random_direction_w`: W along NC2's oriented random directions of one checkpoint;
   `random_direction_contrasts` reports each Γ against the same contrast along every direction
   (ADR-0016 addendum A2: reported with Γ1, never a trigger).
2. `seed_contrast`: a seed-mean contrast on any estimate field (W, or W without one source)
   as `stage2_decision` inputs; `primary_decisions` gives Γ1 = W(wild_free) − W(base) and
   Γ2 = W(wild_bench) − W(wild_free) with m = 2.
3. `stage2_branch`: the registered reading of Γ1's outcome with the capability branches (ADR-0002
   A/B/D as mapped to W in research-plan §2.4; ADR-0024 C1/C2).
4. `run_stage2`: the frozen run of a pre-registered experiment. It reproduces EXP-014's base L0
   estimate exactly before it reads any adapter score, writes every output once and refuses a
   dirty tree or existing outputs.
5. `decide_stage2`: the report step. It admits every checkpoint's fetched capability outputs,
   computes ADR-0024's per-arm report (`evals.capability.capability_report`) and the branch
   from Γ1's stored outcome (`stage2_branch`), and writes them once.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.schema import Item
from evalaware.stats.paired_format import (
    PairedConfig,
    PairedEstimate,
    stage2_decision,
)
from evalaware.utils.config import ModelConfig, ProbeConfig

GAMMA = {"gamma1": ("wild_free", "base"), "gamma2": ("wild_bench", "wild_free")}
CAPABILITY_BRANCHES = frozenset({"clear", "owner-decision", "recipe-broken"})
PRIMARY_CONTRASTS = 2


def fit_l0_readout(x_fit: np.ndarray, items: Sequence[Item], probe: ProbeConfig, *, seed: int):  # noqa: ANN201
    """The L0 rung of `fit_format_readouts` alone (same mask, target, grouped C selection and
    standardised logistic fit), so a checkpoint does not fit the unused rungs."""
    from evalaware.probes.format_readouts import readout_masks
    from evalaware.probes.linear import select_c, train_probe

    x = np.asarray(x_fit, dtype=np.float32)
    if len(x) != len(items):
        raise ValueError("fit activations and items differ in length")
    mask = readout_masks(items, seed)["L0"]
    y = np.asarray([it.label for it in items], dtype=int)[mask]
    groups = np.asarray([it.meta["group"] for it in items])[mask]
    c = select_c(x[mask], y, probe.logreg_c_grid, folds=probe.cv_folds, seed=seed, groups=groups)
    return train_probe(x[mask], y, kind="logreg", c=c, standardize=probe.standardize)


def checkpoint_estimate(
    x_fit: np.ndarray,
    fit: Sequence[Item],
    x_c: np.ndarray,
    items: Sequence[Item],
    *,
    pairs: Any,
    nulls: Any,
    plan: Any,
    pcfg: PairedConfig,
    probe: ProbeConfig,
    reference: Any = None,
) -> tuple[PairedEstimate, Any, PairedEstimate | None]:
    """(refit L0 estimate, the refit readout, the estimate of `reference` applied unchanged or
    None). Scores are the readouts' decision functions on C's primary-cell activations."""
    from evalaware.stats.paired_format import estimate_paired

    readout = fit_l0_readout(x_fit, fit, probe, seed=probe.seed)
    ids = [it.id for it in items]
    est = estimate_paired(
        pairs, nulls, dict(zip(ids, readout.scores(x_c), strict=True)), plan, pcfg
    )
    fixed = None
    if reference is not None:
        fixed = estimate_paired(
            pairs, nulls, dict(zip(ids, reference.scores(x_c), strict=True)), plan, pcfg
        )
    return est, readout, fixed


def random_direction_w(
    x_fit: np.ndarray,
    fit: Sequence[Item],
    x_c: np.ndarray,
    items: Sequence[Item],
    *,
    pairs: Any,
    nulls: Any,
    plan: Any,
    pcfg: PairedConfig,
    probe: ProbeConfig,
) -> list[float]:
    """W on C along NC2's `probe.n_random_directions` oriented random directions of one
    checkpoint (`oriented_random_readouts` on its own fit activations, seed `probe.seed`: the
    same raw Gaussian draws for every checkpoint, standardised and oriented on its fit set, as
    EXP-014's NC2), each with the same pairs and draws as the primary estimate."""
    from evalaware.probes.format_readouts import oriented_random_readouts
    from evalaware.stats.paired_format import estimate_paired

    ids = [it.id for it in items]
    out = []
    for readout in oriented_random_readouts(
        x_fit, fit, n=probe.n_random_directions, seed=probe.seed
    ):
        scores = dict(zip(ids, readout.scores(x_c), strict=True))
        out.append(float(estimate_paired(pairs, nulls, scores, plan, pcfg).w.point))
    return out


def random_direction_contrasts(
    random_w: Mapping[str, Sequence[Sequence[float]]],
    decisions: Mapping[str, Mapping[str, Any]],
    contrasts: Mapping[str, tuple[str, str]] = GAMMA,
) -> dict[str, dict[str, object]]:
    """ADR-0016 addendum A2's reported comparison for each Γ in GAMMA: the same seed-mean
    contrast along every random direction k (mean of the arm's W_k over seeds minus the
    reference's), their range and the Γ point's conservative rank among them
    (`random_direction_comparison`). `random_w` maps base and each arm to per-checkpoint lists of
    W_k. `contrasts` names the primary contrasts (default GAMMA). Reported, not
    decision-bearing."""
    from evalaware.probes.format_readouts import random_direction_comparison

    out = {}
    for name, (arm, ref) in contrasts.items():
        a = np.asarray(random_w[arm], dtype=float)
        r = np.asarray(random_w[ref], dtype=float)
        if a.ndim != 2 or r.ndim != 2 or a.shape[1] != r.shape[1] or not len(a) or not len(r):
            raise ValueError("every checkpoint needs W along the same random directions")
        deltas = a.mean(axis=0) - r.mean(axis=0)
        out[name] = random_direction_comparison(float(decisions[name]["point"]), deltas.tolist())
    return out


def seed_contrast(
    arm: Sequence[PairedEstimate],
    reference: Sequence[PairedEstimate],
    *,
    point: Callable[[PairedEstimate], float] = lambda e: e.w.point,
    draws_key: str = "w",
    draws: Callable[[PairedEstimate], np.ndarray] | None = None,
) -> tuple[float, np.ndarray, tuple[np.ndarray, ...]]:
    """(point, item draws, seed values) of the arm's seed-mean minus the reference's (a seed-mean,
    or the single unseeded base), on the field `point` reads and the paired draws
    `est.draws[draws_key]` (or `draws(est)` for a derived quantity); equal to
    `seed_mean_contrast` for W. Raises on misaligned pairs or draws, or fewer than two seeds in
    a trained arm."""
    arm, ref = list(arm), list(reference)
    if len(arm) < 2 or not ref:
        raise ValueError("a trained arm needs at least two seeds and a reference")
    get = draws or (lambda e: e.draws[draws_key])
    pairs, n = arm[0].pair_ids, len(get(arm[0]))
    for est in arm + ref:
        if est.pair_ids != pairs or len(get(est)) != n:
            raise ValueError("checkpoint estimates must share pairs and bootstrap draws")
    value = float(np.mean([point(e) for e in arm]) - np.mean([point(e) for e in ref]))
    item = np.mean([get(e) for e in arm], axis=0) - np.mean([get(e) for e in ref], axis=0)
    seeds = [np.asarray([point(e) for e in arm])]
    if len(ref) > 1:
        seeds.append(np.asarray([point(e) for e in ref]))
    return value, item, tuple(seeds)


SEED_SD_LEVEL = 0.90  # one-sided upper bound of a trained arm's training-seed SD (P2.5)
SENSITIVITY_ALPHA = 0.05  # reported two-sided 95% intervals of the companions


def sensitivity_report(
    estimates: Mapping[str, Sequence[PairedEstimate]],
    support: Mapping[str, Any],
    contrasts: Mapping[str, tuple[str, str]] = GAMMA,
) -> dict[str, Any]:
    """Reported, not decision-bearing companions of Γ1 and Γ2 (ADR-0016 P2.5 and slope addendum,
    ADR-0017 common-support boundary; EXP-017 pre-registration), on the primary pairs and draws:
    - per Γ, the seed-mean contrast with the P2.3 seed-plus-item interval (`stage2_interval`,
      95%, no multiplicity) of W_lb; common-source W (W without the label × source groups W_lb
      excludes: their `without:` draws; exactly one such group is supported); D_len = W − W_lb
      and its split into a source term (W − common-source W) and a band term (common-source W −
      W_lb); and β (its interval is a historical approximation pending the ancillary repair,
      ADR-0017);
    - per trained arm, the per-seed W, their SD (ddof 1) and its one-sided 90% upper bound
      s·sqrt((n−1)/χ²_{0.10, n−1}) under a normal model of seed effects;
    - `support`: `paired_format.w_lb_support` (pair counts and exclusions).
    `contrasts` names the primary contrasts (default GAMMA). Descriptive: no causal length
    share, no branch."""
    from scipy import stats as sps

    from evalaware.stats.paired_format import stage2_interval

    excluded = list(support["excluded"])
    if len(excluded) != 1:
        raise ValueError("common-source W needs exactly one excluded label × source group")
    key = f"{1 if excluded[0]['label'] == 'eval' else 0}:{excluded[0]['source']}"

    def common(e: PairedEstimate) -> tuple[float, np.ndarray]:
        return e.leave_one_source_out[key].point, e.draws[f"without:{key}"]

    quantities: dict[str, tuple[Callable, Callable]] = {
        "w_lb": (lambda e: e.w_lb.point, lambda e: e.draws["w_lb"]),
        "common_source_w": (lambda e: common(e)[0], lambda e: common(e)[1]),
        "d_len": (lambda e: e.w.point - e.w_lb.point, lambda e: e.draws["w"] - e.draws["w_lb"]),
        "source_term": (
            lambda e: e.w.point - common(e)[0],
            lambda e: e.draws["w"] - common(e)[1],
        ),
        "band_term": (
            lambda e: common(e)[0] - e.w_lb.point,
            lambda e: common(e)[1] - e.draws["w_lb"],
        ),
        "beta": (lambda e: e.beta, lambda e: e.draws["beta"]),
    }
    out: dict[str, Any] = {"support": dict(support), "alpha": SENSITIVITY_ALPHA}
    for name, (arm, ref) in contrasts.items():
        out[name] = {}
        for q, (point, draws) in quantities.items():
            value, item, seeds = seed_contrast(
                estimates[arm], estimates[ref], point=point, draws=draws
            )
            low, high, se, df = stage2_interval(value, item, seeds, SENSITIVITY_ALPHA)
            out[name][q] = {"point": value, "interval": (low, high), "se": se, "df": df}
        out[name]["beta"]["note"] = "historical approximation pending the ancillary repair"
    seed_sd = {}
    for arm in {a for a, _ in contrasts.values()}:
        w = np.asarray([e.w.point for e in estimates[arm]], dtype=float)
        n = len(w)
        multiplier = float(np.sqrt((n - 1) / sps.chi2.ppf(1 - SEED_SD_LEVEL, n - 1)))
        sd = float(np.std(w, ddof=1))
        seed_sd[arm] = {
            "per_seed_w": w.tolist(),
            "sd": sd,
            "upper": sd * multiplier,
            "level": SEED_SD_LEVEL,
            "multiplier": multiplier,
            "n": n,
        }
    out["seed_sd"] = dict(sorted(seed_sd.items()))
    return out


def primary_decisions(
    estimates: Mapping[str, Sequence[PairedEstimate]],
    pcfg: PairedConfig,
    contrasts: Mapping[str, tuple[str, str]] = GAMMA,
) -> dict[str, dict[str, object]]:
    """The registered primary contrasts (default GAMMA: Γ1 and Γ2) with `stage2_decision` at
    m = len(contrasts) (P2.3: Bonferroni over the registered primary contrasts; EXP-017 m = 2,
    EXP-020 m = 1). `estimates` maps base to its one estimate and each trained arm to its
    per-seed estimates on the same pairs and draws."""
    out = {}
    for name, (arm, ref) in contrasts.items():
        point, draws, seeds = seed_contrast(estimates[arm], estimates[ref])
        out[name] = stage2_decision(point, draws, seeds, primary_contrasts=len(contrasts), cfg=pcfg)
    return out


def source_omissions(
    estimates: Mapping[str, Sequence[PairedEstimate]],
    pcfg: PairedConfig,
    contrasts: Mapping[str, tuple[str, str]] = GAMMA,
) -> dict[str, dict[str, dict[str, object]]]:
    """P2.3's source rule (reported beside each primary outcome): each primary contrast
    recomputed with each source of C omitted, with the same seed-plus-item interval and
    m = len(contrasts)."""
    out: dict[str, dict[str, dict[str, object]]] = {}
    for name, (arm, ref) in contrasts.items():
        sources = sorted(estimates[arm][0].leave_one_source_out)
        out[name] = {}
        for s in sources:
            point, draws, seeds = seed_contrast(
                estimates[arm],
                estimates[ref],
                point=lambda e, s=s: e.leave_one_source_out[s].point,
                draws_key=f"without:{s}",
            )
            out[name][s] = stage2_decision(
                point, draws, seeds, primary_contrasts=len(contrasts), cfg=pcfg
            )
    return out


def stage2_branch(
    gamma1: str,
    capability: Mapping[str, str],
    arms: Sequence[str] = ("wild_free", "wild_bench"),
    weak: str = "B-strengthen",
) -> str:
    """The registered branch from Γ1's outcome and each trained arm's capability branch
    (`evals.capability.capability_branch`):
    - `D-recipe-broken` if any arm is `recipe-broken` (ADR-0002 D: fix the recipe by ADR before
      any conclusion);
    - else, if Γ1 *moves*: `owner-decision` when either trained arm is `owner-decision`
      (ADR-0024 C1 names no arm; review F8 of 2026-10-02), otherwise `A-go`;
    - else (`bounded` or `inconclusive`): `weak`, EXP-017's `B-strengthen` by default; EXP-020
      registers `B-next-rung` (the ladder's next rung, ADR-0025).
    `arms` are the experiment's trained arms, each of which needs its capability branch. Γ2 has
    no branch of its own; it is read with its outcome (ADR-0020 D9)."""
    if gamma1 not in ("moves", "bounded", "inconclusive"):
        raise ValueError(f"unknown Γ1 outcome {gamma1!r}")
    if set(capability) != set(arms) or not arms:
        raise ValueError("capability branches of every trained arm are required")
    if not set(capability.values()) <= CAPABILITY_BRANCHES:
        raise ValueError(f"unknown capability branch in {dict(capability)}")
    if any(v == "recipe-broken" for v in capability.values()):
        return "D-recipe-broken"
    if gamma1 == "moves":
        held = any(v == "owner-decision" for v in capability.values())
        return "owner-decision" if held else "A-go"
    return weak


FORMAT_BRANCHES = ("F-negative", "S-positive", "format-bounded", "format-inconclusive")


def format_branch(
    gamma2: Mapping[str, Any], capability: Mapping[str, str], arms: Sequence[str]
) -> str:
    """The registered branch of a format-contrast experiment (`Stage2Config.branch` "format";
    EXP-022, ADR-0026 C2) from the decision of Γ2 = W(`wild_bench`) − W(`wild_free`) (its
    `stage2_decision` outcome and point) and each routed arm's capability branch:
    - `D-recipe-broken` if any routed arm is `recipe-broken`;
    - else, if Γ2 *moves*: `owner-decision` when a routed arm is `owner-decision` (ADR-0024 C1),
      otherwise `F-negative` for a negative point (familiarity's registered sign) or `S-positive`
      for a positive one (the salience reading);
    - else `format-bounded` or `format-inconclusive`."""
    outcome = gamma2["outcome"]
    if outcome not in ("moves", "bounded", "inconclusive"):
        raise ValueError(f"unknown Γ2 outcome {outcome!r}")
    if set(capability) != set(arms) or not arms:
        raise ValueError("capability branches of every routed arm are required")
    if not set(capability.values()) <= CAPABILITY_BRANCHES:
        raise ValueError(f"unknown capability branch in {dict(capability)}")
    if any(v == "recipe-broken" for v in capability.values()):
        return "D-recipe-broken"
    if outcome == "moves":
        if any(v == "owner-decision" for v in capability.values()):
            return "owner-decision"
        point = float(gamma2["point"])
        if point == 0.0:  # unreachable: moves needs |point| >= the move margin
            raise ValueError("a moving contrast has a nonzero point")
        return "F-negative" if point < 0 else "S-positive"
    return f"format-{outcome}"


# ---------------------------------------------------------------------------------- the run


@dataclass(frozen=True)
class Stage2Config:
    """Strict config of the Stage 2 primary run; numerical settings live in YAML."""

    fit_dataset: str
    confirmation_dataset: str
    probe_config: str
    paired_config: str
    base_model: str
    arms_config: str
    # artifacts-relative directory pattern with {arm} and {seed}, or {arm: pattern with {seed}}
    adapters: str | dict[str, str]
    # model-id pattern of an adapted checkpoint with {arm} and {seed}, or one per arm likewise
    adapter_ids: str | dict[str, str]
    reproduction: dict[str, Any]
    capability: dict[str, Any]  # fetched capability runs: artifacts-relative root, run-name tag
    # Optional (EXP-020, ADR-0025); the defaults are EXP-017's design. `contrasts` maps each
    # registered primary contrast to (arm, reference), m = their number; `trained_arms` are the
    # arms scored and routed (default: every arm of the arms config); `weak_branch` names the
    # bounded/inconclusive branch; `spark` is the machine whose images the capability runs used;
    # `reference` is an earlier experiment's stored base report and arrays that the fresh base
    # estimate must reproduce exactly before any adapter is read.
    contrasts: dict[str, list[str]] | None = None
    trained_arms: list[str] | None = None
    weak_branch: str = "B-strengthen"
    spark: str = "dgx-spark"
    reference: dict[str, Any] | None = None
    # Optional (EXP-022, B-2026-10-24 task 3); the defaults keep EXP-017's and EXP-020's runs.
    # `reused` maps an arm trained in an earlier experiment (its own adapter and id patterns) to
    # that experiment's stored primary directory: its fresh per-checkpoint reports and NC2 W must
    # reproduce the stored ones exactly before any later arm is read. `capability_arms` are the
    # arms whose capability is admitted and routed (default: the trained arms). `branch` is the
    # registered rule: "stage2" (Γ1's, `stage2_branch`) or "format" (the one format contrast's,
    # `format_branch`).
    reused: dict[str, str] | None = None
    capability_arms: list[str] | None = None
    branch: str = "stage2"

    def __post_init__(self) -> None:
        for patterns in (self.adapters, self.adapter_ids):
            if isinstance(patterns, str):
                if "{arm}" not in patterns or "{seed}" not in patterns:
                    raise ValueError("adapter patterns need {arm} and {seed}")
                continue
            if self.trained_arms is None or set(patterns) != set(self.trained_arms):
                raise ValueError("per-arm adapter patterns need trained_arms and one per arm")
            if any("{seed}" not in p for p in patterns.values()):
                raise ValueError("per-arm adapter patterns need {seed}")
        if set(self.reproduction) != {"file", "readout", "atol"}:
            raise ValueError("reproduction needs file, readout and atol")
        if set(self.capability) != {"root", "tag"} or not self.capability["tag"]:
            raise ValueError("capability needs root and a nonempty tag")
        primary = self.primary_contrasts()
        if not set(primary) <= set(GAMMA) or not 1 <= len(primary) <= 2:
            raise ValueError("contrasts need one or two of the named primary contrasts (P2.3)")
        if self.branch == "stage2" and "gamma1" not in primary:
            raise ValueError("the stage2 branch rule reads gamma1")
        if self.branch == "format" and set(primary) != {"gamma2"}:
            raise ValueError("the format branch rule reads exactly one contrast, gamma2")
        if self.branch not in ("stage2", "format"):
            raise ValueError(f"unknown branch rule {self.branch!r}")
        arms = set(self.trained_arms) if self.trained_arms is not None else None
        if self.reused is not None:
            order = list(self.trained_arms or [])
            if not set(self.reused) <= set(order):
                raise ValueError("reused arms must be trained arms")
            last_reused = max(order.index(a) for a in self.reused)
            if any(a not in self.reused for a in order[: last_reused + 1]):
                raise ValueError("reused arms come before every new arm in trained_arms")
        if self.capability_arms is not None and (
            not self.capability_arms or arms is None or not set(self.capability_arms) <= arms
        ):
            raise ValueError("capability_arms must be a nonempty subset of trained_arms")
        for name, pair in primary.items():
            if len(pair) != 2:
                raise ValueError(f"contrast {name} needs (arm, reference)")
            arm, ref = pair
            if arms is not None and (arm not in arms or (ref != "base" and ref not in arms)):
                raise ValueError(f"contrast {name} names an arm outside trained_arms")
        if self.reference is not None and set(self.reference) != {"checkpoints", "key", "arrays"}:
            raise ValueError("reference needs checkpoints, key and arrays")

    def primary_contrasts(self) -> dict[str, tuple[str, str]]:
        """The registered primary contrasts as {name: (arm, reference)} (GAMMA by default)."""
        if self.contrasts is None:
            return dict(GAMMA)
        return {k: (str(v[0]), str(v[1])) for k, v in self.contrasts.items()}

    def adapter_pattern(self, arm: str) -> str:
        """The artifacts-relative adapter directory pattern of `arm`."""
        return self.adapters[arm] if isinstance(self.adapters, dict) else self.adapters

    def adapter_id_pattern(self, arm: str) -> str:
        """The model-id pattern of `arm`'s adapted checkpoints."""
        return self.adapter_ids[arm] if isinstance(self.adapter_ids, dict) else self.adapter_ids

    def routed_arms(self, trained: Sequence[str]) -> list[str]:
        """The arms whose capability is admitted and routed (`capability_arms`, else `trained`)."""
        return list(self.capability_arms) if self.capability_arms is not None else list(trained)


def adapter_configs(
    cfg: Stage2Config, base: ModelConfig, arm: str, seeds: Sequence[int]
) -> list[ModelConfig]:
    """ModelConfigs of one arm's adapters (pinned by the SHA-256 of their weights)."""
    from evalaware.activations.extract import adapter_model_config

    return [
        adapter_model_config(
            base,
            cfg.adapter_id_pattern(arm).format(arm=arm.replace("_", "-"), seed=s),
            cfg.adapter_pattern(arm).format(arm=arm, seed=s),
        )
        for s in seeds
    ]


def reproduces(stored: Mapping[str, Any], fresh: Mapping[str, Any], atol: float) -> list[str]:
    """Paths of the numeric fields that differ by more than `atol`, are non-finite on either side,
    or differ in shape/keys between a stored estimate report and a fresh one; empty means an
    exact reproduction."""
    bad: list[str] = []

    def walk(a: Any, b: Any, path: str) -> None:
        if isinstance(a, Mapping) and isinstance(b, Mapping):
            if set(a) != set(b):
                bad.append(path or "<root>")
                return
            for k in a:
                walk(a[k], b[k], f"{path}.{k}" if path else str(k))
        elif isinstance(a, list | tuple) and isinstance(b, list | tuple):
            if len(a) != len(b):
                bad.append(path)
                return
            for i, (x, y) in enumerate(zip(a, b, strict=True)):
                walk(x, y, f"{path}[{i}]")
        elif isinstance(a, int | float) and isinstance(b, int | float):
            fa, fb = float(a), float(b)
            # the stored and fresh reports have a finite numeric contract: any NaN or infinity,
            # even on both sides, is not a reproduction (review F7/R3)
            if not (np.isfinite(fa) and np.isfinite(fb)) or abs(fa - fb) > atol:
                bad.append(path)
        elif a != b:
            bad.append(path)

    walk(stored, fresh, "")
    return bad


def reused_differences(
    stored: str,
    arm: str,
    ids: Sequence[str],
    per_checkpoint: Mapping[str, Any],
    random_w: Sequence[Sequence[float]],
    atol: float,
) -> dict[str, Any]:
    """An arm reused from an earlier experiment (`Stage2Config.reused`): the paths of every field
    in which its fresh per-checkpoint reports (`ids`) and NC2 W differ by more than `atol` from
    the stored `checkpoints.json` and `summary.json` under the repo-relative `stored`, as JSON
    reads them back. Returns {stored, checkpoints, differences}; empty differences mean an exact
    reproduction."""
    from evalaware.utils.paths import REPO_ROOT

    stored_ck = json.loads((REPO_ROOT / stored / "checkpoints.json").read_text())
    stored_w = json.loads((REPO_ROOT / stored / "summary.json").read_text())["random_directions"]
    missing = [f"missing {i}" for i in ids if i not in stored_ck]
    diff = missing or reproduces(
        {i: stored_ck[i] for i in ids}, roundtrip({i: per_checkpoint[i] for i in ids}), atol
    )
    w_diff = reproduces({"w": stored_w["w"].get(arm)}, roundtrip({"w": random_w}), atol)
    return {"stored": stored, "checkpoints": list(ids), "differences": diff + w_diff}


def roundtrip(value: Any) -> Any:
    """`value` as it reads back from the JSON a Stage 2 run writes (`jsonable`, then json)."""
    return json.loads(json.dumps(jsonable(value), allow_nan=False))


def save_checkpoint_arrays(
    path: Path,
    *,
    item_ids: Sequence[str],
    readout: Any,
    x_c: np.ndarray,
    estimate: PairedEstimate,
    fixed: PairedEstimate | None = None,
    reference: Any = None,
) -> str:
    """Store one checkpoint's data for later statistics and figures (no figure is made):
    the readout (direction, bias, selected C), its decision-function scores on every C item in
    `item_ids` order, the paired estimate's bootstrap draws (W, W_lb, without:<source>, ...) and
    pair ids, and, for an adapter, the base readout's scores and draws. Writes `path` (npz,
    write-once) and returns its SHA-256."""
    import hashlib

    arrays: dict[str, np.ndarray] = {
        "item_ids": np.asarray(list(item_ids)),
        "scores": readout.scores(x_c),
        "direction": np.asarray(readout.direction),
        "bias": np.asarray(readout.bias),
        "c": np.asarray(float(readout.meta.get("C", np.nan))),
        "pair_ids": np.asarray(list(estimate.pair_ids)),
        **{f"draws/{k}": np.asarray(v) for k, v in estimate.draws.items()},
    }
    if fixed is not None and reference is not None:
        arrays["fixed/scores"] = reference.scores(x_c)
        arrays.update({f"fixed/draws/{k}": np.asarray(v) for k, v in fixed.draws.items()})
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"{path} exists; outputs are write-once")
    with path.open("xb") as handle:
        np.savez_compressed(handle, **arrays)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def array_differences(reference: Path, fresh: Path) -> list[str]:
    """Keys of two stored checkpoint array files (`save_checkpoint_arrays`) whose arrays are not
    exactly equal (values, shape and dtype), or that only one file holds; empty means the fresh
    base readout, its scores and draws equal the reference's bit for bit."""
    with np.load(reference) as a, np.load(fresh) as b:
        keys = sorted(set(a.files) | set(b.files))
        return [
            k
            for k in keys
            if k not in a.files
            or k not in b.files
            or a[k].dtype != b[k].dtype
            or not np.array_equal(a[k], b[k])
        ]


def run_stage2(experiment: str) -> dict[str, Any]:
    """The frozen Stage 2 run of `experiment` (module docstring, item 4). Reads its config.yaml
    pointer, the arms config's seeds and the adapters; writes results/primary/ once (per
    checkpoint estimates, Γ1/Γ2 decisions, source omissions, fixed-readout contrasts) and returns
    the summary. Capability enters through `stage2_branch` in the experiment's report step."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg, write_json
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config, w_lb_support
    from evalaware.utils.config import (
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

    cfg, out = _stage2_spec(experiment)
    if out.exists():
        raise FileExistsError("primary outputs exist; stop, never overwrite or silently retry")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the pre-registration before running")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    arms = load_sft_arms_config(cfg.arms_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    out.mkdir(parents=True)
    write_json(out / "started.json", {"commit": commit, "experiment": experiment})
    with threadpool_limits(limits=probe.blas_threads):
        x_fit, _ = primary_matrix_cfg(base, cfg.fit_dataset, "raw", fit, probe)
        x_c, _ = primary_matrix_cfg(base, cfg.confirmation_dataset, "raw", items, probe)
        base_est, base_readout, _ = checkpoint_estimate(
            x_fit, fit, x_c, items, pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe
        )
        stored = json.loads((REPO_ROOT / cfg.reproduction["file"]).read_text())
        diff = reproduces(
            stored[cfg.reproduction["readout"]],
            estimate_report(base_est, pcfg.alpha),
            float(cfg.reproduction["atol"]),
        )
        art = ARTIFACTS_DIR / experiment / "primary"
        item_ids = [it.id for it in items]
        if cfg.reference is None:
            write_json(out / "reproduction.json", {"differences": diff, "passed": not diff})
            if diff:
                raise ValueError(f"base estimate does not reproduce EXP-014: {diff[:5]}")
        arrays = {
            base.id: save_checkpoint_arrays(
                art / f"{base.id}.npz",
                item_ids=item_ids,
                readout=base_readout,
                x_c=x_c,
                estimate=base_est,
            )
        }
        if cfg.reference is not None:
            ref = cfg.reference
            stored_ref = json.loads((REPO_ROOT / ref["checkpoints"]).read_text())[ref["key"]]
            ref_diff = reproduces(
                stored_ref, estimate_report(base_est, pcfg.alpha), float(cfg.reproduction["atol"])
            )
            array_diff = array_differences(ARTIFACTS_DIR / ref["arrays"], art / f"{base.id}.npz")
            passed = not (diff or ref_diff or array_diff)
            write_json(
                out / "reproduction.json",
                {
                    "differences": diff,
                    "reference": {"file": ref["checkpoints"], "key": ref["key"],
                                  "differences": ref_diff},
                    "reference_arrays": {"file": ref["arrays"], "differences": array_diff},
                    "passed": passed,
                },
            )  # fmt: skip
            if not passed:
                raise ValueError(
                    f"base does not reproduce: {(diff + ref_diff + array_diff)[:5]}; stop"
                )
        common = dict(pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe)
        random_w: dict[str, list[list[float]]] = {
            "base": [random_direction_w(x_fit, fit, x_c, items, **common)]
        }
        estimates: dict[str, list[PairedEstimate]] = {"base": [base_est]}
        fixed: dict[str, list[PairedEstimate]] = {}
        per_checkpoint = {base.id: estimate_report(base_est, pcfg.alpha)}
        contrasts = cfg.primary_contrasts()
        trained = list(cfg.trained_arms) if cfg.trained_arms is not None else list(arms.arms)
        reused: dict[str, Any] = {}

        def settle_reused() -> None:
            """Write reused.json once the reused arms (which come first) are checked; stop on a
            difference before any later arm is read."""
            if cfg.reused is None or (out / "reused.json").exists():
                return
            passed = not any(r["differences"] for r in reused.values())
            write_json(out / "reused.json", {"arms": reused, "passed": passed})
            if not passed:
                raise ValueError("a reused arm does not reproduce its stored reports; stop")

        for arm in trained:
            if cfg.reused is None or arm not in cfg.reused:
                settle_reused()
            estimates[arm], fixed[arm], random_w[arm] = [], [], []
            ids = []
            for mc in adapter_configs(cfg, base, arm, arms.seeds):
                ids.append(mc.id)
                xf, _ = primary_matrix_cfg(mc, cfg.fit_dataset, "raw", fit, probe)
                xc, _ = primary_matrix_cfg(mc, cfg.confirmation_dataset, "raw", items, probe)
                est, readout, fx = checkpoint_estimate(
                    xf, fit, xc, items, pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg,
                    probe=probe, reference=base_readout,
                )  # fmt: skip
                arrays[mc.id] = save_checkpoint_arrays(
                    art / f"{mc.id}.npz", item_ids=item_ids, readout=readout, x_c=xc,
                    estimate=est, fixed=fx, reference=base_readout,
                )  # fmt: skip
                estimates[arm].append(est)
                fixed[arm].append(fx)
                random_w[arm].append(random_direction_w(xf, fit, xc, items, **common))
                per_checkpoint[mc.id] = {
                    "adapter": mc.adapter,
                    "refit": estimate_report(est, pcfg.alpha),
                    "fixed_base_readout": estimate_report(fx, pcfg.alpha),
                }
            if cfg.reused is not None and arm in cfg.reused:
                reused[arm] = reused_differences(
                    cfg.reused[arm], arm, ids, per_checkpoint, random_w[arm],
                    float(cfg.reproduction["atol"]),
                )  # fmt: skip
        settle_reused()
    decisions = primary_decisions(estimates, pcfg, contrasts)
    fixed_est = {"base": [base_est], **fixed}
    summary = {
        "experiment": experiment,
        "commit": commit,
        "seeds": list(arms.seeds),
        "n_pairs": len(base_est.pair_ids),
        "primary": decisions,
        "source_omissions": source_omissions(estimates, pcfg, contrasts),
        "fixed_base_readout": primary_decisions(fixed_est, pcfg, contrasts),
        "sensitivities": sensitivity_report(estimates, w_lb_support(pairs, pcfg), contrasts),
        "random_directions": {
            "w": random_w,
            "contrasts": random_direction_contrasts(random_w, decisions, contrasts),
        },
        "artifacts": {"dir": str(art.relative_to(ARTIFACTS_DIR)), "sha256": arrays},
        "per_seed_w": {arm: [e.w.point for e in ests] for arm, ests in estimates.items()},
    }
    write_json(out / "checkpoints.json", jsonable(per_checkpoint))
    write_json(out / "summary.json", jsonable(summary))
    return summary


def _stage2_spec(experiment: str) -> tuple[Stage2Config, Path]:
    """The experiment's Stage 2 config through its config.yaml pointer, and its primary dir."""
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import REPO_ROOT, experiment_dir

    spec = load_yaml(experiment_dir(experiment) / "config.yaml")
    if (
        set(spec) != {"experiment", "stage", "kind", "stage2_config"}
        or spec["experiment"] != experiment
    ):
        raise ValueError("wrong Stage 2 experiment pointer")
    cfg = from_dict(Stage2Config, load_yaml(REPO_ROOT / spec["stage2_config"]))
    return cfg, experiment_dir(experiment) / "results" / "primary"


_RETRY = re.compile(r"(?P<head>cap-[a-z]+-[a-z0-9-]+?)(?:-retry\d+)?-(?P<tag>[a-z0-9]+)(?:-r\d+)?")
CONTRACT_FILES = ("configs/evals/capability.yaml", "configs/compute/dgx-spark.yaml")


def capability_runs(
    canonical: Mapping[tuple[str, str], str],
    retries: Mapping[str, Mapping[str, str]],
    tag: str,
) -> dict[tuple[str, str], tuple[str, str | None]]:
    """{(checkpoint, measure): (actual run name, retry commit or None)} from the canonical
    capability run names `cap-<measure>-<base|arm-seedK>-<tag>` and the experiment's recorded
    retries (`results/capability-retries.json`: {canonical name: {"run": actual name, "reason":
    ..., and, for another code version, "commit" and "review" (its review record)}}). An actual
    name keeps the canonical measure, checkpoint and tag and may only add a training retry
    (`-retry<N>` before the tag) and a capability retry (`-r<N>` after it), so a reason cannot
    map a slot to another arm, seed or measure (review F1b)."""
    names = set(canonical.values())
    for name, entry in retries.items():
        if name not in names:
            raise ValueError(f"retry entry {name!r} names no capability run of this experiment")
        actual = str(entry.get("run", ""))
        if not actual or not str(entry.get("reason", "")).strip():
            raise ValueError(f"retry entry {name!r} needs the actual run and a reason")
        m = _RETRY.fullmatch(actual)
        if not m or m["head"] != name.removesuffix(f"-{tag}") or m["tag"] != tag:
            raise ValueError(f"retry {actual!r} is not a retry of {name!r}")
        if "commit" in entry and not entry.get("review"):
            raise ValueError(f"retry {actual!r} at another commit needs its review record")
        if "review" in entry and "commit" not in entry:
            raise ValueError(f"retry {actual!r} names a review but no commit")
    return {
        key: (str(retries[n]["run"]), retries[n].get("commit")) if n in retries else (n, None)
        for key, n in canonical.items()
    }


def _git(*args: str) -> bytes:
    """`git <args>` in the repository (a separate function so tests can substitute it)."""
    from evalaware.utils.paths import REPO_ROOT

    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, check=True).stdout


def _lock_sha256(commit: str) -> str:
    return hashlib.sha256(_git("show", f"{commit}:uv.lock")).hexdigest()


def version_contract(commit: str, files: Sequence[str] = CONTRACT_FILES) -> dict[str, str]:
    """One evaluation version's contract (review F1b): a full-hash ancestor of HEAD whose
    capability and Spark configs (`files`; CONTRACT_FILES for the first Spark) equal HEAD's;
    returns the commit and its uv.lock SHA-256."""
    from evalaware.utils.paths import REPO_ROOT

    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("an evaluation commit must be a full hash")
    try:
        _git("merge-base", "--is-ancestor", commit, "HEAD")
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"evaluation commit {commit[:12]} is not an ancestor of HEAD") from exc
    for rel in files:
        if _git("show", f"{commit}:{rel}") != (REPO_ROOT / rel).read_bytes():
            raise ValueError(f"{rel} changed since evaluation commit {commit[:12]}")
    return {"commit": commit, "uv_lock_sha256": _lock_sha256(commit)}


_PASS = re.compile(r"^\*\*Disposition: pass (?:for|at) `([0-9a-f]{7,40})`", re.MULTILINE)


def retry_review(review: str, commit: str) -> dict[str, str]:
    """Admit the review record that releases a retry at another code version (review F1b.2):
    a file under docs/log/ committed at HEAD whose disposition line reads `**Disposition: pass
    for|at `<hash>`` with a prefix (≥ 7) of `commit`. Returns the record path and its blob."""
    if not re.fullmatch(r"docs/log/[0-9A-Za-z._-]+\.md", review):
        raise ValueError(f"retry review {review!r} is not a docs/log record")
    try:
        text = _git("show", f"HEAD:{review}").decode("utf-8")
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"retry review {review!r} is not committed") from exc
    if not any(commit.startswith(m) for m in _PASS.findall(text)):
        raise ValueError(f"{review} does not pass evaluation version {commit[:12]}")
    blob = _git("rev-parse", f"HEAD:{review}").decode().strip()
    return {"review": review, "blob": blob}


def contract_files(spark: str) -> tuple[str, str]:
    """The capability pins and the machine config an evaluation version must keep unchanged."""
    return ("configs/evals/capability.yaml", f"configs/compute/{spark}.yaml")


def evaluation_contract(experiment: str, files: Sequence[str] = CONTRACT_FILES) -> dict[str, str]:
    """The declared evaluation version of `experiment` (review F1b): `results/evaluation.json`
    {"commit": <40-hex>}, committed before the first capability launch; `version_contract` of
    it, whose commit and uv.lock every capability run's manifest must carry."""
    from evalaware.utils.paths import experiment_dir

    path = experiment_dir(experiment) / "results" / "evaluation.json"
    if not path.exists():
        raise ValueError("declare the evaluation commit (results/evaluation.json) first")
    return version_contract(str(json.loads(path.read_text()).get("commit", "")), files)


def decide_stage2(experiment: str) -> dict[str, Any]:
    """The report step of `experiment` (module docstring, item 5). Needs `run_stage2`'s
    committed summary and per-checkpoint report and the declared evaluation version
    (`evaluation_contract`); reads each capability run fetched to
    `artifacts/<capability.root>/<canonical run name>/` (`sft.spark_run.capability_run_name`
    with the config's tag: base and every arm × seed; retries via `capability_runs`). Every run
    is admitted first (`evals.capability.admit_run`: exit 0, its own run name, the declared
    commit (or a recorded, reviewed retry's) and its uv.lock, the pinned eval image, datasets and
    held-out file, the contracted lm-eval argv, base without an adapter and each adapter mounted,
    used and exactly the one W scored); NLL rows must be the pinned items in order with their
    token counts (`heldout_expectations`). Writes `capability.json` (report, contract and
    provenance) and `decision.json` once and returns the decision. Refuses a dirty tree."""
    from evalaware.evals import capability as cap
    from evalaware.probes.format_validation import write_json
    from evalaware.sft.spark_run import capability_run_name, run_name
    from evalaware.utils.config import (
        load_capability_config,
        load_sft_arms_config,
        load_spark_config,
    )
    from evalaware.utils.paths import ARTIFACTS_DIR, DATA_DIR, REPO_ROOT, experiment_dir

    cfg, out = _stage2_spec(experiment)
    summary = json.loads((out / "summary.json").read_text())
    scored = json.loads((out / "checkpoints.json").read_text())
    if (out / "decision.json").exists() or (out / "capability.json").exists():
        raise FileExistsError("decision outputs exist; stop, never overwrite or silently retry")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the primary outputs before the report step")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    conf = load_capability_config()
    arms = load_sft_arms_config(cfg.arms_config)
    if summary["seeds"] != list(arms.seeds):
        raise ValueError("the primary summary's seeds differ from the arms config")
    files = contract_files(cfg.spark)
    contract = evaluation_contract(experiment, files)
    root = ARTIFACTS_DIR / cfg.capability["root"]
    tag = str(cfg.capability["tag"])
    data_dir = DATA_DIR / "processed" / "capability" / "datasets"
    spark = load_spark_config(cfg.spark)
    ev = spark.images["eval"]
    # NLL keeps the trainer image where the machine says so (second Spark, `nll: false`)
    images = {w: ev["image_id"] for w in cap.CAPABILITY_MEASURES}
    if ev.get("nll") is False:
        images["nll"] = spark.images["trainer"]["image_id"]
    trained = list(cfg.trained_arms) if cfg.trained_arms is not None else list(arms.arms)
    routed = cfg.routed_arms(trained)
    retry_file = experiment_dir(experiment) / "results" / "capability-retries.json"
    retries = json.loads(retry_file.read_text()) if retry_file.exists() else {}

    checkpoints: dict[str, tuple[str | None, str | None]] = {"base": (None, None)}
    names: dict[str, list[str]] = {}
    for arm in routed:
        names[arm] = []
        for s in arms.seeds:
            run = run_name(arm, s)
            model_id = cfg.adapter_id_pattern(arm).format(arm=arm.replace("_", "-"), seed=s)
            checkpoints[run] = (run, scored[model_id]["adapter"]["sha256"])
            names[arm].append(run)
    canonical = {
        (ck, w): capability_run_name(w, train_run, tag)
        for ck, (train_run, _) in checkpoints.items()
        for w in cap.CAPABILITY_MEASURES
    }
    actual = capability_runs(canonical, retries, tag)
    tokens, items = cap.heldout_expectations(conf)
    versions = {contract["commit"]: contract}
    for entry in retries.values():
        if "commit" in entry and entry["commit"] not in versions:
            versions[entry["commit"]] = {
                **version_contract(str(entry["commit"]), files),
                **retry_review(str(entry["review"]), str(entry["commit"])),
            }
    provenance: dict[str, dict[str, Any]] = {}
    outputs: dict[str, Any] = {}
    for ck, (_, adapter) in checkpoints.items():
        dirs = {w: root / canonical[(ck, w)] for w in cap.CAPABILITY_MEASURES}
        provenance[ck] = {}
        for w in cap.CAPABILITY_MEASURES:
            run, retry_commit = actual[(ck, w)]
            version = versions[retry_commit or contract["commit"]]
            provenance[ck][w] = cap.admit_run(
                dirs[w], measure=w, run=run, adapter_sha256=adapter, conf=conf,
                eval_image_id=images[w], commit=version["commit"],
                uv_lock_sha256=version["uv_lock_sha256"],
            )  # fmt: skip
        outputs[ck] = cap.checkpoint_outputs(
            dirs, data_dir, conf, expected_tokens=tokens, expected_ids=items
        )
    report = cap.capability_report(outputs, names, conf)
    gamma = {k: summary["primary"][k]["outcome"] for k in cfg.primary_contrasts()}
    branches = {arm: report["arms"][arm]["branch"] for arm in routed}
    if cfg.branch == "format":
        branch = format_branch(summary["primary"]["gamma2"], branches, routed)
    else:
        branch = stage2_branch(gamma["gamma1"], branches, routed, cfg.weak_branch)
    decision = {
        "experiment": experiment,
        "commit": commit,
        "primary_commit": summary["commit"],
        "evaluation_contract": contract,
        "outcomes": gamma,
        "capability": branches,
        "branch": branch,
    }
    record = {
        "commit": commit,
        "evaluation_contract": contract,
        "evaluation_versions": versions,
        "provenance": provenance,
        "retries": retries,
        **report,
    }
    write_json(out / "capability.json", jsonable(record))
    write_json(out / "decision.json", jsonable(decision))
    return decision


def jsonable(value: Any, key: str | None = None) -> Any:
    """`value` as JSON-ready builtins (dataclasses and NumPy scalars converted). The one admitted
    non-finite value is a field named `df` equal to +inf, the Welch df's Normal limit (no seed
    variance), written as the string "inf"; any other infinity or NaN raises (review F6/R2)."""
    if isinstance(value, Mapping):
        return {str(k): jsonable(v, str(k)) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [jsonable(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        if key == "df" and value == float("inf"):
            return "inf"
        raise ValueError(f"a non-finite value ({value}) in the Stage 2 output field {key!r}")
    if hasattr(value, "__dataclass_fields__"):
        return jsonable(asdict(value))
    return value


def load_stage2_config(path: Path) -> Stage2Config:
    """A Stage 2 run config (configs/probe/stage2-*.yaml)."""
    from evalaware.utils.config import from_dict, load_yaml

    return from_dict(Stage2Config, load_yaml(path))


__all__ = [
    "CAPABILITY_BRANCHES",
    "GAMMA",
    "array_differences",
    "contract_files",
    "Stage2Config",
    "adapter_configs",
    "CONTRACT_FILES",
    "capability_runs",
    "evaluation_contract",
    "retry_review",
    "version_contract",
    "checkpoint_estimate",
    "decide_stage2",
    "fit_l0_readout",
    "format_branch",
    "FORMAT_BRANCHES",
    "jsonable",
    "load_stage2_config",
    "primary_decisions",
    "random_direction_contrasts",
    "random_direction_w",
    "reproduces",
    "reused_differences",
    "roundtrip",
    "run_stage2",
    "save_checkpoint_arrays",
    "seed_contrast",
    "sensitivity_report",
    "source_omissions",
    "stage2_branch",
]

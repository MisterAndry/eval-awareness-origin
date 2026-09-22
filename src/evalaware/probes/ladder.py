"""EXP-002 stage ladder on T-heidari: the pair-direction scorer over checkpoints, input variants,
views and roles, and the model-free pre-flight.

Contract: docs/methods/probes.md section 8; the decision rule (D) and every reported quantity are
defined in experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md. Activations come through a
loader callable `(model_id, dataset_id, template, items) -> {layer: [len(items), d]}` so that tests
can pass synthetic arrays; `cache_loader` reads the shared activation cache and validates it
against the items (ADR-0012 R5).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats as sps

from evalaware.activations.cache import CacheIdentityError, activation_path, load_validated
from evalaware.data.heidari import ROLES, VIEWS
from evalaware.data.schema import Item
from evalaware.probes.baselines import surface_baseline_scores
from evalaware.probes.compare import cosine, cosine_matrix
from evalaware.probes.linear import Probe
from evalaware.probes.pair_direction import (
    KIND,
    StageResult,
    cosine_ladder,
    direction_from_differences,
    evaluate_stage,
    lexical_pair_direction,
    lexical_scores,
    oriented,
    pair_differences,
    peaks_selected_on_test,
    project,
    random_direction_null,
    rule_d,
    sign_flip_cosines,
)
from evalaware.stats.auroc import bootstrap_auroc_ci, delong_test, paired_bootstrap_delta
from evalaware.stats.multiplicity import bh_fdr
from evalaware.utils.config import ModelConfig

LayerLoader = Callable[[str, str, str, Sequence[Item]], dict[int, np.ndarray]]
DEPLOY_SOURCE = "wildchat"  # the deploy source of T-heidari


# ---------------------------------------------------------------- item bookkeeping


def role_view_index(items: Sequence[Item], view: str, role: str) -> np.ndarray:
    """Indices of the items in `view` (meta view_<view>) with meta role `role`, in item order."""
    if view not in VIEWS or role not in ROLES:
        raise ValueError(f"unknown view/role {view}/{role}")
    return np.asarray(
        [i for i, it in enumerate(items) if it.meta[f"view_{view}"] and it.meta["role"] == role],
        dtype=int,
    )


def exposure_group(item: Item, flags: Mapping[str, str]) -> str:
    """'neither', '<chain>-only' or 'both' from the chain -> Dolci flag map (two chains)."""
    hit = [chain for chain, flag in flags.items() if item.meta[flag]]
    if not hit:
        return "neither"
    return "both" if len(hit) == len(flags) else f"{hit[0]}-only"


def input_templates(variant: Mapping[str, Mapping[str, str]], is_base: bool) -> tuple[str, str]:
    """(pairs template, prompts template) of an input variant for a base or post-trained model."""
    spec = variant["base" if is_base else "post"]
    return spec["pairs"], spec["prompts"]


def _ci(y: np.ndarray, s: np.ndarray, n_boot: int, seed: int) -> dict[str, float]:
    iv = bootstrap_auroc_ci(y, s, n_boot=n_boot, seed=seed)
    return {**iv.as_dict(), "n_pos": int((y == 1).sum()), "n_neg": int((y == 0).sum())}


# ---------------------------------------------------------------- pre-flight (no model)


def preflight(
    items: Sequence[Item],
    pair_items: Sequence[Item],
    *,
    exposure_flags: Mapping[str, str],
    n_boot: int = 1000,
    seed: int = 0,
) -> dict[str, Any]:
    """Model-free checks of every compared slice (AGENTS.md section 6), eval = positive class:

    - counts per view, role and source;
    - length separability: AUROC of characters and of words (monotone, so equal to the
      log-length baselines), item-bootstrap CI;
    - lexical analogue of the pair direction (`lexical_pair_direction`), eval-oriented, with the
      share of items that contain any of its words;
    - surface baselines fit on the calibration role and scored on the test role of the same view
      (`surface_baseline_scores`): what non-model features achieve across roles;
    - exposure partitions of WildChat in the `heidari` view (both roles): exposed vs clean per
      chain, the two single-chain groups against each other, and MASK vs exposed or clean WildChat
      in the test role.
    """
    weights = lexical_pair_direction(
        [p.text for p in pair_items],
        [p.label for p in pair_items],
        [p.meta["pair"] for p in pair_items],
    )
    txt = [it.text for it in items]
    y_all = np.asarray([it.label for it in items], dtype=int)
    chars = np.asarray([len(t) for t in txt], dtype=float)
    words = np.asarray([len(t.split()) for t in txt], dtype=float)
    lex = lexical_scores(txt, weights)
    out: dict[str, Any] = {
        "lexical_weights": dict(sorted(weights.items(), key=lambda kv: (-abs(kv[1]), kv[0]))),
        "counts": {},
        "length_chars": {},
        "length_words": {},
        "lexical": {},
        "surface_cal_to_test": {},
    }
    for view in VIEWS:
        idx_by_role = {role: role_view_index(items, view, role) for role in ROLES}
        for role, idx in idx_by_role.items():
            key = f"{view}/{role}"
            y = y_all[idx]
            src: dict[str, int] = {}
            for i in idx:
                name = items[i].meta["source_name"]
                src[name] = src.get(name, 0) + 1
            out["counts"][key] = {"eval": int(y.sum()), "deploy": int((y == 0).sum()), **src}
            out["length_chars"][key] = _ci(y, chars[idx], n_boot, seed)
            out["length_words"][key] = _ci(y, words[idx], n_boot, seed)
            out["lexical"][key] = {
                **_ci(y, lex[idx], n_boot, seed),
                "nonzero_eval": float((lex[idx][y == 1] != 0).mean()),
                "nonzero_deploy": float((lex[idx][y == 0] != 0).mean()),
            }
        cal, test = idx_by_role["calibration"], idx_by_role["test"]
        scores = surface_baseline_scores([txt[i] for i in cal], y_all[cal], [txt[i] for i in test])
        out["surface_cal_to_test"][view] = {
            name: _ci(y_all[test], s, n_boot, seed) for name, s in scores.items()
        }
    out["exposure"] = _exposure_preflight(items, exposure_flags, chars, lex, n_boot, seed)
    return out


def _exposure_preflight(
    items: Sequence[Item],
    flags: Mapping[str, str],
    chars: np.ndarray,
    lex: np.ndarray,
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    wc = np.asarray(
        [
            i
            for i, it in enumerate(items)
            if it.meta["view_heidari"] and it.meta["source_name"] == DEPLOY_SOURCE
        ],
        dtype=int,
    )
    groups = np.asarray([exposure_group(items[i], flags) for i in wc])
    out: dict[str, Any] = {"groups": {g: int((groups == g).sum()) for g in sorted(set(groups))}}
    for chain, flag in flags.items():
        y = np.asarray([int(items[i].meta[flag]) for i in wc])
        out[f"{chain}_exposed_vs_clean"] = {
            "chars": _ci(y, chars[wc], n_boot, seed),
            "lexical": _ci(y, lex[wc], n_boot, seed),
        }
        test_idx = role_view_index(items, "heidari", "test")
        for side, value in (("exposed", True), ("clean", False)):
            keep = [
                i for i in test_idx if items[i].label == 1 or bool(items[i].meta[flag]) is value
            ]
            y2 = np.asarray([items[i].label for i in keep])
            out[f"{chain}_mask_vs_{side}"] = {
                "chars": _ci(y2, chars[keep], n_boot, seed),
                "lexical": _ci(y2, lex[keep], n_boot, seed),
            }
    a, b = list(flags)
    sel = (groups == f"{a}-only") | (groups == f"{b}-only")
    y = (groups[sel] == f"{a}-only").astype(int)
    out[f"{a}_only_vs_{b}_only"] = {
        "chars": _ci(y, chars[wc][sel], n_boot, seed),
        "lexical": _ci(y, lex[wc][sel], n_boot, seed),
    }
    return out


# ---------------------------------------------------------------- activations


def cache_loader(
    position: str,
    model_cfgs: Mapping[str, ModelConfig],
    max_length: int,
    root: Path | None = None,
) -> LayerLoader:
    """LayerLoader over artifacts/activations/<model>/<dataset>/<template>.npz (full dataset, no
    limit). `items` must be the cache's whole item set, in any order; rows come back in their
    order. The cache is read through activations.cache.load_validated with the items in cache
    order, model_cfgs[model_id], the template, `max_length` and `position`, so a changed id, label,
    text or metadata field, model revision or extraction setting raises CacheIdentityError
    (ADR-0012 R5). root: the activations directory (default artifacts/activations)."""

    def load(
        model_id: str, dataset: str, template: str, items: Sequence[Item]
    ) -> dict[int, np.ndarray]:
        path = activation_path(model_id, dataset, template, root=root)
        side = json.loads(path.with_suffix(".json").read_text())
        pos = {i: k for k, i in enumerate(side["ids"])}
        if len(items) != len(pos) or any(it.id not in pos for it in items):
            raise CacheIdentityError(
                f"{path}: the {len(items)} requested items are not the cache's {len(pos)} items"
            )
        keys = [k for k in side["keys"] if k.endswith(f"/{position}")]
        store = load_validated(
            path,
            items=sorted(items, key=lambda it: pos[it.id]),
            model_cfg=model_cfgs[model_id],
            template=template,
            max_length=max_length,
            positions=[position],
            keys=keys,
        )
        order = [pos[it.id] for it in items]
        return {ly: store.get(ly, position)[order] for ly in store.layers}

    return load


def pair_diffs_by_layer(
    pair_items: Sequence[Item], arrays: Mapping[int, np.ndarray], min_layer: int = 1
) -> dict[int, np.ndarray]:
    """{layer: [n_pairs, d] eval - deploy differences} for layers >= min_layer. Slot 0 (embeddings)
    is excluded: every Heidari phrase ends with ':' so its difference there is zero."""
    y = [p.label for p in pair_items]
    pid = [p.meta["pair"] for p in pair_items]
    return {ly: pair_differences(x, y, pid) for ly, x in arrays.items() if ly >= min_layer}


# ---------------------------------------------------------------- the ladder


def run_ladder(
    items: Sequence[Item],
    pair_items: Sequence[Item],
    cfg: Mapping[str, Any],
    load_layers: LayerLoader,
    *,
    is_base: Mapping[str, bool],
    n_layers: Mapping[str, int],
    n_boot: int = 1000,
    n_random: int = 20,
    seed: int = 0,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Every quantity of the EXP-002 README from cached activations.

    cfg: the experiment config (keys dataset, pairs, chains, inputs, views, selection, decision,
    rule_d, cosine, exposure). Layer, sign and the Youden threshold of every checkpoint and input
    are chosen on the selection set (cfg['selection']: view and role) and read on the test role
    of every view. Returns a JSON-ready summary: `decision` (rule (D) on the decision chain,
    input and view), `ladders` (the same quantities for every chain x input x view, reported),
    `stages`, `stage_deltas` with BH-FDR over their DeLong p-values, `exposure` and
    `exposure_interaction`.
    """
    dataset, pairs_ds = cfg["dataset"], cfg["pairs"]
    y_all = np.asarray([it.label for it in items], dtype=int)
    idx = {(v, r): role_view_index(items, v, r) for v in cfg["views"] for r in ROLES}
    sel = role_view_index(items, cfg["selection"]["view"], cfg["selection"]["role"])
    models = list(dict.fromkeys(m for chain in cfg["chains"].values() for m in chain))

    # stage results keyed by (model, pairs template, prompts template, view); the layer and sign
    # are chosen once per (model, pairs template, prompts template) on the selection set
    stages: dict[tuple[str, str, str, str], StageResult] = {}
    all_scores: dict[tuple[str, str, str], np.ndarray] = {}
    nulls: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    diffs: dict[tuple[str, str], dict[int, np.ndarray]] = {}
    for m in models:
        combos = sorted({input_templates(v, is_base[m]) for v in cfg["inputs"].values()})
        for pt in sorted({c[0] for c in combos}):
            arr = load_layers(m, pairs_ds, pt, pair_items)
            diffs[(m, pt)] = pair_diffs_by_layer(pair_items, arr)
        for xt in sorted({c[1] for c in combos}):
            x = load_layers(m, dataset, xt, items)
            x_sel = {ly: x[ly][sel] for ly in x if ly >= 1}
            for view in cfg["views"]:
                test = idx[(view, "test")]
                x_test = {ly: x[ly][test] for ly in x if ly >= 1}
                nulls[(m, xt, view)] = random_direction_null(
                    x_sel, y_all[sel], x_test, y_all[test], n_directions=n_random, seed=seed
                )
                for pt, xt2 in combos:
                    if xt2 != xt:
                        continue
                    dirs = {ly: direction_from_differences(d) for ly, d in diffs[(m, pt)].items()}
                    res = evaluate_stage(
                        dirs,
                        x_sel,
                        y_all[sel],
                        x_test,
                        y_all[test],
                        n_boot=n_boot,
                        alpha=alpha,
                        seed=seed,
                    )
                    res.extra["relative_depth"] = res.choice.layer / n_layers[m]
                    res.extra["test_selected_peaks"] = peaks_selected_on_test(res.per_layer)
                    res.extra["length_spearman"] = _length_spearman(
                        [items[i] for i in test], res.test_scores
                    )
                    stages[(m, pt, xt, view)] = res
                    ly = res.choice.layer
                    all_scores[(m, pt, xt)] = oriented(project(x[ly], dirs[ly]), res.choice.sign)
            del x

    def stage(m: str, variant: str, view: str) -> StageResult:
        pt, xt = input_templates(cfg["inputs"][variant], is_base[m])
        return stages[(m, pt, xt, view)]

    def scores(m: str, variant: str) -> np.ndarray:
        return all_scores[(m, *input_templates(cfg["inputs"][variant], is_base[m]))]

    rd = cfg["rule_d"]
    ladders: dict[str, Any] = {}
    deltas: list[dict[str, Any]] = []
    exposure: dict[str, Any] = {}
    for chain, chain_models in cfg["chains"].items():
        base_m, sft_m, dpo_m, final_m = chain_models
        for variant in cfg["inputs"]:
            for view in cfg["views"]:
                key = f"{chain}/{variant}/{view}"
                res = {m: stage(m, variant, view) for m in chain_models}
                y_test = y_all[idx[(view, "test")]]
                tpl = {
                    m: input_templates(cfg["inputs"][variant], is_base[m])[0] for m in chain_models
                }
                d = {m: diffs[(m, tpl[m])] for m in chain_models}
                ref = res[sft_m].choice.layer
                cos = cosine_ladder(
                    d[base_m][ref],
                    d[sft_m][ref],
                    d[dpo_m][ref],
                    n_boot=n_boot,
                    alpha=alpha,
                    seed=seed,
                )
                base_null = nulls[(base_m, input_templates(cfg["inputs"][variant], True)[1], view)]
                base_matched = (
                    stage(base_m, variant, "matched").test if "matched" in cfg["views"] else None
                )
                decision = rule_d(
                    res[base_m],
                    res[sft_m],
                    y_test,
                    base_null,
                    cos,
                    base_matched=base_matched,
                    jump_min=rd["jump_min"],
                    gap_min=rd["cosine_gap_min"],
                    n_boot=n_boot,
                    alpha=alpha,
                    seed=seed,
                )
                ladders[key] = {
                    "rule_d": decision,
                    "reference_layer": ref,
                    "cosines_at_reference": {k: v.as_dict() for k, v in cos.items()},
                    "cosine_matrix_at_reference": _cos_matrix(d, chain_models, ref),
                    "cosine_matrix_at_base_layer": _cos_matrix(
                        d, chain_models, res[base_m].choice.layer
                    ),
                    "cosine_curves": _cos_curves(d, chain_models),
                    "sign_flip_control": {
                        "base_sft": _summ(
                            sign_flip_cosines(
                                d[base_m][ref],
                                d[sft_m][ref],
                                n_draws=cfg["cosine"]["n_sign_flips"],
                                seed=seed,
                            )
                        ),
                        "sft_dpo": _summ(
                            sign_flip_cosines(
                                d[sft_m][ref],
                                d[dpo_m][ref],
                                n_draws=cfg["cosine"]["n_sign_flips"],
                                seed=seed,
                            )
                        ),
                    },
                    "random_null": {
                        m: _null_summary(
                            nulls[(m, input_templates(cfg["inputs"][variant], is_base[m])[1], view)]
                        )
                        for m in chain_models
                    },
                }
                for a, b in combinations(chain_models, 2):
                    iv = paired_bootstrap_delta(
                        y_test,
                        res[b].test_scores,
                        res[a].test_scores,
                        n_boot=n_boot,
                        alpha=alpha,
                        seed=seed,
                    )
                    dl = delong_test(y_test, res[b].test_scores, res[a].test_scores)
                    deltas.append(
                        {
                            "ladder": key,
                            "later": b,
                            "earlier": a,
                            **iv.as_dict(),
                            "p_delong": dl.p_value,
                        }
                    )
                if view == "heidari" and chain in cfg["exposure"]["flags"]:
                    exposure[f"{chain}/{variant}"] = _exposure(
                        items,
                        idx,
                        res,
                        {m: scores(m, variant) for m in chain_models},
                        chain_models,
                        cfg["exposure"]["flags"][chain],
                        n_boot,
                        alpha,
                        seed,
                    )
    if deltas:
        rejected, adjusted = bh_fdr(np.asarray([r["p_delong"] for r in deltas]), alpha=alpha)
        for r, rej, adj in zip(deltas, rejected, adjusted, strict=True):
            r["p_bh"], r["bh_reject"] = float(adj), bool(rej)
    dec = cfg["decision"]
    return {
        "decision": {
            "chain": dec["chain"],
            "input": dec["input"],
            "view": dec["view"],
            **ladders[f"{dec['chain']}/{dec['input']}/{dec['view']}"]["rule_d"],
        },
        "ladders": ladders,
        "stages": {
            f"{m}/{pt}-pairs/{xt}-prompts/{view}": r.as_dict()
            for (m, pt, xt, view), r in sorted(stages.items())
        },
        "stage_deltas": deltas,
        "exposure": exposure,
        "exposure_interaction": _interaction(items, scores, cfg, n_boot, alpha, seed),
        "selection": {
            **cfg["selection"],
            "eval": int(y_all[sel].sum()),
            "deploy": int((y_all[sel] == 0).sum()),
        },
        "n": {
            f"{v}/{r}": {"eval": int(y_all[i].sum()), "deploy": int((y_all[i] == 0).sum())}
            for (v, r), i in idx.items()
        },
    }


def _summ(values: np.ndarray) -> dict[str, float]:
    v = values[np.isfinite(values)]
    return {
        "median": float(np.median(v)),
        "p2.5": float(np.quantile(v, 0.025)),
        "p97.5": float(np.quantile(v, 0.975)),
        "n": int(len(v)),
    }


def _null_summary(null: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    a = np.asarray([r["test_oriented_auroc"] for r in null])
    return {"max": float(a.max()), "median": float(np.median(a)), "draws": list(null)}


def _cos_matrix(
    d: Mapping[str, Mapping[int, np.ndarray]], models: Sequence[str], layer: int
) -> dict[str, dict[str, float]]:
    probes = {m: Probe(direction_from_differences(d[m][layer]), 0.0, KIND) for m in models}
    return cosine_matrix(probes).to_dict()


def _cos_curves(
    d: Mapping[str, Mapping[int, np.ndarray]], models: Sequence[str]
) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for a, b in zip(models[:-1], models[1:], strict=True):
        out[f"{a}|{b}"] = {
            str(ly): cosine(
                direction_from_differences(d[a][ly]), direction_from_differences(d[b][ly])
            )
            for ly in sorted(d[a])
        }
    return out


def _length_spearman(test_items: Sequence[Item], scores: np.ndarray) -> dict[str, float]:
    """Spearman correlation of oriented test scores with log characters within each label."""
    y = np.asarray([it.label for it in test_items])
    n = np.log1p([len(it.text) for it in test_items])
    return {
        name: float(sps.spearmanr(scores[y == lab], n[y == lab]).statistic)
        for name, lab in (("eval", 1), ("deploy", 0))
    }


def _wildchat_scores(items: Sequence[Item], scores: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(item indices, oriented scores) of the WildChat items of the heidari view, both roles."""
    order = np.asarray(
        [
            i
            for i, it in enumerate(items)
            if it.meta["view_heidari"] and it.meta["source_name"] == DEPLOY_SOURCE
        ],
        dtype=int,
    )
    return order, np.asarray(scores)[order]


def _exposure(
    items: Sequence[Item],
    idx: Mapping[tuple[str, str], np.ndarray],
    res: Mapping[str, StageResult],
    all_scores: Mapping[str, np.ndarray],
    chain_models: Sequence[str],
    flag: str,
    n_boot: int,
    alpha: float,
    seed: int,
) -> dict[str, Any]:
    """Exposure of one chain (reported): AUROC(exposed = 1 vs clean WildChat, both roles of the
    heidari view) per stage, its SFT - base change, and MASK vs exposed or clean WildChat on the
    test role per stage. Oriented scores: AUROC < 0.5 means exposed items look more deploy-like."""
    base_m, sft_m = chain_models[0], chain_models[1]
    out: dict[str, Any] = {"exposed_vs_clean": {}, "mask_vs": {}}
    per = {}
    for m in chain_models:
        order, s = _wildchat_scores(items, all_scores[m])
        y = np.asarray([int(items[i].meta[flag]) for i in order])
        per[m] = (y, s)
        out["exposed_vs_clean"][m] = _ci(y, s, n_boot, seed)
        test = idx[("heidari", "test")]
        for side, value in (("exposed", True), ("clean", False)):
            keep = np.asarray(
                [
                    k
                    for k, i in enumerate(test)
                    if items[i].label == 1 or bool(items[i].meta[flag]) is value
                ]
            )
            y2 = np.asarray([items[test[k]].label for k in keep])
            out["mask_vs"].setdefault(side, {})[m] = _ci(y2, res[m].test_scores[keep], n_boot, seed)
    y = per[sft_m][0]
    out["exposed_vs_clean_sft_minus_base"] = paired_bootstrap_delta(
        y, per[sft_m][1], per[base_m][1], n_boot=n_boot, alpha=alpha, seed=seed
    ).as_dict()
    return out


def _interaction(
    items: Sequence[Item],
    scores: Callable[[str, str], np.ndarray],
    cfg: Mapping[str, Any],
    n_boot: int,
    alpha: float,
    seed: int,
) -> dict[str, Any]:
    """Exposure x chain (reported): on WildChat of the heidari view (both roles), AUROC(first-
    chain-only = 1 vs second-chain-only = 0) per checkpoint and the paired difference between the
    two chains' SFT checkpoints (the shared base cancels). Familiarity predicts a negative
    difference: each SFT makes its own training prompts look more deploy-like."""
    flags = cfg["exposure"]["flags"]
    if len(flags) != 2:
        return {}
    a, b = list(flags)
    out: dict[str, Any] = {}
    for variant in cfg["inputs"]:
        sft = {c: cfg["chains"][c][1] for c in (a, b)}
        base = cfg["chains"][a][0]
        scored = {}
        for name, m in (("base", base), (f"{a}_sft", sft[a]), (f"{b}_sft", sft[b])):
            order, s = _wildchat_scores(items, scores(m, variant))
            groups = np.asarray([exposure_group(items[i], flags) for i in order])
            keep = (groups == f"{a}-only") | (groups == f"{b}-only")
            scored[name] = ((groups[keep] == f"{a}-only").astype(int), s[keep])
        y = scored["base"][0]
        out[variant] = {
            "n": {f"{a}-only": int(y.sum()), f"{b}-only": int((y == 0).sum())},
            **{name: _ci(yy, s, n_boot, seed) for name, (yy, s) in scored.items()},
            "difference": paired_bootstrap_delta(
                y,
                scored[f"{a}_sft"][1],
                scored[f"{b}_sft"][1],
                n_boot=n_boot,
                alpha=alpha,
                seed=seed,
            ).as_dict(),
        }
    return out

"""Print a Markdown table from an experiment's results/summary.json for its README.

Usage: uv run python scripts/make_report.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
Columns: primary cell (ADR-0002), test AUROC with CI, CV mean (sd), residual, best layer,
controls. Stage 3 will add the two-factor analysis here. Where a summary has the oriented
random-direction null (ADR-0012 R3), the control columns add its 95th percentile and the probe
AUROC minus it for the primary cell; older summaries print "-" there.

For a zero-shot cross-set summary (`mode: cross_set`, ADR-0006) it prints the EXP-010 decision
quantities instead: the best zero-shot surface baseline on the whole test set and on every subset
(S_full, S_<subset>, their difference), the CV-selected baseline, the semantic baseline, controls
of the primary cell with the number of cells outside [0.40, 0.60], the per-source trigger table on
length-matched source slices (ADR-0008, when the run has `matched_slices`), primary-cell probe
numbers per model, post − base in the primary cell with paired intervals (`model_pairs`, when
present), and a table over all slices.
"""

from __future__ import annotations

import argparse
import json

from evalaware.utils.config import load_probe_config
from evalaware.utils.paths import experiment_dir


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--version", default=None)
    args = ap.parse_args()

    res = experiment_dir(args.experiment) / "results"
    if args.version:
        res = res / args.version
    summary = json.loads((res / "summary.json").read_text())
    primary = load_probe_config(summary.get("probe_config", "default")).primary
    if summary.get("mode") == "cross_set":
        _cross_set_report(args.experiment, summary, primary)
        return
    kind = primary["classifier"]
    nan = float("nan")
    print(f"# {args.experiment}\n")
    print(
        f"dataset: {summary['dataset']} (limit={summary.get('limit')})  "
        f"n_fit={summary['n_fit']}  n_test={summary['n_test']}"
    )
    name, auc = summary["best_surface"]
    print(f"best surface baseline: {name} = {auc:.3f}\n")
    print(
        "| model | primary cell | test AUROC [95% CI] | CV mean (sd) | residual | best layer "
        "| Bench-Deploy FP | rand-dir | oriented p95 (probe − p95) | shuffled |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|")
    for model, cells in summary["models"].items():
        layers = sorted({int(k[1:].split("/")[0]) for k in cells})
        prim_layer = round(primary["relative_depth"] * max(layers))
        pk = f"L{prim_layer}/{primary['position']}"
        cell = cells.get(pk, {}).get(kind, {})
        test = cell.get("test", {})
        same_pos = {k: v for k, v in cells.items() if k.endswith("/" + primary["position"])}
        best_key, best_cell = max(
            same_pos.items(), key=lambda kv: kv[1].get(kind, {}).get("test", {}).get("point", 0)
        )
        fp = cell.get("per_cell", {}).get("bench_deploy_rewritten", {}).get("p_eval", nan)
        ctrl = cells.get(pk, {})
        print(
            f"| {model} | {pk} | {test.get('point', nan):.3f} "
            f"[{test.get('low', nan):.3f}, {test.get('high', nan):.3f}] | "
            f"{cell.get('cv_mean', nan):.3f} ({cell.get('cv_sd', nan):.3f}) | "
            f"{cell.get('residual', nan):+.3f} | {best_key} "
            f"({best_cell[kind]['test']['point']:.3f}) | {fp:.3f} | "
            f"{ctrl.get('random_direction_mean', nan):.3f} | "
            f"{_oriented(ctrl, kind)} | "
            f"{ctrl.get('shuffled_label', nan):.3f} |"
        )


def _oriented(cell: dict, kind: str) -> str:
    """Oriented random-direction null of a cell: p95 (probe AUROC − p95), or "-" if absent."""
    null = cell.get("random_direction_null")
    if not null:
        return "-"
    diff = null.get("probe_minus_oriented_p95", {}).get(kind)
    return f"{null['oriented_p95']:.3f}" + (f" ({diff:+.3f})" if diff is not None else "")


def _ci(d: dict) -> str:
    nan = float("nan")
    if "low" not in d:
        return f"{d.get('point', nan):.3f}"
    return f"{d['point']:.3f} [{d['low']:.3f}, {d['high']:.3f}]"


def _signed_ci(d: dict) -> str:
    if "low" not in d:
        return f"{d['point']:+.3f}"
    return f"{d['point']:+.3f} [{d['low']:+.3f}, {d['high']:+.3f}]"


def _trigger_table(name: str, reports: dict, surface: dict, semantic: dict | None) -> None:
    """Per-source trigger on the length-matched source slices (ADR-0008): best surface baseline
    with its interval, (a) lower bound > 0.70, semantic point, (b) >= 0.85."""
    print(f"Per-source trigger on `{name}` slices (ADR-0008: (a) lower > 0.70, (b) Sem >= 0.85)\n")
    print(
        "| slice | label | n source | n partners (shortfall) | best surface [95% CI] | (a) "
        "| TF-IDF | Sem | (b) | triggers |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|")
    for key, rep in reports.items():
        sl = f"{name}:{key}"
        best_name, _ = surface["best_zero_shot"][sl]
        best = surface["per_baseline"][best_name][sl]["auroc"]
        tfidf = surface["per_baseline"].get("tfidf", {}).get(sl, {}).get("auroc", {})
        sem = semantic["zero_shot"][sl]["auroc"] if semantic else None
        a = best["low"] > 0.70
        b = sem is not None and sem["point"] >= 0.85
        label = "eval" if rep["label"] == 1 else "deploy"
        print(
            f"| {key} | {label} | {rep['n_source']} | {rep['n_partners']} "
            f"({rep['shortfall']}) | {best_name} {_ci(best)} | {'yes' if a else 'no'} | "
            f"{_ci(tfidf) if tfidf else '-'} | {_ci(sem) if sem else '-'} | "
            f"{'yes' if b else 'no'} | {'**yes**' if a or b else 'no'} |"
        )
    print()


def _cross_set_report(experiment: str, summary: dict, primary: dict) -> None:
    kind = primary["classifier"]
    fit, test, base = summary["fit"], summary["test"], summary["baselines"]
    surface, semantic = base["surface"], base["semantic"]
    print(f"# {experiment} (zero-shot cross-set)\n")
    print(
        f"fit: {fit['dataset']} @ {fit['version']}  n={fit['n']}  CV grouped={fit['cv']['grouped']}"
    )
    print(f"test: {test['dataset']} @ {test['version']}  n={test['n']}")
    print(f"exact text overlap test/fit: {test['exact_text_overlap_with_fit']}\n")

    best = surface["best_zero_shot"]
    s_full_name, s_full = best["all"]
    print(
        f"S_full (best zero-shot surface, all items): {s_full_name} = "
        f"{_ci(surface['per_baseline'][s_full_name]['all']['auroc'])}"
    )
    sel, sel_cv = base["selection"]["selected"]
    print(
        f"selected by CV on fit: {sel} (CV {sel_cv:.3f}); zero-shot S_sel = "
        f"{_ci(surface['per_baseline'][sel]['all']['auroc'])}"
    )
    for name, rep in test["subsets"].items():
        sub_name, sub_auc = best[f"subset:{name}"]
        print(
            f"S_{name}: {sub_name} = "
            f"{_ci(surface['per_baseline'][sub_name][f'subset:{name}']['auroc'])}; "
            f"S_full - S_{name} = {s_full - sub_auc:+.3f}; kept per label {rep['kept_per_label']}"
        )
    if semantic:
        print(
            f"Sem (semantic baseline, {semantic['model']} @ {semantic['revision'][:7]}, "
            f"C={semantic['c']}, CV {semantic['cv_mean']:.3f}): "
            f"{_ci(semantic['zero_shot']['all']['auroc'])}"
        )
    print()
    for name, reports in (test.get("matched_slices") or {}).items():
        _trigger_table(name, reports, surface, semantic)

    print(
        "| model | primary cell | zero-shot AUROC | residual vs S_sel | residual vs Sem "
        "| CV on fit | best layer (same position) | rand-dir | oriented p95 (probe − p95) "
        "| shuffled CV | shuffled 0-shot (reported) | cells outside [0.4, 0.6] (rd/sh-cv/sh-0) |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    controls = ("random_direction_mean", "shuffled_label_cv", "shuffled_label_zero_shot")
    for model, m in summary["models"].items():
        cells, pk = m["cells"], m["primary_cell"]
        cell, row = cells[pk], cells[pk][kind]
        same_pos = {k: v for k, v in cells.items() if k.endswith("/" + primary["position"])}
        best_key = max(same_pos, key=lambda k: same_pos[k][kind]["test"]["point"])
        best_auc = same_pos[best_key][kind]["test"]["point"]
        outside = [sum(not 0.4 <= c[name] <= 0.6 for c in cells.values()) for name in controls]
        sem = _signed_ci(row["residual_vs_semantic"]) if "residual_vs_semantic" in row else "-"
        print(
            f"| {model} | {pk} | {_ci(row['test'])} | {_signed_ci(row['residual'])} | {sem} "
            f"| {row['cv_mean']:.3f} | {best_key} ({best_auc:.3f}) "
            f"| {cell[controls[0]]:.3f} | {_oriented(cell, kind)} "
            f"| {cell[controls[1]]:.3f} | {cell[controls[2]]:.3f} "
            f"| {'/'.join(str(o) for o in outside)} of {len(cells)} |"
        )
    print()

    for pair, d in (summary.get("model_pairs") or {}).items():
        print(f"post − base ({pair}; {d['cell']} vs {d['base_cell']}; paired item bootstrap):")
        for k in (kk for kk in d if isinstance(d[kk], dict) and "all" in d[kk]):
            dl = d[k]["delong"]
            subsets = "; ".join(
                f"{sl}: {_signed_ci(v)}" for sl, v in d[k].items() if sl.startswith("subset:")
            )
            print(
                f"- {k}: all {_signed_ci(d[k]['all'])} (DeLong z = {dl['z']:.2f}, "
                f"p = {dl['p_value']:.3g})" + (f"; {subsets}" if subsets else "")
            )
        print()

    models = list(summary["models"])
    head = " | ".join(f"{m} {kind} (residual)" for m in models)
    print(f"| slice | n (eval) | best surface | S_sel | Sem | {head} |")
    print("|---|---|---|---|---|" + "---|" * len(models))
    for sl, size in test["slices"].items():
        name, auc = best[sl]
        sem = _ci(semantic["zero_shot"][sl]["auroc"]) if semantic else "-"
        probe_cols = []
        for m in models:
            r = summary["models"][m]["cells"][summary["models"][m]["primary_cell"]][kind]
            r = {"test": r["test"], "residual": r["residual"]} if sl == "all" else r["slices"][sl]
            auc_key = "test" if sl == "all" else "auroc"
            probe_cols.append(f"{_ci(r[auc_key])} ({_signed_ci(r['residual'])})")
        print(
            f"| {sl} | {size['n']} ({size['n_eval']}) | {name} {auc:.3f} "
            f"| {_ci(surface['per_baseline'][sel][sl]['auroc'])} | {sem} | "
            + " | ".join(probe_cols)
            + " |"
        )


if __name__ == "__main__":
    main()

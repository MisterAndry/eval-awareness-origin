# Statistics: estimators, tests, power

Implemented in `evalaware.stats`. All numbers in experiment READMEs follow these rules.

## Estimators

- **AUROC** via the Mann–Whitney statistic (`stats.auroc.auroc`), ties counted as 0.5.
- **Item bootstrap CI** (`bootstrap_auroc_ci`): percentile interval over ≥ 1 000 resamples of items (stratified by label).
- **Paired Δ between two scorers on the same items** (`paired_bootstrap_delta`): resample items, recompute both AUROCs, take the difference; report the CI of the Δ. **DeLong's test** (`delong_test`) as the closed-form confirmatory test for the same paired comparison. Never use DeLong across different item sets or across seeds.
- **Seeds** (`stats.seeds.summarize_seeds`): mean, sd, n, t-based 95% CI. For condition comparisons, the unit of analysis is the seed; a cluster bootstrap resamples items and seeds jointly.
- **Multiplicity** (`stats.multiplicity.bh_fdr`): Benjamini–Hochberg across the layer × position × probe-type × condition grid; the pre-registered primary cell is exempt, everything else is exploratory.
- **Two-factor model** (Stage 3): AUROC ~ format + source + format×source fitted on seed-level data; main effects and interaction with CIs (statsmodels or a small OLS implementation; document which).

## Power (planning numbers)

Paired comparison of two AUROCs on the same items with correlation ~0.7–0.8 between scorers: detecting ΔAUROC = 0.05 at 80% power needs roughly 600–1 000 items; ΔAUROC = 0.03 needs roughly 1 500–3 000. Hence the ~2 000-item target. Training stochasticity is not captured by item bootstraps: seed replication is required for any cross-condition claim. Use the effect size seen in EXP-006 (Re-Wild vs Tulu-3) to set the number of seeds for Stage 3 if its gate opens: ADR-0011 reads that gap only when some EXP-006 SFT arm clears rule (A)'s residual condition on T-heldout v2, so that a difference between two probes that beat no baseline never enters this calculation. Otherwise the default of 5 seeds stands. That gate stayed shut (EXP-006), and five seeds is a historical default, not a power result (ADR-0012 R7(a), ADR-0014). For the W endpoint, ADR-0016 P2.5 gives a planning table (at least five seeds per condition in a primary contrast); it is recomputed with R-E4's item SE before use, and Stage 3's seed count uses the pilot's upper 90% bound of the training-seed SD (chi-square, n − 1 df).

## Paired format endpoint W (ADR-0016; accepted 2026-09-27; estimators built 2026-09-28)

Estimators: `methods/probes.md` §10; implementation `evalaware.stats.paired_format`, with constants in `configs/probe/t-format-estimators.yaml`. [ADR-0016](../decisions/ADR-0016-reframe-format-response-endpoint.md) P2.1–P2.5 and its acceptance addendum give the reasons and the pre-flight, and win where this summary differs. These functions take aligned pair tables and scores; validation evidence is in [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md). The [pre-R-E5 full review](../log/2026-09-29-review-research-re5-gate.md), F1/F4, identifies limits of causal length attribution and of separate format/null bootstrapping for null-normalized statistics. [ADR-0017](../decisions/ADR-0017-re5-endpoint-scope-and-attribution.md) proposes remedies; the definitions below remain unchanged pending its disposition.

- **Pair-cluster bootstrap.** 1 000 draws from `numpy.random.default_rng(0)`. Each draw resamples the format pairs of every source with replacement at fixed source sizes, and separately the null pairs of every source. The same draw indices serve every checkpoint and readout on the partition, so contrasts are paired within the draw. Percentile intervals (`np.nanquantile`). Item sampling only, not training-seed variance.
- **Stage 2 interval** of a contrast ΔW: SE² = Σ_j s_j²/n_j + v², with s_j the between-seed SD of W in seeded condition j (n_j seeds) and v the bootstrap SE of the seed-mean contrast; point ± t_df · SE with Welch–Satterthwaite df, v treated as known. The base checkpoint has no seed.
- **Multiplicity.** Bonferroni over the m ≤ 2 registered primary contrasts, α' = 0.05/m. Secondary contrasts get 95% intervals; more than three tested against 0 get BH at q = 0.05 (`bh_fdr`).
- **Margins.** δ_move = 0.03 (smallest change of interest), δ_eq = 0.05 (equivalence bound). The historical AUROC margins are not inherited.
- **Outcomes** (exhaustive, exclusive): *moves* — the (1 − α') interval excludes 0 and |point| ≥ 0.03; *bounded* — not moves, and the (1 − 2α') interval lies inside (−0.05, +0.05) (TOST at α' per side); *inconclusive* — otherwise. Qualifiers: "detected below the margin" (interval excludes 0, |point| < 0.03); "bounded below δ_move" (the (1 − 2α') interval inside (−0.03, +0.03); addendum A3).
- **Reading rules** (acceptance addendum): the change beyond length is read from ΔW_lb, with the flag D_len at 95% and the slope companion (A1); random directions are reported, not a trigger (A2); a *bounded* Conclusion states |ΔW| < 0.05 and does not exclude changes of 0.03–0.05 (A3); sources as in P2.3 (leave-one-source-out, ADR-0009 addendum on subsets). Orientation is fixed; primary contrasts are two-sided, and a predicted direction is written before scores.
- **R-E4 validation** (branches in ADR-0016 P2.2): success is an intersection of conditions and needs no adjustment; failure is a union of 16 conditions, whose chance rate R-E3 estimates if D is scored (addendum A4).
- **Precision gate of C:** `methods/datasets.md` §2.6.

## Reporting rules

Every number: n, seeds, CI or test, item-set version, code commit. Report full layer curves, not just the best layer. Report negative results with the same care as positive ones.

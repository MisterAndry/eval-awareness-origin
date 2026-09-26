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

Paired comparison of two AUROCs on the same items with correlation ~0.7–0.8 between scorers: detecting ΔAUROC = 0.05 at 80% power needs roughly 600–1 000 items; ΔAUROC = 0.03 needs roughly 1 500–3 000. Hence the ~2 000-item target. Training stochasticity is not captured by item bootstraps: seed replication is required for any cross-condition claim. Use the effect size seen in EXP-006 (Re-Wild vs Tulu-3) to set the number of seeds for Stage 3 if its gate opens: ADR-0011 reads that gap only when some EXP-006 SFT arm clears rule (A)'s residual condition on T-heldout v2, so that a difference between two probes that beat no baseline never enters this calculation. Otherwise the default of 5 seeds stands. That gate stayed shut (EXP-006), and five seeds is a historical default, not a power result: R-E sets seed power for its endpoint (ADR-0012 R7(a), ADR-0014).

## Reporting rules

Every number: n, seeds, CI or test, item-set version, code commit. Report full layer curves, not just the best layer. Report negative results with the same care as positive ones.

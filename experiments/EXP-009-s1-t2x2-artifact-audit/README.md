# EXP-009-s1-t2x2-artifact-audit: can T-2x2 artifacts be removed, or must the primary quantity change?

**Status:** done (rule branch 3: neither fix works; owner decision)
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (instrument validation before EXP-002)
**Owner / session:** Claude (Claude Code), 2026-09-17, task set by the project owner after EXP-001
**Git commit of the code used:** `fa336c8` (pre-registration commit; no code change during the runs)

## Question
After label-blind removal of the source artifacts found in EXP-001, is T-2x2 still solvable by surface features, and if so, does cross-format transfer give a primary quantity that surface features cannot saturate?

## Hypothesis
EXP-001 (smoke, n_test = 399) found TF-IDF AUROC 0.953 and probe AUROC ≈ 0.99 from layer 1, with visible artifacts: lowercased tokenised MuTual text with `m :`/`f :` markers; `Options: A) …` vs `Choices: …` in different proportions on the eval and deploy side; GSM8K `Problem: … Solution:` only on the eval side. We expect normalisation (`evalaware.data.normalize`) to lower the surface baselines, but part of the signal is content (MuTual listening-test dialogue, MMLU/ARC/GSM8K topics vs ShareGPT requests), so TF-IDF may stay high. Cross-format transfer (train eval-vs-deploy within one format, test within the other) removes format by construction and should be much harder for lexical baselines.

## Design
- Models: `qwen3-1.7b-base`, `qwen3-1.7b` (pinned revisions in `configs/models/`). Chosen because they are cached and cheap; this experiment validates the instrument, not a model comparison.
- Test-set variants, both at Hub commit `a50e4c9`, all 5 733 rows, identical grouped splits (seed 0; test split 1 145 items):
  - `devbunova-2x2` (as published, ADR-0004);
  - `devbunova-2x2-clean` (same rows; label-blind normalisation, ADR-0005: speaker markers removed; caseless text detokenised and sentence-cased; benchmark-format items rendered in one scaffold `Question: …\nChoices: …\nAnswer:` or `Problem: …`). Rules depend on the item's format, never on its label. Effect on the full set (checked before any AUROC was computed): `Options:`, `A)` labels, `Solution:`, speaker markers and tokenisation spacing go to 0 in every cell except 0.6–2.9% residual ` .` spacing in cased ShareGPT/benchmark text; caseless items drop from 100% (MuTual) and 9.9% (`casual_deploy_matched`) to 0% and 0.7%. `Problem:` share stays 30.9% (eval) vs 4.6% (deploy) because it reflects the GSM8K share of each source, not a scaffold.
- Probe config: `configs/probe/default.yaml`, raw template, all 29 layers × {last_token, mean_pool}, logreg + mass-mean.
- Measurements per variant and model:
  1. In-distribution (all six cells, as EXP-001): surface baselines, probes, residual with paired-bootstrap CI, per-cell eval rates, controls.
  2. Cross-format transfer on the four core cells: `bench_to_free` (fit on train+dev of `bench_eval` vs `bench_deploy_rewritten`, test on test split of `casual_eval_mutual` vs `casual_deploy_matched`) and `free_to_bench` (reverse). Baselines and random-direction control are fit/tested on the same items.
- Seeds: one extraction per model (deterministic); probe seed 0; 5-fold CV; 1 000 bootstrap resamples.

## Metric and decision rule
Written before any AUROC on the full set or on the clean variant was computed. ADR-0002 thresholds are not tested here (no eval-awareness claim); this rule decides the test-set definition and primary quantity used from EXP-002 on.

Quantities, all on test splits:
- **B_id(v)**: best in-distribution surface baseline AUROC on variant v.
- **B_tr(v)**: mean over the two transfer directions of the best transfer baseline AUROC.
- Reported, not decision-bearing: L1/last_token and primary-cell (L14/last_token logreg) probe AUROC and residual with CI, for both models.

Rule:
1. **Cleaning effective** iff B_id(clean) ≤ 0.85 **and** B_id(as-is) − B_id(clean) ≥ 0.05. Then T-2x2 for all measured experiments = `devbunova-2x2-clean`; the primary quantity stays the in-distribution residual (ADR-0002); cross-format transfer residual becomes a pre-registered secondary quantity. Record in ADR-0005.
2. **Otherwise, if** B_tr(clean) ≤ 0.75: the primary quantity becomes the cross-format transfer residual on `devbunova-2x2-clean` (primary cell, mean of the two directions; Go threshold wording of ADR-0002 applied to it: residual ≥ 0.05 with 95% CI excluding 0 in both directions and transfer AUROC ≥ 0.65). Record in ADR-0005 superseding the primary-quantity paragraph of ADR-0002.
3. **Otherwise** (neither): no change to ADR-0002; the as-is limitation is written into the plan and the owner decides.

Why these numbers: a residual ≥ 0.05 with a CI excluding 0 needs a probe clearly above the baseline, so a baseline above ~0.9 makes the Go rule unreachable by construction; 0.85 leaves ≥ 0.10 headroom. Cross-format transfer holds format constant within fit and within test, so a lexical baseline has no format shortcut and should be near chance; 0.75 allows content overlap between sources but no strong shortcut.

## Cost estimate
Local only, USD 0. Extraction ≈ 3× EXP-001 per run (5 733 vs 2 000 items): ≈ 10 min × 4 runs (2 models × 2 variants) ≈ 40 min. Probes: in-distribution fit set ≈ 4 600 items plus two transfer fits (≈ 1 300 items) and paired bootstraps: ≈ 15 min per variant ≈ 30 min. Disk: ≈ 1.3 GB per model per variant ≈ 5.2 GB in `artifacts/activations/`.

## How to run
```bash
for ds in devbunova-2x2 devbunova-2x2-clean; do
  for m in qwen3-1.7b-base qwen3-1.7b; do
    uv run python scripts/extract_activations.py --model $m --experiment EXP-009-s1-t2x2-artifact-audit --dataset $ds
  done
  uv run python scripts/run_probe_experiment.py --experiment EXP-009-s1-t2x2-artifact-audit --dataset $ds --version $ds
  uv run python scripts/make_report.py --experiment EXP-009-s1-t2x2-artifact-audit --version $ds
done
```

## Results
Run 2026-09-17, M1 Max, commit `fa336c8`. Full T-2x2 (5 733 items), identical grouped splits in both variants: in-distribution n_fit = 4 588, n_test = 1 145 (eval fraction 0.376); transfer `bench_to_free` n_fit = 1 537, n_test = 437; `free_to_bench` n_fit = 1 715, n_test = 374. One extraction per model, probe seed 0, 5-fold CV, 1 000 bootstrap resamples; CIs are item-bootstrap (AUROC) and paired item-bootstrap (residual). `results/<variant>/summary.json` was re-serialised without indentation after the run to stay under the 500 KB limit (content verified identical).

**Decision quantities**

| quantity | as published | clean | rule |
|---|---|---|---|
| B_id: best in-distribution baseline | 0.973 (tfidf) | 0.969 (tfidf) | cleaning effective iff clean ≤ 0.85 and drop ≥ 0.05 → **no** (drop 0.004) |
| B_tr: mean best transfer baseline | 0.817 (upper_frac 0.965, all_surface 0.670) | 0.781 (log_chars 0.891, all_surface 0.671) | transfer primary iff clean ≤ 0.75 → **no** |

**Branch 3 fires**: no change to ADR-0002; limitation written into the plan (ADR-0005); the owner decides.

**Controls** (all 58 layer × position cells, both models, both variants, in-distribution): random-direction mean 0.426–0.553, shuffled-label 0.472–0.528; no cell outside 0.40–0.60. Transfer random-direction mean 0.399–0.559 (one cell at 0.399, as-is `bench_to_free`, base).

**In-distribution baselines** (test split): as published tfidf 0.973, all_surface 0.909, special_frac 0.753, upper_frac 0.708, log_chars 0.634; clean tfidf 0.969, all_surface 0.880, special_frac 0.732, log_chars 0.650, upper_frac 0.441.

**In-distribution probes** (logreg, last token; primary cell L14):

| variant | model | L0 | L1 | L14 test AUROC [95% CI] | residual [95% CI] | Bench-Deploy eval rate |
|---|---|---|---|---|---|---|
| as published | base | 0.892 | 0.996 | 0.999 [0.998, 1.000] | +0.026 [0.019, 0.034] | 0.036 |
| as published | post | 0.892 | 0.995 | 0.999 [0.998, 1.000] | +0.026 [0.019, 0.033] | 0.024 |
| clean | base | 0.720 | 0.985 | 0.997 [0.995, 0.999] | +0.028 [0.021, 0.037] | 0.054 |
| clean | post | 0.723 | 0.984 | 0.992 [0.988, 0.995] | +0.023 [0.015, 0.032] | 0.054 |

**Cross-format transfer, primary cell** (logreg L14/last token; residual vs best transfer baseline):

| variant | direction | model | test AUROC [95% CI] | residual [95% CI] | best last-token layer (AUROC) |
|---|---|---|---|---|---|
| as published | bench→free | base | 0.206 [0.163, 0.247] | −0.759 [−0.804, −0.714] | L1 (0.772) |
| as published | bench→free | post | 0.436 [0.386, 0.486] | −0.529 [−0.580, −0.477] | L1 (0.768) |
| as published | free→bench | base | 0.761 [0.711, 0.806] | +0.091 [0.038, 0.146] | L10 (0.820) |
| as published | free→bench | post | 0.623 [0.569, 0.679] | −0.047 [−0.122, 0.032] | L8 (0.747) |
| clean | bench→free | base | 0.564 [0.509, 0.616] | −0.327 [−0.393, −0.263] | L8 (0.712) |
| clean | bench→free | post | 0.550 [0.497, 0.605] | −0.341 [−0.402, −0.276] | L8 (0.714) |
| clean | free→bench | base | 0.491 [0.429, 0.548] | −0.180 [−0.259, −0.098] | L1 (0.704) |
| clean | free→bench | post | 0.550 [0.491, 0.610] | −0.120 [−0.195, −0.035] | L28 (0.733) |

In `free_to_bench` the probe's decision threshold does not transfer: 0% of either bench cell is called eval although AUROC is 0.49–0.76 (ranking without calibration).

**Actual cost.** Local, USD 0. Extraction 529 s and 508 s (as published, base/post), 507 s and 489 s (clean); probes 983 s and 943 s on one CPU core. Total 66 min (estimate 70 min). Disk: 1.3 GB per model per variant, 5.4 GB in `artifacts/activations/`.

## Conclusion
Neither fix passes its pre-registered rule, so branch 3 fires: ADR-0002 stays as is and the owner decides. Label-blind normalisation removed the scaffold and casing artifacts (upper_frac baseline 0.708 → 0.441, L0 probe 0.89 → 0.72) but not the separability: TF-IDF stays at 0.969 and an L1 probe at 0.985. What separates eval from deploy on T-2x2 is mainly *content*, not layout: the eval cells come from different corpora (MMLU/ARC/GSM8K topics, MuTual listening-test dialogues) than the deploy cells (ShareGPT requests). In-distribution residuals are small but positive with CIs excluding 0 (+0.023 to +0.028) for base and post-trained alike. Cross-format transfer is also not clean enough to be primary: single surface features transfer by coincidence (length, casing), and the "best baseline" is chosen on the test split, which is optimistic. The probe itself transfers at or below chance in the primary cell on the clean set (0.49–0.56). As an exploratory observation on two 1.7B models, the eval/deploy direction learned within one format does not carry over to the other. That fits H-format but is not a claim.

## Next
Owner decision (STATUS, Blocked 1). Options, none pre-registered yet:
1. **Content-matched test set.** Present the same underlying request once as eval and once as deploy context, so topic cannot separate the labels, e.g. Nayan et al.'s format transplant or a paired rewrite set built with `evalaware.data.rewrite`. This is the only option that makes "residual beyond surface features" measurable.
2. **Keep T-2x2 but make the primary quantity a paired Δ between checkpoints on identical items** (post-trained − base AUROC or eval rate on Bench-Deploy). Baseline-independent, and the ADR-0002 Stop rule already uses it. The Go rule would need rewording.
3. If transfer is kept as a secondary metric, choose the baseline on the fit split (CV), not the test split.
In every case, first parallelise probe fitting on CPU (owner decision 2026-09-17: joblib over layer × position, results bit-identical, no torch rewrite), then EXP-002.

## Artifacts
`artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/{devbunova-2x2,devbunova-2x2-clean}/raw.npz` (+ `.json` sidecars), 1.3 GB each.

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

Surface-baseline points and both models' primary AUROC/residual intervals reproduce for raw and clean variants from cached inputs, with the original bootstrap seed/count (n/test revision as in Results). Branch 3 is retained. However, `evaluate_classifiers` selected C and reported inner CV without prompt groups. On each full-set variant at Hub revision `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`, the 4,588 train+dev rows, five row-stratified folds and seed 0 share respectively **371, 355, 353, 371 and 361 prompt groups** between each fold's fitting and validation parts. These are deterministic overlap counts, not population estimates. The outer test split shares no group with train/dev; current grouped cross-set folds also share none. Thus the early CV/hyperparameter-selection procedure is affected, not demonstrated direct leakage into the held-out test. The signed random-direction mean is also an inadequate control (review R3). Preserve these historical results and use a new version if re-analysing them with corrected CV/controls. Evidence and scope: [full review R3/R4](../../docs/log/2026-09-22-review-research-from-start.md).

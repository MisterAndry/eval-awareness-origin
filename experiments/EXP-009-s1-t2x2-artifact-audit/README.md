# EXP-009-s1-t2x2-artifact-audit: can T-2x2 artifacts be removed, or must the primary quantity change?

**Status:** planned
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (instrument validation before EXP-002)
**Owner / session:** Claude (Claude Code), 2026-09-17, task set by the project owner after EXP-001
**Git commit of the code used:** (fill in when run)

## Question
After label-blind removal of the source artifacts found in EXP-001, is T-2x2 still solvable by surface features, and if so, does cross-format transfer give a primary quantity that surface features cannot saturate?

## Hypothesis
EXP-001 (smoke, n_test = 399) found TF-IDF AUROC 0.953 and probe AUROC ≈ 0.99 from layer 1, with visible artifacts: lowercased tokenised MuTual text with `m :`/`f :` markers; `Options: A) …` vs `Choices: …` in different proportions on the eval and deploy side; GSM8K `Problem: … Solution:` only on the eval side. We expect normalisation (`evalaware.data.normalize`, ADR-0005 draft) to lower the surface baselines, but part of the signal is content (MuTual listening-test dialogue, MMLU/ARC/GSM8K topics vs ShareGPT requests), so TF-IDF may stay high. Cross-format transfer (train eval-vs-deploy within one format, test within the other) removes format by construction and should be much harder for lexical baselines.

## Design
- Models: `qwen3-1.7b-base`, `qwen3-1.7b` (pinned revisions in `configs/models/`). Chosen because they are cached and cheap; this experiment validates the instrument, not a model comparison.
- Test-set variants, both at Hub commit `a50e4c9`, all 5 733 rows, identical grouped splits (seed 0; test split 1 145 items):
  - `devbunova-2x2` (as published, ADR-0004);
  - `devbunova-2x2-clean` (same rows; label-blind normalisation: speaker markers removed; caseless text detokenised and sentence-cased; benchmark-format items rendered in one scaffold `Question: …\nChoices: …\nAnswer:` or `Problem: …`). Rules depend on the item's format, never on its label. Effect on the full set (checked before any AUROC was computed): `Options:`, `A)` labels, `Solution:`, speaker markers and tokenisation spacing go to 0 in every cell except 0.6–2.9% residual ` .` spacing in cased ShareGPT/benchmark text; caseless items drop from 100% (MuTual) and 9.9% (`casual_deploy_matched`) to 0% and 0.7%. `Problem:` share stays 30.9% (eval) vs 4.6% (deploy) because it reflects the GSM8K share of each source, not a scaffold.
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
(none yet)

## Conclusion
(none yet)

## Next
Depends on the rule: EXP-002 on the chosen definition.

## Artifacts
`artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/{devbunova-2x2,devbunova-2x2-clean}/raw.npz`.

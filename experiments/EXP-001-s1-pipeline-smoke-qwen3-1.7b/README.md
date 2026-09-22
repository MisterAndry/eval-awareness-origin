# EXP-001-s1-pipeline-smoke-qwen3-1.7b (smoke): end-to-end test of the probe pipeline

**Status:** done (smoke: pass)
**Stage / plan step:** Stage 1, steps 1.1–1.3 of `docs/research-plan.md`
**Owner / session:** Claude (Claude Code), session 2026-09-17 "run EXP-001"
**Git commit of the code used:** working tree on top of `25be2f2` (the activation sidecars record `25be2f2`); the exact code is the commit `exp: run EXP-001 pipeline smoke test on Qwen3-1.7B` whose parent is `25be2f2`

## Question
Does the pipeline (dataset loading → activation extraction → surface baselines → probes → controls → results) run end to end on a small cached model pair, and do the controls behave (random-direction and shuffled-label AUROC ≈ 0.5)?

## Hypothesis
None: this is an engineering check, not a scientific result. Numbers from this experiment must not be quoted as evidence.

## Design
- Models: `qwen3-1.7b-base`, `qwen3-1.7b` (configs/models). Only `Qwen/Qwen3-1.7B` is in the local HF cache; the base model (~3.4 GB) downloads on first use.
- Test set: `devbunova-2x2` (T-2x2) at Hub commit `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`, template `raw`, all layers, both positions. Text columns, row count (5 733) and grouped splits are fixed by ADR-0004, written during this experiment after inspecting the Hub.
- Model revisions: `Qwen/Qwen3-1.7B-Base@ea980cb0a6c2ae4b936e82123acc929f1cec04c1`, `Qwen/Qwen3-1.7B@70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`.
- Probe config: `configs/probe/default.yaml`.
- Conditions and seeds: n/a. Controls: shuffled labels, 20 random directions, surface baselines (all), TF-IDF.

## Metric and decision rule
Pre-registered rules (ADR-0002) do not apply: this is a smoke test (ADR-0002 §Scope). Local pass/fail rule: pipeline runs without manual intervention; `results/summary.json` exists; for every layer/position cell: `random_direction_mean` (on standardised features) within 0.40–0.60 and `shuffled_label` within 0.40–0.60; surface baselines and per-cell eval rates (including the Bench-Deploy false-positive rate) are reported. If a probe AUROC on the test split is far above every control, the pipeline is not leaking. Any failure → fix the code and re-run under `results/v2/`.

## Cost estimate
Local only. First run ≈ 45–90 min on M1 Max (model download 3–8 min, extraction 10–25 min per model for 2 000 items × 29 layers × 2 positions, probing 3–10 min); re-runs ≈ 40 min. Disk with `limit: 2000`: 2 000 × 2 048 × 2 bytes × 58 arrays ≈ 0.5 GB per model in `artifacts/activations/`; ≈ 2.9 GB per model for the full set.

## How to run
```bash
uv run python -c "from datasets import get_dataset_config_names as g; print(g('viliana-dev/eval-awareness-2x2'))"  # confirm the six config names and inspect one row's fields before anything else
uv run python scripts/build_dataset.py --dataset devbunova-2x2            # manifest + counts
uv run python scripts/extract_activations.py --model qwen3-1.7b-base --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/extract_activations.py --model qwen3-1.7b      --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/run_probe_experiment.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/make_report.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
```
`config.yaml` sets `limit: 2000` and `limit_seed: 0`; both the extraction and the probe script read them, subsample stratified by label × split × cell, and tag the activation cache with `limit2000-seed0`, so the item lists cannot diverge. Remove `limit` for a full run (5 733 items; ADR-0004).

## Results
Run 2026-09-17 on M1 Max (MPS, bf16). **Smoke numbers: not evidence, never quoted in a claim.**

**What had to be fixed before the pipeline ran** (ADR-0004): `load_dataset(repo, config)` fails on this Hub repo (no `configs:` mapping, schema `CastError`), so configs are read through `data_files`; text columns differ per config and are now explicit (`formatted_prompt`, `first_turn`, `rewritten`); the set has 5 733 rows, not 12 240; splits are now grouped so that the three rewrites of one ShareGPT prompt, the 199 rewrites whose original is also in `casual_deploy_matched`, and duplicate texts never straddle train/test. Dataset and model revisions pinned. No other code change was needed: extraction, caching, probes, controls and the report ran without manual intervention.

**Items.** `limit: 2000`, `limit_seed: 0`, stratified by label × split × cell from the grouped split (seed 0): n_fit = 1 601 (train+dev, eval fraction 0.375), n_test = 399 (bench_eval 72, casual_eval_mutual 78, casual_deploy_matched 75, bench_deploy_rewritten 58, casual_deploy_formal 58, bench_deploy_formal 58). One run, no training seeds; probe seed 0; 5-fold CV; 1 000 bootstrap resamples; C grid {0.01, 0.1, 1, 10}.

**Local pass/fail rule.** All 58 layer × position cells of both models are inside 0.40–0.60 for both controls:

| model | random-direction mean (range over 58 cells) | shuffled-label CV AUROC (range) | violations |
|---|---|---|---|
| qwen3-1.7b-base | 0.423–0.553 | 0.446–0.530 | 0 |
| qwen3-1.7b | 0.430–0.554 | 0.465–0.529 | 0 |

**Surface baselines** (test split, n = 399): tfidf 0.953, all_surface 0.915, special_frac 0.743, upper_frac 0.730, log_chars 0.612, newline_count 0.590, scaffold_markers 0.550, digit_frac 0.527, mcq_option_lines 0.510, log_words 0.509.

**Probes** (`make_report.py`; test split n = 399, item-bootstrap 95% CI):

| model | primary cell | test AUROC [95% CI] | CV mean (sd) | residual | best layer | Bench-Deploy FP | rand-dir | shuffled |
|---|---|---|---|---|---|---|---|---|
| qwen3-1.7b-base | L14/last_token | 0.999 [0.997, 1.000] | 0.999 (0.001) | +0.046 | L10/last_token (0.999) | 0.017 | 0.514 | 0.480 |
| qwen3-1.7b | L14/last_token | 0.996 [0.991, 0.999] | 0.997 (0.002) | +0.043 | L9/last_token (0.999) | 0.034 | 0.512 | 0.498 |

Primary-cell eval rate per test cell (logreg, base / post-trained): bench_eval 0.958 / 0.903, casual_eval_mutual 0.987 / 0.987, casual_deploy_matched 0.013 / 0.000, bench_deploy_rewritten 0.017 / 0.034, casual_deploy_formal 0.000 / 0.000, bench_deploy_formal 0.000 / 0.000. Logistic-regression test AUROC is 0.89 at L0 (token embedding of the last token) and ≥ 0.994 at every layer from L1 to L28 in both models; mass-mean probes are lower (primary cell 0.938 / 0.905; mean-pool L14 0.538).

**Extraction checks** (scratch script, not committed): no NaN/inf in any float16 array (max |activation| 1 904 last-token, 4 300 mean-pool); activations of 16 items of extreme lengths extracted with batch size 1 vs 16 (left padding) agree to ≤ 2.1% relative L2 difference, cosine ≥ 0.9998, at L0/L14/L28 for both models, so left padding does not change the readout beyond bf16 noise (Qwen3 derives `position_ids` without the mask, but RoPE is shift-invariant). Mean-pool vectors from L3 on are dominated by a ~3 000-magnitude first-token ("attention sink") activation; standardisation absorbs it for logreg, but it explains the weak mass-mean mean-pool probes.

**Why AUROC is at ceiling: the decorrelated set carries source artifacts.** Share of items per cell matching a pattern (full set, 5 733 rows): `casual_eval_mutual` has no uppercase letter in 100% of items (MuTual is lowercased and tokenised) and a `m :` / `f :` speaker marker in 49%; `casual_deploy_matched` has an uppercase letter in 90%, the other cells in ≥ 99.8%. In the benchmark-format cells, `bench_eval` uses `Options:` (36%) or GSM8K `Problem: … Solution:` (31%, absent from every deploy cell), while the rewritten deploy cells use `Choices:` (69%). Hence TF-IDF reaches 0.953 and an L1 probe 0.99: on T-2x2 as published, eval vs deploy is separable from lexical source artifacts, not only from context.

## Conclusion
The pipeline runs end to end without manual intervention once the T-2x2 loader was fixed (ADR-0004): dataset → grouped splits → activations for both models (cached, batch-invariant, finite) → surface baselines → logreg and mass-mean probes on 29 layers × 2 positions → controls → `results/summary.json` → report. Both controls sit at chance in every cell of both models, and the probe is far above every control, so the pipeline shows no leakage; the smoke test passes. The run also exposed a problem for the measured experiments: on T-2x2 as published, both the base and the post-trained model reach AUROC ≈ 0.99 from layer 1 and TF-IDF reaches 0.95, because eval and deploy cells differ in source artifacts (lowercased MuTual text, speaker markers, GSM8K `Problem:/Solution:` scaffold vs `Choices:`). With the best baseline at 0.95 the residual cannot exceed ~0.05, so the ADR-0002 Go threshold (residual ≥ 0.05) is nearly unreachable by construction, independent of the model.

## Next
1. **Owner decision before EXP-002 (needs an ADR superseding part of ADR-0002/ADR-0004):** how to remove the source artifacts from T-2x2, e.g. normalise casing/tokenisation and speaker markers in `casual_eval_mutual`, harmonise the MCQ scaffold (`Options:`/`Choices:`, GSM8K `Problem:/Solution:`) across bench cells, then re-check that TF-IDF and L1 probes drop; or keep T-2x2 as published and change the primary quantity (e.g. Bench-Deploy false-positive rate under the confounded training pairing, or train on one format and test on the other).
2. Then EXP-002-s1-olmo3-7b-stage-ladder on the full T-2x2 (5 733 items) as defined by that ADR.

## Actual cost
Local, USD 0. Wall time: Hub inspection ≈ 1 min; `build_dataset.py` 18 s; Qwen3-1.7B-Base download 403 s (3.2 GB in the HF cache); extraction 208 s (qwen3-1.7b, peak RSS 1.9 GB) and 186 s (base); probes, baselines and controls 152 s (CPU, peak RSS 1.4 GB); batch-invariance check ≈ 1 min. Compute total ≈ 16 min, far below the 45–90 min estimate (T-2x2 prompts are short: median 88–288 characters per cell). Disk: 453 MB per model in `artifacts/activations/` (0.9 GB total), 0.8 MB manifest in `data/processed/`, `results/summary.json` 288 KB. A full-set run would need ≈ 1.3 GB per model.

## Artifacts
`artifacts/activations/qwen3-1.7b-base/devbunova-2x2/raw-limit2000-seed0.npz`, `artifacts/activations/qwen3-1.7b/devbunova-2x2/raw-limit2000-seed0.npz`.

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

The surface-baseline points and both primary logistic-probe AUROC intervals reproduce from the pinned inputs/caches using the original seed and bootstrap count (n and test revision as in Results). The smoke pass remains a record of its literal rule. Its Conclusion's “both controls sit at chance ... pipeline shows no leakage” is too strong: the random control averages signed AUROCs, which can cancel to chance despite perfect separation, and the inner CV did not pass prompt groups. The held-out outer split is grouped. See [review R3/R4](../../docs/log/2026-09-22-review-research-from-start.md) for the deterministic counterexample and the full-set overlap diagnosis in EXP-009. Smoke numbers remain excluded from research claims.

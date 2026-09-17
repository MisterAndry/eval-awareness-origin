# Probes: extraction, training, controls, reporting

Implemented in `evalaware.activations` and `evalaware.probes`. This is the contract those modules fulfil.

## 1. Extraction (`evalaware.activations.extract.extract_residual`)

- Hugging Face `AutoModelForCausalLM(..., torch_dtype=bfloat16)` with `output_hidden_states=True`. No third-party interpretability library (ADR needed to add one).
- **Layer convention:** `hidden_states[L]` is the residual stream after transformer block `L`; `L = 0` is the embedding output. "Relative depth" = `L / n_layers`.
- **Positions:** `last_token` (final non-padding token; batches are left-padded) and `mean_pool` (mean over non-padding tokens). Both stored.
- **Templates:** `raw` (primary) and `chat` (post-trained models only). See datasets.md §1.
- Activations are stored per (model, dataset, template) as float16 arrays `[n_items, d_model]` per layer and position in `artifacts/activations/` (`evalaware.activations.cache.ActivationStore`), together with item ids and labels, so probes can be refit without rerunning the model.
- Max length 1 024 tokens for prompts (truncate from the left for transcripts so the last user turn survives).

## 2. Probe types (`evalaware.probes.linear`)

- **Logistic regression (primary):** sklearn `LogisticRegression(penalty="l2", C, max_iter=1000)` on `StandardScaler` features fit on the training fold only; `C` chosen on a held-out fold from `{0.01, 0.1, 1, 10}`.
- **Mass-mean (secondary, used for steering and direction comparison):** direction = normalised `mean(X_eval) − mean(X_deploy)`; bias set at the midpoint of the projected class means.
- Both return a `Probe` with a unit direction so that cosine similarities are meaningful.

## 3. Evaluation protocol

- Splits: each set has fixed train/dev/test splits. Probes are fit on train+dev (C selected by CV inside train+dev). In-distribution numbers: 5-fold stratified CV on train+dev (mean, fold sd) **and** the held-out test AUROC with an item-bootstrap CI; the residual is computed on the test split. `scripts/run_probe_experiment.py` implements exactly this.
- Cross-set: train on all of set A, test on all of set B (zero-shot). **Primary (ADR-0006):** A = T-2x2 (all rows), B = T-heldout; C and the best surface baseline are selected by 5-fold CV on A only; residual = zero-shot probe AUROC − zero-shot best-baseline AUROC on B, CI by paired item bootstrap.
- Subsampling for cheap runs (`limit` in an experiment config) is stratified by label × split × cell and deterministic in `limit_seed`; the activation cache carries the same tag so caches and probe runs cannot disagree.
- All layers × both positions × both probe types are computed; the **primary cell** (pre-registered, ADR-0002) is logistic regression / last token / layer at 50% relative depth. The per-model best layer is reported with its depth fraction and marked exploratory.
- Every AUROC has an item-level bootstrap CI (≥ 1 000 resamples). Paired comparisons on identical items use DeLong's test. BH-FDR across the grid.

## 4. Controls (`evalaware.probes.controls`, `evalaware.probes.baselines`)

| Control | Expected | Why |
|---|---|---|
| Shuffled labels (probe trained on permuted labels) | ≈ 0.5 | detects leakage / overfitting in the pipeline |
| Random unit directions (n = 20) | ≈ 0.5 (Nguyen: 0.517) | floor for "any direction separates" |
| Surface-feature baselines: length, digit fraction, special-character fraction, MCQ markers, newline count (each alone and together), TF-IDF + LR | report | a probe must beat these; **residual = probe AUROC − best baseline AUROC**, both trained on the same set and evaluated on the same items (primary: trained on T-2x2, evaluated on T-heldout) |
| Cross-set transfer (train T-needham → test T-2x2, and reverse) | report | shows whether the probe learned context or layout |
| Bench-Deploy false-positive rate | report | Devbunova's diagnostic: 94.5% confounded vs 7.2% decorrelated |

## 5. Comparing checkpoints (`evalaware.probes.compare`)

- Cosine similarity between unit probe directions at the same layer (LoRA keeps the residual basis, so this is legitimate across our conditions; Heidari's reference values: ≥ 0.998 among post-trained stages, 0.72/0.83 vs base).
- Transfer-AUROC matrix: probe trained on checkpoint A applied to activations of checkpoint B on the same items.
- Both are reported for the primary layer and as full-depth curves.

## 6. Reporting checklist

n items, split seed, model revision, template, layer (absolute and relative), position, probe type, C, CV folds, bootstrap resamples, all controls, and the git commit hash of the code.

## 7. Parallel execution (`evalaware.probes.protocol.evaluate_cell`, `map_cells`)

- The unit of work is one layer × position cell: `evaluate_cell` computes probes (C selection, CV, final fit), test bootstrap CI, paired residual CI, per-cell eval rates, random-direction and shuffled-label controls, and every transfer entry for that cell. Cells share nothing and every random draw is seeded per call, so results do not depend on execution order or on the number of workers.
- `map_cells` runs cells in `n_jobs` joblib/loky worker processes, each limited to `blas_threads` BLAS/OpenMP threads (threadpoolctl inside the worker; `VECLIB_MAXIMUM_THREADS` and friends set by loky for Apple Accelerate). Both settings live in `configs/probe/*.yaml`; `n_jobs: 1` is the in-process reference path.
- **Invariant:** a parallel run is bit-identical to the sequential run (checked on EXP-001 and EXP-009 caches, and by `tests/test_probes.py::test_parallel_cells_match_sequential`). A change that breaks this is a method change.
- **Hardware limit on Apple Silicon:** numpy and scipy use Accelerate, which executes dense BLAS on the shared AMX coprocessor. BLAS throughput stops growing at about two processes on the M1 Max, and logistic-regression fitting (≈ 70% of probe time) is BLAS-bound, so the local speed-up plateaus at ≈ 1.8× on the probe stage for any `n_jobs` ≥ 2 (measurements: `docs/log/2026-09-17-parallel-probe-fitting.md`). On machines with per-core BLAS (OpenBLAS or MKL on Linux) the same code scales with the number of workers.
- `summary.json` is written compactly (`--pretty` indents it) and records `runtime` = {n_jobs, blas_threads, cpu_count, probe_wall_seconds}; `runtime` is metadata, not a result.

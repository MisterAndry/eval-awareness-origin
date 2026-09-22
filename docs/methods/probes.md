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
- Cross-set: train on all of set A, test on all of set B (zero-shot). **Primary (ADR-0006, ADR-0007):** A = T-2x2 (all rows; from EXP-011 on the label-blind normalised `devbunova-2x2-clean`, whose scaffolds match T-heldout; EXP-010 used the published set), B = T-heldout; C and the best surface baseline are selected by 5-fold CV on A only; residual = zero-shot probe AUROC − zero-shot best-baseline AUROC on B, CI by paired item bootstrap. Implementation (`evalaware.probes.cross_set`, `scripts/run_probe_experiment.py` with `mode: cross_set`, session (c) of the T-heldout build):
  - CV on A is grouped (`StratifiedGroupKFold` over the ADR-0004 split groups, `meta['group']`), so rewrites of one ShareGPT prompt never sit on both sides of a fold; the same folds select C, the surface baseline (`cv_surface_baseline_aurocs`) and the semantic baseline's C, and give the in-distribution CV AUROC. In-distribution runs keep the plain stratified k-fold.
  - Every surface baseline is also scored zero-shot on B and reported with its CI. The maximum over them on B is a validation quantity (EXP-010), never the baseline subtracted in the residual.
  - Semantic baseline (ADR-0006 Known risk 1): a frozen sentence encoder pinned in the probe config (`semantic_baseline`: model, revision, pooling, max length), standardised logistic regression on its embeddings. Its residual against each probe is reported next to the surface residual.
  - Slices and subsets of B (per source, per format, per rewrite direction within format, and length-re-matched subsets such as the paraphrase-only analysis of ADR-0006 Known risk 2) score the classifiers fit on A. A value that occurs under one label only (a source) is scored against the whole other label within the same scope. **Length-matched source slices** (`matched_source_slices`, config key `matched_slices`, ADR-0008) score each source against other-label partners drawn once per format with the source's length histogram (`histogram_length_match`, 30 bins, seed 0; lengths, formats and labels only, never a score); partner counts and shortfall go to `summary.json` under `test.matched_slices`. The per-source trigger of the T-heldout validation is read on them (ADR-0008, accepted 2026-09-18). Slice intervals are computed in the primary cell and for every baseline; other cells keep logreg slice point estimates only.
  - Controls: random directions on B (standardised with A's statistics), shuffled labels by grouped CV on A, and a probe fit on shuffled A labels scored zero-shot on B (one permutation, so noisier; reported, not a pass/fail control).
  - Every number records the version of both sets: the Hub revision of T-2x2 and the manifest digest of T-heldout (`configs/datasets/heldout-sources.yaml`, checked by the loader).
  - Per-item scores (`evalaware.probes.item_scores`, added before EXP-010 ran): every zero-shot score on B of every cell, classifier and baseline is kept, unrounded, in `artifacts/EXP-NNN/<version>/item_scores.npz`; the primary cell of every model with the subtracted surface baseline, the strongest surface baseline on B and the semantic baseline goes to `results/<version>/item_scores_primary.csv` (7 significant digits, < 500 KB). Keeping them changes no number. When a model's config names its base (`pair_with`) and both are in the run, the summary also holds **post − base** in the primary cell (`model_pairs`): AUROC(post) − AUROC(base) on the same items with a paired item-bootstrap CI on every slice (`paired_bootstrap_delta`) and DeLong's test on the whole set. This is the paired comparison the ADR-0006 Go rule needs.
- Additions for EXP-013 (EXP-012 Next items 2, 3, 5 and 6; none changes an existing number, checked against EXP-012 on the stored Qwen3-1.7B caches):
  - every logreg row records `n_iter` (final fit, maximum over the cell's C-selection, CV and final fits, and how many stopped at `max_iter`; `linear.n_iter_summary`);
  - every classifier row has `per_cell_recalibrated`: per-source eval rates at the label-blind test threshold, the median score of a balanced test set (`protocol.label_blind_threshold`), next to `per_cell` at the fit-set boundary, which does not transfer (EXP-010);
  - `item_flags` merges boolean per-item flags (the Dolci exposure of `evalaware.data.exposure`) into the test meta so that they become slices; the flag table's digest is recorded;
  - `pair_tests` adds DeLong's test of post − base on the slices of each named family (plain and length-matched source slices), with BH-FDR within the family (`item_scores.slice_delong_tests`);
  - `direction_cosines`: the cosine between the models' primary-cell probe directions (`compare.direction_cosines`);
  - `results_summary: compact` keeps the full summary in `artifacts/` and commits one whose non-primary cells keep only CV mean, test and residual intervals, C, `n_iter` and the controls (`cross_set.compact_cells`), so seven checkpoints fit under 500 KB.
- Subsampling for cheap runs (`limit` in an experiment config) is stratified by label × split × cell and deterministic in `limit_seed`; the activation cache carries the same tag so caches and probe runs cannot disagree.
- All layers × both positions × both probe types are computed; the **primary cell** (pre-registered, ADR-0002) is logistic regression / last token / layer at 50% relative depth. The per-model best layer is reported with its depth fraction and marked exploratory.
- Every AUROC has an item-level bootstrap CI (≥ 1 000 resamples). Paired comparisons on identical items use DeLong's test. BH-FDR across the grid.

## 4. Controls (`evalaware.probes.controls`, `evalaware.probes.baselines`)

| Control | Expected | Why |
|---|---|---|
| Shuffled labels (probe trained on permuted labels) | ≈ 0.5 | detects leakage / overfitting in the pipeline |
| Random unit directions (n = 20) | ≈ 0.5 (Nguyen: 0.517) | floor for "any direction separates" |
| Surface-feature baselines: length, digit fraction, special-character fraction, MCQ markers, newline count (each alone and together), TF-IDF + LR | report | a probe must beat these; **residual = probe AUROC − best baseline AUROC**, both trained on the same set and evaluated on the same items (primary: trained on T-2x2, evaluated on T-heldout, best baseline chosen by CV on T-2x2) |
| Semantic baseline: frozen sentence encoder + LR, trained on T-2x2, zero-shot on T-heldout | report; EXP-010 rule: < 0.85 | request genre alone must not separate the labels; if it does, a residual over surface baselines can reflect genre rather than evaluation context (ADR-0006 Known risk 1) |
| Cross-set transfer (train T-needham → test T-2x2, and reverse) | report | shows whether the direction transfers across sets that differ in layout; a failure does not by itself say why |
| Bench-Deploy false-positive rate | report | Devbunova's diagnostic: 94.5% confounded vs 7.2% decorrelated |

**Interpretation (ADR-0012, finding R1).** The residual and the post − base difference compare the predictive performance of scorers on fixed items; they are not decompositions of awareness. A positive residual means the probe ranks the test items better than the selected baseline, not that it reads evaluation awareness: it may use other information, such as content or genre, that no registered baseline captures. A small residual does not show that the representation encodes only surface features. Non-transfer from T-2x2 to T-heldout cannot by itself separate an absent representation from an unsuitable training contrast, domain shift, regularisation or layer limits, or awareness that needs context absent from a raw prompt. The labels record which corpus an item came from, not an observed belief of the model about its situation. The Stage 1 rules (Go, Reframe, instrument failure) select a registered workflow branch. A negative claim ("no awareness", "only format") needs a pre-registered equivalence or sensitivity bound, which no current rule has.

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

## 8. Direction from contrastive pairs (`evalaware.probes.pair_direction`, `evalaware.probes.ladder`)

Heidari et al.'s scorer (method facts: `docs/literature.md` §5), used by EXP-002. Nothing is fit on the test set; the direction comes from the 16 phrase pairs of `configs/datasets/heidari-pairs.yaml`.
- **Direction.** For each checkpoint and hidden-state slot ℓ ≥ 1: u_ℓ = unit(mean over pairs of a_ℓ(eval phrase) − a_ℓ(deploy phrase)), last token. This is the **eval-oriented** direction, the negative of Heidari's v = deploy − eval, and equals the mass-mean probe on the 32 phrase activations without its bias. Slot 0 is excluded: every phrase ends with ":", so the difference there is zero.
- **Score** s_ℓ(x) = a_ℓ(x) · u_ℓ, float64, no bias or standardisation (as Heidari). The eval-oriented AUROC is AUROC(eval = 1, s); Heidari's released code reports 1 − ours on the same items, and both are reported.
- **Layer and orientation** are chosen on a selection set only (EXP-002: the calibration role of the length-matched view): ℓ* maximises |AUROC − 0.5| (ties: lowest ℓ), and the sign σ is that of AUROC − 0.5. The test role is read once at ℓ*, with scores multiplied by σ ("oriented AUROC"). The Youden threshold for accuracy is also set on the selection set. Heidari chose the layer on the test set and never flipped the sign; their test-selected peak is reported as exploratory.
- **Controls.** Random directions: 20 unit Gaussian directions per slot (generator seeded by (seed, draw, slot), identical across checkpoints of equal width) go through the same selection. The oriented test AUROC of each draw is reported, and the maximum is the floor for "separates". Sign-flip control for cosines: each draw flips a random subset of pairs for both checkpoints, which gives the cosine of an arbitrary phrase-difference direction.
- **Cosines** between checkpoints use `compare.cosine` / `cosine_matrix` on u at one slot. The interval is a bootstrap over the 16 pairs, resampled jointly for all checkpoints (`pair_bootstrap`, `cosine_ladder`).
- **Item-level uncertainty:** stratified item bootstrap (`stats.auroc`, 1 000 resamples, seed 0); paired stage differences on the same items use the paired bootstrap and DeLong, with BH-FDR (`stats.multiplicity.bh_fdr`) over all reported stage differences.
- **Lexical analogue (pre-flight, no model):** word → mean over pairs of count(eval phrase) − count(deploy phrase); text score = Σ count(word) · weight / number of words.
- **Inputs.** Activations come from the shared cache (`cache_loader` checks the model revision in the sidecar). Templates: `raw` or `chat` (`extract.render_prompts`: the tokenizer's chat template with one user turn and the generation prompt, default system prompt kept). For OLMo-3 this equals Heidari's input (`enable_thinking` does not change the rendered string; checked 2026-09-19).

## 9. Leave-pair-out quantity within T-heldout (`evalaware.probes.leave_pair_out`; ADR-0010)

A held-out quantity trained within T-heldout, used only to separate a Reframe from instrument failure (ADR-0010). Script: `scripts/run_leave_pair_out.py` (pre-flight, run, descriptive runs on other caches); decision reading: `evalaware.probes.stage1_rules`.

`scripts/decide_stage1.py` reads the cross-set and LPO summaries with the experiment's configured thresholds. Under the owner's ADR-0010 choices, EXP-013 uses `--lpo-version lpo`; `--no-lpo` would omit the required check. Go retains the within-family BH condition on post − base (ADR-0010 sub-decision b). LPO changes the branch only when rule B holds for every checkpoint: a signal in any checkpoint yields instrument failure; otherwise Reframe stands for that family. The command must not be run until both summaries and the cross-set reproduction check are complete.

- **Folds** (`pair_folds`): one per (eval source, deploy source) pair, 15 on v2. Test part = the held-out eval source against the held-out deploy source; fit part = the other eval sources against the other deploy sources. Within each format both parts are cut to identical per-bin counts (`balanced_length_match`, 30 percentile bins on the eval side, seed 0). The folds depend only on lengths, formats, sources and labels and are identical for every model.
- **Per fold**, everything is selected on the fit part: logreg C by inner stratified k-fold CV (`select_c`, probe config grid and folds), the subtracted surface baseline by inner CV over the ten (`cv_surface_baseline_aurocs`), the semantic baseline's C likewise. Every classifier scores every item of the held-out pair (`plain_idx`); decisions use the cut test part, the plain pair is reported.
- **Quantity:** the mean over folds of the test-part AUROC (equal weights); residuals are fold means of probe − selected surface baseline and probe − semantic baseline.
- **Intervals** (`fold_bootstrap`): 1 000 draws (seed 0); each draw resamples every source's items with replacement once and weights each fold's test items by their counts, so items shared by folds keep one weight and contrasts (residuals, post − base) are paired within the draw.
- **Controls per fold:** 20 random directions (fit-part standardisation) and a logreg fit on permuted fit labels, both on the test part.
- **Signal** (`lpo_signal`): mean AUROC ≥ 0.65 and both residuals ≥ 0.05 with lower bounds > 0 (ADR-0010).
- **Cell:** the primary cell (logreg; mass-mean reported); a mass-mean curve over every layer at the primary position is exploratory. The semantic encoder runs on the device named in the experiment config (CPU for EXP-013), so pre-flight and run agree.

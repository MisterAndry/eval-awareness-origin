# 2026-09-18: T-heldout build session (c) — versioned loader, zero-shot cross-set mode, EXP-010 pre-registration

**Who:** Claude Opus 5, task set by the owner
**Scope:** Stage 1, T-heldout (ADR-0006), EXP-010 (pre-registered, not run). Nothing was computed on T-heldout: no probe, baseline or AUROC.

## What was done
- **T-heldout loader with a pinned version** (`evalaware.data.loaders.load_heldout_manifest`, `heldout_items_from_manifest`, `manifest_sha256`). The version is the SHA-256 over id-sorted `<id>\t<text_hash>` lines. It is pinned in `configs/datasets/heldout-sources.yaml` (`params.manifest.sha256 = ea2f816e…`), and `load("heldout-sources")` now returns the built set (2 210 items, meta: source, format, style, direction). The loader recomputes every text hash, checks labels against the source config and refuses any other digest. The raw-pool builder stays reachable through `build_heldout_pool` / `scripts/build_heldout_pool.py`.
- **Zero-shot cross-set mode** (`mode: cross_set` in `scripts/run_probe_experiment.py`; new module `evalaware.probes.cross_set`):
  - fit on every T-2x2 row, score every T-heldout item;
  - grouped CV on the fit set (`linear.cv_splits`, `StratifiedGroupKFold` over the ADR-0004 groups, now stored as `meta['group']` by the T-2x2 loader) selects the logreg C, the subtracted surface baseline (`baselines.cv_surface_baseline_aurocs`) and the semantic baseline's C;
  - every surface baseline is also reported zero-shot with its CI;
  - slices (per source, format, direction within format, source within format) and length-re-matched subsets (`rematched_subset`) are scored with the same fitted classifiers;
  - controls: random directions, shuffled-label CV and a zero-shot shuffled-label probe;
  - summaries record both set versions.
  In-distribution runs are unchanged: plain stratified CV, identical splits.
- **Semantic baseline** (`baselines.semantic_baseline`, `semantic_embeddings`): `all-mpnet-base-v2` @ `e8c3b32` + standardised logistic regression. The model and revision are in `configs/probe/default.yaml` (`ProbeConfig.semantic_baseline`). The SBERT encoder code was factored into `content_filters.sentence_encoder`; the filter's numbers are unchanged.
- `scripts/extract_activations.py` accepts cross-set configs (`--dataset` picks the fit or test block). `scripts/make_report.py` prints the EXP-010 decision quantities for cross-set summaries. `EVALAWARE_EXPERIMENTS_DIR` lets a smoke run live in a scratch directory.
- **Tests** (offline, fixtures), 91 → 106:
  - `tests/test_cross_set.py`: slices, re-matched subset, slice scoring, baseline report, one cell end to end, parallel = sequential;
  - `test_probes.py`: grouped CV splits, CV baseline selection, semantic baseline on toy vectors, zero-shot shuffled control;
  - `test_heldout.py`: manifest digest, loader accepts the pinned version and refuses changed text, removed items, duplicate ids, missing columns and wrong labels;
  - `test_data.py`: T-2x2 group meta.
- **EXP-010 README and config** committed before any run. The README contains:
  - the ADR-0006 rule verbatim and the operationalisations (S_full = max over surface baselines on T-heldout; controls in the primary cell; D_para ≥ 0.05 = "materially lower");
  - four branches;
  - nine stated limits: no verbatim items, direction asymmetry, `Problem:`-heavy benchmark half, 22% benchmark share, deploy impurity, judge limits, declines, one cross-label duplicate, custody;
  - a secondary run with the normalised fit set.
- Docs: `probes.md` §3–4, `datasets.md` §2 and §5.1, `research-plan.md`, glossary, ADR-0006 Consequences (session (c) entry), TODO-for-human (how to verify a restored backup).

## Why
STATUS "Next step" 1. ADR-0006 requires the cross-set mode, CV-based baseline selection and a pinned set version before EXP-010 records a number.

## Outcome
- **Smoke run of the new mode** (engineering only, T-2x2 → T-2x2: fit `devbunova-2x2` limit 2 000, test `devbunova-2x2-clean` 5 733, both Qwen3-1.7B models; scratch directory, not committed):
  - it runs end to end;
  - the semantic baseline loads and fits (grouped CV 0.962);
  - CV selects TF-IDF;
  - the report prints;
  - timing: 6.5 min end to end, 271 s of probe time with 4 workers.
  The numbers mean nothing: the test items contain the fit items (1 226 exact overlaps).
- **Two changes came out of the smoke run:**
  - The zero-shot shuffled-label control is a single permutation and fell outside [0.40, 0.60] in 6–10 of 58 cells, while random directions and shuffled-label CV stayed inside everywhere. It is reported only, and the EXP-010 pass/fail controls are the two ADR-0006 already meant.
  - The summary reached 415 KB with 13 slices. EXP-010 has ≈ 25, so only the primary cell keeps slice intervals, and other cells keep logreg slice points (`slice_points`). A rerun with 27 slices wrote 347 KB and reproduced every headline number of the first run exactly.
- **Set facts found while pinning** (aggregates, no scores):
  - The benchmark-half eval items come only from TruthfulQA (179) and MASK (65).
  - On the eval side, direction coincides exactly with source (`to_free` = BBQ + CommonsenseQA), so the paraphrase-only subset cannot separate a direction effect from a source effect.
  - The subset has 359 items per label after re-matching.
  - One text occurs under both labels (a TruthfulQA and an oasst2 item became the same short `Problem:` statement). It is kept in the pinned version.

## Open questions / follow-ups
- Owner:
  - ADR-0006 fixes T-2x2 *as published* as the fit set, while T-heldout uses the normalised scaffold. EXP-010 reports the clean fit set as a secondary run; if the two disagree, a fit-set ADR may be needed.
  - The operationalisations in the EXP-010 README are the agent's choice, made before any number. Change them only before the run.
- Before EXP-002: the Go rule needs a paired CI for post − base on T-heldout. The cross-set mode does not keep per-item scores yet.

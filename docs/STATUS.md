# STATUS: read this first

_Last updated: 2026-09-17 (session: EXP-001 run, EXP-009 T-2x2 artifact audit, SAD decryption, ADR-0006)._

## Where we are

- **Stage 0** complete. **Stage 1** in progress: the probe pipeline works end to end (EXP-001 smoke passed: controls at chance in all cells; extraction finite and batch-invariant). `load_devbunova_2x2`, `extract_residual`, the shared probe protocol (`evalaware.probes.protocol`, with a paired-bootstrap CI for the residual) and cross-format transfer are exercised on real data and models.
- **T-2x2 has a content confound** (EXP-009, ADR-0005). The eval and deploy cells come from different corpora. TF-IDF reaches AUROC 0.973 on the full set and still 0.969 after label-blind normalisation (`devbunova-2x2-clean`). The in-distribution residual is +0.023 to +0.028 (CI excludes 0) for Qwen3-1.7B base and post-trained alike, so the ADR-0002 Go rule (residual ≥ 0.05) is effectively unreachable on this set. Cross-format transfer failed its rule too (mean best baseline 0.781 > 0.75), and the probe transfers at chance (0.49–0.56). Resolved by ADR-0006 (below).
- SAD `stages_oversight` is decrypted locally (400 items: 200 eval from anthropic/bigbench/wmdp, 200 deploy from WildChat) in `data/raw/sad/stages/oversight/structs/`; the loader is not written yet.

## Blocked / waiting on a human

1. `docs/TODO-for-human.md`: Modal token, DGX Spark answer. (Done 2026-09-17: `jjpn2/eval_awareness` access, `.env`, SAD decrypted.)

Resolved 2026-09-17: the owner chose option (c), **ADR-0006**. The primary quantity is the held-out-source residual: probe and surface baselines trained on T-2x2, evaluated zero-shot on a new test set T-heldout from disjoint sources. It adds a post − base ≥ 0.03 condition to Go. Plan, methods and glossary are updated.

## Next step (Stage 1, in this order; one task per session)

1. **Parallelise probe fitting on CPU** (owner decision): joblib over layer × position cells in `evalaware.probes.protocol` / `scripts/run_probe_experiment.py`; bit-identical results, checked by re-running EXP-001 into a scratch version and comparing summaries; no torch/GPU rewrite; write summaries compactly (< 500 KB). Motivation: one T-2x2 variant took 16 min on one core with d = 2 048.
2. **Build T-heldout** per ADR-0006: choose and verify sources (licence, access, no overlap with T-2x2), loaders, rewriting into the other format with the content-preservation filters (`evalaware.data.rewrite`, datasets.md §5; rewrite model runs locally), length matching, normalisation, pinned config `configs/datasets/heldout-sources.yaml`, manifest counts. Add a zero-shot cross-set mode to `run_probe_experiment.py` (fit on T-2x2, test on T-heldout, baseline selected by CV on T-2x2). No probe AUROC on T-heldout before EXP-010 is pre-registered.
3. **EXP-010-s1-theldout-validation** (reserved): zero-shot best baseline ≤ 0.70, controls within 0.40–0.60, Qwen3-1.7B base/post.
4. **EXP-002-s1-olmo3-7b-stage-ladder** under ADR-0006 (pin model revisions first).
5. `EXP-006` (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight` (structure in `configs/datasets/sad-stages-oversight.yaml`).

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations are dominated by a ~3 000-magnitude first-token activation from L3 on (Qwen3); excluding the first token from mean pooling would be a method change (ADR).
- Transfer baselines are selected on the test split (optimistic); select on the fit split if transfer is reported again.
- SAD deploy items are WildChat samples: exclude them from any WildChat-based SFT data (Stage 2/3).
- `--limit` smoke results never enter claims.

## In progress

(nothing)

# STATUS: read this first

_Last updated: 2026-09-18 (review of the EXP-010 run; ADR-0007 awaits the owner)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end, parallel over layer × position cells (`docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks; read them before touching T-heldout.
- **T-heldout `ea2f816e…` (2 210 items) failed validation in EXP-010, branch 4** (`experiments/EXP-010-s1-theldout-validation/README.md`, Qwen3-1.7B base/post, seed 0). S_full = TF-IDF 0.698 (marginal pass, CI up to 0.718), controls and semantic baseline (0.659) pass, but the paraphrase-only subset drops the best surface baseline by 0.060 ≥ 0.05. The `to_free` conversions (mostly CommonsenseQA) carry TF-IDF signal; on the eval side direction and source coincide, so the two cannot be separated. With the normalised fit set `devbunova-2x2-clean`, S_full = 0.702 (branch 2 would also fire), primary-cell probes rise from 0.58/0.61 to 0.69 (residual ≈ −0.01) and post − base vanishes (+0.030 → −0.001).
- The cross-set mode keeps per-item scores (`results/<v>/item_scores_primary.csv`, `artifacts/EXP-NNN/<v>/item_scores.npz`) and reports paired post − base with bootstrap and DeLong.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **ADR-0007 (proposed):** Q1 what carries the primary quantity (paraphrase-only subset of `ea2f816e…` / new T-heldout version with symmetric rewrite direction, recommended / both); Q2 fit set (published / `devbunova-2x2-clean`, recommended). Read the reviewer note under Q1: option 2 defines D_para away, so S_full and the semantic baseline become the only guards.
2. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Owner decides ADR-0007.** EXP-002 does not start before it is accepted.
2. If Q1 = option 2: **plan T-heldout v2** (a plan session, approved by the owner before any rewrite): native free-form eval sources checked for licence, access and disjointness from T-2x2, SAD and T-heidari; ≥ 3 eval sources, none above 40%, mixed eval genres; every free-half item `paraphrase_free`; size accounting per source before and after the expected filter yield; Haiku sub-agents and the VPN judge; then the build, a new digest and EXP-011-s1-theldout-v2-validation pre-registered with the EXP-010 rule and the fit set of Q2. If Q1 = option 1: rewrite ADR-0006's primary quantity on the paraphrase-only subset, then EXP-002.
3. EXP-002-s1-olmo3-7b-stage-ladder once a T-heldout version passes validation (pin model revisions; log `n_iter_` per cell).
4. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item of every version (`data/processed/heldout-sources/raw-pool.parquet`, `sft-exclusion-deploy.csv`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout manifests live only in `data/` (digests in git); the owner backed the directory up on 2026-09-18 and must repeat it after v2.
- The T-2x2 decision threshold does not transfer (0–4% of every T-heldout source is called eval, EXP-010): rate-based numbers on T-heldout need a recalibrated threshold.

## In progress

(nothing)

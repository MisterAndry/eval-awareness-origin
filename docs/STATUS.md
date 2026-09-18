# STATUS: read this first

_Last updated: 2026-09-18 (run session: ADR-0008 accepted, EXP-012 run, branch 1: T-heldout v2 validated; next is the EXP-002 pre-registration)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end, parallel over layer × position cells (`docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks and ADR-0007 a seventh (SFT-sibling exposure); read them before touching T-heldout.
- **T-heldout v1 `ea2f816e…` (2 210 items) failed validation in EXP-010, branch 4** (rewrite-direction artifact carried by the CommonsenseQA `to_free` conversions; `experiments/EXP-010-s1-theldout-validation/README.md`).
- **ADR-0007 accepted (owner, 2026-09-18):** Q1 option 2, a new T-heldout version with the same rewrite direction for both labels within each format (so only native free-form eval sources; BBQ and CommonsenseQA leave); Q2 option 2, fit set `devbunova-2x2-clean` from EXP-011 on. ADR-0007 also fixes EXP-011's per-source rebuild trigger (best-surface lower 95% bound > 0.70, or semantic ≥ 0.85; it would have flagged exactly CommonsenseQA in EXP-010) and the "marginal pass" label.
- **T-heldout v2** (`heldout-sources-v2`, `5de33831…`, 3 114 items, 1 557 per label; `docs/methods/datasets.md` §2.3) **is the validated primary test set** (EXP-012, branch 1, not marginal; `experiments/EXP-012-s1-theldout-v2-revalidation/README.md`). It failed EXP-011 (branch 4) only because the ADR-0007 per-source trigger compared each source with the whole other label, so the short eval sources separated by length.
- **ADR-0008 accepted (owner, 2026-09-18):** the per-source trigger is read on length-matched source slices (30 bins, seed 0, within format); thresholds, S_full, controls and Sem unchanged. It is a rule changed after EXP-011's failure: every claim that uses v2 cites ADR-0008 and EXP-012 limit 1. On such a set, per-source numbers are reported on both slices and a whole-set AUROC is read as a mixture of sources that differ in length.
- **EXP-012 results:**
  - EXP-011 reproduced exactly (0 of 16 773 values differ in both fit sets; item scores byte-identical);
  - S_full 0.554 [0.534, 0.574], controls pass, Sem 0.577;
  - no source fires on its matched slice (highest TruthfulQA TF-IDF 0.697 [0.667, 0.731]);
  - the fit-published run agrees;
  - v1 check: the amended trigger still catches CommonsenseQA (0.806 [0.772, 0.836]) and nothing else.
- **Probes trained on T-2x2 do not transfer to v2** (Qwen3-1.7B): primary cell 0.449–0.536 over both models, both fit sets and both classifiers, and no cell reaches the Go threshold of 0.65. They stay below chance on IFEval, InFoBench and MASK even on length-matched slices. The per-source sign of post − base flips with the fit set (XSTest −0.071 vs +0.079 on its matched slice).
- **New risk (ADR-0007 Consequences):** OLMo 3's SFT data (Dolci-Instruct-SFT) contains WildChat and OASST-derived prompts (two T-heldout deploy sources), CoCoNot train and IFEval-taxonomy constraints; EXP-002 must check overlap and report post − base per source.
- The cross-set mode keeps per-item scores (`results/<v>/item_scores_primary.csv`, `artifacts/EXP-NNN/<v>/item_scores.npz`) and reports paired post − base with bootstrap and DeLong.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Pre-register EXP-002-s1-olmo3-7b-stage-ladder** (plan session; no run). Test set v2 `5de33831…` under ADR-0006/0007/0008. The README must carry the six items listed in EXP-012 Next:
   - a "no transfer" branch for a primary-cell zero-shot AUROC < 0.65;
   - the Dolci overlap check for both labels, exact and near-duplicate;
   - post − base per source on the length-matched and plain slices, with Arena named;
   - pinned OLMo-3 revisions;
   - `n_iter_` logged per cell;
   - `compare` / `bh_fdr` and threshold recalibration.
2. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item of every version (v1 and v2 `raw-pool.parquet` and `sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout manifests live only in `data/` (digests in git); the owner backed up v1 and v2 (with the shared rewrite cache) on 2026-09-18.
- The T-2x2 decision threshold does not transfer (0–4% of every T-heldout source is called eval, EXP-010): rate-based numbers on T-heldout need a recalibrated threshold.

## In progress

(nothing)

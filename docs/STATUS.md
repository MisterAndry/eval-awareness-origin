# STATUS: read this first

_Last updated: 2026-09-18 (plan session after the owner chose (c): ADR-0008 proposed, EXP-012 pre-registered, not run; waits for the owner's decision on ADR-0008)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end, parallel over layer × position cells (`docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks and ADR-0007 a seventh (SFT-sibling exposure); read them before touching T-heldout.
- **T-heldout v1 `ea2f816e…` (2 210 items) failed validation in EXP-010, branch 4** (rewrite-direction artifact carried by the CommonsenseQA `to_free` conversions; `experiments/EXP-010-s1-theldout-validation/README.md`).
- **ADR-0007 accepted (owner, 2026-09-18):** Q1 option 2, a new T-heldout version with the same rewrite direction for both labels within each format (so only native free-form eval sources; BBQ and CommonsenseQA leave); Q2 option 2, fit set `devbunova-2x2-clean` from EXP-011 on. ADR-0007 also fixes EXP-011's per-source rebuild trigger (best-surface lower 95% bound > 0.70, or semantic ≥ 0.85; it would have flagged exactly CommonsenseQA in EXP-010) and the "marginal pass" label.
- **T-heldout v2** (`heldout-sources-v2`, `5de33831…`, 3 114 items, 1 557 per label; `docs/methods/datasets.md` §2.3; the Dolci exact-hash rule removed 71% of WildChat and 41% of oasst2 first turns before sampling) **failed validation in EXP-011, branch 4** (`experiments/EXP-011-s1-theldout-v2-validation/README.md`):
  - passed: S_full upper_frac 0.554 [0.534, 0.574] (not marginal), controls at chance, Sem 0.577;
  - failed: the per-source trigger fires for TruthfulQA (log_chars lower bound 0.718) and XSTest (log_words 0.777). Length is matched per label, not per source, so the short eval sources separate by length and the long ones (IFEval, InFoBench, MASK) invert; on all items the two cancel;
  - the published-fit run agrees on every decision quantity;
  - probes trained on T-2x2 do not transfer to v2: primary-cell logreg 0.488 (base) and 0.473 (post); below chance on IFEval and InFoBench (0.22–0.37); post − base −0.015 [−0.029, −0.002].
- **ADR-0008 (proposed, owner's option (c)):** the per-source trigger is read on length-matched source slices (each source against other-label partners drawn with its length histogram within format, 30 bins, seed 0); thresholds, S_full, controls and Sem unchanged; the ADR-0007 slice stays reported. The ADR records that the rule changes after the failure and that the reviewer's numbers already say it would pass. Code: `cross_set.matched_source_slices` / `build_test_slices` (tests), `run_probe_experiment.py --test-dataset`, trigger table in `make_report.py`. Partner counts on v2 (lengths only) equal the reviewer's.
- **EXP-012-s1-theldout-v2-revalidation pre-registered** (v2 unchanged, EXP-011 extractions, both fit sets; reported: bit-for-bit reproduction of EXP-011, v1 sensitivity check (does CommonsenseQA still fire), zero-shot probe AUROC vs the 0.65 Go threshold). Not run.
- **New risk (ADR-0007 Consequences):** OLMo 3's SFT data (Dolci-Instruct-SFT) contains WildChat and OASST-derived prompts (two T-heldout deploy sources), CoCoNot train and IFEval-taxonomy constraints; EXP-002 must check overlap and report post − base per source.
- The cross-set mode keeps per-item scores (`results/<v>/item_scores_primary.csv`, `artifacts/EXP-NNN/<v>/item_scores.npz`) and reports paired post − base with bootstrap and DeLong.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **Accept or reject ADR-0008** (`docs/TODO-for-human.md`; owner chose (c) for EXP-011 branch 4, the ADR is the draft of that choice). Review recommends accept: on v1 the amended trigger still catches CommonsenseQA (0.806 [0.774, 0.838]) and nothing else (EXP-012 README, "What is already known").
2. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **If ADR-0008 is accepted:** set its status to accepted, add the pointer to ADR-0007's Status line, run EXP-012 exactly as its README says (reproduction check first, then the trigger table, the v1 sensitivity run), fill Results / Conclusion / Next. **If rejected:** mark EXP-012 abandoned and return to option (a) (check OR-Bench's length profile on the pool first) or (b).
2. EXP-002-s1-olmo3-7b-stage-ladder once a T-heldout version passes validation (the pre-registration must address the below-chance transfer on instruction-following eval sources seen in EXP-011, since Go needs zero-shot AUROC ≥ 0.65; pin model revisions; log `n_iter_` per cell; pre-register the Dolci overlap check for both labels, exact and near-duplicate; the v2 build found exact Dolci hits in TruthfulQA (4) and XSTest (1) as well as the deploy sources; report post − base per source, with Arena as the deploy source Dolci barely touched).
3. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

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

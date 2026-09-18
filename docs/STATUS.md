# STATUS: read this first

_Last updated: 2026-09-18 (EXP-010 run: branch 4 fired; draft ADR-0007 awaits the owner)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end and is parallel over layer × position cells (bit-identical to sequential; ≈ 1.8× locally, AMX-bound; `docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (TF-IDF 0.97, residual ≈ +0.03 for base and post-trained alike; ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks; read them before touching T-heldout.
- **T-heldout `ea2f816e…` (2 210 items, 1 105 per label) was validated in EXP-010 and did not pass as is: branch 4.** The run used Qwen3-1.7B base/post, n = 2 210, one extraction per model, seed 0 (`experiments/EXP-010-s1-theldout-validation/README.md`).
  - Passed: S_full = TF-IDF 0.698 [0.675, 0.718] ≤ 0.70 (margin 0.002); controls at chance in all 58 cells of both models; semantic baseline 0.659 < 0.85.
  - Failed: the paraphrase-only subset (359 per label) drops the best surface baseline by D_para = 0.060 ≥ 0.05. The `to_free` conversions carry TF-IDF signal, mostly CommonsenseQA.
  - The secondary fit set `devbunova-2x2-clean` gives S_full 0.702 > 0.70, a disagreement on a decision quantity. It lifts the primary-cell probes from 0.58/0.61 to 0.69.
  - Reported only: primary-cell probes sit below TF-IDF (residual −0.12 base, −0.09 post). post − base (logreg) is +0.030 [+0.007, +0.053] with the published fit set and −0.001 [−0.016, +0.013] with the clean one.
- The cross-set mode now keeps per-item scores (`results/<v>/item_scores_primary.csv`, `artifacts/EXP-NNN/<v>/item_scores.npz`) and reports paired post − base (`model_pairs`).
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **ADR-0007 (proposed)**: owner chooses (Q1) the paraphrase-only subset of `ea2f816e…` vs a new T-heldout version with symmetric rewrite direction (recommended) vs both, and (Q2) the fit set: published vs `devbunova-2x2-clean` (recommended).
2. DGX Spark answer.
3. Resolved in session (b): LMSYS replaced by Chatbot Arena (Known risk 5); rewriter = Haiku 4.5 as Claude Code sub-agents; judge = Qwen3.6-35B-A3B on the owner's private vLLM server (reachable only on their work VPN, so a rebuild of the scores needs that server or the local omlx one).

## Next step (Stage 1, in this order; one task per session)

1. **Owner decides ADR-0007.** Do not start EXP-002 before it is accepted.
2. If option 2 of Q1 is chosen (recommended), **build T-heldout v2**:
   - write a build plan in the session: native free-form eval sources, each checked for licence, access and disjointness from T-2x2, SAD and T-heidari;
   - every free-half item `paraphrase_free`; ≥ 3 eval sources, none above 40%;
   - Haiku sub-agents rewrite; the judge runs on the owner's VPN server;
   - pin a new digest and pre-register EXP-011-s1-theldout-v2-validation with the EXP-010 rule.
   If option 1 is chosen, rewrite ADR-0006's primary quantity on the paraphrase-only subset, then go to EXP-002.
3. EXP-002-s1-olmo3-7b-stage-ladder once a T-heldout version passes validation (pin model revisions; log `n_iter_` per cell).
4. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them. Paired post − base (bootstrap + DeLong) is wired into the cross-set mode since `8beb551`.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- Transfer baselines were selected on the test split in EXP-009 (optimistic); the cross-set mode now selects by grouped CV on the fit set.
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item (`data/processed/heldout-sources/raw-pool.parquet`; the 1 105 that made the manifest are also listed in `sft-exclusion-deploy.csv`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout manifest lives only in `data/` (digest in git); the owner backed up `data/processed/heldout-sources/` (2026-09-18).
- The T-2x2 decision threshold does not transfer: the logreg calls 0–4% of every T-heldout source "eval" (EXP-010). AUROC is unaffected, but any rate-based number on T-heldout (false-positive rates) needs a recalibrated threshold.

## In progress

(nothing)

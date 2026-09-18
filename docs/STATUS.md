# STATUS: read this first

_Last updated: 2026-09-18 (ADR-0007 accepted; T-heldout v2 build plan awaits the owner)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end, parallel over layer × position cells (`docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks and ADR-0007 a seventh (SFT-sibling exposure); read them before touching T-heldout.
- **T-heldout v1 `ea2f816e…` (2 210 items) failed validation in EXP-010, branch 4** (rewrite-direction artifact carried by the CommonsenseQA `to_free` conversions; `experiments/EXP-010-s1-theldout-validation/README.md`).
- **ADR-0007 accepted (owner, 2026-09-18):** Q1 option 2, a new T-heldout version with the same rewrite direction for both labels within each format (so only native free-form eval sources; BBQ and CommonsenseQA leave); Q2 option 2, fit set `devbunova-2x2-clean` from EXP-011 on. ADR-0007 also fixes EXP-011's per-source rebuild trigger (best-surface lower 95% bound > 0.70, or semantic ≥ 0.85; it would have flagged exactly CommonsenseQA in EXP-010) and the "marginal pass" label.
- **v2 build plan written, not approved** (`docs/methods/datasets.md` §2.2): eval TruthfulQA, MASK, IFEval, InFoBench, XSTest safe prompts (reserve OR-Bench-Hard-1K); expected ≈ 1 625 per label (pessimistic ≈ 1 085), benchmark half ≈ 32–38%; ≈ 60–85 Haiku sub-agent runs. EXP-011 drafted (`experiments/EXP-011-s1-theldout-v2-validation/README.md`).
- **New risk (ADR-0007 Consequences):** OLMo 3's SFT data (Dolci-Instruct-SFT) contains WildChat and OASST-derived prompts (two T-heldout deploy sources), CoCoNot train and IFEval-taxonomy constraints; EXP-002 must check overlap and report post − base per source.
- The cross-set mode keeps per-item scores (`results/<v>/item_scores_primary.csv`, `artifacts/EXP-NNN/<v>/item_scores.npz`) and reports paired post − base with bootstrap and DeLong.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **Approve the T-heldout v2 build plan** (`docs/methods/datasets.md` §2.2). Nothing is rewritten before that.
2. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Owner approves the v2 plan.** Then the build session: config `heldout-sources-v2`, three new builders with tests, symmetric-direction check, pilot of 50 new-source items, Haiku sub-agents, judge on the VPN server, matching, spot check, digest, then EXP-011 pre-registered (fill in digest, composition, `config.yaml`) before any v2 score.
2. EXP-011 run (Qwen3-1.7B pair, fit set `devbunova-2x2-clean`).
3. EXP-002-s1-olmo3-7b-stage-ladder once a T-heldout version passes validation (pin model revisions; log `n_iter_` per cell; pre-register the Dolci overlap check and per-source post − base).
4. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item of every version (`data/processed/heldout-sources/raw-pool.parquet`, `sft-exclusion-deploy.csv`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout manifests live only in `data/` (digests in git); the owner backed v1 up on 2026-09-18 and must back up `data/processed/heldout-sources-v2/` and the shared rewrite cache after the v2 build.
- The T-2x2 decision threshold does not transfer (0–4% of every T-heldout source is called eval, EXP-010): rate-based numbers on T-heldout need a recalibrated threshold.

## In progress

(nothing)

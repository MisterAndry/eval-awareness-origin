# STATUS: read this first

_Last updated: 2026-09-18 (T-heldout build session (c): versioned loader, zero-shot cross-set mode, semantic baseline, EXP-010 pre-registered)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end and is parallel over layer × position cells (bit-identical to sequential; ≈ 1.8× locally, AMX-bound; `docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (TF-IDF 0.97, residual ≈ +0.03 for base and post-trained alike; ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks; read them before touching T-heldout.
- **T-heldout is built and versioned** (sessions (a)–(c); `datasets.md` §2.1 and §5.1). Version = manifest digest `ea2f816e…`, pinned in `heldout-sources.yaml` and checked by `load("heldout-sources")`: raw pool 11 700 items (eval TruthfulQA 795 / MASK 594 / BBQ 311 / CommonsenseQA 1 000, deploy WildChat / Arena / oasst2 3 000 each, pinned revisions, disjoint from T-2x2 and SAD), then every planned item rewritten by Haiku 4.5 sub-agents and filtered by SBERT, NLI and a Qwen3.6-35B judge. **Manifest: 2 210 items, 1 105 per label**, formats, styles and lengths matched across labels, no source over 0.4. Manifest, statistics and the SFT exclusion list are in `data/` (gitignored). No probe, baseline or AUROC has touched it; EXP-010 is pre-registered (README committed), not run.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.
2. Resolved in session (b): LMSYS replaced by Chatbot Arena (Known risk 5); rewriter = Haiku 4.5 as Claude Code sub-agents; judge = Qwen3.6-35B-A3B on the owner's private vLLM server (reachable only on their work VPN, so a rebuild of the scores needs that server or the local omlx one).

## Next step (Stage 1, in this order; one task per session)

1. **Run EXP-010-s1-theldout-validation** exactly as its README says (extract T-heldout for Qwen3-1.7B base/post; `run_probe_experiment.py --version primary` and `--fit-dataset devbunova-2x2-clean --version fit-clean`; `make_report.py`), fill Results/Conclusion, apply the pre-registered branch (1 validated; 2 revise T-heldout; 3 semantic ≥ 0.85 → ADR; 4 paraphrase gap ≥ 0.05 → ADR).
2. **EXP-002-s1-olmo3-7b-stage-ladder** under ADR-0006 if branch 1 (pin model revisions; log `n_iter_` per cell).
3. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test`, `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them (post − base on T-heldout needs a paired test: `paired_bootstrap_delta` or DeLong on the two models' scores, not yet wired into the cross-set mode).
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- Transfer baselines were selected on the test split in EXP-009 (optimistic); the cross-set mode now selects by grouped CV on the fit set.
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item (`data/processed/heldout-sources/raw-pool.parquet`; the 1 105 that made the manifest are also listed in `sft-exclusion-deploy.csv`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout manifest lives only in `data/` (digest in git); the owner is asked to back it up (`docs/TODO-for-human.md`).
- ADR-0006 fixes T-2x2 *as published* as the fit set, while T-heldout is normalised (scaffold mismatch); EXP-010 runs the clean fit set as a secondary; if they disagree the owner decides (ADR).

## In progress

(nothing)

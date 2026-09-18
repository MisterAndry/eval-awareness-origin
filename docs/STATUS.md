# STATUS: read this first

_Last updated: 2026-09-18 (review of T-heldout build session (b); the test set exists)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end and is parallel over layer × position cells (bit-identical to sequential; ≈ 1.8× locally, AMX-bound; `docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (TF-IDF 0.97, residual ≈ +0.03 for base and post-trained alike; ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks; read them before touching T-heldout.
- **T-heldout is built** (sessions (a) and (b); `datasets.md` §2.1 and §5.1): raw pool 11 700 items (eval TruthfulQA 795 / MASK 594 / BBQ 311 / CommonsenseQA 1 000, deploy WildChat / Arena / oasst2 3 000 each, pinned revisions, disjoint from T-2x2 and SAD), then every planned item rewritten by Haiku 4.5 sub-agents and filtered by SBERT, NLI and a Qwen3.6-35B judge. **Manifest: 2 210 items, 1 105 per label**, formats, styles and lengths matched across labels, no source over 0.4. Manifest, statistics and the SFT exclusion list are in `data/` (gitignored). No probe, baseline or AUROC has touched it.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.
2. Resolved in session (b): LMSYS replaced by Chatbot Arena (Known risk 5); rewriter = Haiku 4.5 as Claude Code sub-agents; judge = Qwen3.6-35B-A3B on the owner's private vLLM server (reachable only on their work VPN, so a rebuild of the scores needs that server or the local omlx one).

## Next step (Stage 1, in this order; one task per session)

1. **T-heldout build session (c):** zero-shot cross-set mode in `run_probe_experiment.py` (fit on T-2x2, test on T-heldout, baselines selected by CV on T-2x2), semantic (sentence-embedding) baseline in `evalaware.probes.baselines`, tests, README EXP-010 committed before any run. The README must state: no verbatim benchmark items (Known risk 2, option A); per-source numbers (Arena and WildChat users sometimes probe models); judge limits; 22% of the set is benchmark format, 93% of it `Problem:` statements rather than multiple choice (so T-heldout's benchmark scaffold differs from T-2x2's MCQ cells); and the direction asymmetry inside the free half (eval 58% converted from multiple choice, deploy 100% paraphrased; Known risk 2 residue) with the paraphrase-only sub-analysis it requires. A pinned T-heldout version (manifest hash in `heldout-sources.yaml`, checked by the loader) must exist before EXP-010 records a number.
2. **EXP-010-s1-theldout-validation:** zero-shot best surface baseline ≤ 0.70, semantic baseline reported (< 0.85), controls within 0.40–0.60, Qwen3-1.7B base/post.
3. **EXP-002-s1-olmo3-7b-stage-ladder** under ADR-0006 (pin model revisions; log `n_iter_` per cell).
4. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test`, `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- Transfer baselines were selected on the test split in EXP-009 (optimistic); select on the fit split if transfer is reported again.
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item (`data/processed/heldout-sources/raw-pool.parquet`; the 1 105 that made the manifest are also listed in `sft-exclusion-deploy.csv`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.
- T-heldout has no version identifier in git yet (manifest lives in `data/`); the owner is asked to back that directory up (`docs/TODO-for-human.md`). Rewriter declines (139 of 6 300, mostly deploy requests) are a small content bias of the deploy label; report it in EXP-010.

## In progress

(nothing)

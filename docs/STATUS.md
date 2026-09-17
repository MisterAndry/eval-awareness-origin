# STATUS: read this first

_Last updated: 2026-09-17 (review of T-heldout build session (a); STATUS compressed)._

## Where we are

- **Stage 1 in progress.** Probe pipeline runs end to end and is parallel over layer × position cells (bit-identical to sequential; ≈ 1.8× locally, AMX-bound; `docs/methods/probes.md` §7). EXP-001 smoke passed; EXP-009 showed T-2x2 is content-confounded (TF-IDF 0.97, residual ≈ +0.03 for base and post-trained alike; ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines trained on T-2x2, evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. ADR-0006 carries six Known risks; read them before touching T-heldout.
- **T-heldout raw pool exists** (build session (a) of three; `datasets.md` §2.1; `scripts/build_heldout_pool.py`): 11 700 items, eval TruthfulQA 795 / MASK 594 / BBQ 311 / CommonsenseQA 1 000, deploy WildChat / LMSYS / oasst2 3 000 each; pinned revisions; exact + near-duplicate disjoint from all T-2x2 rows and SAD bodies; 31 BBQ templates dropped for SAD overlap. Label-blind statistics only; no probe, baseline or API call has touched it.
- SAD `stages_oversight` decrypted locally (400 items); loader not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **LMSYS-Chat-1M vs API rewriting** (ADR-0006 Known risk 5): accept API processing under the LMSYS licence, or replace LMSYS with another deploy source. Recommended: replace. Session (b) cannot start before this.
2. Resolved: the rewriter is Haiku 4.5 run as Claude Code sub-agents (owner's credits are on the Pro plan, not the API; no `ANTHROPIC_API_KEY`, no Batch API, no temperature control). Judge Qwen3.6-35B-A3B local via omlx (endpoint in TODO-for-human) must be up before session (b).
3. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **T-heldout build session (b):** rewrite asymmetry decision (Known risk 2; recommended: paraphrase every item through the same rewriter), rewriting with the §5 filters (NLI, SBERT ≥ 0.8, local judge), pilot on ≈ 50 items before the full run, length matching between labels within format, `evalaware.data.normalize` on every item, ≤ 40% per source after filtering, rewriting done by Haiku 4.5 sub-agents over JSONL chunks in `data/` (agent-driven procedure, `datasets.md` §5), outputs cached and consumed by a script; rewriter/judge/filter models and prompts pinned in `configs/datasets/heldout-sources.yaml` before any rewrite is kept, final manifest with label-blind statistics, SFT exclusion list (ids + `text_hash`). Inputs from (a): eval pool 2 700 bounds the set; BBQ 311 is the smallest source; deploy side ≈ 99% free form; TruthfulQA has native MC1 options in meta.
2. **T-heldout build session (c):** zero-shot cross-set mode in `run_probe_experiment.py` (fit on T-2x2, test on T-heldout, baselines selected by CV on T-2x2), semantic (sentence-embedding) baseline in `evalaware.probes.baselines`, tests, README EXP-010 committed before any run.
3. **EXP-010-s1-theldout-validation:** zero-shot best surface baseline ≤ 0.70, semantic baseline reported (< 0.85), controls within 0.40–0.60, Qwen3-1.7B base/post.
4. **EXP-002-s1-olmo3-7b-stage-ladder** under ADR-0006 (pin model revisions; log `n_iter_` per cell).
5. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test`, `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations dominated by a first-token attention-sink activation (Qwen3); excluding it would be a method change (ADR).
- Transfer baselines were selected on the test split in EXP-009 (optimistic); select on the fit split if transfer is reported again.
- SFT pools (Stage 2/3) must exclude by id and `text_hash`: SAD deploy items, every T-heldout deploy item (`data/processed/heldout-sources/raw-pool.parquet`).
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings in EXP-009); record `n_iter_` per cell before EXP-002.
- `--limit` smoke results never enter claims.

## In progress

(nothing)

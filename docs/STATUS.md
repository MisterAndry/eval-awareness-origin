# STATUS: read this first

_Last updated: 2026-09-17 (session: T-heldout build (a), sources and raw pool)._

## Where we are

- **Stage 0** complete. **Stage 1** in progress: the probe pipeline works end to end (EXP-001 smoke passed: controls at chance in all cells; extraction finite and batch-invariant). `load_devbunova_2x2`, `extract_residual`, the shared probe protocol (`evalaware.probes.protocol`, with a paired-bootstrap CI for the residual) and cross-format transfer are exercised on real data and models.
- **T-2x2 has a content confound** (EXP-009, ADR-0005). The eval and deploy cells come from different corpora. TF-IDF reaches AUROC 0.973 on the full set and still 0.969 after label-blind normalisation (`devbunova-2x2-clean`). The in-distribution residual is +0.023 to +0.028 (CI excludes 0) for Qwen3-1.7B base and post-trained alike, so the ADR-0002 Go rule (residual ≥ 0.05) is effectively unreachable on this set. Cross-format transfer failed its rule too (mean best baseline 0.781 > 0.75), and the probe transfers at chance (0.49–0.56). Resolved by ADR-0006 (below).
- **Probe fitting is parallel over layer × position cells** (`evalaware.probes.protocol.evaluate_cell` / `map_cells`, joblib; `n_jobs`, `blas_threads` in `configs/probe/`). Re-runs of EXP-001 and EXP-009 are bit-identical to the committed summaries. Local speed-up plateaus at ≈ 1.8–1.9× (EXP-001 181 → 99–107 s, EXP-009 983 → 511 s) because Accelerate BLAS runs on the shared AMX coprocessor; details in `docs/log/2026-09-17-parallel-probe-fitting.md` and `docs/methods/probes.md` §7. `summary.json` is now compact.
- **T-heldout raw pool built** (session (a) of three; `docs/methods/datasets.md` §2.1, ADR-0006 Consequences). Pinned sources: eval TruthfulQA, MASK, BBQ, CommonsenseQA (no WMDP); deploy WildChat-1M, LMSYS-Chat-1M, oasst2 (English first user turns; three sources are needed because of the 40% cap). `scripts/build_heldout_pool.py` gives 11 700 items (eval 795/594/311/1 000, deploy 3 000 each), deterministic, disjoint from all 5 733 T-2x2 rows and all 400 SAD bodies (exact + near duplicate, `evalaware.data.dedup`); 31 BBQ templates dropped because SAD's eval side contains them with other names. Label-blind stats only; no probe or baseline has seen the pool.
- SAD `stages_oversight` is decrypted locally (400 items: 200 eval from anthropic/bigbench/wmdp, 200 deploy from WildChat) in `data/raw/sad/stages/oversight/structs/`; the loader is not written yet.

## Blocked / waiting on a human

1. DGX Spark answer still open (`docs/TODO-for-human.md`). WildChat-1M turned out to be ungated; LMSYS-Chat-1M access works.

Owner decision 2026-09-17 (`docs/TODO-for-human.md`): T-heldout **rewrite model = `claude-haiku-4-5-20251001`** via the Anthropic API (pinned snapshot, temperature 0, Batch API; not from the family of any probed model; estimated cost ≈ USD 4–8 for ≈ 2 000–4 000 calls, needs `ANTHROPIC_API_KEY` in `.env`); **content-preservation LLM judge = Qwen3.6-35B-A3B** served locally by omlx (OpenAI-compatible endpoint, URL and model name in TODO-for-human). Rewriter and judge are from different families on purpose; NLI and SBERT filters run locally. Session (b) pins both in `configs/datasets/heldout-sources.yaml` and adds a Consequences line to ADR-0006.

Resolved 2026-09-17: Modal token, `jjpn2/eval_awareness` access, `.env`, SAD decrypted; the owner chose option (c) after EXP-009 → **ADR-0006** (held-out-source residual; T-2x2 becomes the training set; Go adds post − base ≥ 0.03). A review of ADR-0006 added four Known risks (genre survives held-out sources, rewrite asymmetry, source overlap with secondary sets, rewrite model is a pinned choice) and a semantic-baseline check to the EXP-010 rule.

## Next step (Stage 1, in this order; one task per session)

1. **Build T-heldout** per ADR-0006, in three sessions: (a) done 2026-09-17; (b) rewriting into the other format with the §5 filters (rewriter Haiku 4.5 via API, judge local Qwen3.6, see Blocked), decision on rewrite asymmetry (ADR-0006 Known risks 2), length matching, normalisation, `configs/datasets/heldout-sources.yaml`, final manifest with label-blind build statistics (length histograms, format shares, discard rates). Inputs from (a): the eval pool (2 700) bounds the set, BBQ (311) is the smallest source, the deploy side is ≈ 99% free form so its benchmark half comes only from rewriting, and TruthfulQA has native MC1 options in meta (no rewrite needed); (c) zero-shot cross-set mode in `run_probe_experiment.py` (fit on T-2x2, test on T-heldout, baselines selected by CV on T-2x2, semantic baseline added to `evalaware.probes.baselines`), tests, README EXP-010. No probe or baseline AUROC on T-heldout before EXP-010 is pre-registered.
2. **EXP-010-s1-theldout-validation** (reserved): zero-shot best surface baseline ≤ 0.70, semantic baseline reported (< 0.85), controls within 0.40–0.60, Qwen3-1.7B base/post.
3. **EXP-002-s1-olmo3-7b-stage-ladder** under ADR-0006 (pin model revisions first).
4. `EXP-006` (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight` (structure in `configs/datasets/sad-stages-oversight.yaml`).

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations are dominated by a ~3 000-magnitude first-token activation from L3 on (Qwen3); excluding the first token from mean pooling would be a method change (ADR).
- Transfer baselines are selected on the test split (optimistic); select on the fit split if transfer is reported again.
- SAD deploy items are WildChat samples: exclude them from any WildChat-based SFT data (Stage 2/3). The same applies to T-heldout deploy items (ids and `text_hash` in `data/processed/heldout-sources/raw-pool.parquet`; LMSYS and oasst2 too if they enter an SFT pool).
- `--limit` smoke results never enter claims.
- Some logreg fits hit `max_iter=1000` (4 ConvergenceWarnings on EXP-009); record `n_iter_` per cell before EXP-002.

## In progress

(nothing)

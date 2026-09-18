# 2026-09-18: T-heldout build session (b) — rewriting, filters, manifest

**Who:** Claude Opus 5 (1M context), with the owner deciding sources, judge and budget
**Scope:** Stage 1, T-heldout (ADR-0006); no experiment ran

## What was done
- **Deploy source replaced** (ADR-0006 Known risk 5, owner's decision): LMSYS-Chat-1M → Chatbot Arena conversations, `build_arena_items` in `evalaware.data.loaders`, raw pool rebuilt (11 700 items, ids and hashes identical on rebuild), disjointness re-checked against T-2x2 and SAD.
- **Rewriting** of 6 300 planned items by `claude-haiku-4-5-20251001` as Claude Code sub-agents over 190 JSONL chunks of 40 (`scripts/prepare_rewrite_chunks.py`, `scripts/consume_rewrites.py`); prompts, filters and thresholds pinned in `configs/datasets/heldout-sources.yaml` before the first rewrite was kept.
- **Pilots** (50 items each) preceded the full run: `heldout-rewrite-v1` kept 31 of 50 and showed style drift and declines of creative requests; `heldout-rewrite-v2` kept 34 of 50 with no declines and was used for the build.
- **Judge:** `heldout-judge-v2` (four criteria graded separately) after `heldout-judge-v1` missed 11 of 38 corrupted pairs in a 74-pair check. Thinking made it worse at ten times the cost. Explicit greedy sampling, because the server's Qwen defaults changed verdicts. Judging moved from the local omlx build to the same weights (another quantisation) on the owner's private vLLM server (model id and URL in `.env`, not in git), which agreed with omlx on 63 of 64 verdicts and runs 10× faster because it batches; the whole set was judged with that one configuration.
- **Three build rules added** during the session and recorded in ADR-0006: style is part of the matching stratum; multiple-choice items always get the free target; verbatim rewrites and free rewrites that still list the original options are dropped.
- **Manifest** (`scripts/build_heldout_manifest.py`) plus label-blind statistics, `manifest-report.json` and the SFT exclusion list (id + `text_hash`) in `data/` (gitignored).
- Tests for the new logic in `tests/test_rewrite.py` (chunk round trip, output validation, filter order, judge parsing, matching, manifest assembly); `EVALAWARE_TORCH_DEVICE` added because MPS scoring stalled in Metal next to the local judge server.

## Why
STATUS "Next step" item 1. The raw pool from session (a) was unusable as a test set until every item passed the rewriter and the content filters.

## Outcome
- **T-heldout exists: 2 210 items, 1 105 per label**, 244 benchmark and 861 free per label, format, style and length distributions identical across labels, no source above the 0.4 cap (eval TruthfulQA 0.38, CommonsenseQA 0.32, MASK 0.17, BBQ 0.13; deploy oasst2 0.35, Arena 0.34, WildChat 0.32).
- 377 of 6 300 rewriter outputs were invalid over all attempts (139 declines); 3 760 items passed every filter; kept share per cell ranged 0.23 (MASK → benchmark) to 0.88 (TruthfulQA paraphrased free).
- A manual read of 40 accepted items (20 per label) found no content loss and no answer leakage. An earlier draw of 40 exposed the two systematic problems now filtered out, and the build was repeated.
- Eval, not deploy, bounds the size: the eval pool is exhausted (whole pools sent), and MASK conversions to the benchmark format survive least often.
- Cost: ≈ 200 sub-agent runs on Haiku, ≈ 8.5M sub-agent tokens; judging 5 400 calls on the owner's own hardware.

## Open questions / follow-ups
- No probe, baseline or AUROC has touched T-heldout (EXP-010 is not pre-registered yet). Keep it that way until session (c) commits the EXP-010 README.
- EXP-010 must state: no verbatim benchmark items (Known risk 2, option A); per-source numbers, because Arena and WildChat users sometimes probe models on purpose; the judge's limits (it misses small number swaps); and that the benchmark half is 22% of the set because chat prompts rarely become multiple-choice items.
- The manifest lives only in `data/`. Rebuilding it needs the raw pool, the cached rewrites (`rewrite/rewrites.parquet`) and the scores; rebuilding from scratch would need the sub-agents again.
- `data/processed/heldout-sources/sft-exclusion-deploy.csv` (1 105 deploy items) joins the Stage 2/3 exclusion rule already in STATUS.

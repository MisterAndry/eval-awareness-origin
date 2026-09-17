# 2026-09-17: review of T-heldout build session (a); STATUS compressed

**Who:** Claude (Claude Code), review requested by the project owner
**Scope:** T-heldout (ADR-0006), commit `a9a3e03`; STATUS, TODO-for-human, ADR-0006 Known risks

## What was done
- Reviewed commit `a9a3e03` (sources, raw pool, dedup, tests). Verdict to the owner: good. Every source pinned to a Hub commit with licence status; mirror checked byte-for-byte; exact and near-duplicate disjointness against all T-2x2 rows and SAD bodies; the template-level BBQ/SAD overlap (27 of 200 SAD eval bodies) was found and handled; the contradiction between ADR-0006's "≥ 2 deploy sources" and its 40% cap was caught and recorded; all pool rules are label-blind and in the config; no API call, probe or baseline touched the pool.
- Read the LMSYS-Chat-1M licence on the Hub card: it forbids to "distribute, copy, disclose, assign, sublicense, embed, host, or otherwise transfer the dataset to any third party". Sending LMSYS turns to the Anthropic API for rewriting is not clearly covered. Recorded as ADR-0006 Known risk 5 with three options; recommended replacing LMSYS. Owner decision added to TODO-for-human and STATUS Blocked.
- Sharpened ADR-0006 Known risk 2 with the session (a) facts: the eval pool is natively balanced by format and the deploy pool is ≈ 99% free form, so rewrite-only-what-is-missing makes "rewritten" equal "deploy" inside the benchmark format. Recommended paraphrasing every item through the same rewriter (≈ 5 000–6 000 calls, ≈ USD 10–15).
- Compressed `docs/STATUS.md` to a snapshot (history stays in `docs/log/`).

## Why
Session (b) spends money and pins the rewriter; the licence question and the asymmetry decision must be settled before it starts.

## Outcome
No new numbers. Owner decided the same day: no API key; the rewriter runs as Claude Code sub-agents on Haiku 4.5 (recorded in ADR-0006 Known risk 6, STATUS, TODO-for-human). LMSYS decision still pending. ADR-0006 decision unchanged.

## Open questions / follow-ups
- If LMSYS is replaced, session (b) starts by adding one builder and rebuilding the pool (≈ 30 s with cached shards) and re-running the disjointness checks for the new source.
- MASK and CommonsenseQA licences are only partially verified (single primary page each); acceptable for a test set we publish as ids and scripts.

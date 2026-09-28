# 2026-09-28: review of R-E2 T-format C rewriting

**Who:** Codex (GPT-6), `$review-step`
**Scope:** commit `954e70a`, the only commit after the last step review `caefe48`; R-E2 build session 5, no experiment

## What was done

- Read STATUS first, then the relevant Stage 2 plan, ADR-0016's T-format contract in `datasets.md` §2.6/§5.3, TODO, the session log, and the changed files. Read the outcomes of the two preceding step reviews. The starting working tree was clean.
- Recomputed the saved C census from the pinned plan and shared rewrite cache using `tformat.plan_sha256`, `heldout_build.keys_to_send`, `decline_table`, `discard_table`, and `content_filters.first_failed_filter`. All Python ran through `uv run` with a temporary cache outside the repository. Recomputed pair intersections by original and source from the per-request filter verdicts; no manifest was built.
- Checked the three full cache-table SHA-256 values against the backup TODO, chunk input/output coverage, the stored judge model and prompt-version consistency with the earlier cache, and the 127 retry outcomes. Checked the reviewed diff for restricted text, secrets and private endpoints; no raw data or heavy artifacts were tracked. Ran `make check`: Ruff clean, 329 tests passed.

## Why

The previous session completed the pinned C rewrite and filter path after judge access was restored. C's filter counts must be reviewed before the separate manifest build can establish its set version and precision gate.

## Outcome

**Verdict: excellent.** Plan `ee24e2d0…` has 8,703 requests for 4,017 originals, and all 8,703 have final ledger outcomes: 8,451 valid rewrites, 243 declines, nine other invalid outputs, zero recorded blocks, and zero requests left to send. The 127 second attempts ended in 113 valid outputs, five declines and nine invalid outputs. Of 8,451 valid rewrites, 6,578 passed SBERT and NLI and all have a stored judge verdict under one model id and prompt version matching the earlier cache. First-failure totals are 804 SBERT, 1,069 NLI and 663 judge; 5,915 passed all three. Every source-by-slot row in the session log reproduces.

The filter-only main-pair intersections reproduce: eval 1,100 (LongFact 410, OR-Bench-Hard-1K 404, SimpleQA 286); deploy 941 (Arena 251, Arena 2025 247, oasst2 221, WildChat 222). Filter-only null intersections are eval 228 and deploy 204. These are deterministic counts on the saved C plan and outputs, with no sampling seed, model score or confidence interval. The three shared-table byte hashes match the TODO exactly, and all 222 C chunk inputs have output files. The final exclusions and 1,024-token bound have not run, so these counts do not establish the C size or precision gate.

The stored model-id match does not independently establish the live server's identity or reconstruct the external Haiku/API history. No model was run, and no paper or external-code claim was added. The source-specific judge failures, especially on SimpleQA's benchmark rendering, make the manifest's per-source yield important; the session reported them without changing the pinned plan. The DGX Spark answer in TODO is a separate owner update and does not change this build.

Full review: not due (9/12 step reviews since `7327a0c`, counting this review; next gate: R-G's Stage-level design ADR, the first Stage 2 pre-registration, or the first run spending Modal budget).

## Open questions / follow-ups

- The owner backs up the shared rewrite cache and C plan/pool and verifies the three hashes in TODO. This does not block the manifest build.
- Next R-E2 build session adds the 1,024-token check, then builds D and C manifests from the saved outputs. Only the built C counts and precision calculation determine whether a separate label-blind top-up is needed. A top-up uses the two guards in `datasets.md` §2.6, reviewer note N13.

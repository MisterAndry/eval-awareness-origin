# 2026-09-27: review of R-E2 build session 4 (C's freshness fix, sizing, blocked-chunk rule)

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** commit `6068c81` (the only commit after the last review `38dddf6`).

## What was done
- Read the commit's diff (`tformat.sent_requests`/`c_reference_sets`/`target_probability`/`raise_counts`/`sizing_report`, `heldout_build.block_chunk`/`decline_table`/`keys_to_send`, `split_blocked_chunk.py`, `consume_rewrites.py`, `plan_tformat.py`, `t-format-c.yaml`, `datasets.md` §2.6 and §5.1 step 3, TODO, STATUS, the session log).
- `make check`: 329 tests pass; `git status` clean; nothing under `data/` or `artifacts/` is tracked beyond the READMEs and `.gitkeep`; no user text, SAD/Needham item, token or endpoint in the diff. The real rewrite cache has no `tf-c` chunk.
- **Recomputed in memory** (scratchpad script, package functions, pinned config, `default_rng(0)`): plan `ee24e2d0…` equals the pin and the stored file; 8 703 requests (eval 4 368, deploy 4 335), 4 017 originals (eval 2 013, deploy 2 004; per source 671 × 3, WildChat 595, Arena 471, oasst2 435, Arena 2025 503), null members 342 / 327, freshness digest `302a476e…`. `raise_counts` at the pinned inputs gives r = 0.13 with counts equal to `per_source` and P(all) 0.969; r = 0.12 gives 0.948. N10 at the earlier counts: 0.042 (0.077 / 0.491 / 0.284). Uniform acceptance shifts at the new counts: −0.01 0.90, −0.02 0.75, −0.03 0.52, −0.05 0.06. Seeds 1–3: 0.967–0.969.
- **N9 independently** on a scratch copy of the rewrite cache (other `data/` inputs symlinked read-only; copy deleted afterwards): wrote C's 218 chunks with `separated_chunks` and `write_chunk_files`, closed one chunk with `block_chunk` (split into `tf-c-split-000`/`-001`), added 8 703 `valid` ledger rows. Re-plan: `ee24e2d0…`, freshness digest unchanged; +10 per source keeps all 4 017 originals (4 087 in total); unfixed code (`chunk_prefix` None) stops on "or_bench_hard_1k: 590 fresh originals available, 671 requested". `decline_table` then shows 8 703 sent and valid, and 40 requests through a split (eval 17, deploy 23).
- Not checked: the null-target break-even rates (0.66 / 0.68) beyond reading the formula, and the N8 caveat's "at most 17 of 3 632" (taken from the reviewed D log).

## Why
Step review between sessions (ADR-0009); the next session sends C's 8 703 requests, after which C's plan inputs can no longer be changed without a new version.

## Outcome
**Verdict: excellent.** The session did exactly the task the previous review set (N9 fix with a test, sizing under N11's guard, re-pinned plan, complete N12 rule), stated every choice label-blind and model-free, and wrote down its one deviation (a scratch copy of the cache). Every number I recomputed reproduces exactly; the session's "+12% 0.954" raises the earlier counts rather than pairs wanted (0.952), which rounds the same.

**Findings (`datasets.md` §2.6, reviewer note of this date).**
- **N13.** The top-up's two guards are not enforced by code: the freshness digest is recorded but not pinned, and nothing checks that a raised plan keeps the pinned originals. A top-up session checks both before re-pinning; pinning the digest and a superset check in `plan_tformat.py` would make them mechanical.
- **N14 (main finding).** A top-up is likely, not a remote fallback. Uniform −0.02 in every acceptance already drops P(all) to 0.75; if only the four unmeasured sources are 0.05 lower, 0.33. WildChat's break-even 0.336 is 0.04 below its planning value, which N11 calls an upper bound. Pair acceptance includes the manifest's exclusions, so the top-up decision reads the manifest build's yields.
- Minor: `decline_table` counts an invalid output awaiting its re-queue as `invalid`; the table is final only after the last consume.

**Edits.** `datasets.md` §2.6 reviewer note; STATUS header and Next step 1 (top-up as its own session with N13's guards).

Full review: not due (8/12 step reviews since `7327a0c`, counting this one; the next session is an R-E2 build; next gate: R-G's design ADR, the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups
- Next session: C's rewriting. Afterwards the owner backs up the rewrite cache (new TODO item then).
- If WildChat's pair yield after the manifest build is below about 0.34, the owner decides on a new WildChat pool version or another remedy (Known gaps).

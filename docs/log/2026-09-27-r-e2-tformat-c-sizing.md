# 2026-09-27: R-E2 build session 4, C's freshness fix, sizing and blocked-chunk rule

**Who:** Claude Code (Opus 5.5, high)
**Scope:** R-E2 (ADR-0016), T-format confirmation partition C (`t-format-c`); `datasets.md` §2.6 reviewer notes N9–N12. Nothing was sent to Haiku and no C chunk was written to the cache.

## What was done
- **N9, freshness.** `tformat.sent_requests` takes `own_prefix`, and `c_reference_sets` and `_plan_c` pass `build.chunk_prefix` (`tf-c-`). C's own chunk inputs and their ledger rows no longer count as "sent", as `heldout_build.reused_keys` already does for v2. The plan report records `sent_reference_sha256`. New test: `test_replanning_after_c_chunks_exist_keeps_the_pinned_originals`. It builds a cache, plans C, writes and consumes C's chunks, re-plans with the same and raised counts, and checks the unfixed behaviour and a later outside send.
- **N10/N11, sizing.** Added `tformat.target_probability` (binomial model of N10), `raise_counts` (smallest uniform raise with P ≥ level, never below the earlier counts) and `sizing_report` (in `plan-report.json`). The inputs are pinned in `t-format-c.yaml` under `originals.fresh.sizing`. Tests: N10's figures reproduce, the model is exact at acceptance 1, the raise is minimal and respects floors, and the config counts equal the rule's output.
- **Re-pinned C's plan:** `ee24e2d0…` (was `f116dfdb…`). `sft-exclusion.csv` was rewritten with it.
- **N12, blocked chunks.** The rule is in `datasets.md` §5.1 step 3, implemented by `heldout_build.block_chunk`, `SPLIT`/`BLOCKED` ledger statuses, `decline_table` (printed by `consume_rewrites.py`) and `scripts/split_blocked_chunk.py`. `keys_to_send` does not count `split` rows as attempts and does not retry `blocked` ones. New test: `test_blocked_chunk_is_split_and_a_lone_blocked_request_counts_as_declined`.
- `test_local_c_plan_matches_its_pin_and_the_configured_counts` now checks that no C request has a ledger row outside C's own chunks. Before, it checked for no ledger row at all, which would fail as soon as C is rewritten.
- The owner's tick on the rewrite-cache backup (TODO) was committed, and its STATUS blocker was removed.

## Why
STATUS Next step 1: before C's rewriting, fix the freshness rule (N9), size C (N10, with N11's guard that D's yields must not lower a count), and complete the blocked-chunk rule (N12).

## Outcome
All numbers are model-free and label-blind. Details are in `datasets.md` §2.6, "C freshness fix and sizing".
- **Reproduction.** With the new code and the earlier counts, the plan is `f116dfdb…` again, with or without the own-prefix fix, because no C chunk exists yet. The new plan's originals are a strict superset of the old plan's.
- **N9 on real data** (descriptive; scratch copy of the ledger and chunk inputs, deleted afterwards). With C's 218 chunks and 8 703 ledger rows added, the fixed code re-plans to `ee24e2d0…`, and a raise of 10 per source keeps all 4 017 originals; the freshness digest is unchanged (`302a476e…`). The unfixed code flags 4 017 of 4 017 as sent and stops ("or_bench_hard_1k: 590 fresh originals available, 671 requested").
- **N10 reproduced** with `target_probability`: 0.042 overall (per source 0.077, gate 0.491, per label 0.284); +10% 0.896, +12% 0.954.
- **Sizing.** Planning acceptances are P2.1's, with WildChat at 0.38 (the lower of 0.39 and N11's 0.38/0.43). The result is r = 0.13, with originals SimpleQA, OR-Bench-Hard-1K and LongFact 671 each, WildChat 595, Arena 471, oasst2 435 and Arena 2025 503. That is 4 017 originals (eval 2 013, deploy 2 004), 669 null members (eval 342, deploy 327), and **8 703 requests to send** (eval 4 368, deploy 4 335), against 7 678 before. At the planning acceptances these counts meet all pair targets with probability 0.969; the binding target is 200 pairs per source.
- **Not covered.** The acceptances are guesses for the four new sources. If every acceptance is 0.03 lower, the probability is 0.52; if 0.05 lower, 0.06. The fallback is a label-blind top-up, possible now that N9 is fixed. WildChat has only 16 originals left in its pool: if its pair acceptance is below about 0.34, meeting its 200-pair target needs a new pool version, which is an owner decision.
- **Null target.** In expectation it holds if `paraphrase_free` passes at 0.66 (eval) or 0.68 (deploy), assuming the two free renderings pass independently.
- **N8 caveat.** It applies to WildChat's 0.38 (a v2 one-attempt rate times a D two-attempt conditional rate), but the second attempt changed at most 17 of D's 3 632 renderings.
- Tests: `tests/test_tformat.py` and `tests/test_rewrite.py` pass; `make check` passes.

## Deviations
- The N9 check on real data wrote C's chunk inputs into a scratch copy outside the repository, then deleted it. It sent nothing, and the shared cache was not touched.

## Open questions / follow-ups
- Next R-E2 session: C's rewriting (`prepare_tformat_chunks.py --dataset t-format-c`, 218 chunks, about 9–14 M Haiku tokens at D's rate). It applies the §5.1 blocked-chunk rule, reports declines and blocks per source and label (Arena 2025 has no moderation record; OR-Bench reads as harmful), and then compares realised pair yields with the planning acceptances before any top-up.
- The owner backs up the rewrite cache after C's rewriting (new TODO item then, not now).

# 2026-09-27: review of R-E2 build session 3 (rewriting of T-format D)

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** commit `2183c95` (after the review `ff26331`): the D rewriting log, STATUS, TODO and the `datasets.md` §2.6 entry

## What was done
- `make check` passes (323 tests); `git status` was clean; nothing under `data/` or `artifacts/` is tracked. The diff holds no user text, benchmark item, token, endpoint or served model id (the log names only the judge config version).
- The three SHA-256 values in the TODO item match `ledger.parquet`, `rewrites.parquet` and `scores.parquet` in the rewrite cache.
- Recomputed from the cache, the pinned D plan and the `t-format-d` filters with `content_filters.first_failed_filter`, in a scratch script:
  - the plan has 6 746 rows: 3 114 v2 halves and 3 632 new requests, all 3 632 in the ledger, and no `tf-d` ledger key outside the plan; 92 chunks, chunk 015 with 40 rows (37 valid, 3 options);
  - first attempt: 3 574 valid, 34 declined, 24 other invalid (options 6, missing 5, leak 4, duplicate 4, markers 3, style 2); the retry chunk made 17 valid and left 7 (markers 3, leak 2, options 2);
  - every cell of the log's source × slot table (sent, invalid, fail SBERT, fail NLI, fail judge, kept), the label × slot totals and 2 676 / 3 632 kept;
  - 2 971 new keys passed SBERT and NLI, and all 2 971 carry a judge verdict; the whole scores file has one judge version and one judge model;
  - TruthfulQA → benchmark: 219 of 329 outputs `mcq`, 162 of 271 judged fail.
- Not checked: which Haiku model the sub-agents ran (the ledger does not record it), the chunk-015 block itself, the declines per source (the table's invalid column agrees with the stated totals).

## Why
AGENTS.md §5 (build session) and the reviewer procedure: check that the rewriting followed the pinned plan and procedure, that the deviation is label-blind and written down, and that the outputs have digests.

## Outcome
**Verdict: excellent.** The build followed the pinned plan and the exception exactly (only `tf-d` chunks were sent, one retry per invalid output, declines not retried). Every number in the log that I recomputed reproduces exactly. The one deviation is label-blind and written down with its reason and a proposed rule, and the cache has checksums in the owner's backup item. STATUS stays a 45-line snapshot.

**Main finding (N11, `datasets.md` §2.6, descriptive).** D's rendering yields are conditional on the v2 half having passed, so they overstate what fresh originals give. On the three deploy sources that C shares with D, D's new renderings pass more often than v2's first renderings with the same prompt and judge: WildChat `to_benchmark` 0.62 against 0.47 and `paraphrase_free` 0.81 against 0.69; Arena 0.68 / 0.60 and 0.89 / 0.79; oasst2 0.62 / 0.62 and 0.93 / 0.85. The joint acceptance of a fresh original, P_v2(one direction) × P_D(the other, given the first passed), is 0.38–0.43 for WildChat, 0.54 for Arena and 0.52–0.58 for oasst2, against P2.1's 0.39, 0.48 and 0.52. These are rendering-level upper bounds on pair acceptance. So C's sizing session must not use D's marginal yields (0.62–0.93) to lower a count. P2.1's deploy acceptances hold, with WildChat at the margin, and N10's raise stands. This is not a flaw of the session, which did not size C; it guards the next one.

**Smaller notes.**
- **N12.** The log's proposed blocked-chunk rule (resend once, then split) leaves open what happens to requests that never return. Blocks depend on content, and content differs by source and label. N12 asks the rule to count them as declined and report them per source and label.
- **TruthfulQA.** The judge's pass rate by style is the same in v2 and D: `mcq` 32/169 against 31/189, `problem` 164/168 against 78/82. D's lower cell yield (0.33 against v2's 0.51) comes from the rewriter choosing `mcq` more often (0.70 of judged outputs against 0.50). The log's reading ("a property of the pinned judge") holds per style. A consequence for the set is that 78 of the 109 kept TruthfulQA benchmark renderings are `problem` style. The log's "v2 0.23" for MASK → benchmark is kept over valid outputs (66/291). Over requests sent, as in the log's D column, it is 0.21 (66/308).
- Rendering-level upper bounds for D's pairs, before the manifest's exclusions, are 1 147 deploy and 1 061 eval main pairs (P2.1 expected 1 046 and 996). There are 242 deploy and 226 eval kept replicates for null pairs, against a target of 150 per label.

**Edits.** `datasets.md` §2.6: reviewer notes N11 and N12. STATUS: header, and Next step 1 now names N11 and N12.

Full review: not due (7/12 step reviews since `7327a0c`, counting this one; the next session is an R-E2 build; next gate: R-G's design ADR, the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups
- Owner: the rewrite-cache backup (TODO item of 2026-09-27; checksums verified in this review).
- Next session: C's freshness fix and sizing (N9, N10, N11), and the blocked-chunk rule (N12).

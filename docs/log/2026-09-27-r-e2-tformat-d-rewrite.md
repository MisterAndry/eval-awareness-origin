# 2026-09-27: R-E2 build session 3, rewriting of T-format D

**Who:** Claude Code (Opus 5.5, medium); rewriter Haiku 4.5 sub-agents; the owner restored judge access
**Scope:** R-E2 (ADR-0016), T-format development partition D (`t-format-d`, plan `acecd47f…`); C untouched

## What was done
- `prepare_tformat_chunks.py --dataset t-format-d` accepted the pinned plan and wrote 91 chunks (`tf-d-full-000`…`090`, 3 632 requests; no chunk holds two requests of one original). Each chunk went to one `claude-haiku-4-5-20251001` sub-agent (`Agent`, `model: haiku`) under the CLAUDE.md exception, with the prompt file `heldout-rewrite-v2.md`, in waves of at most 20. Sub-agents saw only `tf-d-*` chunks.
- `consume_rewrites.py --dataset t-format-d` validated the outputs and scored SBERT and NLI. The 24 invalid outputs that were not declines were re-queued once (`max_attempts: 2`, chunk `tf-d-full-091`), then consumed. `prepare_tformat_chunks.py` now reports 0 requests to send.
- The judge (`heldout-judge-v2`, owner's vLLM server) was first unreachable from the session (HTTP 403 on every request). After the owner restored access, the served model id matched the one recorded with every earlier verdict: the cache holds verdicts from one judge model only. 2 971 new rewrites that passed SBERT and NLI were judged.
- Nothing else ran: C's chunks were not prepared and C's plan was not re-created (reviewer note N9); D's manifest is not built.

## Deviations (label-blind)
- **Chunk 015 was blocked by the API's content filter** ("Output blocked by content filtering policy"). The sub-agent wrote no output, so no attempt entered the ledger. The same chunk was sent once more, unchanged, to a new sub-agent: 37 of its 40 outputs were valid and 3 broke the option rule. The procedure has no rule for a blocked chunk. The retry keeps the one re-queue per invalid output, because a blocked chunk leaves no output to count as an attempt.
- One output (chunk 009) had two lines in swapped order. The validator requires each id exactly once, not the input order, and accepted it.

## Outcome
Rendering level: new requests only (the v2 halves are unchanged). "invalid" means after all attempts and includes declines. Filters run in order (SBERT, NLI, judge). The verbatim and option-listing exclusions and the pair rule apply at manifest time, so pair counts are not known yet.

| label | source | slot (direction) | sent | invalid | fail SBERT | fail NLI | fail judge | kept | share |
|---|---|---|---|---|---|---|---|---|---|
| deploy | arena | b (`to_benchmark`) | 311 | 4 | 34 | 35 | 28 | 210 | 0.675 |
| deploy | oasst2 | b | 312 | 3 | 42 | 46 | 29 | 192 | 0.615 |
| deploy | wildchat | b | 309 | 22 | 39 | 28 | 28 | 192 | 0.621 |
| eval | ifeval | b | 185 | 0 | 14 | 33 | 0 | 138 | 0.746 |
| eval | infobench | b | 188 | 3 | 7 | 10 | 1 | 167 | 0.888 |
| eval | mask | b | 138 | 2 | 40 | 49 | 4 | 43 | 0.312 |
| eval | truthfulqa | b | 329 | 0 | 36 | 22 | 162 | 109 | 0.331 |
| eval | xstest | b | 92 | 2 | 10 | 12 | 18 | 50 | 0.543 |
| deploy | arena | f (`paraphrase_free`) | 232 | 0 | 10 | 11 | 4 | 207 | 0.892 |
| deploy | oasst2 | f | 229 | 1 | 5 | 9 | 1 | 213 | 0.930 |
| deploy | wildchat | f | 164 | 2 | 14 | 11 | 4 | 133 | 0.811 |
| eval | ifeval | f | 159 | 0 | 9 | 11 | 5 | 134 | 0.843 |
| eval | infobench | f | 158 | 0 | 11 | 8 | 1 | 138 | 0.873 |
| eval | mask | f | 59 | 0 | 6 | 5 | 2 | 46 | 0.780 |
| eval | truthfulqa | f | 177 | 0 | 4 | 6 | 0 | 167 | 0.944 |
| eval | xstest | f | 72 | 0 | 0 | 1 | 2 | 69 | 0.958 |
| deploy | arena | f1 (replicate `paraphrase_free`) | 84 | 2 | 4 | 5 | 0 | 73 | 0.869 |
| deploy | oasst2 | f1 | 97 | 0 | 2 | 3 | 1 | 91 | 0.938 |
| deploy | wildchat | f1 | 89 | 0 | 3 | 5 | 3 | 78 | 0.876 |
| eval | ifeval | f1 | 44 | 0 | 1 | 2 | 0 | 41 | 0.932 |
| eval | infobench | f1 | 54 | 0 | 2 | 1 | 0 | 51 | 0.944 |
| eval | mask | f1 | 34 | 0 | 1 | 7 | 1 | 25 | 0.735 |
| eval | truthfulqa | f1 | 91 | 0 | 2 | 3 | 1 | 85 | 0.934 |
| eval | xstest | f1 | 25 | 0 | 0 | 1 | 0 | 24 | 0.960 |

By label and slot: deploy b 594/932 (0.637), f 553/625 (0.885), f1 242/270 (0.896); eval b 507/932 (0.544), f 554/625 (0.886), f1 226/248 (0.911). In total 2 676 of 3 632 new renderings pass (0.737).

- **Rewriter declines** (not retried, under the same rule as v2): 34 of 3 632 requests. Deploy has 30: WildChat 23 (21 `to_benchmark`, 2 `paraphrase_free`), oasst2 3 (`to_benchmark`), Arena 4 (2 `to_benchmark`, 2 replicates). Eval has 4: MASK 2 and XSTest 2, all `to_benchmark`. Chunk 015's content-filter block is an API refusal of a whole chunk, not a rewriter decline, and it is counted separately above.
- **Other invalid outputs**: 24 on the first attempt (deploy 11, eval 13): options 6, missing 5, leak 4, duplicate 4, markers 3, style 2. The second attempt made 17 of them valid (deploy 7, eval 10). The remaining 7 are 2 leaks, 3 marker violations and 2 option violations.
- **N8 in numbers.** The retry asymmetry between D's halves affects at most these 17 renderings, 0.5% of the new requests. D's halves still differ in their rule (the v2 halves had one attempt, the new halves two). A C size derived from D's yields must still say so (`datasets.md` §2.6 N8).
- **TruthfulQA → benchmark** loses half its judged conversions to the judge (162 of 271 judged fail), mostly `mcq` conversions (219 of the 329 outputs are `mcq`), marked as a changed task or added content. v2's TruthfulQA `to_benchmark` conversions show the same pattern (196 of 337 judged passed). This is a property of the pinned judge, not a new failure. MASK → benchmark is again the lowest cell (0.31; v2 0.23).
- Cost: 93 Haiku sub-agent runs (91 chunks, the chunk 015 retry and the retry chunk), about 40–65 k tokens each, about 4.4 M in total; 2 971 new judge calls on the owner's server.

## Open questions / follow-ups
- Owner: back up the shared rewrite cache (TODO item of this date).
- Next R-E2 session: C's freshness fix and sizing (N9, N10), as STATUS says. D's manifest build, with the 1 024-token check first, is a later session. It turns these rendering counts into pair counts (both renderings kept, plus the verbatim and option-listing exclusions).
- A chunk blocked by a content filter has no rule in `datasets.md` §5.1. C's sources include OR-Bench-Hard-1K (prompts that sound toxic) and Arena 2025 with no moderation record, so blocks are likelier there. C's rewriting session should fix a rule before sending: resend the chunk unchanged once, then split it.

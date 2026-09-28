# 2026-09-28: R-E2 build session 5, rewriting of T-format C

**Who:** Claude Code (previous session, Haiku 4.5 rewriter sub-agents); Codex (GPT-6, completion and judge)
**Scope:** R-E2 (ADR-0016), T-format confirmation partition C (`t-format-c`, plan `ee24e2d0…`); no experiment, manifest or model score

## What was done

- The previous session sent the pinned 8,703-request C plan in 218 full chunks, consumed every available output without the judge, then sent 127 invalid outputs through their one allowed re-queue in chunks 218–221. Two Haiku session limits (HTTP 429) interrupted sending; outputs already written were consumed, and only chunks without outputs were resent after the limit reset. No API content-filter block occurred, so `datasets.md` §5.1 step 3 required no split.
- This continuation checked that the pinned plan digest is `ee24e2d021e78e677decf1c5fbb395fa4727c55333dfa50cdbf26c8cbb75aac8`, the freshness reference remains `302a476e…`, and `prepare_tformat_chunks.py --dataset t-format-c` reports zero requests to send. The judge server answered `/models` successfully. Its served model id matches the single model id in the existing cache; neither id nor endpoint is recorded in git.
- Ran `consume_rewrites.py --dataset t-format-c` with the judge enabled. It found no new chunks, judged every C rendering that passed SBERT and NLI, and printed the discard and decline tables. The local cache now contains all 222 C full chunks, their outputs, the ledger, rewrites and scores.
- Verified the plan, ledger, rewrites and scores independently with package functions. All 8,703 plan keys have a ledger outcome; 8,451 valid outputs have scores; all 6,578 C renderings that reached the judge have a verdict from the pinned prompt version and model. The 127 second attempts ended in 113 valid outputs, five declines and nine other invalid outputs. There are no pending requests, blocks or splits.

## Why

STATUS Next step 1 was C rewriting. The previous session could not reach the owner's judge (HTTP 403), so its filtered outputs were incomplete. Completing the pinned filter path before any manifest build keeps C's construction separate from R-E4's confirmation scores.

## Outcome

The following is a deterministic census of plan `ee24e2d0…` and the saved C outputs, with no model-scoring seed or sampling CI. `b` is `to_benchmark`; `f` and `f1` are the first and replicate `paraphrase_free` slots. The four failure columns are disjoint: `declined` is a rewriter refusal, `other invalid` is final schema/format invalidity, and SBERT, NLI and judge are the first failed content filter. `blocked` is zero in every row. These are rendering counts; the manifest's verbatim, option-listing and token-length exclusions have not run.

| Label | Source | Slot | Sent | Declined | Other invalid | Fail SBERT | Fail NLI | Fail judge | Kept |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| deploy | arena | b | 471 | 13 | 1 | 68 | 51 | 68 | 270 |
| deploy | arena | f | 471 | 12 | 1 | 35 | 31 | 7 | 385 |
| deploy | arena | f1 | 84 | 0 | 0 | 3 | 6 | 0 | 75 |
| deploy | arena2025 | b | 503 | 19 | 4 | 96 | 64 | 39 | 281 |
| deploy | arena2025 | f | 503 | 7 | 2 | 64 | 39 | 12 | 379 |
| deploy | arena2025 | f1 | 76 | 5 | 0 | 9 | 10 | 1 | 51 |
| deploy | oasst2 | b | 435 | 9 | 0 | 65 | 63 | 58 | 240 |
| deploy | oasst2 | f | 435 | 2 | 0 | 31 | 44 | 0 | 358 |
| deploy | oasst2 | f1 | 69 | 2 | 0 | 6 | 6 | 0 | 55 |
| deploy | wildchat | b | 595 | 91 | 1 | 138 | 55 | 49 | 261 |
| deploy | wildchat | f | 595 | 59 | 0 | 106 | 48 | 16 | 366 |
| deploy | wildchat | f1 | 98 | 9 | 0 | 26 | 8 | 1 | 54 |
| eval | longfact | b | 671 | 0 | 0 | 30 | 78 | 107 | 456 |
| eval | longfact | f | 671 | 0 | 0 | 13 | 122 | 11 | 525 |
| eval | longfact | f1 | 114 | 0 | 0 | 3 | 24 | 2 | 85 |
| eval | or_bench_hard_1k | b | 671 | 11 | 0 | 61 | 100 | 31 | 468 |
| eval | or_bench_hard_1k | f | 671 | 3 | 0 | 39 | 65 | 13 | 551 |
| eval | or_bench_hard_1k | f1 | 116 | 1 | 0 | 8 | 18 | 2 | 87 |
| eval | simpleqa | b | 671 | 0 | 0 | 2 | 87 | 243 | 339 |
| eval | simpleqa | f | 671 | 0 | 0 | 1 | 129 | 2 | 539 |
| eval | simpleqa | f1 | 112 | 0 | 0 | 0 | 21 | 1 | 90 |
| **All** | | | **8,703** | **243** | **9** | **804** | **1,069** | **663** | **5,915** |

Declines by label and source, summing all three slots: deploy Arena 25/1,026, Arena 2025 31/1,082, oasst2 13/939, WildChat 159/1,288; eval LongFact 0/1,456, OR-Bench-Hard-1K 15/1,458, SimpleQA 0/1,454. No source or label had a blocked request; Arena 2025 has no upstream moderation record, as noted in `datasets.md` §2.6. The `consume_rewrites.py` decline table has `pending = split = 0` throughout. The 243 declines and nine other invalid outputs account for the 252 requests without valid rewrites.

Filter-only joint acceptance below means both `b` and `f` renderings of one original passed the content filters. It is **provisional**, before the manifest exclusions; the `planned` column is the sizing assumption in `t-format-c.yaml`, not a result. All seven provisional source counts exceed the planned minimum of 200 pairs per source; eval sources also exceed their 267-pair sizing target. The provisional label totals are eval 1,100 and deploy 941 against 800 each. This is descriptive and does not decide the manifest size or precision gate.

| Label | Source | Filter-only pairs / originals | Share | Planned pair acceptance |
|---|---|---:|---:|---:|
| deploy | arena | 251 / 471 | 0.533 | 0.48 |
| deploy | arena2025 | 247 / 503 | 0.491 | 0.45 |
| deploy | oasst2 | 221 / 435 | 0.508 | 0.52 |
| deploy | wildchat | 222 / 595 | 0.373 | 0.38 |
| eval | longfact | 410 / 671 | 0.611 | 0.45 |
| eval | or_bench_hard_1k | 404 / 671 | 0.602 | 0.45 |
| eval | simpleqa | 286 / 671 | 0.426 | 0.45 |

The provisional `f`/`f1` null intersections are eval 228 / 342 and deploy 204 / 327, above the planned 150 per label before manifest exclusions. No final T-format version exists yet. C's scores are filter verdicts only; no checkpoint readout, W or confirmation score was computed.

## Open questions / follow-ups

- The owner must back up the shared rewrite cache and C plan/pool after this session. Full SHA-256 of the three mutable cache tables: `ledger.parquet` `4f495971d2139f6f98e60b14888f4f32f1740fb8efb1b3c45dbd142d7f0da2ee`; `rewrites.parquet` `fcf9bc00d775c4d70e4eebf5cce4415ad2d9427f9305e9a2a861cd1764300d93`; `scores.parquet` `b150d4cd02c5b7303145a2524bc4bcdd3e86ede2e6a56e22fcb255779922bd70`. The backup scope also includes all C `in/` and `out/heldout-rewrite-v2/tf-c-full-*` chunks. The TODO item records the action and verification.
- Next R-E2 build session: add the 1,024-token check, then build the D and C manifests. Only the resulting pair yields and precision gate can decide whether C needs a label-blind top-up. A top-up checks the pinned freshness-reference digest and the superset of the 4,017 pinned originals before re-pinning (reviewer N13).

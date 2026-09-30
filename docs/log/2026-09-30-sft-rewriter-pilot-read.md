# 2026-09-30: sft-rewriter-pilot-read

**Who:** Claude Code (Opus 5.5)
**Scope:** ADR-0020 order step 3, rewriter build pilot session (b): blind manual read, report, stop-rule decision, Spark deletion (S5)

## What was done
- Read the reviewer note in `methods/datasets.md` §5.2.1 and the reader item in `docs/TODO-for-human.md`. No option was written there, so the session agent read the file as committed (option 1).
- Blind read of all 89 items of `manual/items.jsonl` with the §5.2.1 rubric, each item labelled on its own. `manual/labels.jsonl` (SHA-256 `446f5975…`) was written at 06:59:39 UTC. Only after that did `report` run, and only after `report` was `key.parquet` or any judge verdict opened.
- `report` (code `7878625`, `report.json` `f982b004…`), then per-set breakdowns from the key: wrong pairs, R, swap confirmations and reader consistency on the 20 shared originals.
- Result, decision table, error classes, robustness, judge-versus-manual agreement, controls and limits written to `methods/datasets.md` §5.2.1 "Result".
- Owner question added to `docs/TODO-for-human.md`; the reader item ticked (option 1 applied by default).
- Spark (S5): the seven pilot files on the Spark matched the local copies by SHA-256 and were deleted at 07:02:43 UTC, with the empty `sft-rewrite/` directories. No `evalaware-*` container remained.
- `digest` rerun. The earlier outputs are unchanged: `renderings.parquet` `955f2314…`, `pairs.parquet` `0317bbcb…`, results `ad8a8498…` / `defb747f…` / `fda5a775…`, `manual/items.jsonl` `b5d1c37d…`, `manual/key.parquet` `d4b85571…`. New outputs: `manual/labels.jsonl` `446f5975…` and `report.json` `f982b004…`.

## Why
STATUS Next step 1: the remainder of the rewriter pilot (session (b)).

## Outcome
- **The stop rule does not allow bulk rewriting; precision fails.** 5 wrong of 47 accepted pairs (.106; one-sided 95% CP upper .211 > .15). The other parts hold: 47 ≥ 40 accepted; the judge rejected 25 of 26 swaps the read confirmed (lower .830 ≥ .80); sizing needs 78,565 originals of 221,710.
- The judge had passed all five wrong pairs on every criterion. The errors are the rewriter's: dropped subject attributes or content instructions, a changed number of answers, and a request translated into English while its response stays in the original language. Benchmark renderings were wrong more often than free ones (4 vs 2 of 47).
- The failure does not hinge on one label: without the one label marked borderline during the read, 4/47 gives upper .184. The reader was consistent on the 20 shared originals (20/20 pairs), but it saw the repeats, so this is not an independent reliability check.
- Other reported numbers (controls, throughput, strata, repeatability) are in §5.2.1 "Result".

## Open questions / follow-ups
- The owner chooses the next step in `docs/TODO-for-human.md` (recommended: rewriter prompt `sft-rewrite-v2` and a re-pilot from original 101).
- The local pilot outputs (WildChat text) stay in gitignored `data/processed/sft-rewrite/wildchat-1m/pilot/`.

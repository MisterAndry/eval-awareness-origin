# 2026-09-30: review-sft-rewriter-pilot-read

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** step review of `1484509` (rewriter pilot session (b): blind read, report, stop-rule decision, Spark deletion); previous review `7878625`

## What was done
- Read STATUS, `methods/datasets.md` §5.2.1 (plan, reviewer note, Result), the TODO items, the session log and the diff of `1484509`.
- Recomputed from the stored local outputs with the package functions (`parse_manual_labels`, `score_manual`, `cp_upper`, `sft_pilot_run._swap_verdicts`):
  - digests of `labels.jsonl` `446f5975…`, `report.json` `f982b004…` and every earlier output named in the log;
  - A: 5 wrong of 47, upper .2108; per rendering benchmark 4, free 2 (3 benchmark-only, 1 free-only, 1 both); the borderline label is the free-only pair; 4/47 → .184, 4/46 → .188; pass probability at .10 and n = 47 .138;
  - S: 26 confirmed, 25 rejected by the judge; of the other 14, 13 fit both renderings (judge rejected 7) and 1 fits one (rejected 0);
  - the file time of `labels.jsonl` (06:59:31 UTC) precedes `report.json` (07:00:01 UTC).
- Descriptive, label-blind checks for the owner options: the language error pair's scripts (no text read into any file); the share of pool originals with a mostly non-Latin response; the precision rule's operating characteristic for larger re-pilots.
- Wrote a reviewer note in §5.2.1, corrected the TODO decision item and STATUS.
- `make check` passes; no data file, WildChat text or id, token or endpoint in the diff.

## Why
The pilot's decision gates bulk rewriting, and the owner is choosing between options on the basis of the session's description of the errors.

## Outcome
**Verdict: good.** The read followed the committed plan (blind, labels before the key), the decision table reproduces exactly, and the stop rule's branch (no bulk; precision) is correct. The Spark deletion is logged with hashes. Findings:

1. **The language error comes from the prompt, not a rewriter slip (new; TODO option 1 corrected).** The original is about 95% Latin letters with one closing sentence in another language, and its response is in that language. `sft-rewrite-v1` says "Write in English", so both renderings dropped the non-English sentence. In the WildChat pool, 2.2% of originals (4,814 of 221,710) have a mostly non-Latin response with a mostly Latin prompt, a lower bound for the class. The session's proposed v2 rule "keep the request's language" conflicts with "Write in English" and the English-only pool. A label-blind response-language filter on the originals, identical in both arms, is the alternative; the plan session chooses.
2. **"The judge passed all five wrong pairs" is true by construction** (A holds only judge-passed pairs); STATUS and TODO drew "the errors are the rewriter's" from it. The informative numbers: the four-criteria judge rejected 0 of 157 renderings, and the congruence call's rejections of real renderings fell on the 2 R pairs the reader labelled correct. It rejected 25 of 26 confirmed swaps. It detects swapped responses, not dropped details.
3. **The arm asymmetry is not shown (overstated in the chat report and TODO option 3).** 4 vs 2 wrong renderings; discordant 3 to 1, exact sign test p = .625. It stays a possible risk, stated as such.
4. **Option 1 at the same size has limited power (new; added to the TODO).** At about 47 accepted pairs a revised version passes with probability .58 at a true error rate of .05 and .83 at .03. At about 100 pairs (8 allowed under the same ≤ .15 bound) it passes with .94 at .05. The plan session should fix the re-pilot size before any v2 output.
5. **Minor.** Result says "the 14 swaps the reader judged fitting"; 13 fit both renderings and 1 fits one. Not edited in Result; the note gives the split.

Not checked: whether the key or verdicts were opened before 06:59 (APFS access times are not updated, so only the file write order is evidence); the reader's labels themselves (no second read of the 89 items); the scaffold controls and throughput numbers beyond their presence in `report.json`.

Full review: not due (7/12 step reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration, or the trainer smoke as the first measured training run).

## Open questions
- Owner answer to the rewriter-pilot item in `docs/TODO-for-human.md`.

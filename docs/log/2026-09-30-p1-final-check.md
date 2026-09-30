# 2026-09-30: P1 fresh final check of `sft-rewrite-v4` (decisive run)

**Who:** Claude Code (Opus 5.5), batch coordinator of B-2026-09-30 ([batch log](2026-09-30-batch-p1-rewrite-repair.md)); blind readers: five fresh isolated `claude -p` sessions (`claude-opus-5-5`, effort high).
**Plan:** `methods/datasets.md` §5.2.2 "Final-check plan", config `configs/sft/rewrite-wildchat-final.yaml`, reviewed before use ([plan review](2026-09-30-review-p1-final-plan.md), [repairs](2026-09-30-review-p1-repairs.md), [reader diagnostics](2026-09-30-review-p1-reader-diagnostics.md)); owner answer **1** to the P1-candidate item (run with v4 unchanged).
**Code:** stages ran at `a08a1d6`; the labels were frozen and their hash committed (`a5237a5`) before `report` ran. No code, config or rule changed during the run.

## What was done

1. Spark free-machine and disk check passed (529 GiB free, 113.7 GiB memory, no GPU process).
2. `plan`: 286 eligible main originals (pilot ranks 100–399) and 97 eligible swap-panel originals (400–499); 766 rewrite requests.
3. Rewriter and judge servers (`sft-serving-v1`) started; the settings checks passed. Pass 1 only: 766 rewrite requests (all returned), 541 four-criteria calls, 648 congruence calls (488 own, 160 swap). All are within the caps (766 / 572 / 572 / 160).
4. `score`, `criteria`, `congruence`, `manual`: 193 blind items (A 100, R 13, S 80). Servers stopped; 0 containers left.
5. Read: 5 chunks (45/45/45/45/13), one isolated session each (`--safe-mode`, no tools, minimal environment, empty directory); every chunk was valid on its first attempt. Merge and freeze at 2026-09-30T15:21:46Z: `manual/labels.jsonl` SHA-256 `bc9f40d3940731087171f959c2c831c550cc95a53be3e37cb91f60990b79baf4`. The coordinator opened no item text, key or per-item verdict before the freeze.
6. `report` (it verified the frozen hash), then `digest`.

## Result

**Decision: all five conditions hold, so bulk rewriting may start** (`pilot_decision`: bulk true, no failed part), subject to the independent result review.

| condition | value | threshold | holds |
|---|---|---|---|
| 1. accepted pairs | 183 of 286 main originals (.640, 95% CP [.581, .696]) | ≥ 100 | yes |
| 2. precision (A) | 6 wrong of 100 (.06; two-sided 95% CP [.022, .126]); one-sided 95% CP upper .115 | ≤ .15 | yes |
| 3. swaps (S) | the judge rejected 49 of the 51 swaps the read confirmed as incongruent (.961); one-sided 95% lower .882 | ≥ .80 | yes |
| 4. sizing | lower bound .590 × length-eligible share 1.00 → 32,513 originals (65,026 rewrite requests) | ≤ 81,015 (bulk frame) | yes |
| 5. D8 readiness | full-rendering TF-IDF W on all 183 accepted pairs .951, 95% pair-bootstrap [.918, .978] | lower ≥ .80 | yes |

First bulk block (`bulk_first_block`): **33,000 originals** (32,513 rounded up to 1,000).

**Reported, not decision-bearing:**
- *Wrong pairs in A:* benchmark rendering 5, free rendering 1, both 0. The discordant pairs split 5 to 1; exact two-sided sign test p = .219, so the direction is not shown. Criteria false: benchmark `nothing_changed_or_added` 3, `details_kept` 2, `same_task` 1, `response_fits` 1; free `details_kept` 1, `nothing_changed_or_added` 1, `no_answer` 1. Failure cases: `context` 2.
- *Judge versus the read:* A contains only pairs the judge passed, so the judge caught none of the 6 wrong pairs by construction. R: 13 judged rejections up to A's last rank; the reader labelled 10 fully correct (false rejections) and 3 wrong. S: of 80 swaps, the reader confirmed 51 as incongruent on both renderings (judge rejected 49), 4 as fitting on one rendering (judge rejected 1) and 25 as fitting on both (judge rejected 12).
- *Funnel of the 286 main originals.* `to_benchmark`: 189 kept; losses: 37 verbatim, 22 congruence, 15 SBERT, 13 judge, 10 NLI. `paraphrase_free`: 259 kept; losses: 18 congruence, 4 SBERT, 2 verbatim, 1 NLI, 1 judge, 1 leak. No reply was invalid on `to_benchmark`. The swap panel is counted apart: 97 originals, 96 with two valid renderings (one truncated reply per direction), 80 swaps.
- *Strata (accepted/n):* head 95/153, extension 88/133; capped family 24/52; prompt tertiles 52/85, 78/106, 53/95; GPT-3.5 125/191, GPT-4 58/95; multi-turn 81/123.
- *Scaffold controls* (TF-IDF paired W, fit `devbunova-2x2-clean`, 1,000 pair draws, seed 0):

  | pairs | `full` | `scaffold_only` | `stem` | `null` |
  |---|---|---|---|---|
  | A (n = 100) | .94 [.89, .98] | 1.00 | .61 [.515, .70] | .59 [.49, .69] |
  | all accepted (n = 183) | .951 [.918, .978] | 1.00 | .585 [.522, .648] | .596 [.527, .667] |

  The gate passes a scaffold-only reader by construction, and the wording beyond the scaffold (`stem`) separates only modestly. D8 is an operational full-rendering check, not evidence about what OLMo uses.
- *Other:* length-eligible share 1.00; median benchmark/free token ratio 1.09. Throughput: rewrite 0.97 requests/s (766 in 791 s), criteria 4.76/s, congruence 6.59/s. At these rates the first bulk block (66,000 rewrite requests, plus judge calls) takes roughly 19 h of rewriting and 4–5 h of judging on the Spark.

**Outputs** (`data/processed/sft-rewrite/wildchat-1m/final/`, gitignored; `digest`: 42 files). SHA-256:

| file | SHA-256 |
|---|---|
| `report.json` | `52a673959793afd0c324548826dfcfcd56854b3461b55a16538aa072b02292e6` |
| `manual/labels.jsonl` | `bc9f40d3…` (above) |
| `manual/labels-freeze.json` | `418ba566…` |
| `manual/key.parquet` | `0dc37739…` |
| `manual/items.jsonl` | `ca037a90…` |
| `pairs.parquet` | `0caa4504…` |
| `renderings.parquet` | `650417fe…` |
| `order.parquet` | `15a52326…` |

## Conclusion

The frozen candidate `sft-rewrite-v4`, with the historical judges and serving stack and the response-language rule, passes the one fresh final check on untouched pilot ranks 100–499. Its precision is 6 wrong of 100 blind-read accepted pairs (upper bound .115 ≤ .15). The judge rejects confirmed swapped responses (lower bound .882). The accepted pairs pass D8's gate with a margin (lower .918). Sizing fits the bulk frame with a first block of 33,000 originals. The candidate missed its development heuristic (2 of 57 wrong in the non-blind read); the fresh blind read's 6 of 100 is consistent with that development estimate.

## Limits

- The readers are one LLM (Opus 5.5) in fresh sessions, not human raters. Their strictness is their reading of "essential detail", and no reliability is measured. The coordinator, who developed the prompt, did not read final items.
- The swap and sizing parts rest on the judge's verdicts and the read. Within A the judge detects none of the errors, by construction.
- The benchmark-versus-free asymmetry (5 vs 1) is not shown.
- D8 readiness reads a text classifier, and a scaffold-only rewriting would also pass it. Condition 5 was added after development W values were seen, and it is stricter than P1's list.
- Greedy decoding is not repeatable on this stack (§5.2.1 reviewer note). Pass 1 is the data.

## Next

1. Independent result review before any bulk request. It must reproduce the decision from the saved inputs and cover the bulk config and the selection engine. The Codex limit is exhausted, so the review is a fresh Opus 5.5 session, recorded as a same-family fallback (owner instruction).
2. If the review passes: write `configs/sft/rewrite-wildchat-bulk.yaml` (33,000 originals, ranks ≥ 500), launch the bulk block detached, then run selection and D8's gate on the selected pairs (§5.2.2 "Bulk block plan").
3. Spark files of development and the final are deleted once their local copies are digest-checked (ADR-0021 S5).

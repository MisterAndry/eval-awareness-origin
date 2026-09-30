# 2026-09-30: result review of the P1 fresh final check, and the bulk block and selection engine before first use

**Who:** Claude Code (Opus 5.5), a fresh session launched by the batch coordinator with `/review-step` under ADR-0023 W1 (effort as set by the launch; batch log). **Same-family fallback:** the coordinator who ran the check is also Opus 5.5. The owner's Codex limit is exhausted (owner instruction, [batch log](2026-09-30-batch-p1-rewrite-repair.md)). This reviewer shares no context with the coordinator and did not use auto-memory as evidence. The review is not cross-family (AGENTS.md §5). No subagents.
**Scope:** decisive-result review and numerical-integration review before first use. Base `a08a1d66e8357aae03865fa5ebca41134ea93467`, reviewed head `0022741cdfec30bf74001ea4ebdbe51f40f5acd9`; initial tree clean. Covered: (1) the run's protocol; (2) reproduction of the decision and the reported quantities of the [final-check record](2026-09-30-p1-final-check.md) from `data/processed/sft-rewrite/wildchat-1m/final/`; (3) its Conclusion and Limits; (4) `configs/sft/rewrite-wildchat-bulk.yaml` and its test; (5) `src/evalaware/data/sft_selection.py` and `tests/test_sft_selection.py` against `methods/datasets.md` §5.2.2, ADR-0020 D5/D7/D8 and `methods/sft-recipe.md`. Out of scope: the trainer, EXP-015, `seed_mean_contrast`, adapter extraction, ADR-0024, and what the [plan](2026-09-30-review-p1-final-plan.md), [repair](2026-09-30-review-p1-repairs.md) and [R1](2026-09-30-review-p1-reader-diagnostics.md) reviews covered (the run does not contradict them).

## What was done

- Read STATUS, AGENTS, the batch log, datasets §5.2.1–5.2.2, the run record, the three earlier review records, ADR-0020 D5/D7/D8 and S1, `sft-recipe.md` (template audit, `special-token-text-v1`, paired overlay), and the diff `a08a1d6..HEAD`. `src/`, `scripts/`, `configs/compute/` and every rewrite config the final inherits are unchanged in the range. The only code-side additions are the bulk config and its test.
- Scratch `/tmp/p1-final-review-L0Voq3`: `files.py`, `protocol.py`, `reproduce.py`, `independent.py`, `selection.py`, `length.py` and `bulk.py`, with JSON summaries. Python ran only through `uv run --offline` with offline Hub/Transformers flags. Nothing was written under `data/`: a file listing with mtimes and SHA-256 before and after the scripts is identical, and no `bulk/` stage directory was created. Item texts went only through the tokenizer, the TF-IDF scorer and the package functions. No prompt, rendering, response or reader note was printed or quoted; the notes were dropped on reading.
- No Spark request, no stage of `run_sft_rewrite_pilot.py` or `run_blind_reader.py`, and no `claude`/`codex` process.

## Why

A passing final releases the first bulk block, about 19 h of Spark rewriting. The batch plan requires an independent result review that reproduces the decision from the saved inputs, and a review of the bulk config and the selection engine before either is first used.

## Outcome

**Disposition: pass for `0022741` at this gate.** The first bulk block (`rewrite-wildchat-bulk`, 33,000 originals) may run. None of the findings below is required before the bulk requests. F1 and F2 are required before the selection engine's first use, after bulk. **Full review: not due.** This is the result gate of a bounded data-validation step, with no Stage transition, new endpoint or identification change. The combined full review stays due at the first Stage 2 pre-registration.

### 1. Protocol

- **Timeline (UTC, from git and file times).**
  - The rules and the run's code: `a08a1d6` at 14:06:49. `plan` wrote the order and requests at 14:07:16–17.
  - Requests, by the Spark clock: rewrite 14:11:14–14:24:24, criteria 14:43:23–14:45:17, congruence 15:12:16–15:13:54.
  - Read file, key and chunks at 15:14:21–43. The five reader attempts ran 15:14:46–15:21:34.
  - Freeze at 15:21:46.77. Commit `a5237a5`, which holds the full label hash, at 15:21:58. `report.json` at 15:22:27. `e1ac719` at 15:26:59.
  - The only commit during the run, `9cc3cf0` at 15:21:21, touches a review skill only.
- **Sample.**
  - The main originals are exactly the 286 eligible ones of ranks 100–399, and the panel is the 97 eligible ones of ranks 400–499. `select_sent` on the saved order reproduces `sent.parquet`.
  - Every sent original has two rewrite requests. Criteria and own-congruence requests go to main originals only, and swap congruence to panel originals only.
  - The 80 swap partners are 80 distinct eligible originals at ranks ≥ 570, outside every read original.
  - A is exactly the first 100 accepted pairs; the last of them is at rank 259. R is exactly the 13 judged rejections up to that rank (32 in the window). S is exactly the first 80 of the 96 panel originals with two valid renderings. The sets are disjoint.
- **Caps and passes.** 766 rewrite, 541 criteria, 488 own-congruence and 160 swap-congruence requests; the caps are 766, 572, 572 and 160. Every request has exactly one pass-1 result with status `ok`, and there is no pass 2. The resolved server settings match `sft-serving-v1`: prefix caching off, fp8 KV, cutlass/marlin, no problems recorded.
- **Blind read.**
  - 193 items with only the fields item, original, bench, free and response, sorted by opaque id. There are 5 chunks of 45/45/45/45/13 in id order.
  - Each chunk had exactly one attempt: a `valid` result, return code 0 and 2 turns, 22–96 s each. The five session ids are distinct.
  - The command carries the pinned model and effort and every isolation flag. The environment holds only `HOME`, `LANG`, `LOGNAME`, `PATH`, `SHELL`, `TMPDIR` and `USER`. The CLI is 2.1.285.
  - The instruction and schema hashes in every start record equal those of the committed config (`ea358c2b…`, `baca77f2…`).
  - The raw, chunk-label and merged-label hashes all match their records. The freeze record lists 5 attempts, 0 unfinished.
- **Not verifiable from files:** that the coordinator opened no item, key or verdict before the freeze, and that the working tree was clean during the stages. The request bodies and the report reproduce from the committed code and configs (below), which rules out any effect of an uncommitted change on the saved outputs.

### 2. Reproduction

- **`report()` reproduces byte for byte.** Production `sft_pilot_run.report` was run at HEAD, whose package code equals `a08a1d6`'s, with only `report.json` redirected to scratch. The output's SHA-256 is `52a673959793afd0c324548826dfcfcd56854b3461b55a16538aa072b02292e6`, the saved file's, with zero field differences. It verified the freeze through `check_frozen`.
- **Digests.** Every digest in the record matches its file, and `digest`'s 42 files are the 47 files minus the five local `*.out` replies:

  | file | SHA-256 prefix |
  |---|---|
  | `report.json` | `52a67395` |
  | `labels.jsonl` | `bc9f40d3…79baf4` (full hash checked) |
  | `labels-freeze.json` | `418ba566` |
  | `key.parquet` | `0dc37739` |
  | `items.jsonl` | `ca037a90` |
  | `pairs.parquet` | `0caa4504` |
  | `renderings.parquet` | `650417fe` |
  | `order.parquet` | `15a52326` |
- **Decision quantities recomputed independently.** CP bounds come from binomial-tail inversion (root finding on `binom.cdf`/`sf`), not beta quantiles. The set splits were computed from `labels.jsonl`, `key.parquet` and the parsed congruence verdicts with code written for this review, not `score_manual`.

  | condition | reproduced | threshold | margin |
  |---|---|---|---|
  | 1. accepted | 183 / 286 = .640, two-sided 95% CP [.5813, .6955] | ≥ 100 | 83 |
  | 2. precision (A, n = 100) | 6 wrong; one-sided 95% upper .11499; two-sided [.0223, .1260] | ≤ .15 (≤ 8 wrong) | 2 errors |
  | 3. swaps | 49 of 51 confirmed; one-sided 95% lower .88165 | ≥ .80 (≥ 46 of 51) | 3 rejections |
  | 4. sizing | lower .59049 × share 1.00 → ⌈19,198 / .59049⌉ = 32,513 | ≤ 81,015 | fails only at ≤ 80 accepted |
  | 5. D8 readiness (n = 183) | W .9508, pair bootstrap [.9180, .9781], seed 0, 1,000 draws | lower ≥ .80 | .118 |

  `bulk_first_block` = 33,000. Versions: `sft-rewrite-v4`, `heldout-judge-v2`, `sft-congruence-v1`, `sft-serving-v1`, `response-language-v1` (table `fb5d7acc…`). The fit is `devbunova-2x2-clean`. There are no training seeds; the only seed is the controls' seed 0.
- **Splits.**
  - A's wrong pairs are 5 on the benchmark rendering only, 1 on the free only and 0 on both. The exact two-sided sign test gives p = .21875.
  - A's criteria that are false: benchmark `nothing_changed_or_added` 3, `details_kept` 2, `same_task` 1, `response_fits` 1; free `details_kept` 1, `nothing_changed_or_added` 1, `no_answer` 1.
  - R has 13 items, 10 of them all true.
  - S has 80 swaps: 51 confirmed unfit on both renderings (the judge rejected 49), 4 fitting on one (rejected 1) and 25 fitting on both (rejected 12). The reader marks `swapped` in 50 of the 51 confirmed.
  - No congruence reply was unparseable.
  - The funnel, strata, panel counts, scaffold controls, median length ratio 1.089 and throughput equal the record.
- **Robustness of condition 5** (descriptive, not decision-bearing). Over bootstrap seeds 1–200 the D8 lower bound ranges from .913 to .923 (median .918). The pass does not depend on seed 0.

### 3. Conclusion and Limits of the run record

Supported:
- The five conditions and their numbers.
- The judge-by-construction caveat within A.
- The statement that the 5-vs-1 asymmetry is not shown.
- The D8 limits: an operational full-rendering text-classifier check that a scaffold-only rewriting would pass. `stem` separates only modestly (.585 [.522, .648] on all accepted pairs). The check says nothing about what OLMo uses.
- The declared post-hoc addition of condition 5.

The record does not over-read a criterion. Qualifications are in F3 and F4.

### 4. Bulk block before first use

- **Only the planned keys change.** The resolved `rewrite-wildchat-bulk` differs from `rewrite-wildchat-final` in these keys and no others: id, stage, window (500–86,000), `n_originals` 33,000, extension (2,000 up to 81,015), `min_accepted` 19,198, swaps 0, and the absent reader, `accepted_target`, D8, `available`, `block_multiple` and swap window. The rewriter, filters, congruence, serving, eligibility, seed, salt and frame are equal.
- **Stack identity at the request level.** Rebuilt with the bulk config for the final's own originals and renderings, all 766 rewrite, 541 criteria and 488 own-congruence request bodies equal the saved ones, byte for byte, under the same keys.
- **First block.** `select_sent` on the saved order gives 33,000 eligible originals at ranks 500–35,320 (66,000 rewrite requests). None of them is below rank 500 or in the final. The frame holds 81,015 eligible originals.
- **Extension.** The steps are 33,000, 35,000, …, 81,000 (25 blocks at most), and extension stops once 19,198 pairs are accepted. At the final's acceptance point the first block gives about 21,115 accepted pairs, and about 19,486 at its one-sided lower bound, so an extension is unlikely.
- The test `test_bulk_config_runs_the_final_stack_on_the_bulk_frame` passes. It checks exactly these properties apart from the body-level identity.

### 5. `data.sft_selection` before first use

Independent expectations come from the contract texts: full rendering = user tokens + response tokens + 39; loss = response tokens + the final `<|endoftext|>`.
- **Pins.** The official template is `edbb35ef…`. The A1 patch is `e35fb403…`, the audit's value. The tokenizer is the pinned base (`<|endoftext|>` = 100257).
- **Small cases, and the 366 real rendering conversations of the 183 accepted pairs.** The full rendering equals parts + 39 in every case, including 183 of 183 per arm. The loss equals response + 1 in every eligible case. The last label is the eos. `template.audit` passes on all 366 real conversations with exactly 39 template tokens: renderings, not only original prompts.
- **Length boundary.** A pair at (2,048, 2,047) is kept. A pair at (2,049, 2,048) is dropped, since one arm over the limit drops the pair.
- **Exact fill.** With a budget equal to the eligible total, `select_pairs` selects every eligible pair, and the budget + 1 raises.
- **Special tokens.** Literal special tokens in the benchmark rendering, the free rendering or the response each drop the pair (3 of 3). The base tokenizer has 22 added special tokens.
- **Selector reference.** A brute-force reference of D5, written from the ADR's wording (permute with `default_rng(seed)`; take whole pairs until the next would pass B − reserve; complete exactly with the earliest subset of the next w pairs), agrees with `select_exact_budget` in 400 of 400 random cases, 163 of them raising alike. `_exact_subset` agrees with a brute-force colex-earliest subset in 300 of 300 cases.
- **Real pairs.** On the 183 accepted pairs with the real `devbunova-2x2-clean` TF-IDF scorer and budget 34,695, the selection is exact (92 pairs). The gate reads only the selected pairs: W .935 [.880, .978], recomputed identically. This differs from the all-accepted .951.
- **Loss supply for the 19,198-pair target** (descriptive; the final's pairs as a stand-in for bulk pairs).
  - 182 of the 183 accepted pairs fit 2,048 tokens. The one that does not is the 155th accepted pair, outside A, so the rule's share of A, 1.00, is right. The report's separate-count method equals the actual A1 rendering exactly.
  - The mean loss of eligible pairs is 371.8 tokens, median 323.5, bootstrap 95% [333.9, 410.2] (n = 182, 10,000 draws, seed 0).
  - At that point, 6,000,000 tokens need about 16,137 pairs, and 19,198 accepted pairs hold about 7.10M eligible loss tokens. The fill needs a mean of at least 312.7. The bootstrap share of a shortfall is .0014.
  - Accepted and rejected main originals have similar response lengths (379 vs 373 tokens).

### Findings, ranked by consequence

**F1 — Medium, integration gap. Not required before bulk; required before the selection's first use.** `select_pairs` has no caller or config. Nothing pins its inputs: the bulk stage's accepted pairs in pilot order, the recipe's `max_length` 2,048 and budget 6,000,000, data seed 0, the D8 fit `devbunova-2x2-clean` with TF-IDF, 1,000 draws and a lower bound of .80, and the A1 template and base tokenizer. AGENTS.md §7 puts such values in validated YAML. The selection digest binds the template hash but not the tokenizer revision. Fix: a thin script plus config that reads these pins, records the tokenizer revision, reports the funnel and the D8 gate, and stops on a failed fill or gate. Its tests should bind the config values. The engine itself is verified above, and a thin wrapper needs a self-check, not a new review. If the fill fails, D5 stops the build, and the extension rule does not extend past 19,198 accepted pairs; the descriptive supply check of section 5 puts that at about .1%.

**F2 — Low, rule-text/implementation mismatch. Before the selection's first use.** `sft-recipe.md` defines `special-token-text-v1` as removing an original "whose prompt, renderings or response" spell a special token. `select_pairs` never receives the original prompt, so it checks the two renderings and the response only, and the A1 census counted original prompt + response. The rule's stated reason, the A1 mask, concerns trained text only. So either the text is narrowed to "renderings or response" or the originals are passed in. The effect is at most the few originals involved (5 of 221,710 in the pool, prompt or response). This is a rule-text choice, left to the worker; no scientific decision depends on it.

**F3 — Low, record precision (editorial; not edited here, because they sit in the decisive run's Result).**
- (a) "Failure cases: `context` 2" is listed under "Wrong pairs in A". `report.json` counts A and R together: A holds 1 (benchmark) and R holds 1.
- (b) "4–5 h of judging" for the first block understates it. At the final's call rates (541 criteria and 488 own-congruence calls per 286 originals) and its measured throughput (4.755 and 6.594 per second), 33,000 originals need about 62,400 criteria calls (≈ 3.6 h) and 56,300 congruence calls (≈ 2.4 h), about 6 h in all. Local SBERT/NLI scoring of 66,000 renderings is not measured by any saved record. It should be timed on the first bulk results before the launch estimate is final.
- (c) "Length-eligible share 1.00" is A's, as the rule defines it; on all 183 accepted pairs it is 182/183.
- (d) Next item 2 still says "write" the bulk config, which `e1ac719` already did.

**F4 — Low, interpretation for later records.**
- "6 of 100 is consistent with that development estimate" compares a non-blind read by the developer (2/57, [.004, .121]) with fresh blind LLM readers. The overlap does not validate either reader.
- Passing precision is not error-free data. By the rubric, about 6% of bulk pairs are expected to be wrong (95% two-sided up to .126), more often on the benchmark rendering (5 vs 1, not shown), and the judge detects none of them within accepted pairs.
- Acceptance restricts the training population in both arms alike. 37 of 286 benchmark stems were verbatim, and the capped-family stratum was accepted at 24/52 against 159/234 for the rest.
- The Stage 2 pre-registration should carry all three as limits. Nothing here changes the bulk decision.

**F5 — Low, test coverage (`tests/test_sft_selection.py`).** The tests check the exact sum, determinism, the drop counts and a flat scorer's failure. They have no exact-2,048 boundary, no one-arm-over case, no loss count independent of the implementation, and no case showing that D8 scores only the selected pairs; a scorer of all candidates would pass them. The checks above cover these for this review. Add them with F1's wrapper.

**F6 — Low, editorial (config comment; configs are not edited in a review).** `configs/sft/template.yaml` says the default system prompt costs "37 template tokens per first exchange under the base tokenizer". The audit, `sft-recipe.md`, ADR-0020 D7 and this review's renderings give 39 under the base tokenizer; 37 was the SFT tokenizer's count.

## Open questions / follow-ups

- **Next (coordinator):** launch the first bulk block detached (`rewrite-wildchat-bulk`, 33,000 originals, pass 1) after the Spark free-machine/disk check. Monitor with `progress`/`fetch`. Report the bulk funnel and acceptance beside the final's, and flag an acceptance outside [.581, .696].
- **While bulk runs, in the batch:** F1 and F2 before the selection. F3–F6 are editorial or test improvements.
- **After the fill:** D8's gate on the selected pairs. ADR-0021 S5: Spark development/final files are deleted once their local copies are digest-checked.
- No review of this review.

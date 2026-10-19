# 2026-10-19: independent review of EXP-020 final data validation

## Who

Codex, GPT-6 family, high-effort reasoning; fresh independent reviewer, cross-family from author Claude Code Opus 5.5. No subagents or personal research-context material used.

## Gate

B-2026-10-14 task 4: EXP-020’s final data validation before training, under AGENTS.md §5 and datasets §5.2.3.

**The data gate passes. No material defect remains.** The existing owner stop concerning the Mac and the next job’s S3 requirements remain separate prerequisites.

## Coverage

Exact range: `620dc9a72c6e75903862a17e47ec842d5e57ee18..447cb70221fc6776a64fea95a0c41f5b83800227`.

Eleven commits: `6414c0a`, `77dae9f`, `996e658`, `5773464`, `cf8d40d`, `9667b08`, `93e21ef`, `512d7b1`, `00f7ee6`, `09d9717`, `447cb70`.

Read:

- AGENTS.md, STATUS, the complete B-2026-10-14 batch log, the open TODO item, Stage 2 plan and REGISTRY context.
- EXP-020’s README; datasets §§5.2.2–5.2.3; ADR-0018, ADR-0020 D5/D8, ADR-0023’s review/autonomy policy and ADR-0025 R4.
- The four requested configs and their relevant inherited rewrite, filter, serving, template, tokenizer, dataset and accounting pins.
- The block-1 review/run records, prior Strengthen reviews and relevant engineering-review records.
- Planning, request construction, reply validation, filter, report, selection, template, identity and accounting implementations; their consumers and relevant tests.

Executed offline, using the prescribed environment overrides: raw-file checks, complete request reconstruction, scratch stage/report/selection replay, an independent selector and classifier/bootstrap, targeted CPU SBERT/NLI inference, identity checks and accounting for both arms at seeds 0–4.

**119 repository tests passed; one `.env` test was deselected.** No `make check` was run. Import resolved into REPO. Initial scratch-harness errors were corrected before the completed checks. REPO remained clean; all **66 reviewed source data files** retained identical contents, sizes and mtimes, with no added files.

Previously reviewed upload, flush and health-URL engineering was not reopened beyond its bearing on data integrity.

## Verification

**Plan and requests.** The pinned pool, production order/strata functions and eligibility table reproduce the saved order and exactly **25,000 sent originals**, ranks **35,321–61,664**. All are eligible, unique, outside spent/final/panel ranks and disjoint from block 1. Every original has both directions. The frame contains **81,489 eligible originals**; block orders are byte-identical.

All **50,000 rewrite bodies**, **46,229 criteria bodies** and **41,956 congruence bodies**, including their keys and metadata associations, match reconstruction. Saved rewrite validation/renderings and independently parsed criteria/congruence verdicts agree with the stored columns.

Before production deduplication:

| Raw result file | Records | Unique keys, exact request coverage | Pass 1, `ok`, no error |
|---|---:|---|---|
| rewrite | 50,000 | yes | yes |
| criteria | 46,229 | yes | yes |
| congruence | 41,956 | yes | yes |

The final rewrite file is complete and newline-terminated; interim fetching has left no missing or duplicate result. Fourteen rewrite replies finished with `length` and are rejected by validation. Every criteria/congruence result finished with `stop`.

**Report and decisions.** Scratch replay reproduces all twelve derived block-2 files byte for byte. The three result files and two serving summaries were copied unchanged, giving **17 matching stage-file digests**. All published stage pins match. `report.json` reproduces exactly:

`63c644266eb6cf11ce886ea48cfdc5139c6400aa60a01f93a9e0d81f6e2d7bc5`.

The independent sequential funnel, without production `funnel` or `pair_table`, gives:

| Outcome | Benchmark | Free |
|---|---:|---:|
| sent | 25,000 | 25,000 |
| invalid | 152 | 68 |
| fail SBERT | 1,616 | 535 |
| fail NLI | 1,185 | 215 |
| fail judge | 948 | 161 |
| fail verbatim | 2,675 | 489 |
| fail congruence | 1,739 | 1,790 |
| kept | 16,685 | 21,742 |

Acceptance is **15,973/25,000 = .63892**, with independently inverted two-sided 95% Clopper–Pearson interval **[.63293020, .64487749]**. The **[.581, .696]** gate passes. **15,973 ≥ 15,635**, so no extension is required.

Block 2 minus block 1 is **+.00598061**, Newcombe hybrid score 95% **[−.00193014, +.01387956]**, reproducing the reported descriptive difference.

An independently fitted TF-IDF/logistic classifier and independently generated pair-bootstrap draws reproduce all controls on **15,973 accepted pairs**:

| Control | W | 95% interval |
|---|---:|---|
| full | .954799 | [.951481, .958117] |
| scaffold-only | .999937 | [.999812, 1] |
| stem | .599042 | [.591685, .606682] |
| null | .584455 | [.576691, .592533] |

**Numerical filters.** The targeted CPU check covered **96 renderings**: the union of boundary-near saved NLI probabilities and SBERT cosines, following block 1’s method. The pinned offline models preserve every sampled NLI label and filter outcome. Maximum SBERT discrepancy is **5.96×10⁻⁷**; maximum NLI entailment-probability discrepancy is **6.96×10⁻⁵**. The sampled minimum argmax gap is **.0005761**. This is descriptive verification, not a new gate or proof of universal device/batch invariance.

**Selection and D8.** Production `run_selection` on scratch copies reproduces both files byte for byte:

- `selection.json`: `c0ed3175814eddd3…`
- `selected.parquet`: `2caab2f2b44f0765…`

The independent selector calls none of `select_pairs`, `select_exact_budget`, `paired_loss_tokens` or `render_assistant_example`. It reproduces:

- **36,860** accepted candidates in pilot order;
- **1** special-token-text exclusion, **96** over-length exclusions, **36,763** eligible pairs;
- exactly **31,782 selected ids in the saved order**;
- equal per-pair loss labels and exactly **12,000,000 loss tokens per arm**.

Across **73,718 non-special candidate renderings**, official/A1 tokenizations agree, and response-plus-EOS tails agree with the independently extracted loss spans. The exact-fill prefix supplies **11,995,850 tokens**; an earliest subset of the next **64** candidates supplies **4,150**.

Selection digest:

`573ffa8a28da2dafae4e4cf1a47cb63ee176c890e7fcfb7b772c61feb5469fd9`.

Independent D8 is **.9578692342 [.9556981939, .9601362406]**, n = **31,782**; lower bound **≥ .80**.

Selected counts are **18,004 from block 1** and **13,778 from block 2**. Overlap with EXP-017 is **15,499/15,910 = .974167**. The shared-position permutation-rank correlation is **.430901**, supporting the author’s explanation. The approximate simple-prefix calculation gives 15,500; exact-fill completion produces the observed 15,499. The rule was followed without outcome-driven reselection.

**Identity and accounting.** `verify_identity` passes for EXP-020’s **18 file pins** and EXP-017’s **10 pins**. EXP-017’s selection files match their historical digests.

The composite is sufficient at this gate: pinned orders bind responses, pinned renderings/pairs bind prompts and acceptance, selection files bind membership/order/loss counts, and the reviewed configs bind eligibility, template, tokenizer and D8. The prepared arm bytes also match reconstruction from those inputs and their manifest hashes. Unpinned request metadata does not supply unbound training content.

Arm, ordered-id and manifest digests match the log: `5fcfda9d…`, `db10c3a1…`, `e3aabccf…`, `7bb2e4d6…`.

All ten accounting summaries reproduce exactly, including accounting and packed-data digests:

| Seed | Free packed rows / steps | Benchmark packed rows / steps |
|---|---|---|
| 0 | 7,792 / 244 | 7,812 / 246 |
| 1 | 7,791 / 244 | 7,812 / 246 |
| 2 | 7,792 / 244 | 7,808 / 244 |
| 3 | 7,793 / 244 | 7,810 / 246 |
| 4 | 7,793 / 244 | 7,811 / 246 |

Every case retains all **31,782 conversations**, has **12 M selected / 24 M trained loss tokens**, and has no truncation, zero-loss example or dropped sequence. Only optimizer-step equality is false at seeds 0, 1, 3 and 4; the log correctly explains this under ADR-0018.

**Records and scientific boundaries.** The numbers and chronology from 16:25Z onward agree with saved results and receipts. Recorded serving settings match: prefix caching off, FP8 KV, cutlass/marlin. The recorded rewriter stop, later zero-container flush receipt and subsequent judge start are consistent with one server at a time.

Treating the 91-hour monitoring interruption conservatively as the batch’s unreachable stop is consistent with its working instructions and AGENTS.md §5. Independent selection, review and version/preparation work need not wait. The coordinator still requires the owner’s answer and a passing current S3 check; the saved post-judge check **failed on memory**. No additional data hold is warranted.

The night-link-outage account and later Mac-sleep account are internally consistent; their causes are not independently established here.

The range changes no registered scientific rule, threshold, metric, C, frozen recipe or serving setting. Precision transport remains adequately conditional: full-control W is lower than block 1’s **.9597**, while kept shares are similar (**.667/.870** versus **.663/.868**). Neither these checks nor D8 establish unchanged content precision across machines/drivers. The P1 final’s **6/100 errors, one-sided upper .115**, remains transported evidence rather than a bulk measurement.

## Findings

1. **Low — scientific interpretation — the overlap forecast needs the recorded correction carried forward.**

   Evidence: `docs/methods/datasets.md:698`, EXP-020 `README.md:158`, versus `docs/log/2026-10-14-batch-exp020-run.md:265`.

   The approximately 87% forecast assumed independence that the fixed seed-0 permutations do not provide. The observed 97.42% overlap changes the description of the strengthened data bundle, not EXP-020’s registered Γ1 analysis. The batch log already supplies the correction.

   **Required fix:** use the observed overlap in eventual Results and downstream comparisons, retaining the frozen forecast as historical planning evidence. No reselection or rule amendment is required.

2. **Low — editorial — the method pointer prematurely implies the independent review is recorded.**

   Evidence: `docs/methods/datasets.md:707`, versus the pending review at `docs/log/2026-10-14-batch-exp020-run.md:282`.

   **Required fix:** when storing this review, link it directly and reconcile that sentence. This is nonblocking.

## Limits

No `.env`, network, SSH, model service, OLMo weights, rewriter weights or judge weights were accessed. Only the permitted local scoring models and tokenizer/template assets were loaded. No WildChat text was printed or stored outside byte-identical production-needed scratch data files.

The private served alias prevents independent reconstruction of alias-bearing `body_sha256`. Serving summaries lack timestamps and record only selected resolved settings; historical server lifecycle and actual running weight identity remain partly attested. Interim snapshots and the external `pmset` log were not inspected.

The 08:35Z entry publishes eight stage hashes, not seventeen historical hashes. Those eight match; all seventeen current files were hashed and checked through scratch replay, with result/serve files retained unchanged.

No full bulk neural rescore, fresh manual precision read, training or primary analysis was performed. The full test suite and the author’s reported `make check` counts were not independently rerun.

## Outcome

**No material defect remains in EXP-020’s training-data validation.** Acceptance, extension, exact selection, token equality, D8, identity and accounting are supported. The two findings are nonblocking documentation actions. This pass does not clear the existing owner/Mac stop or replace the next job’s S3 check.

**Disposition: pass for `447cb70221fc6776a64fea95a0c41f5b83800227`**
Full review: not due (unchanged EXP-020 data gate; no Stage transition or new construct, endpoint or identification-design trigger)

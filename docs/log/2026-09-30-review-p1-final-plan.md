# 2026-09-30: P1 final-check plan and numerical-integration review

**Who:** Codex (gpt-6-astra), independent of the Claude Code / Opus 5.5 author; `$review-step`, fresh coordinator launch. No subagents or personal project memory used as evidence.
**Scope:** design/pre-registration and numerical integration of the P1 fresh final check, including adoption of W1/P1/S1. Base `db3b256947de177d95aae835d7f461113f70b298`; reviewed head `673a331e38c9cab5ab3f69399f86b214b8c60b5b`. Initial working tree clean. This is scoped coverage of that range, not approval of every intervening change.

## What was done

- Read STATUS first, AGENTS, the authorised batch log, ADR-0023, datasets §§5.2.1–5.2.2, the relevant research-plan stage, review skills, adoption diffs and source records. Checked the final config and its complete inheritance chain, the runner, rule functions, response-language implementation, reader/pre-flight scripts and relevant tests.
- Prior coverage: the v1 request review covers `0d2b6a0`, `149c3d8`, `68de9b8`; the v1 read review covers `1484509`; the workflow full review covers `e22eaf3..65aa12d` and supplies the ADR-0023 proposal. The interrupted attempt at `6440e1a` produced no review. None of these supplies approval of this final plan.
- Reproduced v1 and development reports with production package functions, checked development request metadata and the language-table digest, reran both registered pre-flights, and exercised final sample/decision integration on synthetic data. See reproduction details below.
- No Spark request, neural model inference, reader invocation, training, fresh final stage or access to final-rank items. Python ran with `uv run --offline`, offline Hub/Transformers flags and scratch output outside the repository. No WildChat text was displayed or quoted. For report reproduction, the order read was restricted by the parquet predicate `pilot_rank < 100`; the only whole-pool input inspected was non-content eligibility metadata. Fresh-rank counts stated in the plan were not independently recounted.
- Explicit exclusions: trainer/EXP-015, A1 implementation beyond the 39-token fact, `sft_selection`, detached Spark client, `seed_mean_contrast`, adapter extraction and proposed ADR-0024. Running the mandatory test suite does not confer scientific review coverage on those paths.

## Why

The batch authorises one final check only after this gate. A passing result would release bulk rewriting, so the decision must use the available population and the read must leave an auditable, frozen label record. No final output is needed to repair the findings below.

## Outcome

**Disposition: fix-before-use for `673a331`, this gate.** F1–F5 must be addressed before the final. The worker may repair within the batch and obtain a targeted review of the changed risks. No threshold relaxation, extra candidate or fresh retry is approved. An owner decision is needed if F2 cannot be resolved under the existing development rubric/stop condition, or if a proposed repair enlarges scope.

**Full review: not due (this is the bounded P1 data-validation design/integration gate, with no new endpoint or Stage transition).** The first Stage 2 pre-registration retains its combined full readiness/design review; this record neither repeats nor closes that future gate.

### Findings, ranked by consequence

**F1 — High, rule/consumer mismatch: sizing can pass outside the authorised bulk frame. Required before final.**

`sft_pilot_run.report` lines 794–796 counts every eligible pool id. Datasets §5.2.2 condition 4 accordingly compares against 209,522. However, the bulk plan added at `1f25b3b` restricts consumption to eligible pilot ranks ≥ 500 within the 86,000-original frame, and records only 81,015 available originals. This is not the population the sizing decision checks.

Deterministic counterexample with the actual final config: `sizing_rule(100, 286, .5, 209522, rule)` returns acceptance lower bound .3028481037, **126,784 originals needed, holds=true**. Against the declared available frame size 81,015, the identical calculation returns **holds=false**. Precision and swaps can independently pass, and length eligibility does not mechanically force D8 to fail. The rule can therefore authorise an initial bulk block that cannot be drawn from its own frozen population. This is a counterexample, not a prediction of final yield; at 179/286 and eligibility 1, the reproduced estimate is 33,316 and fits either bound.

Repair the prospective condition and consumer together: derive and pin the actually available bulk frame, preserve the 19,198 target and CP formula/levels, and handle rounding/extension at the frame boundary. Do not expand the frame silently: that would change the population validated by the final. Add a test where full-pool sizing passes but available-frame sizing fails, plus a boundary test. The bulk selector itself remains outside this review.

**F2 — Medium, candidate-eligibility evidence gap: the pre-set development stop remains conditional. Required before final.**

Datasets §5.2.2's pre-request selection paragraph requires no v1-class error and at most one accepted-pair error, and says that no qualifying candidate means an owner packet. Its frozen-candidate paragraph says v4 qualifies when only clear errors count, but has two errors if its borderline case counts. The batch log contains no final Boolean adjudication of that case under the original rubric. Calling the targets heuristics and declaring development does not itself settle the explicitly attached stop condition.

Before consuming fresh data, record the worker's final rubric adjudication on the already-spent case, with an aggregate rationale for whether the detail is essential; also make the stated v1/new-class classification explicit. No private text need enter git. This reviewer did not reread or relabel either item and does not assert that the borderline case is an error. If the unchanged rubric yields two errors or a v1-class error, use the authorised owner-packet route; do not redefine the target as clear-errors-only after observing the candidates. A supported adjudication within the existing rubric is ordinary batch work, not automatically a new owner choice.

**F3 — Medium, blind-reader isolation is not established by the launcher. Required before final.**

`scripts/run_blind_reader.py` lines 46–54 disables built-in tools, external MCP configurations and persistence, and uses an empty working directory. Those are useful controls. It nevertheless inherits the calling environment and normal user configuration; an empty working directory does not disable user-level instructions, their imports or startup hooks. Therefore the promised input consisting only of pinned instructions and the chunk is not established by this command. The synthetic two-item smoke demonstrates label/schema plumbing, not this isolation property.

Verified sources: local `claude --help` (no model call) and the official [memory documentation](https://code.claude.com/docs/en/memory) and [settings documentation](https://code.claude.com/docs/en/settings), checked 2026-09-30. User instructions apply across projects; instruction imports can load further files. This is a launcher guarantee gap, not evidence that a final reader has been contaminated or that the user's current configuration contains a key.

Pin and verify a supported reader context with no unreviewed user/project instructions or hooks, while retaining the authorised provider/authentication route. Do not switch billing or authentication just to obtain isolation. Test command/environment construction without a model call and record the permitted sources of reader context. The reviewer did not inspect private user instruction contents.

**F4 — Medium, the one-read/retry/freeze protocol lacks durable attempt protection. Required before final.**

Datasets §5.2.2 promises that every attempt is logged and only invalid replies are retried. In `scripts/run_blind_reader.py` lines 55–62, failures exit without an attempt record, successful labels overwrite `labels-NN.jsonl`, and no existing-label or merged-freeze check precedes the model call. Success metadata is printed but is not itself a durable attempt ledger. `merge_labels` also rewrites the merged file. A repeated chunk invocation can silently replace a valid read, including after a previous merged hash was recorded; the saved artifacts would not establish that the retained labels are the first valid read.

Implement immutable per-attempt provenance (chunk/instruction/schema identities, session, outcome and available cost metadata), retain failed-attempt evidence locally without displaying item text, accept only the first valid attempt, and refuse relabelling/remerging that would replace frozen accepted labels. Alternatively, supply and test an explicit coordinator enforcement layer providing the same guarantees. A controlled invalid-output retry stays within the existing plan. Add tests for invalid-then-valid, attempted repetition of an already valid chunk and a merged-label freeze; no reader call is necessary for these tests.

**F5 — Low, numerical reporting defect: swap-panel non-calls are counted as judge failures. Required before final.**

`report` line 685 passes all renderings to `sr.funnel`, although `score_rewrites` and `apply_criteria` deliberately omit the panel from own criteria/congruence calls. The integrated synthetic final has 286 main originals (179 accepted, 107 judge rejections) plus 97 valid panel originals. It reports, in each direction, **sent=383, fail_judge=204, kept=179**, instead of a main funnel with sent=286 and fail_judge=107 plus a separately identified panel. The decisive pair table and D8 denominator are correct in this test; the reported failure attribution is not.

Separate the main acceptance funnel from panel validation counts and test their denominators against the actual stage consumer. Repair now so the frozen run does not require a code change merely to deliver its registered funnel.

### Verified adoption and design properties

- W1 is applied consistently across AGENTS §5, ADR-0009 and the review skills. S1 changes future scope to five seeds in each symmetric WildChat arm, retaining the recipe, per-arm budget, primary contrasts/multiplicity and readiness gates; Dolci/Fieller, chat and reserve generation are deferred as selected. The amendments in ADR-0020/0021/0022 and the research plan agree. Historical Results, original configs/thresholds, tracked manifests and `configs/sft/recipe.yaml` are unchanged in the reviewed range. The final sizing overhead correction is prospective, not a rewrite of v1's Result.
- Each development candidate has 182 recorded rewrite requests, pass 1 only, all from the same 91 eligible spent originals: 546 total. The three first request times follow their respective config commits by 489, 25 and 50 seconds. The single SFT-only judge revision has 298 calls after its commit; it was rejected, and the final inherits the historical judge versions and unchanged serving stack. These are local saved-record checks, not a remote service audit.
- `response-language-v1` reads the shared original response tag and applies before both directions. The table has 221,710 unique ids/rows and canonical digest `fb5d7acc430f51af3470a901eea1bf2f6afaed4f5c6e7a916280bf0413c0285c`, matching the pin. It leaves 91 of the 100 spent originals and excludes the recorded v1 language-error original. The documented tag/detector limitations and changed training population remain; symmetry is preserved. UltraChat's equivalent pinned response-language implementation is a future dependency, not a validated current artifact.
- The final inherits v4 exactly, with A capped at the first 100 accepted in order, R restricted to A's last rank, a separate S panel, and partner exclusions. The expanded panel ending at rank 499 supersedes the earlier development paragraph's preliminary ending at 489; no request beyond rank 99 was found in the reviewed development rewrite metadata. This does not independently attest to the contents or history of the forbidden fresh window.
- The final caps are 766 rewrites, 572 criteria, 572 own-congruence and 160 swap-congruence requests, no repeat pass. The opaque item construction exposes no set/score/key field. A synthetic shared-neighbour case preserves all 80 S originals after `0b6d949`; A/R and S remain original-disjoint. Donor responses can repeat across S items: the disjointness guarantee is against spent/A/R/panel originals, not uniqueness of donors.
- D8 consumes all accepted main-window pairs, not just A. The synthetic accepted count 179 yields A=100 and D8 n=179. A scaffold-only scorer passes: the gate is an operational full-rendering check, not evidence for independent benchmark wording or what OLMo uses. Its added final threshold was declared after development values were seen; it retains the same D8 metric/threshold and does not replace the later selected-training-pair gate.
- Using the cached official template with the pinned base tokenizer on a synthetic first exchange gives 50 full tokens minus 11 content tokens = **39 overhead tokens**. The template hash matches `edbb35ef1219ad2273f716feed08f535a868e167be5b5518adc37ab2bcb8afe6`. This verifies the fact used by this final plan, not the broader A1 mask implementation or every possible exchange.

### Reproduction and tests

Scratch root: `/tmp/p1-review-63rblZ`. `reproduce.py` uses a read-only `Pilot.path` override with only `report.json` redirected to scratch, and a spent-only `_order` read. It calls the production `report`; `pair_table` is separately reconstructed from stored renderings. It invokes a tokenizer and the pinned TF-IDF fit, no neural model inference. Parsed reports compare exactly for v3/v4; v1 retains every original field exactly with only the new `set_a=47` field. No saved data/report was overwritten.

| Saved stage/version | Reproduced acceptance (two-sided 95% CP) | Full-rendering W (95% pair-bootstrap interval) | Comparison |
|---|---|---|---|
| v1 pilot | 47/100 [.369405, .572419] | .787234 [.659574, .914894], n=47 | all historical report fields equal |
| dev v2 | 0/91 [0, .039726] | accepted-pair W undefined | reconstructed pair table equal |
| dev v3 | 62/91 [.575330, .775126] | .919355 [.854839, .983871], n=62 | entire saved report equal |
| dev v4 | 57/91 [.518685, .725592] | .912281 [.824561, .982456], n=57 | entire saved report equal |

All W intervals use the config's fit `devbunova-2x2-clean`, 1,000 pair draws and seed 0. These are spent-development data, not a fresh quality estimate; no training seeds or checkpoint scores are involved. All four controls and the v3/v4 all-two-valid-pair controls reproduce. A separate explicitly lenient reconstruction of v2's invalid free styles reproduces full W .978022 [.945055, 1], n=91; it does not turn those replies into accepted data.

The v1 decision remains precision failure: 5/47, one-sided 95% upper .2107597611; swaps 25/26 confirmed, one-sided 95% lower .8301687770; sizing 78,565; bulk=false. Its report SHA-256 is `f982b004a59bce6a98d1fe82b8417636f30a11f69bbc052d43aed3370dd6ba41`. The v3/v4 stored reports hash to `a71155ba3e33a48bdfc2492ccec0a6de8de96f7bd7e20f31f81e66ba54cad908` / `3b85d23e3b55a4bb52f36abc240f37e7acba5c8100664ad3e5975403a1914161`.

The rejected judge revision reparses identically to its saved validation table: on v1 A it catches 1/5 labelled wrong pairs and rejects 3/42 labelled correct pairs; on v1 S it rejects 25/26 confirmed swaps; the named v3 critical original is still accepted. These are checks against spent labels, not independent sensitivity/specificity estimates. Its rejection by the pre-set development targets reproduces.

Both `scripts/preflight_sft_final.py` runs reproduce (§5.2.2, `--d8-n 179` and `--d8-n 100`, seed 0, 1,000 simulated checks). Precision allows 8 errors: upper .1397171192; 9 gives .1517954286. Pass probabilities at error .05/.15 are .936910/.027476. Swap mixture probabilities at confirmation .65 and rejection .90/.93/.96/.98 are .549670/.822045/.975729/.998718 for 80 constructed swaps. These are analytic binomial calculations, not estimates from final data. Independent binomial-tail inversion agrees with the beta-quantile boundaries (precision 8 passes/9 fails; 25 of 26 swap rejections passes/24 fails).

D8 simulation pass probabilities at true W .80/.82/.85/.88/.91/.94 are .034/.112/.445/.851/.983/1.000 for n=179 and .056/.122/.358/.652/.926/.997 for n=100. Monte Carlo uncertainty is at most about ±.031 at 95% under 1,000 independent simulated checks; the Bernoulli-win assumption and randomized bootstrap seeds make these planning approximations, not a power guarantee for the real fixed-seed/tie-bearing sample. Reaching A=100 from 286 has analytic probability .964765/.999772 at acceptance .40/.45. Component branches can pass and fail; F1 is a mismatch with the downstream population, not a CP arithmetic error.

`synthetic_integration.py` builds only invented records under scratch and calls `select_sent`, `apply_criteria`, `apply_congruence`, `manual_file`, `report` and rule functions, with external scoring replaced by a known scaffold scorer and a constant token counter. It tests the actual consumers and catches F5; it also verifies disjoint sets, first-100 selection, R's rank restriction, 80 items with a shared partner, and D8's all-accepted denominator. A zero-accepted synthetic case returns a failure decision. These checks complement the existing unit tests, which do not exercise this final report path end to end.

Scratch aggregate evidence: `reproduction-summary.json`, `development-checks.json` (request/output hashes included), `further-checks.json`, `synthetic-summary.json`, `preflight-179.json`, `preflight-100.json`, `template-fact.json`. The exact counterexample for F1 is recorded above so it does not depend on retaining scratch. **`make check` passed: ruff clean, 151 files formatted, 479 tests passed in 29.22 s.** A scratch PATH wrapper added `--offline` to each Makefile `uv run`; the targets were otherwise unchanged. Caches/test temporary outputs stayed in scratch. `git diff --check` passed; STATUS remains 45 lines. Only this record, the batch handoff and STATUS are review changes.

## Limits and next handoff

No assessment of unseen final correctness, no relabelling of development items and no remote audit. The language table's stored identity and code were verified, but rebuilding it from raw WildChat was excluded by the fresh-data boundary. The existing plug-in length-eligible share is not a joint confidence bound for usable yield; exact fill and later D8 remain mandatory. Reader reliability is not measured by schema validation. A final operational launch packet should also state expected wall time and reader cost from the saved development throughput, rather than treating request caps as measured runtime.

Worker next: resolve F1–F5, commit the changed prospective plan/code and checks, append the batch handoff and request targeted re-review. Preserve v1/development outputs, all original thresholds, the candidate/model envelope and untouched ranks 100–499. No final request until that review passes. Then exactly one final check, labels frozen before report/key inspection, independent result reproduction before bulk. No routine review of this review.

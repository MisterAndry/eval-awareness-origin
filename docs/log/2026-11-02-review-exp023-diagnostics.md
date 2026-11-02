# 2026-11-02: EXP-023 exploratory numerical and interpretation review

**Who:** Codex `gpt-6.1-sol`, high, fresh independent reviewer under `$review-step` and ADR-0027. Worker: Codex GPT-6. Worker and reviewer share the GPT family and OpenAI provider; this is fresh-session independent verification, not cross-family validation. No inherited worker conversation, personal project context, assistant memory or other conversation was used as evidence.

**Scope:** B-2026-11-02, the single owner-authorised combined numerical-integration/interpretation gate for EXP-023's first exploratory score-only panel. Exact coverage: `5054b8d81b02a9e82adbf7a85f78909e01372668..bddb814559b4aadeacb91953b57b66be91e58174`. Initial HEAD was the latter, with a clean working tree. The reviewer was the sole checkout writer; no delegation or additional reviewer was used.

## Coverage and authority

Read STATUS first, the [authorised batch](2026-11-02-batch-endpoint-diagnostics.md), AGENTS, the local review skill, research-plan §5, REGISTRY, ADR-0017/0026/0027, EXP-023's specification/config/Results/Conclusion/Next, the new implementation/CLI/tests and the source experiment records. The owner explicitly authorised saved-output calculations within one local CPU hour and this one fresh OpenAI review; no model/data/training work or endpoint adoption is released.

The source EXP-022 numerical/result gate already passed independently in `e897d7969b4ecc2089c0c960286b24767bd4456a` ([review](2026-10-31-review-exp022-result.md)). Its unchanged admissions, full cache/readout refits, NC2, matched C5, rung/crossed audit and chat computations were not repeated. This review checks the new integration from the eleven saved primary score arrays, and uses those prior reviews as context with their original limits.

The panel specification, code, YAML and twelve synthetic tests were committed at `6cab68b11043b09abaf215f0246e99fd5c895dcc` before the one score-only run. Its `started.json` records that launch and the config digest. The reviewed result commit changes only the permitted header hash and Results/Conclusion/Next; the scientific header equals the frozen specification. The three panel-v1 files were each created once. Source EXP-017/020/022 records/results, frozen recipe, paired config and existing statistical/readout functions are unchanged across the review range. No endpoint, threshold, source mixture or candidate-selection branch was added.

## Independent numerical verification

Used `uv run --no-sync`, offline environment flags, dotenv loading disabled, explicit local data/artifact/experiment roots and one BLAS thread. Scratch: `/private/tmp/exp023-fresh-review-20261102/`. No model weights, inference, extraction, network/SSH, download, SFT or new dataset build/validation was used. Restricted item text and secrets were not displayed.

First invoked the score-only reproduction path with the registered package estimators: all saved checkpoint reports and refit/fixed bootstrap arrays reproduce exactly, as do the five named summary fields `primary`, `fixed_base_readout`, `source_omissions`, `sensitivities` and `per_seed_w`. This is saved-score/report reproduction, not a readout or NC2 refit. Independently re-opened and SHA-verified all eleven source NPZs against their pins: 3,013,953 bytes. Package loaders and the frozen bootstrap plan give T-format C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 pairs, base plus five training seeds per arm, 1,000 shared source-stratified pair draws, seed 0.

Then reconstructed the new panel independently of `pair_statistic`, `checkpoint_panel`, `summarise_panel`, `contrast_interval` and the stored accounting flag:

- Mapped benchmark/free ids directly into each NPZ's item order; formed score differences, wins with half-ties, nonnegative gains and losses.
- Constructed explicit macro pair weights (half per label, equal sources within label) and micro weights (equal pairs), plus dense per-draw weights counting repeated sampled pairs. The original shared draw plan is preserved, including across checkpoints/arms.
- Rebuilt all fourteen metrics for all eleven checkpoints, their item-percentile intervals, every trained-arm mean and all three contrasts. Arm and contrast intervals use independently written NumPy/SciPy seed-plus-item Welch arithmetic: variance of the shared-draw mean difference plus each trained arm's independent sample variance divided by five; an unseeded base has no seed term. Welch degrees of freedom and Student-t quantiles were independently evaluated.
- All 924 scalar leaves agree. Maximum absolute difference for points, interval bounds, SE and alpha is `1.4432899320127035e-15`; maximum df difference is `6.039044819772243e-10` from reduction order. Exact old-report reproduction and this floating-point-equivalent independent reduction are distinct checks.
- Every pair obeys the half-tie gain/loss identity. Maximum weighted draw identity error is `8.326672684688674e-17`, below the frozen `1e-12` tolerance. Neither the JSON pass flag nor the implementation's own identity check substitutes for this reconstruction.

Independent synthetic examples discriminate unequal weights (macro .25 versus micro .375), half-tie transitions, and perfect common item-jitter cancellation with independent seed terms remaining (SE sqrt(.0008), df 2). The repository's twelve focused tests additionally exercise actual stratified draws, offset/positive-scale behavior, fixed-only gaps, malformed inputs/configs, dirty-tree refusal, failure-before-panel and write-once behavior. These checks target plausible wrong computations rather than only reproducing a happy-path implementation.

The independent calculation used 22.57 process-CPU seconds. Scratch reproduction script SHA-256: `c42f1dd7a19bf2fc890d97b8de8e25a4ec28d7e365de237a264330de90f02a9c`; complete independent numeric evidence JSON: `23676bb91c5d9605d8f6ad6110e5cace98932ad7048a259c570881a9cf2e9255`. These are review evidence, not a second diagnostic run or new result version.

## Findings, ranked

1. **No material numerical, input, rule or scientific-interpretation defect found.** All predeclared W/gap contrasts retain negative shifts and their exploratory intervals exclude zero. These are dependent views of the same models/pairs on spent C, not independent confirmations. On this C population, refitting, registered unequal source weights and the binary win transform are each insufficient as the sole operational explanation. The panel does not establish the correct awareness score, arbitrary-weight robustness or a general-SFT causal mechanism. Gain/loss is accounting, and the same-sign shifts remain algebraically compatible with an extra rendering effect without identifying independent causes.
2. **Low, editorial ambiguity corrected in Conclusion.** Replaced “support an operational measurement change” with “document changes in measured raw-coordinate responses” so the sentence cannot be read as recommending adoption of a measurement correction. No numerical claim, header, rule or result file changed. The coordinator will remove review-pending wording and complete the consistent final statuses during close-out.

Fixed signed gaps remain in the unchanged base readout's raw units. Activation scale/geometry and nuisance loading can change their magnitude; a negative gap contrast does not identify awareness or isolate a mechanism. The failed original free-minus-base sign, failed registered fixed C5 claim condition, raw/chat specificity, known/selected reused arm, nonblind sign and data/steps/platform limitations remain. The conventional intervals are not selection-adjusted. No new literature claim was introduced.

## Next choice and limits

Reviewed the proposed owner packet supplied in scratch, SHA-256 `454b9233d55b402837ce3e880cd87f769ca84c2a78144253eecd8ee63a96b17a`. Its three choices are appropriately design-only: a construct/independent-validation proposal; a finite stored-activation geometry-panel proposal; or deferral. It releases no new numerical variant, data/model call, SFT, validation sample or endpoint adoption.

Recommend the construct/validation design choice. Define whether the intended target is source/genre discrimination, format response or recognition of assigned evaluation/deployment context; state which claims the current label-trained readout supports. Specify independent validation and discriminating controls before new scores. Assigned context is not ground-truth latent belief; a behavioral counterpart and lexical-cue controls need their own specification. A finite geometry panel could characterize a narrower coordinate explanation, but normalization/alignment can remove signal as well as nuisance and cannot establish awareness by recovering a preferred sign. No additional numerical variants are proposed for execution in this batch.

## Outcome

**Pass for `bddb814559b4aadeacb91953b57b66be91e58174` at the EXP-023 exploratory numerical/interpretation gate.** No fix-before-use scientific/code/input defect remains within this scope. This verdict permits reporting the complete bounded panel and its limits; it validates no awareness endpoint, causal decomposition or next experiment. The next scientific/resource choice belongs to the owner after coordinator close-out.

Full review: not due (the earlier Stage 2→3 full/design gate is complete; this spent-C diagnostic panel adopts no changed construct, endpoint or identification design, introduces no new cross-experiment contradiction, and the owner requested this bounded numerical/interpretation review. Re-expressing the already documented same-sign observation is not a new trigger; no count-only trigger applies). A future construct/endpoint/identification change must receive its applicable design/full review before use.

Validation: `make check` passes: Ruff lint/format (209 Python files) and all 965 tests, no failures or deselections (72.44 s). Reviewed-range/final whitespace and source/frozen-result immutability checks pass; STATUS remains 37 lines. The coordinator next completes EXP-023's README/REGISTRY status and review link, the concrete owner packet and batch close-out, then identity-checks/stops only task caffeinate 57549. It remains running during close-out. No review of this review or second reviewer is required.

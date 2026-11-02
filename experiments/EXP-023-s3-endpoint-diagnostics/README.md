# EXP-023-s3-endpoint-diagnostics: exploratory score-only diagnostics of the same-sign W shifts

**Status:** done, exploratory panel-v1 (run 2026-11-02, code 6cab68b11043b09abaf215f0246e99fd5c895dcc); independent numerical/interpretation review passed; no endpoint adopted or new SFT released.
**Stage / plan step:** Stage 3 measurement diagnosis under ADR-0017/0026; advancement to the factorial remains unreleased.
**Owner / session:** Codex (GPT-6), [batch B-2026-11-02](../../docs/log/2026-11-02-batch-endpoint-diagnostics.md).
**Git commit of the code used:** `6cab68b11043b09abaf215f0246e99fd5c895dcc` (score-only panel-v1).

## Question

Do the negative trained-minus-base W changes persist under the unchanged base readout, under mean signed pair-score gaps instead of binary wins, and under pair-micro rather than the registered source/label-macro weights? Which operational aspects of the measurement can the saved outputs distinguish?

## What is already known

All input models' W, primary scores, source omissions and existing raw/chat/readout audits have already been inspected. [EXP-020 Results](../EXP-020-s2-strengthen-wildfree-r128/README.md#results), [EXP-022 Results](../EXP-022-s3-wildbench-r128/README.md#results) and the [independent result review](../../docs/log/2026-10-31-review-exp022-result.md) are the numerical sources. Fixed-readout shifts already retain the negative direction; refitting alone is insufficient. C5's fixed statistic did not meet its claim condition. Chat W remains unvalidated. The sign anticipated for the within-source format contrast differs from the failed original free-minus-base prediction (ADR-0026).

This is a nonblind descriptive re-analysis on explicitly spent C, not prospective confirmation of a new endpoint. The candidate panel below is fixed before its new score-gap/weight/flip outputs. No candidate is selected by obtaining a desired sign.

## Hypothesis and metrics

The initial diagnostic family is a finite panel, not competing rules to find a winner:

1. Refit and unchanged-base-readout paired W under registered source/label-macro weights (reproduction), plus pair-micro weights (each C pair equally weighted).
2. Mean signed pair gap `s_base_readout(b) - s_base_readout(f)` under those two weighting schemes. Only the unchanged readout is used for gap contrasts, keeping one raw-coordinate direction and score unit. No per-checkpoint renormalisation or refitted-score magnitude comparison. Activation scale/nuisance changes remain possible explanations; these units are not awareness probabilities.
3. Relative to base, per-pair win loss `max(win_base - win_checkpoint, 0)` and gain `max(win_checkpoint - win_base, 0)`, including half-ties. Their weighted means must satisfy `change_in_W = gain - loss` exactly. Report both readouts/weightings and both arms; this identifies the accounting of W movement, not its cause.

Base and five seeds per arm; raw L16/last-token score arrays from EXP-022's primary output. Same frozen T-format C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, n = 1,957 pairs. Reuse the registered 1,000 source-stratified pair-cluster draws, seed 0. All checkpoints share the same draws. Existing frozen config supplies every seed/path/interval setting; experiment-specific choices are in its diagnostic YAML.

Report per-checkpoint points and item intervals, seed-mean arm estimates, and free-minus-base, benchmark-minus-base and benchmark-minus-free contrasts. Use package seed-plus-item Welch interval algebra for trained-arm means/contrasts; base has no seed component. All 95% intervals are exploratory, unadjusted descriptive intervals, not a new familywise test. Existing per-source/omission diagnostics remain in the source experiments; no source mixture is searched. No d_null/beta normalisation or new use of their historical intervals. Gain/loss accounting is an exact algebraic identity checked to the predeclared floating-point tolerance in YAML.

## Decision rule

No scientific branch or endpoint-selection cutoff. Every specified result is reported. The only pass/fail gate is engineering: saved numerical reproduction/identity checks, deterministic tests, finite outputs and exact gain/loss accounting. A changed weighting or score-gap sign flags a sensitivity; neither establishes the correct metric. Persistence across variants is not awareness validation, genericity proof, or identification of a general SFT cause. No correction is adopted here.

## Config

`configs/probe/endpoint-diagnostics-exp023.yaml`, validated into `EndpointDiagnosticConfig` by `probes.endpoint_diagnostics`. It references EXP-022's committed summaries/array digests and the unchanged paired config. Existing full-audit/chat results are contextual evidence, not newly rerun estimators. No new model/data call.

## Cost estimate

No download, remote compute or LLM inference. Eleven existing primary score arrays, rather than activation-cache refits. Conservative ceiling: one local CPU hour for the initial panel and under 500 KB per committed result. Implementation/tests and one combined fresh OpenAI review are additional agent work; the owner explicitly authorised the calculations and one `gpt-6.1-sol` / high review on 2026-11-02. No independent final-validation sample is spent.

## How to run

Build/test and commit first; then `uv run python scripts/diagnose_endpoint.py --experiment EXP-023-s3-endpoint-diagnostics` from a clean tree. It writes the launch hash and reproduction record before any new diagnostic output, refuses existing output paths and stops on every saved-score/report/summary mismatch. The reproduced summary fields are primary/fixed decisions, omissions, sensitivities and per-seed W; all saved checkpoint reports and draws are checked. This score-only run does not refit readouts or reconstruct NC2. An independent numerical review is required before consequential use of the new panel.

## Results

**Exploratory, not decision-bearing; independent review passed.** The frozen first panel ran once from clean code `6cab68b11043b09abaf215f0246e99fd5c895dcc`, exit 0, using 26.43 local process-CPU seconds and eleven saved NPZs (3,013,953 bytes). No model inference, cache refit, remote compute or new data. Output [summary.json](results/panel-v1/summary.json) is 48,049 bytes; complete checkpoint/arm/contrast estimates for all fourteen panel quantities are retained.

[Reproduction](results/panel-v1/reproduction.json) passes at tolerance 0 before new quantities: every source checkpoint report and saved refit/fixed bootstrap array, plus registered primary/fixed decisions, omissions, sensitivities and per-seed W. Array digests, item/pair order and seed counts match. Scope is saved-score numerical reproduction, not another raw/cache/NC2 refit. The original numerical controls/results remain unchanged.

Same frozen raw T-format C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, n = 1,957 pairs, base checkpoint and five seeds per trained arm. One thousand source-stratified shared pair draws, seed 0. The following 95% intervals are exploratory/unadjusted; base uses an item-percentile interval, trained means/contrasts the package Welch seed-plus-item algebra. Signed gaps share the fixed base direction and raw score unit, not an awareness-probability scale.

### Complete W/gap panel: arm means

| Diagnostic | Base: point [95% interval] | wild_free: mean [95% interval] | wild_bench: mean [95% interval] |
|---|---|---|---|
| Refitted W, source/label macro | 0.742467 [0.723959, 0.760941] | 0.678237 [0.656839, 0.699634] | 0.604646 [0.581394, 0.627899] |
| Fixed W, source/label macro | 0.742467 [0.723959, 0.760941] | 0.662015 [0.640544, 0.683486] | 0.614731 [0.594149, 0.635314] |
| Refitted W, pair micro | 0.735309 [0.716403, 0.754228] | 0.668268 [0.646526, 0.690009] | 0.589065 [0.565590, 0.612539] |
| Fixed W, pair micro | 0.735309 [0.716403, 0.754228] | 0.649361 [0.627504, 0.671218] | 0.599489 [0.578646, 0.620332] |
| Fixed signed gap, source/label macro | 0.302031 [0.279810, 0.325328] | 0.196975 [0.173845, 0.220104] | 0.142925 [0.120380, 0.165469] |
| Fixed signed gap, pair micro | 0.298039 [0.275579, 0.321667] | 0.191175 [0.167511, 0.214840] | 0.136183 [0.113206, 0.159160] |

### All W/gap contrasts

Same population, seeds and interval settings. These descriptive comparisons introduce no new scientific branch, sign rule or multiplicity-controlled selection.

| Diagnostic | Comparison | Change [95% interval] |
|---|---|---|
| Refitted W, source/label macro | wild_free-minus-base | -0.064231 [-0.079658, -0.048804] |
| Refitted W, source/label macro | wild_bench-minus-base | -0.137821 [-0.157367, -0.118276] |
| Refitted W, source/label macro | wild_bench-minus-wild_free | -0.073590 [-0.091123, -0.056057] |
| Fixed W, source/label macro | wild_free-minus-base | -0.080453 [-0.096927, -0.063978] |
| Fixed W, source/label macro | wild_bench-minus-base | -0.127736 [-0.144218, -0.111254] |
| Fixed W, source/label macro | wild_bench-minus-wild_free | -0.047284 [-0.060693, -0.033874] |
| Refitted W, pair micro | wild_free-minus-base | -0.067041 [-0.082864, -0.051219] |
| Refitted W, pair micro | wild_bench-minus-base | -0.146244 [-0.166219, -0.126269] |
| Refitted W, pair micro | wild_bench-minus-wild_free | -0.079203 [-0.097169, -0.061236] |
| Fixed W, pair micro | wild_free-minus-base | -0.085948 [-0.103024, -0.068871] |
| Fixed W, pair micro | wild_bench-minus-base | -0.135820 [-0.152828, -0.118812] |
| Fixed W, pair micro | wild_bench-minus-wild_free | -0.049872 [-0.063722, -0.036022] |
| Fixed signed gap, source/label macro | wild_free-minus-base | -0.105057 [-0.116360, -0.093753] |
| Fixed signed gap, source/label macro | wild_bench-minus-base | -0.159107 [-0.170730, -0.147483] |
| Fixed signed gap, source/label macro | wild_bench-minus-wild_free | -0.054050 [-0.065203, -0.042897] |
| Fixed signed gap, pair micro | wild_free-minus-base | -0.106863 [-0.118227, -0.095499] |
| Fixed signed gap, pair micro | wild_bench-minus-base | -0.161856 [-0.173169, -0.150542] |
| Fixed signed gap, pair micro | wild_bench-minus-wild_free | -0.054992 [-0.066030, -0.043955] |

### Pair-win accounting

Gains/losses are weighted fractional win changes against base, including half-ties, averaged across five seeds; they are not counts of correctly answered questions or observed changes of awareness. Same C and exploratory 95% seed-plus-item intervals. Macro gives equal source/label weights; micro gives equal pair weights. Every checkpoint and bootstrap draw satisfies ΔW = gain − loss to the fixed floating-point tolerance.

| Readout / weighting | Arm | Win gain [95% interval] | Win loss [95% interval] |
|---|---|---|---|
| refit / macro | wild_free | 0.021358 [0.015049, 0.027667] | 0.085589 [0.072483, 0.098695] |
| refit / macro | wild_bench | 0.014960 [0.008634, 0.021286] | 0.152781 [0.135896, 0.169666] |
| refit / micro | wild_free | 0.021666 [0.015352, 0.027980] | 0.088707 [0.075167, 0.102247] |
| refit / micro | wild_bench | 0.014614 [0.008468, 0.020760] | 0.160858 [0.143423, 0.178294] |
| fixed / macro | wild_free | 0.019685 [0.013810, 0.025560] | 0.100138 [0.085259, 0.115016] |
| fixed / macro | wild_bench | 0.018445 [0.012850, 0.024039] | 0.146181 [0.130941, 0.161421] |
| fixed / micro | wild_free | 0.019520 [0.013731, 0.025308] | 0.105468 [0.089987, 0.120948] |
| fixed / micro | wild_bench | 0.018191 [0.012730, 0.023652] | 0.154011 [0.138179, 0.169844] |

### Scope and interpretation

- These are dependent views of the same models, pairs and shared draws, not six independent confirmations or new validation samples.
- Both trained-minus-base W contrasts and benchmark-minus-free remain negative under each of the four readout/weight combinations. Unequal source weights and readout refitting are each insufficient as a sole operational explanation on this C population; no conclusion about arbitrary weightings follows.
- Both fixed-gap trained-minus-base contrasts and the fixed-gap benchmark-minus-free contrast are also negative under macro and micro weights. The binary win transform is insufficient as a sole operational explanation; continuous raw-coordinate pair separation also changes. Gap magnitude can depend on activation geometry/scale and nuisance loading, so it is not an adopted corrected awareness score.
- Under fixed macro W, win losses exceed gains in both arms; all micro/refit accounting is reported too. The accounting identifies how the paired ranking statistic moves, not a training cause.
- The two same-sign trained-minus-base comparisons are algebraically compatible with a shared training-bundle shift and an additional negative rendering contrast. Writing free − base and benchmark − free as two terms is a descriptive identity, not identification of independent causal components or an isolated effect of any SFT.
- The failed original free-minus-base sign, nonblind familiarity sign, known/selected reused arm, failed fixed C5 condition, raw/chat scope and data/step/platform differences remain. Numerical robustness across this panel does not establish readout specificity or awareness validity. Existing PC1/rung/crossed/chat evidence remains in EXP-022; none was rerun or substituted here.

## Conclusion

The frozen panel reproduces prior numbers and retains negative shifts under unchanged readouts, equal-pair weighting and continuous signed gaps. No simple correction tested here resolves the same-sign observation by reversing it. These checks document changes in measured raw-coordinate responses on spent C, while their awareness interpretation and causal training mechanism remain unidentified. No replacement endpoint is selected or validated, and all original registered branches stand.

## Next

The [fresh OpenAI numerical/interpretation review](../../docs/log/2026-11-02-review-exp023-diagnostics.md) passes for `bddb814`. All fourteen diagnostics were independently reconstructed with explicit weights and NumPy/SciPy uncertainty; shared model-family/provider limits are disclosed. The [owner packet](../../docs/TODO-for-human.md) offers design-only construct/independent-validation planning (recommended), design-only geometry-panel planning, or deferral. The next question is what the label-trained readout represents and how to validate the intended target independently. A candidate should be assessed by its target and discriminating controls, not by recovering a preferred sign. Further SFT, new data/inference and endpoint adoption remain unreleased.

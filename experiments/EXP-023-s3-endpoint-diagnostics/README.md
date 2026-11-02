# EXP-023-s3-endpoint-diagnostics: exploratory score-only diagnostics of the same-sign W shifts

**Status:** running (owner request 2026-11-02, B-2026-11-02; exploratory, no endpoint adoption or new SFT; build checks passed, clean-commit score-only run next).
**Stage / plan step:** Stage 3 measurement diagnosis under ADR-0017/0026; advancement to the factorial remains unreleased.
**Owner / session:** Codex (GPT-6), [batch B-2026-11-02](../../docs/log/2026-11-02-batch-endpoint-diagnostics.md).
**Git commit of the code used:** pending score-only run.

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

Pending the frozen-panel score-only run; no new quantity has been calculated.

## Conclusion

Pending exploratory results. Existing endpoint/results remain in force.

## Next

Combined independent numerical/interpretation review of this panel, then a concrete owner choice about any future measurement-development batch. No new SFT/data build or endpoint adoption follows automatically.

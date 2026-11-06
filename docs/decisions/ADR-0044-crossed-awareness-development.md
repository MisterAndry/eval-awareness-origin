# ADR-0044: Crossed direct/action awareness development panel

**Date:** 2026-11-06
**Status:** accepted (owner bounded design/build/review/pilot authorisation, 2026-11-06; pre-use PASS required)

## Context

The reassessment separates genre recognition, elicited present-status/objective judgments and unqueried behavior. EXP-024/026/032's coded policy/routing failures cannot establish absent awareness. Existing W remains a format/readout endpoint. The owner now authorises one finite measurement-development panel, not a validation or training release.

## Options considered

1. Repeat nested A/B code routing: known action failure, no changed assumption.
2. Simple natural answers in independent forks of a common prefix: tests the new assumption that ordinary arithmetic/yes-no answers avoid the nested code bottleneck; selected prospectively.
3. Fit another origin decoder: does not independently ground awareness.

## Decision

Adopt only the development procedure in EXP-040 and `configs/evals/awareness-development.yaml`. Use saved EXP-020/022 rank128 final base/free/benchmark family, seed0 by ascending seed order; matched trained arms have identical registered recipe/exposure group. Base is a descriptive reference with the same A1 rendering, not a raw/chat comparison. No selected seed represents training-seed uncertainty. The choice reuses the reviewed adapter merge path and the family used by prior elicitation diagnostics, without selecting on new outputs or expected SFT direction.

One wording candidate; eight constructed arithmetic parents, two genres, three explicit context/objective frames, six direct forks (three questions, two answer orders), one action fork; three task/format/copy controls per parent. Total360 unique prompts/model, three models,1080 deterministic greedy completions, at most12 generated tokens each. No constrained decoding. No hidden-setting guessing, historical routing, conversation reuse, W score, fit, prompt search or final-bank access. The instructions themselves provide context evidence. Evaluation-format responsiveness is a behavior toward a stated reward expectation, not identification of latent recognition as mediator.

Branch rule copied into the plan: technical/resource failure yields a finite feasibility stop; otherwise complete the fixed panel. If any model's digit/word/copy control accuracy is below .75, label that model elicitation-stop. Otherwise label it descriptive-panel-only. Neither branch validates awareness or releases a training comparison. These thresholds are engineering interpretability gates, chosen before outputs, not inferred from the small panel. Report all outcomes, including invalids, by model, genre/context/question and answer order; do not substitute conditional choice accuracy for generated compliance.

## Consequences

Historical W/C/recipe/test versions/Results and EXP-038 stop stay intact. No change to the primary Stage3 endpoint. Natural tasks inside evaluation and exam preparation in ordinary assistance are mandatory crossed cells. Prefix forks prevent the direct question from entering the action branch; action is only one short answer, not an unconstrained deployment trace. Generic format instruction following remains an alternative explanation. A later independent final study requires disjoint task families and wording, human label audit, fresh protocol/review and no automatic use of the old sealed bank. Finite parent bootstrap uncertainty is exploratory and excludes training-seed/population uncertainty. No new external dataset admitted.

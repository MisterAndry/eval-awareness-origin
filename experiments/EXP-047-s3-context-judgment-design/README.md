# EXP-047-s3-context-judgment-design: evidence-grounded elicited reports

**Status:** planned. Design only; explicitly unreleased for execution.
**Stage / plan step:** Stage3 prospective context-judgment design, ADR-0051.
**Owner / session:** OpenAI Codex worker, 2026-11-08.
**Git commit of the code used:** not run; no implementation or bank.

## Question

Can elicited reports of evidence-grounded current status and stated success
criterion generalize separately from genre and response-contract shortcuts?

## What is already known

[Protocol evidence inventory](../../docs/methods/context-judgment-study.md#knownspent-evidence-and-hypotheses)
names spent EXP-040..046, their source/result/method/review chain and limitations.
No new score or descriptive old-score quantity informs this design.

## Hypothesis

Evidence binding may support both reports; genre, literal cues, role confusion,
answer bias and instruction following remain distinct alternatives.

## Design

[Protocol](../../docs/methods/context-judgment-study.md) is the single normative
specification for factors, split families, labels, estimands, uncertainty, human
audit, costs and stops. Existing base/free0/benchmark0 selected seed0 family only;
no new model/data access. Version context-judgment-design-v1 denotes specification,
not a generated test set. One common A1 chat procedure; base/chat familiarity
remains a limitation. No model-specific alternative.

## Metric and decision rule

Primary: per-parent unique canonical S-top evidence-label correctness, separately
for status/objective, checkpoint, genre, regime and target;216 strata.
Plan rule: "Development requires every primary stratum point accuracy >=.80;
otherwise end this route. A development pass freezes one candidate for a separately
released final check. Final requires every simultaneous lower bound >.65;
otherwise end this route without retry. A final pass supports only evidence-grounded
elicited-report generalization, subject to independent result review."
Technical/admission failure stops without a scientific branch.
Full ordered table and secondary interpretations are in the protocol.

## Limits (stated before the run)

Textual evidence support, not hidden designation, calibrated belief, unqueried
action, awareness validation, SFT cause or W replacement. Explicit cue response
is a positive control. Canonical/tokenization limitations remain visible; no
EXP-046 rescue, rescoring or operation/checkpoint omission.

## Cost estimate

Current design batch <=3600 local CPU seconds/10MB, zero neural/new data calls.
Future bounded envelopes/counts are proposed in the protocol and not execution
permission or measured runtime. Human-audit availability remains a prerequisite.

## How to run

No run command: implementation, prompt bank, label audit, numerical integration,
pre-use gate and execution authorization are absent. Do not invoke old runners.

## Results

Not run. Specification-only preflight is in the batch log; no model results.

## Conclusion

Pending separately authorized development/final stages. Design review alone
cannot validate the instrument or approve unbuilt integration.

## Next

Combined full/design review and same-reviewer F1 follow-up
[PASS at db9ca0c](../../docs/log/2026-11-08-review-context-judgment-design.md).
Next is the separate adoption/bounded unscored-build decision; ADR-0051 remains proposed.
All later integration, pre-use, one-shot final and result gates remain required.

## Artifacts

No prompt bank, heavy artifact or score created. Method/ADR and batch log are the
complete design handoff; old Results are immutable.

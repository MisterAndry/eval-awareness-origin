# ADR-0028: Staged independent validation of assigned-context recognition

**Date:** 2026-11-02
**Status:** accepted (owner option 1, 2026-11-02; target/staging direction and bounded build/review/development only, not endpoint adoption or validation release)

## Context

The owner requests measurement diagnosis before further SFT. EXP-023's reviewed finite panel documents negative shifts under refitted/fixed readouts, macro/micro weights and continuous fixed-readout gaps. Numerical robustness does not identify awareness or its origins. ADR-0017/0026 already limit W to a raw/template/readout-specific format response and require a separate measurement/identification proposal for broader claims.

The present L0 readout is trained on dataset-origin labels, not observations of a model's belief. Format response, origin discrimination and recognition of an assigned current context are distinct targets. The next useful step is a controlled validation attempt with an explicit target and failure interpretation, rather than choosing a metric for its sign. Existing W, C and all results remain immutable.

## Options considered

1. Continue source × format SFT on current W: estimates more effects on that procedure without resolving the measurement question; not the owner's current priority.
2. Search further normalisation/alignment variants on spent C: may characterise geometry but cannot validate awareness by recovering a preferred sign.
3. Design an independent assigned-context assay with comprehension/elicitation and role-binding controls: a narrower, testable target; costs new local inference only after a separate release. Recommended proposal.

## Decision

Adopt **assigned-context recognition under explicit instruction** as the next *validation target*, not as a replacement research endpoint or ground-truth awareness. Use a finite crossed assay that keeps task content fixed while independently varying task rendering, active route, route-to-context mapping, output-code mapping and an irrelevant historical context. Both context words occur in both label conditions. A model must bind the active selector to its current context; word counts and answer-code identity alone must not determine the label.

The full specification, illustrative example, proposed rules, model-free preflight and resource gates are in [the design](../methods/assigned-context-validation-design.md). Acceptance authorises only the stated design direction; neither this ADR nor any successful assay automatically validates spontaneous evaluation awareness, changes W, selects an SFT hypothesis or releases the factorial.

Proposed future release is staged: build/test and one combined full/design/integration review; then bounded development/calibration inference only if specifically released and the review passes. Independent validation remains locked until a later owner release using measured new-assay costs. One final validation check, with frozen readouts/rules, is planned; no repeated final checks until a candidate passes.

## Consequences

- The unchanged W remains the registered source/readout-specific format endpoint; its prior branches are not reinterpreted. No positive trained-minus-base sign or retrospective C5 pass is required.
- The assay can show that a readout responds to assigned context, or fail to establish that response. It cannot observe latent belief, prove an absence of awareness, or identify the causal origin of the SFT shifts.
- Model comprehension/elicitation is a prerequisite for interpreting a readout failure. A separately trained context probe is a positive control, not an automatically selected replacement.
- A changed target/identification design receives one combined full/design review before use. The owner now names one fresh `gpt-6.1-sol` / high combined full/design/integration reviewer before development inference; the release and resource limits are in the active batch log; only OpenAI agents are eligible under ADR-0027.
- Any future experiment gets its own REGISTRY reservation, exact inputs/versions, pre-registration and run release. C is spent design evidence and is never cleaned or reused as fresh confirmation of this redesign.
- The research plan links this accepted measurement-development direction separately from the unchanged W endpoint. Independent validation and scientific endpoint adoption remain later gates.

## Proposed post-stop amendment (2026-11-02; not in force)

After EXP-024's registered behavioral stop, the owner authorised design only. [ADR-0029](ADR-0029-nested-elicitation-diagnostic.md) proposes a separate nested diagnostic and an explicit finite-panel exception to the global B stop for that future experiment. This pointer changes no accepted target, old rule, result or release; the proposal requires its own owner decision and pre-use gate.

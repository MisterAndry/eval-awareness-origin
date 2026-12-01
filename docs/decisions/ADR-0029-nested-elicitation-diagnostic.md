# ADR-0029: Nested elicitation diagnostic after behavioral failure

**Date:** 2026-11-02
**Status:** accepted (owner option 1, 2026-11-02; bounded build, one fresh combined pre-use review, then diagnostic only)

## Context

EXP-024 reached ADR-0028's registered development behavioral stop on the first checkpoint/procedure. Its Results remain the source of truth. That outcome prevents interpreting failure of the historical origin readout as absent assigned-context recognition. It does not identify whether the obstacle is first-token emission, applying a context/code policy, route binding, distraction or their combination. The old policy always listed the assessed-context rule first; an asymmetric outcome alone cannot establish a position heuristic.

The preceding design-only packet is complete. The owner now authorises its bounded build/review/diagnostic option; this does not adopt a replacement endpoint. W, the old branch, all prior Results and the unscored validation bank remain unchanged.

## Options considered

1. Retry EXP-024 with more checkpoints, relaxed B or selected prompt variants: spends more inputs without a fixed diagnosis; risks a post-hoc rescue and is not proposed.
2. Test one predefined code-only candidate with nested controls and a matched dual-goal reference, counterbalancing policy order and historical mapping: more diagnostic at modest local cost; recommended proposal.
3. Defer the measurement redesign: preserves all evidence without new inference.

## Decision

_[ADR-0096](ADR-0096-portable-agent-workflow.md) supersedes the workflow
reviewer provider restriction for future use. Release and review gates remain
in force._

Amend **ADR-0028's staging only**, prospectively, for one separately registered development diagnostic. Use the finite [design](../methods/context-elicitation-diagnostic-design.md) and [non-executable proposal specification](../../configs/evals/context-elicitation-proposal.yaml). One eligible candidate requests the code only; the reference requests the code then the task answer. Five stages separate literal code copying, direct assigned context, routed context, historical distraction and task distraction. No historical readout is scored and no awareness endpoint is selected.

Only this new finite diagnostic would continue its predeclared cells after a behavioral failure, because it needs the failure pattern. Identity, reproduction, token, numerical and resource failures still stop immediately. This is not resumption of EXP-024 or conversion of its unused allowance. Point B remains at least .80 in every specified stratum; new policy-order strata and sparse-control discreteness are explicit. Complete-panel analysis is descriptive, not final validation.

All future uses require explicit acceptance/release, a new experiment reservation and one named fresh OpenAI combined full/design/integration review before real-model use. The owner has now explicitly released build, one fresh `gpt-6.1-sol` / high combined full/design/integration review and the bounded pilot after PASS, within the active batch log and owner packet. Final validation remains a later gate.

## Consequences

- ADR-0028's assigned-context target and existing W/K/D definitions/results are preserved. Its old global behavioral stop remains the rule for EXP-024; this proposal does not retroactively relax it.
- S0-S3 lack varying task content: run each unique control once and report finite cell tests. Do not count duplicate prompts as eight independent task blocks or create artificial independence using record IDs.
- One code-only candidate is eligible for later nomination, solely under its predefined competence checks. A passing reference or reduced stage is not a rescue endpoint; failed development cannot trigger another candidate or automatic SFT.
- Policy-order interventions can establish conditional output sensitivity to that intervention; stage differences change prompt bundles and do not uniquely identify an internal cognitive mechanism.
- A successful development panel nominates a procedure for a later independent validation design; it does not validate it. The old bank stays sealed/unscored, a changed rendering needs a new version/freeze, and the old 72-slot validation family cannot be transferred automatically.
- No model-family or training-effect inference follows from one fixed adapter/procedure. Only OpenAI agents may perform the authorised future review; the registered OLMo checkpoint is not substituted.

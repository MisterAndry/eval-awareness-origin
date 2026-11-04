# ADR-0040: Prompt-path training intervention design

**Date:** 2026-11-03
**Status:** accepted (2026-11-04; full caches and training direction; measured execution gated by ADR-0041)

## Context

The owner selected causal training design after the Astra assessment, not response reassignment or a training release. Existing direction controls establish conditional parameter dependence, not why training produces that direction. The [design packet](../methods/prompt-path-training-design.md) records the scientific contrast, evidence, accounting, precision and finite feasibility gates.

## Options considered

1. Original versus fixed reassigned responses. Identifies the total reassignment-policy effect, bundling broken alignment, task difficulty and optimization. Matching marginal tokens and steps cannot identify a semantic-alignment component. Rejected for this question.
2. Same training sequences with or without the prompt-to-assistant attention path. Selected bounded alternative: tests the contribution of access to prompt content during training while preserving targets and update opportunities. Difficulty and gradients remain treatment mediators; no isolated semantic mechanism follows.

## Decision

Propose only option 2, with the single contrast and stops in the packet. This changes the training attention graph and thus requires a separate versioned recipe extension/config and new EXP before implementation/use. Neither existing recipe file is edited. Historical arms cannot be reused as controls. W, its orientation/procedure, C and old Results stay fixed. This is a proposal for a scoped training mechanism, not adoption of an awareness endpoint or change to the source × format factorial.

## Consequences

The research plan links this proposal separately. No executable config or EXP is created during this design-only pass: exact graph integration, precision and resources remain unconfirmed. Before a later build, reserve the new EXP in REGISTRY, freeze a dataclass-validated config for both graph states, record explicit adoption of this consequential graph change and a finite compute envelope, and review the numerical/training integration before use. The present independent gate can approve the design assessment only; it cannot certify unwritten code or release training. No fallback candidate search follows a failed feasibility gate.

## Build adoption — 2026-11-04

The owner chooses full-layer/both-position new caches and says to start. Adopt the reviewed graph for the finite engineering build in the active batch log, with EXP-036 engineering smoke reserved first. Both historical recipes and results remain frozen; a separate graph config governs the extension. This is no acceptance of unknown precision risk or hundreds of machine hours: new numerical integration retains its fresh Sol/high gate, actual-model smoke and measured training retain their resource/access/pre-registration conditions and finite release. No scientific score follows automatically from building.

## Training/precision adoption — 2026-11-04

After the explicit flush/training-start instruction, the owner accepts ADR-0041 option 1
from TODO. The graph direction now has a finite measured scope and prospective fixed-pair
precision-risk policy. Retain all engineering/resource/comparability and fresh decisive
pre-use gates; no primary score follows before those pass. This does not change the two
historical recipes, W/orientation/C or Results, and requires no duplicate owner release.

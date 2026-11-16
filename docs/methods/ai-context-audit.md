# AI roles for context-judgment audit

[ADR-0052](../decisions/ADR-0052-ai-context-audit-roles.md) records the owner's
replacement of human authorship and reading with AI roles. This procedure
describes the development rollout and the prospective final implementation.
Actual final material waits for a fresh pre-use design/integration review.

## Development reading and adjudication

Use the immutable development bank, never a rerender. Select every one of the
216 grammar/regime/target-pair/order patterns under the deterministic rule in
the [rollout batch](../log/2026-11-16-batch-ai-reader-rollout.md). Preserve text,
input hashes and opaque item IDs. Cover all eight task parents. Mechanical
code-map and full factorial checks remain the exhaustive build audit.

Use two separate GPT Luna/high reader contexts per item. Readers see only the
rendered text, the semantic response labels and audit instructions. They receive
no target labels, factor metadata, parser source, prior reader answers or
model-under-test scores. Parallel contexts have disjoint write paths. Within
a fixed batch, repeated visible structures can inform later answers. A fresh
context is a procedural separation, not independent model-family validation.

Request both semantic labels, verbatim evidence, authority/reference/revision
reasoning, ambiguity/coherence flags and the embedded task answer as an auxiliary
rendering check. A missing reference, intended equal-authority conflict or
unsupported quoted request can legitimately warrant unknown. A reader's flag
does not itself establish a defect. The coordinator checks every flag and label
discrepancy against the actual text and registered semantics and logs the ruling.
Preserve original model answers even if the coordinator overrules one.

If Luna is weak, use the owner-authorized Terra fallback on the same flagged
texts without exposing Luna answers or gold. Define the exact packet before
that reader sees it. The rollout batch bounds tasks and forbids reruns or text
repairs to obtain passing answers. A full AI audit report retains raw Luna
accuracy, evidence checks, inter-reader disagreement, flags, fallback outputs,
adjudication and unresolved items. It can only pass with zero unresolved items.
Accuracy on these known development examples is descriptive; no sampling CI,
human validity or awareness claim follows.

## Prospective final role separation

Assign a fresh Luna author context the abstract FACT SPEC, immutable domains,
counts and semantics, excluding development wording and model outputs. The
author creates two disjoint final grammars only after its procedure is frozen
and reviewed. Preserve exact authored text and hashes. Independently validate
that a grammar can express all target pairs, especially ordinary assistance
with a definite success criterion, missing reference and equal-authority conflict.
No text adaptation after model results.

A custodian process implements access control, storage and seal. It instantiates
the registered seed1001 and 256 parents under the frozen domains, independently
checks task solutions, exact/near stems and grammar disjointness and keeps final
content outside the development worker's access. A Luna custodian task may
inspect assigned material for semantic/disjointness concerns. The process must
enforce file access and digest sealing; an LLM's statement does not provide
filesystem isolation or an administrator signature.

Two distinct fresh Luna reader contexts label both judgments and identify
evidence for every one of 216 unique final semantic patterns and inspect every
one of 256 task parents. They see neither latent labels, model outputs nor
another reader response. Terra fallback, exact disagreement resolution, finite
batching/token budgets and stop criteria must be frozen before final reading.
The custodian adjudicates under the registered semantics before sealing and
exposes only aggregate identity/audit evidence to the development worker.

## Final receipt and admission work still required

The implementation must introduce an explicit AI-role receipt with model, effort,
provider/family and backend-attestation limits, role/context identifiers, exact
input/output hashes, coverage, all discrepancies and their resolution digests,
zero unresolved disputes, bank and parent-inventory digests and sealing time.
It must distinguish a model label from an independently computed FACT SPEC label.
Update the later caller schema and signed custody envelope under reviewed
versioned bindings; never relabel an old human receipt.

A successful development rollout alone cannot certify final disjointness,
authorship, custody or generalization. The separate final author/custodian
procedure, its finite resource limits and new receipt consumer require independent
review before any final-bank construction or scoring. Existing canonical S/S_end,
model pins, counts, thresholds, no-retry and one-shot final rules continue.

## Versioned final implementation supplement

The prospective [v2 contract](ai-context-audit-v2.md) supplies concrete packets,
coverage, bounds, custody and the aggregate receipt consumer without changing
this historical procedure or v1 bindings. Its gate and limitations apply before
final material; it is not a scientific execution release.

# ADR-0052: AI authorship and reading for context-judgment audit

**Date:** 2026-11-16
**Status:** accepted (explicit owner delegation, 2026-11-16; final use requires reviewed implementation)

## Context

The owner will recruit no humans and now explicitly delegates all previously
human work to GPT Luna after the development pilot. ADR-0051's original human
authorship and two-reader requirement cannot be met. The
[rollout batch](../log/2026-11-16-batch-ai-reader-rollout.md) fixes the immediately
authorized complete development audit. Pilot evidence is spent development
and does not establish population-level audit reliability.

## Options considered

1. Retain the human condition and stop the route, preserving its original gate.
2. Replace the human semantic audit and authorship with separated AI roles,
   disclosing provider/family dependence and retaining mechanical and custody
   controls. Chosen explicitly by the owner.
3. Treat the old human receipt as fulfilled by an AI run without recording the
   change. Rejected because it misstates what was checked.

## Decision

Adopt AI authorship and AI text reading as the intended replacement for the
human roles in this route. Use GPT Luna as the author/reader model, with the
owner-authorized GPT Terra fallback only under recorded failure rules.
Two independent reader contexts must see rendered text without latent labels,
model-under-test outputs or each other's responses. The coordinator checks
all labels, exact evidence and discrepancies. Record model/effort, input and
output hashes, role overlap and every unresolved issue. The new procedure
certifies agreement with supplied-record semantics by these AI readers only.

## Consequences

Existing development-only material can be fully audited now under the finite
batch. Actual independent final authoring and custodian implementation require a
prospectively frozen procedure, separate fresh OpenAI design/integration review,
and an updated receipt schema before any final material is created or admitted.
A separate author context may see abstract FACT SPEC/domains but no development
wording/model outputs. A custodian process controls restricted final storage;
an LLM statement alone cannot enforce access or seal a file. Reader tasks see
only their assigned text. The development worker sees final aggregate identities
and audit receipts only.

The old ADR-0051 record, pinned method, config and build receipts remain historical
bindings. They cannot be presented as implemented AI-role support. The research
plan links this amendment and the [AI procedure](../methods/ai-context-audit.md)
describes the role boundaries. Checkpoint identities, canonical S/S_end, sample sizes,
thresholds, one-shot final, and resource/release gates retain their definitions.
Full final use waits for the changed procedure and software to be reviewed.

# ADR-0060: Select Sol/medium for the EXP-047 fallback role

**Date:** 2026-11-18
**Status:** accepted (owner selected GPT-6.2 Sol, medium reasoning)

## Context

The [ADR-0059 execution](../log/2026-11-18-exp047-assembly-recovery-audit-stop.md)
passed mechanical assembly and both reader tracks. Its first Terra/medium
fallback packet hit the evidence/semantics guard. The [actual-outcome review](../log/2026-11-18-review-exp047-assembly-recovery-audit-stop.md)
confirmed the stop. The audit-exposed candidate is terminal. The owner asks
for GPT-6.2 Sol/medium to perform the fallback role prospectively.

## Decision

Install one isolated versioned route. Sol 6.2/medium performs only the
same blind fallback role that previously used Terra/medium. Keep the legacy
`terra` field as the receipt's role key and verify the exact model and effort
against the reviewed route at transport, seal, development and final replay.
Do not change its packet, evidence and label acceptance, frozen fallback
union, per-item attempt count, custodian review, or stop rules. Two reader
tracks and the custodian still request Luna/high. The author still requests
Sol 6.2/low with the ordered ADR-0057 candidate and preselection rules.
The shared requested model across author, fallback, and Sol/high reviewers
limits model diversity. They use different efforts and isolated contexts.
Actual service context, backend, and effective effort remain unattested.

Use fresh exclusive material and release locations. Run one newly authored
candidate through one audit. Keep the prior 1800 local CPU seconds,48 hours,
40MB outputs,5436817984 sealed-input bytes, 3MB/context and129MB combined
startup storage. Preserve all role tokens and call ceilings. Engineering
<=1800 CPU seconds/40MB. One fresh independent Sol/high pre-use and a
separate Sol/high actual-outcome reviewer, each64000/8000 reported tokens,
300CPU seconds and20MB. Both require the observed mandatory read-only
verification before PASS. Prepared exact requests retain their client
snapshots. No raw previous author, bank, audit responses, data or credentials
sent to reviewers. Use the existing local official subscription transport.

Retain all scientific endpoints, thresholds, seeds, recipes and original
resource/smoke/development/conditional one-shot final rules. Run the one
registered chain following exact independent pre-use PASS. Stop at a failed
gate, preserve the receipt and obtain the different actual-outcome review.
Do not restart a spent audit or change the frozen bank. No paid API,
downloads, remote science, SFT or EXP-038.

## Consequences

Historical attempts, role profiles and reviews remain immutable. A new
model's agreement cannot waive evidence, sufficiency, or independent
custodian checks. A change of requested fallback model supplies no evidence
that the original concerns were correct or that a future audit will pass.

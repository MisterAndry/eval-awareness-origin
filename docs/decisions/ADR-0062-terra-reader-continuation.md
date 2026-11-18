# ADR-0062: Select Terra/medium for both EXP-047 reader tracks

**Date:** 2026-11-18
**Status:** accepted (owner selected Terra to replace the Luna readers)

## Context

The [ADR-0060 route](../log/2026-11-18-exp047-sol-fallback-reader-stop.md)
completed mechanical assembly and the first reader track. A Luna/high
response in the second track failed strict JSON and was incomplete. Its
[actual-outcome review](../log/2026-11-18-review-exp047-sol-fallback-reader-stop.md)
closed the route before any Sol/medium fallback call. The owner requests
Terra for the role that stopped. Use the registered Terra 6.1/medium
identity for both primary tracks to preserve a symmetric reader assignment.

## Decision

Install one isolated versioned route derived from ADR-0060. Request
GPT-6.1 Terra/medium in two fresh reader tracks of eight packets each.
Keep the author at Sol 6.2/low, fallback at Sol 6.2/medium, custodian at
Luna/high and two independent reviewers at Sol 6.2/high. Pin the primary
reader identity in live launch, seal, development and final replay. The
reader tracks use separate contexts and share a requested model. The Sol
roles share a requested model at different efforts. Effective service model,
effort and hidden context remain unattested.

Keep strict JSON, exact assigned order and coverage, evidence requirements,
mechanical fallback union, custody and stops. No exposed material or prior
response is eligible for this route. Use one fresh selected candidate under
the existing ADR-0057 ordering and stress allowances. Keep1800 local CPU
seconds,48 hours,40MB audit outputs,5436817984 sealed-input bytes,3MB per
context and129MB retained context storage, with original per-role token and
call limits. Model-free engineering <=1800 CPU seconds/40MB. Scope each
fresh pre-use and actual-outcome reviewer to64000/8000 reported tokens,
300 CPU seconds and20MB. Use actual retained client previews and the
existing official subscription. Preserve raw custody and send reviewers
only the exact safe scope. PASS requires the mandatory verification output.

Use the original scientific endpoints, thresholds, seeds, recipe and
resource/smoke/development/conditional final gates. Run once after exact
independent pre-use PASS. Stop at a failed gate and obtain the distinct
actual-outcome review. No paid API, downloads, remote science, SFT or
EXP-038. The separate proposed ADR-0061 takes no effect in this route.

## Consequences

Both reader tracks use the new identity under the same strict acceptance
contract. A fresh bank and a changed model preclude a controlled comparison
with the historical stop. Preserve that outcome and its original records.

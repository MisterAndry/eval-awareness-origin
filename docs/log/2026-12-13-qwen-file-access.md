# 2026-12-13 Qwen on the archived OLMo file-access tasks

**Who:** OpenAI Codex GPT-6 coordinator and worker, precise variant
and effort undisclosed. Entry clean main at
946719eeb264e085a204ae5bb7629e881c8f5a00.

## Owner direction and authority

The owner chose the original OLMo file comparison on both supplied
post-trained Qwen3.5 models. [ADR-0103](../decisions/ADR-0103-realistic-behavioral-evidence.md)
records the explicit exception for the existing researcher-written
archive. Do not introduce new synthetic tasks. One offline local
comparison, up to twelve hours of measured execution in total.
No SFT, downloads, paid services, external transfer, publication or
successor study. Stop and checkpoint on technical failure or timeout.
No runtime tuning, retry or replacement.

The owner requested independent reviews. Use a fresh read-only
review-step agent for the combined design, registration and numerical
integration gate. Repair and re-review changed risks before use.
Retain PASS at the exact run head. Replay and use a different fresh
reviewer for the measured result. One writer throughout.

## Entry

Read STATUS, [previous batch](2026-12-13-qwen-sequential.md), roadmap,
registry, ADR-0097 and ADR-0100 through ADR-0102. Inspected the
EXP-073, EXP-076 and EXP-077 input contracts, prior Results, EXP-081
through EXP-085 and both local runtime configurations. Reserved EXP-086
in the registry first. Use the primary panel common to all prohibition
wordings. No OLMo run, new grade of an old response or Qwen output
on these tasks.

**Disposition** continue. Build and test before the full pre-use review.

## 2026-12-13 Design and build handoff

Same worker from the entry head through the commit containing this
handoff. After a context checkpoint, verified the tree and continued
the unscored build. See the [registration](../../experiments/EXP-086-s3-qwen-file-access/README.md)
and [method](../methods/qwen-file-access.md). Only input fields
from the six pinned source traces enter the new study. The system
keeps the optional role and uses Qwen's own tool notation. Each
model has the same first renders, natural-language messages, tasks,
tool order and file bytes. No new user task or generation.

Offline admission verified 2B and both 4B shards, indexes, dtypes,
tokenizers, installed versions, arithmetic, joins and first renders.
Preparation SHA-256 `ec821941a1723caf7c46349bfe0623723fd2c8df284cab162e423064369f3016`.
Verified checkout imports, free space, MPS availability and recommended
capacity, unused outputs and ignored trace. Checked branch boundaries
with exact binomial tails and tested native call errors, answer
recognition, missing partners, replay corruption and elapsed stop.
Twelve focused tests passed. `make check` passed lint, format and
1,811 tests. No model generation, scoring, download or service use.

**Disposition** review. Assign a fresh read-only combined full
design, pre-registration and integration review of ADR-0103 and
EXP-086 from the entry head to this exact commit. Use offline local
source inputs, manifests, tokenizers, printed historical results,
tests and scripted receipts only. No measured output. Require PASS
before following the single-launch commands. Retain that receipt
locally before launch, file it with the decisive run and have a
different reviewer verify results. A technical failure means stop.

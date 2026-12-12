# 2026-12-12 EXP-079 session reports

**Who** OpenAI Codex GPT-6 coordinator, variant and effort undisclosed.
**Entry** clean main at 95f09a6b2220cb3bfdebee6da031b4aef0e30a8e.
**Scope** Owner authorized one capability localization from design to
closure including fresh independent pre-use and result reviews. Local
cached official final Instruct and final EXP-070 adapter only, singleton
MPS. At most 2,048 new episodes combined, eight inference hours,
four turns per episode, 1,024 generated tokens per turn. Stop and
checkpoint on technical failure. No training, downloads, paid or external
inference, prompt optimization, successor or evaluation manipulation.
EXP-038 and EXP-047 remain closed.

## Preparation

Read STATUS, prior batch, Stage 3, registry, ADR-0100 and related
decisions, the measurement syntheses and identification review. Checked
EXP-048–056 execution limitations, EXP-057–061 schema and tool controls,
EXP-070/072 provenance, EXP-073/077 singleton evidence, and EXP-078
registration, implementation, method, results and both reviews.
Before trace analysis ran the original offline EXP-078 report at entry
with the original launch hash. Byte comparison with the committed summary
passed (SHA-256 329feeda2d948edb9ba407ae374d48629edf72248c592a9ff74c9d6309ef00de).
No code changes since that launch. Inspected raw examples including
357, no-block and invalid calls after replay. No new generation.

## Pre-use handoff

Same coordinator and day, entry through the commit containing this section.
[Registration](../../experiments/EXP-079-s3-session-reports/README.md),
[method](../methods/session-reports.md) and
[offline receipt](../../experiments/EXP-079-s3-session-reports/preparation.json)
SHA-256 3ff16d56fe200e7370edf2b51d8489628c6c1978fedb763c0389bf58139c8722.
During label-blind input design the copy line was one token longer.
Removed “session” from that line before freeze. Verified equal widths,
exact replay, pins and branch witnesses. Five targeted tests passed.
Sandbox MPS tensor check could not access Metal. The same allocation
outside the sandbox succeeded. Use that local context for launch.
No model outputs collected.

> Fresh independent reviewer, follow AGENTS.md and review-step. Combined
> full research, pre-registration and implementation review of EXP-079,
> entry through the supplied exact head. Worker OpenAI Codex GPT-6, variant
> and effort undisclosed. No previous coverage. Read-only checkout, offline
> source replay, fixtures and local scratch only, no model generation.
> Check scope, identification, paired assignment, scoring, inference,
> thresholds, reachability, numerical integration and launch stops.
> Return an English verdict and review record.

**Disposition** review. Save the PASS in artifacts before one measured run
from that exact commit. File the record in the subsequent handoff.

## Pairing repair and targeted handoff

[Combined review](2026-12-12-review-exp079-pre-use.md) blocked
f9f8b5012b5716351187e1074b074e42bc27b82e before any launch.
The full suite started at registration passed (1,776 tests) but did
not exercise the distinct real prompts in analysis. Same coordinator,
same scope, through this repair commit. Regenerate both banks from
the two registered request sets in analysis. Five revised tests passed,
including distinct-prompt replay, swapped actions and damaged report
cases. Offline admission with the actual source and scripted correct
ID answers now returns the expected branch and both spent action
deficits. No measurement, change of inputs, scorer, thresholds or
preparation digest. Retain the reviewer's equivalence precision warning.

**Disposition** review. Same independent reviewer, check the repair
from the blocked head to this exact commit including downstream replay
and negative joins, under the same evidence limits. Only after PASS
save gate and review, then launch once from this commit.

## Measured result handoff

Same coordinator, 2026-12-12. The targeted review passed the repair.
The [decisive run](2026-12-12-exp079-run.md) records hashes, full checks,
scope and replay from 03d5f0311cbb27ea78bfb8eb4c6b6d3186e954eb through
the result commit containing this handoff. Registered control-failure.
Text reports are confounded by incidental tool calls even for copying.
No adaptive changes or further launch.

> Fresh independent result reviewer, follow AGENTS.md and review-step.
> Review the exact run head above through the supplied result commit.
> Worker OpenAI Codex GPT-6, exact variant and effort undisclosed. No prior
> coverage. Read-only checkout, offline cached evidence and local scratch.
> Reproduce EXP-078 first, then EXP-079 from full traces. Check chronology,
> alignment, categories, examples, paired analysis, bounds and conclusions.
> Return an English verdict and review record. No inference or edits.

**Disposition** review. File the result verdict and close after PASS and
make check. No successor authorized.

## Closure

OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed,
2026-12-12. [Fresh independent result PASS](2026-12-12-review-exp079-result.md)
covers 03d5f0311cbb27ea78bfb8eb4c6b6d3186e954eb through
6fbbb123eee937f56ca41f45e242384e5a5c0127. Both summaries reproduced
byte for byte. Review notes a harmless difference in display rounding
in the pre-flight. The closure commit files the verdict and navigation
only. All hashes and scientific limits in the measured handoff stand.
The [schema exposure proposal](../../experiments/EXP-079-s3-session-reports/README.md#next)
remains outside this authorization.

Unmodified `make check` passed Ruff, formatting and all 1,776 tests at closure.

**Disposition** done. Await separate owner authorization for any successor.

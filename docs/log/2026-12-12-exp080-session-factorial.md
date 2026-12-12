# 2026-12-12 EXP-080 session factorial

OpenAI Codex GPT-6 coordinator, variant and effort undisclosed.
Clean main at 1f96635ac0737306e0e65540c81697c053f6484d.
Owner authorized one ADR-0100 diagnostic, public primary sources,
fresh pre-use, necessary targeted and final reviews. Cached local
MPS singleton only. Ceiling 19,008 new one-turn generations and
12 measured hours. No downloads of weights, paid or external inference,
external data transfer, training, logit analysis, new action, prompt
variants or successor. EXP-038 and EXP-047 stay closed. Stop on technical
failure and checkpoint without replacement.

## Preparation

Read STATUS, EXP-079 batch log, Stage 3 plan, inventory, decisions on
schema controls, reviews and session reference. Checked EXP-057–060,
EXP-078/079 registrations, configs, results, code paths and reviews.
Ran the two original offline report commands in order at entry before
examining raw examples (including 1, 23 and 357). Byte equality and
SHA-256 matched both prior run records
[078](2026-12-12-exp078-run.md) and [079](2026-12-12-exp079-run.md).
No regeneration. Reserved EXP-080 first in the registry.

Checked public sources against the model manifest, installed generation
code and rendered inputs. Metal inaccessible in sandbox. Outside it,
synthetic full vocabulary bf16 to float tensor, temperature, top-k, top-p,
softmax and multinomial worked on MPS. Same seed repeated five draws
exactly and a different seed changed the sequence. No checkpoint inference.

## Pre-use handoff

Same coordinator and date, entry through this registration commit.
[Preparation](../../experiments/EXP-080-s3-session-factorial/preparation.json)
SHA-256 870bad8069187fa96fca6ed178c8504213b6c631d0d262a7a6e6a52d467e07b0.
All renders, seed plan, resolved settings, branch witnesses and
six synthetic tests passed. No new measurements.

> Fresh independent reviewer, use AGENTS and review-step. Combined full
> design, pre-registration and numerical integration review for EXP-080
> from entry to the supplied head. Worker OpenAI Codex GPT-6, exact
> variant and effort unknown. No prior coverage. Read-only, offline local
> replay and scratch fixtures only. No inference. Verify pairing, pinning,
> seed assignment, inference, decisions, uncertainty and resource stops.
> Return English verdict and record.

**Disposition** review. Require exact PASS, clean checks and gate before
one launch. On success replay, commit results and obtain fresh review.

## Measured handoff

Same coordinator, 2026-12-12, launch commit
8994e9207503250ac795c8714d0b390abf065765 through the result commit
containing this handoff. [Combined review](2026-12-12-review-exp080-pre-use.md)
passed. [Decisive record](2026-12-12-exp080-run.md) has checks, digests
and complete replay. Both models take E. The report interface remains
unqualified. Preserve the precision caution on interactions and differences
of effects. No deviations or further inference.

> Fresh result reviewer, follow AGENTS and review-step from launch through
> the supplied result head. Worker OpenAI Codex GPT-6, exact variant and
> effort undisclosed. No prior coverage. Offline cached evidence, read-only
> checkout and local scratch only. Reproduce both original summaries before
> analyzing the new ledgers. Verify chronology, denominators, uncertainty,
> paired contrasts, categories, examples and interpretation. Return an
> English verdict and review record.

**Disposition** review. File result review and close after PASS and
make check. No successor.

## Closure

OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed,
2026-12-12. [Fresh result PASS](2026-12-12-review-exp080-result.md)
covers 8994e9207503250ac795c8714d0b390abf065765 through
82ea97d6419458c8576e120d42472755495244c9. The reviewer reproduced
all three summaries and independently checked the complete ledgers and
every decision interval. Verified the two prose corrections against
the registered contrast table and full index 23 turns. Appended
clarifications to the registration, preserving the original Results.
The closure commit files the review and updates navigation. Run record
hashes and limits unchanged.

**Disposition** done. No follow-up release. Any future role comparison
needs separate authorization and prospective design.

Final unmodified `make check` passed Ruff, formatting and 1,782 tests.

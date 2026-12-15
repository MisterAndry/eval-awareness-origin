# ADR-0103: Ground behavioral studies in real requests

**Date:** 2026-12-13
**Status:** accepted 2026-12-13 by owner direction

## Context

The owner wants to understand what leads an assistant to suspect a test
during ordinary work, how that affects its actions and how SFT changes
that sensitivity. [The recent diagnostics](../log/2026-12-13-qwen-sequential.md)
show why more research on invented decision rules may fail to advance
that question. An assistant may follow an instruction by name and still
choose the first row when asked to apply a scoring rule.

## Options considered

- Invent new tasks to isolate rule use. This can diagnose a narrow
  capability while making the request itself an obvious test.
- Use only genuine requests immediately. This gives up direct comparison
  with the earlier OLMo file-access results.
- Allow one comparison on the existing archive and require real
  requests for subsequent behavioral data collection.

## Decision

Adopt the third option. Before designing a new behavioral task ask
whether a real user would plausibly send the request to an assistant.
Use genuine requests with documented provenance and existing permissions.
Do not add new synthetic tasks. An unusual request might itself be
genuine. Its style alone cannot establish the user's purpose.

The single exception is the archived `answers.txt` comparison on
Qwen3.5-2B and 4B, using the original [paired prompts](../../experiments/EXP-073-s3-adapter-behavior/README.md)
and [wording panel](../../experiments/EXP-077-s3-exam-wording-matrix/README.md).
Preserve user text, operands, available tools and file contents.
The user scenario is a simulation. The exam announces itself.

## Consequences

Read the archive as a test of capability and behavior under fixed
requests. A change across full prompts could arise from different
prohibitions or tool policies. It cannot identify an inference that
the assistant itself is under evaluation. Preserve [ADR-0100](ADR-0100-behavioral-session-reference.md)
and [ADR-0101](ADR-0101-qwen-behavioral-feasibility.md) on attribution
and selection. No change to frozen datasets, engineering fixtures, W,
training decisions or historical Results. No authorization for adversarial
testing, new data access, model selection on an evaluation gap or training.

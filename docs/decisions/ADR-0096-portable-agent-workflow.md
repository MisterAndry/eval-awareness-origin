# ADR-0096: Portable agent workflow and independent reviews

**Date:** 2026-12-01
**Status:** accepted 2026-12-01 (explicit owner instruction)

## Context

[ADR-0027](ADR-0027-openai-only-agent-workflow.md) restricted all agent work to
OpenAI. The owner now permits any suitable agent provider and harness, including
for independent scientific review, and requests one portable review procedure.

## Options considered

1. Keep a working copy of the instructions for each harness. Discovery is
   automatic where configured, and the copies can diverge.
2. Share the canonical instructions and skill. Use native discovery or explicit
   paths, with harness-specific metadata only where it serves an existing route.

## Decision

Adopt option 2. `AGENTS.md` governs the repository and
`.agents/skills/review-step/SKILL.md` defines the review procedure. Keep the existing
Codex invocation metadata separate. Delegate to a fresh reviewer where the
harness can enforce the context boundary. The owner can also assign the review
in a fresh standalone session. The [handoff guide](../methods/agent-workflow.md)
describes both routes.

This supersedes ADR-0027, all earlier provider and model eligibility
requirements for future agent work and workflow reviews, and the delegated-only
invocation rule in [ADR-0009](ADR-0009-session-checklists-and-consistency-checks.md#addendum-2026-11-29-delegated-review-and-research-explanations).
This applies even where an earlier requirement names a provider or model
without citing ADR-0027, as in [ADR-0029](ADR-0029-nested-elicitation-diagnostic.md)
and [ADR-0031](ADR-0031-autonomous-measurement-diagnostics.md).
Past assignments and completed reviews remain part of the historical record.
Model, provider and reasoning preferences for agent work are advisory.
Experiment-specific context, evidence and resource conditions remain binding.
A model whose output is part of a registered scientific procedure keeps its
registered assignment, even if its role is named reviewer.

## Consequences

- Review triggers, verdicts, fresh context, exact commit coverage, independent
  numerical reproduction and read/write assignments remain required. Same-
  provider and cross-provider reviews are both eligible. Differences in provider
  or model family establish neither independence nor correctness.
- Agent eligibility grants no new data transfers, external calls, credential
  access or changes to resource ceilings. Existing authorisation still applies.
- Scientific assignments remain fixed, including models under test, dataset
  rewriters, blind readers, judges and model roles in experiment harnesses.
  Registered prompts, rules, metrics, seeds, protocols and frozen results stay fixed.
- The historical Claude Code skill remains verbatim in the archive. There is
  no installed copy of its procedure in a second discovery directory.

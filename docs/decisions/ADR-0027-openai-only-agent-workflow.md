# ADR-0027: OpenAI-only agents and fresh reviews

**Date:** 2026-10-30
**Status:** accepted 2026-10-30 (explicit owner instruction in chat)

## Context

The owner reports that Claude Code is no longer available and directs all further agent work, including reviews, to use OpenAI models only. Earlier workflow advice preferred a different provider for scientific gates and named Claude as the fallback for Codex-authored work or an exhausted Codex allowance. That fallback is no longer available.

This is an agent-workflow decision under AGENTS.md §5 and ADR-0009. EXP-022 remains within its existing release; its frozen pre-registration and required result review remain in force.

## Options considered

1. Keep waiting for a Claude reviewer: preserves the earlier provider preference but conflicts with the owner's instruction and prevents authorised work from finishing.
2. Use a fresh OpenAI reviewer: preserves independent evidence checking and the review gate, with reduced provider diversity. Chosen by the owner.

## Decision

Use only OpenAI models for coordinating, coding, research assistance and reviews. For a scientific gate, launch a fresh reviewer with scoped repository inputs and no inherited worker conversation. The worker's self-check is never the required review.

Keep the existing advisory OpenAI role defaults: `gpt-6.1-sol` xhigh for scientific gate reviews and targeted re-reviews, high for mechanical work; `gpt-6-astra` xhigh only for a full research review or Stage design when the owner requests it. Select roles per launch without changing global settings. If the selected model is unavailable, checkpoint or use a permitted OpenAI alternative with the actual model recorded; never fall back to Claude.

## Consequences

- A fresh OpenAI reviewer may review OpenAI-authored work. Each review records the worker/reviewer models, fresh-context boundary, exact commit coverage, independent reproductions and limits. Same-model/family/provider use is disclosed; it is not described as cross-family validation. Provider diversity is reduced, while the independent session and numerical verification requirements remain.
- AGENTS.md, STATUS, the active batch log and the local Codex review skill route future sessions to this decision. Historical logs and frozen experiment headers retain their original wording; this ADR supersedes their future Claude-review routing, including EXP-022's run-family instructions.
- Personal memory imports stay outside the repository as ADR-0009 requires. They are contextual hints, never scientific evidence or new run authority.
- Models under test, registered dataset rewriters/judges, recipes, thresholds and inputs retain their scientific contracts. This agent-workflow decision makes no model substitution in those contracts. If a future registered procedure requires an unavailable agent, amend and review that procedure before use rather than silently changing it.
- No new experiment, data validation or model call is authorised here. Recording this explicit owner decision requires self-checks, not a separate review of the decision record (AGENTS.md §5).

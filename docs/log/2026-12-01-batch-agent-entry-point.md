# 2026-12-01: Agent entry point and tracked review skill

**Who:** OpenAI Codex coordinator, exact serving model undisclosed.
**Scope:** Clean entry at `4024e5e569d77b1e05aadc762449ea66ef575c08`
through the maintenance commit. The owner requested a single agent
entry point and version control for the existing Codex review skill.

## What was done

- Established `AGENTS.md` as the sole agent entry point and removed
  the redundant root file and references to it in maintained project
  files. Historical notes refer to the instruction file generically
  where that detail explains the work.
- Added the existing `review-step` instructions and explicit invocation
  metadata to the tracked layout. The ignore rules still exclude
  local maintenance snapshots and other files under `.agents/`.
- Recorded the owner decision in ADR-0027. The dataset rewrite
  procedure remains documented by ADR-0006, ADR-0016 and the dataset
  methods. No experiment, result, config value or runtime logic changed.

## Outcome

`make check` passed offline. Ruff lint and format passed, and pytest
reported 1,707 passed. The staged tree contains both skill files and
has no references to the removed entry point. The parsed YAML values
and executable Python code match the entry commit. Skill SHA-256:
`8042662d4d47aea3612c7c7553e7a606174045a5fd7a56eee78cc1cad4a500e0`.
Invocation metadata SHA-256:
`a0176d7f5adf3f9a6e2a512756e65a6d5feb3d0a4f8570484a3805b1527d5145`.

No independent scientific gate or further experimental work was
released. Disposition: done.

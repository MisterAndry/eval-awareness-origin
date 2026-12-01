# 2026-09-20: Codex workflow adaptation

**Who:** Codex
**Scope:** Agent instructions and review tooling; no experiment run or scoring

## What was done
- Moved client-independent instructions from the original Claude Code instructions into [AGENTS.md](../../AGENTS.md): Python through uv, external scratch files, Russian chat and bounded delegation. Removed the contradictory duplicated session-end reminder.
- Installed the local, gitignored Codex review skill at `.agents/skills/review-step/SKILL.md`, based on the owner's supplied review-step, with explicit-only invocation metadata. Recorded the local skill location in the [ADR-0009 portability addendum](../decisions/ADR-0009-session-checklists-and-consistency-checks.md) and the owner's request in [TODO-for-human.md](../TODO-for-human.md).
- Replaced every reviewer model recommendation in the Codex skill with OpenAI models: gpt-6-astra for planning and substantive review, gpt-5.6-sol for mechanical builds and scripted runs, and gpt-5.6-luna for authorised bulk sub-agent tasks. Efforts are explicit and supported by the installed model catalog. These are workflow recommendations, not substitutions in experimental configurations.
- Adapted argument handling, plan-review blindness, pre-existing-change preservation, reviewer-note timing and memory handling to Codex. The Claude-specific source skill remains available to Claude Code.
- Installed a personal `/prompts:review-step` compatibility prompt in the owner's Codex home. The primary skill invocation is `$review-step`; a bare `/review-step` is not a documented Codex custom command. See official [skills](https://learn.chatgpt.com/docs/build-skills) and [custom prompts](https://learn.chatgpt.com/docs/custom-prompts) documentation (verified 2026-09-20).
- Read the supplied personal memories and installed a separate personal context skill with historical reference files outside the repository. No memory content was imported into project files. This provides file-based recall; it is not an import into Codex's generated memory database. Automatic memories were disabled locally and their configuration was not changed; see official [memory documentation](https://learn.chatgpt.com/docs/customization/memories) (verified 2026-09-20).

## Why
The owner requested portability from Claude Code to Codex and a cold-session review command. This overrides STATUS Next step 1 for this session. AGENTS.md and current repository documents remain the authoritative handoff.

## Outcome
- Both skills passed the skill-creator validator. `make check` passed: ruff lint and formatting, 198 tests.
- Installed files were checked against the prepared copies. Model identifiers and reasoning levels were checked against the local Codex catalog; no paid model calls or experimental computations were made.
- Updated [STATUS](../STATUS.md) with the workflow pointer. The pre-existing extraction-progress edit in STATUS was preserved and included in this session's commit at the owner's explicit request. Its process status was not rechecked.

## Open questions / follow-ups
- Open a fresh Codex session in this repository and invoke `$review-step` with the report, or use `/prompts:review-step`. Interactive invocation itself was not exercised during installation.
- Shared future review-procedure changes must reach both clients' skills when installed. The Codex review skill and personal context remain outside version control and must be reinstalled on another machine.

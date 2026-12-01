# 2026-12-01: Research brainstorming skill

**Who:** OpenAI Codex, GPT-6, implementation and self-check.
**Scope:** Owner-requested advisory skill. Entry tree clean at 5b8179c.
Coverage runs from that base through the commit introducing this record.

## What was done

Added the [canonical skill](../../.agents/skills/research-next/SKILL.md),
explicit-only Codex metadata, scoped Git exceptions and an AGENTS.md pointer.
The procedure separates idea generation from critique, compares rival predictions
and asks what evidence would reverse the recommendation. Methodological inputs
were [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-brainstorming),
[Kalaris Labs](https://github.com/KalarisLabs/research-agent-skills/tree/main/skills/brainstorming-research-ideas)
and [grounded research ideation](https://github.com/Hopotta/grounded-research-ideation).

## Outcome and handoff

Skill SHA-256: e8f2dd3745fa597216afd51a3b9dc584430c7ec4aa1c3f6a49f6bb10dea99ad6.
Checked the instructions against roadmap navigation, existing review gates,
autonomous authority and confidentiality rules. No scientific brainstorm or
live harness invocation was performed. Next: explicitly request research-next
by name or path when strategic advice is wanted. Disposition: done.

Validation: skill-creator validator passed. Git exposes only the intended
skill files. Full make check passed Ruff and 1,706 tests with one failure in
the unrelated prompt-path cleanup timeout test (foreign role, missing calls
file). The complete cleanup and repository-consistency modules passed on
targeted retry (14 tests). The full suite was not rerun.

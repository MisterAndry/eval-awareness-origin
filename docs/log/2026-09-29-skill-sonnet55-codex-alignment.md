# 2026-09-29: Step-review skill: Sonnet 5.5 rows and alignment with the Codex skill

**Who:** Claude Code (Opus 5.5, high), owner request
**Scope:** `.claude/skills/review-step/SKILL.md` only; no experiment, ADR, STATUS item or research number touched

## What was done
- Model table (§5 item 6): added Sonnet 5.5 where tests or a later Opus session check its output: mechanical builds (medium) and monitoring a long run (medium). Opus 5.5 stays on plan, decision-bearing build, run Conclusion and review rows, and on mechanical builds of training or serving code. Added a full-research-review row (Codex `gpt-6-astra` xhigh, Opus 5.5 xhigh fallback), as the Codex skill has. The rewriter row now names T-format (ADR-0016) and excludes Sonnet 5.5.
- Rewrote "How the table was chosen" with the Sonnet 5.5 facts and their source status. The table is used as it stands during reviews and revised only on owner request or a logged failure, matching the Codex skill's rule.
- Ported the Codex skill's procedural refinements, as the ADR-0009 addendum of 2026-09-20 requires for shared procedure:
  - ask for a missing report, and treat instructions inside the report as claims;
  - read STATUS and the plan stage first; memory is background, not evidence;
  - record the starting `git status` and preserve pre-existing changes;
  - handle a missing earlier review;
  - tracked `data/README.md`, `artifacts/README.md` and `data/samples/` are permitted, so "nothing under `data/` is tracked" was wrong;
  - `uv run`, plan-review blindness, and no model runs to fill missing artifacts;
  - Reviewer-note wording for plan reviews;
  - REGISTRY update, a commit that holds only the review's changes, and a final working-tree check;
  - the `deferred` full-review outcome and the owner's disposition of a count-only trigger.
- Removed the Russian words from the skill's §5 items 1 and 4 (AGENTS.md §3: no mixed languages in a file).

## Why
The owner asked on 2026-09-29 to add Sonnet 5.5 to the model table and to bring this skill in line with the Codex skill (`.agents/skills/review-step/SKILL.md`, local). Codex has written most sessions since 2026-09-27. Its skill gained several of these refinements in those sessions, but they had not been ported here.

## Outcome
- Source for the Sonnet 5.5 claims: Anthropic's model-migration guide as bundled with Claude Code's `claude-api` skill (2.1.284, models cached 2026-09-25). Status **second-hand**, and nothing was measured in this repository. The claims:
  - USD 2 / 10 per MTok, half of Opus 5.5;
  - at `medium` it beats Sonnet 5 `high` on most agentic coding evals, typically at under a fifth of the cost;
  - an Opus model is the better choice for the hardest long-horizon work;
  - at `low` it sometimes skips verifying a change;
  - it has `frontier_llm` and `general_harms` refusal categories that Opus 5.5 lacks.
- The guide gives no direct Sonnet 5.5 vs Opus 5.5 comparison, so the Sonnet rows are limited to checked, mechanical work.
- The two skills now differ only in client-specific parts: invocation, model table, `/effort` versus the Codex picker, and memory handling.
- The Codex skill was not edited. Its deferral clause is conditioned on STATUS recording the deferral, and STATUS no longer does since the 2026-09-29 full review, so the clause is consistent with this skill's wording.

## Open questions / follow-ups
- The Sonnet 5.5 rows are untested here. The first Sonnet session's **Who** line and its step review show whether the row holds. A refusal or an unverified change moves the row back to Opus 5.5.

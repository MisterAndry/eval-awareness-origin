# ADR-0027: OpenAI-only agents and fresh reviews

**Date:** 2026-10-30
**Status:** superseded by [ADR-0096](ADR-0096-portable-agent-workflow.md) (accepted 2026-10-30)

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
- AGENTS.md, STATUS, the active batch log and the Codex review skill route future sessions to this decision. This ADR supersedes the Claude-review routing in historical logs and frozen experiment headers, including EXP-022's run-family instructions.
- Personal memory imports stay outside the repository as ADR-0009 requires. They are contextual hints, never scientific evidence or new run authority.
- Models under test, registered dataset rewriters/judges, recipes, thresholds and inputs retain their scientific contracts. This agent-workflow decision makes no model substitution in those contracts. If a future registered procedure requires an unavailable agent, amend and review that procedure before use rather than silently changing it.
- No new experiment, data validation or model call is authorised here. Recording this explicit owner decision requires self-checks, not a separate review of the decision record (AGENTS.md §5).

## Addendum (2026-10-30): Plus-plan role defaults

The owner confirmed a ChatGPT Plus plan and asked to update the local review skill's Role defaults against currently available Codex models/reasoning levels, conserving the included allowance. This supersedes the earlier paragraph's automatic high/xhigh role assignments; the OpenAI-only and fresh-review requirements remain.

The maintained advisory task matrix is `.agents/skills/review-step/SKILL.md`, section Role defaults. It uses lighter settings for bounded mechanical work, reserves deeper reasoning for consequential numerical/scientific questions, and makes Astra and maximum-effort modes explicit escalations. This is an engineering starting point, not a measured optimum or a reason to omit mandatory verification. Global settings and frozen scientific contracts are unchanged.

Availability was checked in the installed CLI's current model catalog; model/effort names must match the actual launcher's list. [OpenAI model guidance](https://learn.chatgpt.com/docs/models) and [subscription usage guidance](https://learn.chatgpt.com/docs/pricing) were verified on 2026-10-30. They distinguish task/model fit from included-plan consumption; API price ratios are not a guarantee of proportional subscription savings. No model benchmark or quota-consuming test call is required to record these advisory defaults.

## Addendum (2026-11-19): Current Codex model defaults

The owner directs new Sol and Astra assignments to use the respective
6.2 versions when the selected Codex client and account list them. The
following advisory matrix supersedes the October workflow defaults.

| Task | Model / effort | When to escalate |
| --- | --- | --- |
| Bounded extraction, fixed wording or repetitive edits | `gpt-6-luna` / `low` | Use Sol `medium` for cross-source reasoning or diagnosis |
| Visual evidence, screenshots or computer use | `gpt-6.1-terra` / `medium` | Use Sol for accompanying substantive code or data analysis |
| Routine implementation, planning and debugging | `gpt-6.2-sol` / `medium` | Use `high` for difficult failures or consequential integration |
| Independent scientific or numerical review | `gpt-6.2-sol` / `high` | Use `xhigh` for complex identification or contradictory evidence |
| Demanding design, research synthesis or difficult unresolved engineering | `gpt-6.2-astra` / `high` | Use `xhigh` when the unresolved issue merits deeper reasoning |

Select model and reasoning per launch. Prefer Standard speed. Use an
available, suitable OpenAI fallback only when the preferred model is
unavailable, and record the requested and actual model. Fresh reviewers
still receive the exact authorized scope without worker history. Keep
registered scientific model assignments and existing release pins in
their original versions. Record any prospective change before use.

The installed Codex CLI 0.170.0 catalog listed both 6.2 models, Terra 6.1
and Luna 6 with the reasoning settings in the matrix. This is a capability
check of the current catalog. Check availability and reasoning at each
future launch. [OpenAI Codex model guide](https://learn.chatgpt.com/docs/models?surface=app),
[OpenAI model-selection guide](https://developers.openai.com/api/docs/guides/model-selection),
[GPT-6.2 release](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol).

## Addendum (2026-12-01, owner request): one entry point and a tracked review skill

Use `AGENTS.md` as the sole repository entry point for agents. Track
`.agents/skills/review-step/SKILL.md` and its explicit-invocation
metadata at `.agents/skills/review-step/agents/openai.yaml` so a fresh
checkout has the same review procedure. The rest of `.agents/` stays
ignored. This supersedes the skill tracking and maintenance rules in
ADR-0009's portability addendum. The legacy Claude Code review skill
is a historical record. Follow ADR-0006 Known risk 6, ADR-0016 and
`docs/methods/datasets.md` for the registered rewrite procedure.

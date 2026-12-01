# ADR-0031: Autonomous continuation of measurement diagnostics

**Date:** 2026-11-02
**Status:** accepted (explicit owner instruction, 2026-11-02)

## Context

The owner accepted option 1 of ADR-0030 and then instructed the coordinator to continue without seeking permission for each next variant, trying useful/promising approaches to understand the same-direction W changes across SFT arms. This supersedes repeated owner releases within that direction; it does not make a desired sign the criterion for choosing a metric.

## Decision

_[ADR-0096](ADR-0096-portable-agent-workflow.md) supersedes the ongoing
reviewer provider and model requirement below._

Continue autonomously through bounded measurement-diagnostic batches. Record each question, fixed candidates, known/spent evidence, metrics, interpretation, resources and stops before new scores. The coordinator may choose the next useful diagnostic and record its batch without a new owner prompt. Preserve old results, recipes, test definitions and branch decisions; new definitions receive an ADR/prospective experiment rather than rewriting the past.

Start with the accepted ADR-0030 cache-only envelope. Prefer discriminating checks on saved evidence before further inference/training. Later batches name finite resource ceilings justified by measured local costs and conservative subscription usage; this is not unlimited compute authority. Keep existing service/budget/data-access restrictions and scientific model/rewriter contracts.

Use one fresh OpenAI `gpt-6.1-sol` / high reviewer at each required scientific/numerical gate, combining related checks rather than routinely reviewing reviews. Fresh reviewers receive exact ranges and scoped repository evidence, without worker history/personal memory. The current ADR-0030 release still authorises its one combined pre-use reviewer and targeted changed-risk follow-up. Retain review-before-use, fixed rules, complete finite profiles and honest uncertainty/negative outcomes.

The objective is an explanation of what W responds to and which operational interpretations survive, including the possibility that the observed signs are valid for a format-response measure. No analysis must produce opposite signs. Report progress/decisions in Russian and keep English repository records. Ask the owner only for unavailable human-only input or a consequential choice that cannot be resolved within this direction/resources. A completed diagnostic branch alone no longer triggers a new permission request.

## Consequences

AGENTS §5's scope/handoff/review safeguards remain. Within this direction the coordinator records subsequent bounded scopes and next actions autonomously. Historical owner packets do not revoke this instruction. Checkpoint on context/resource limits and leave runnable records. Scientific uncertainty may remain after informative diagnostics; state it without manufacturing a successful endpoint.

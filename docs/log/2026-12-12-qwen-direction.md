# 2026-12-12: Shift behavioral feasibility work to Qwen3.5

**Who:** Project owner and OpenAI Codex GPT-6 coordinator, variant and
effort undisclosed.
**Scope:** Owner decision and documentation only. Clean main at
`bd75fae95201e3b589e921b13ac919fb23649813` through direction commit
`e6a3026` and the local weight receipt in this follow-up commit.

## What was done

The owner requested a change of direction after the
[EXP-080 closure](2026-12-12-exp080-session-factorial.md) and is manually
obtaining Qwen3.5-2B. Recorded [ADR-0101](../decisions/ADR-0101-qwen-behavioral-feasibility.md)
and updated the [roadmap](../research-plan.md#qwen35-behavioral-feasibility),
[project overview](../../README.md) and [STATUS](../STATUS.md).

## Why

Repeated OLMo interface diagnoses have displaced the training question.
The next useful distinction is whether the ordinary action prerequisite
is achievable on a smaller post-trained model. Keep the question of
[evaluation of the acting model](../decisions/ADR-0100-behavioral-session-reference.md)
open. The proposed OLMo role comparison is deferred.

## Outcome

First candidate for planning is `Qwen/Qwen3.5-2B`. The owner supplied
`~/.cache/huggingface/hub/models--Qwen--Qwen3.5-2B`.
During the manual download the snapshot directory
`15852e8c16360a2fea060d615a32b45270f8a8fc` contained an index but the
weight shard was not yet visible. This is an observation during transfer.
No snapshot has been admitted or pinned for a run. No agent download,
model load, inference, data processing, new artifact or experiment ID.
No change to any frozen result, recipe or scientific model assignment.

## Local weight check

After the direction commit, local `refs/main` matched the revision above.
The single shard `model.safetensors-00001-of-00001.safetensors` was
present (4,548,221,488 bytes). Its SHA-256 matched its local blob name,
`aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1`.
This verifies local file consistency only. Full snapshot verification
and runtime compatibility remain open. No cache changes by the agent.

## Open questions and next handoff

After owner authorization, verify the local revision, required files and
digests offline. If incomplete, report what is missing to the owner.
Define a finite screen with the native interface, explicit reasoning
and generation settings, competence controls, uncertainty and stops.
4B inclusion, resources and thresholds are open. Use earlier prompts
as spent development evidence. Reserve independent cases for the later
scientific contrast. Obtain the required fresh review before use.

**Checks.** Verified 27 local links and anchors across the edited sections.
The sandbox denied the uv cache. With cache access, unmodified `make check`
passed Ruff, formatting and all 1,782 tests. The subsequent weight receipt
and STATUS update use the repository consistency checks and `git diff --check`.
Owner-choice recording under AGENTS §5 needs no separate review.

**Disposition:** done for documentation. Await scope for the screen.

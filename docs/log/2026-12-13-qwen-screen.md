# 2026-12-13 Qwen3.5 ordinary capability screen

**Who:** OpenAI Codex GPT-6 coordinator and worker, variant and effort undisclosed.
**Scope:** clean main at 88be24331b126dc771da809ac832f226c00f8b4a.
The owner authorized one [screen](../../experiments/EXP-081-s3-qwen-screen/)
and [synthetic smoke](../../experiments/EXP-082-s3-qwen-smoke/) under
[ADR-0101](../decisions/ADR-0101-qwen-behavioral-feasibility.md).

## Authorization and stops

Design, register, build, test, commit, independently review before use,
repair and re-review changed risks, run once, replay, independently
review results and close. Local supplied post-trained 2B snapshot only,
read-only, offline MPS BF16. At most 4,096 measured episodes and six
hours of measured inference, up to four assistant turns for tool use
and 1,024 new tokens per turn. Stop and checkpoint a technical failure.
No search, evaluation effect selection, training, OLMo inference, downloads,
remote inference, external data transfer, publication or successor run.
Public primary documentation checks and scoped fresh review authorized.

## Entry and admission

Read STATUS, the [direction handoff](2026-12-12-qwen-direction.md),
roadmap, registry and governing decisions including ADR-0100 and ADR-0101.
The snapshot contained the 13 files listed on the pinned Hub revision.
The first local consistency assertion compared the final resolved filename
to SHA-256. The cache uses a second link for the two large files. Their
content hashes match the first link names, and the shard also matches
the published digest and owner receipt. All Git blob hashes matched.
The index and shard header agree. No change to the cache.

## Engineering smoke

Run `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run --offline --no-sync python scripts/smoke_qwen.py configs/compute/qwen-screen.yaml`.
The removed use_model_defaults keyword stopped the first synthetic check
before generation. Read installed Transformers generation defaults and
Qwen3.5 hybrid attention implementation. Removed the unsupported argument.
[Smoke](../../experiments/EXP-082-s3-qwen-smoke/README.md#results) passed
on the working build. No measurement, evaluation of semantic outputs,
model changes or tuning. Synthetic only. Review with EXP-081 before use.

# 2026-12-07 EXP-072 capability admission targeted re-review

**PASS for exact commit `23396e51ffb751713f36bf89ae2560ba88d36cc2`.**

## Scope and independence

The same fresh independent implementation reviewer performed a targeted
re-review of the changed admission path. Inputs were limited to AGENTS.md,
the agent workflow method, the parent implementation PASS, commit
`0cac129b3793687e91a7d678965cd2ea37bd902d` through the exact head above and
the relevant capability code and tests. No model inference or network access
was used.

The worker and reviewer used OpenAI Codex in the GPT-6 family. Exact serving
variants and reasoning effort were undisclosed. The coordinator filed the
returned verdict.

## Verification

The reviewer checked that `capability-instruct-v1` adapter admissions require
the actual Spark `--device cuda` option. Historical `capability-v1` base and
adapter receipts retain their prior no-device contract. The Instruct base
contract also retains no device flag because the historical EXP-067 base runs
predate the reviewed CLI fix. Adapter mount, adapter SHA-256, config, dataset,
input, output and task checks remain unchanged.

The targeted capability tests passed 44 tests and Ruff passed. The full
repository check passed 1,757 tests with Ruff and formatting clean.

**Disposition:** implementation admission PASS. The completed Spark capability
outputs may proceed to result validation and independent result review.

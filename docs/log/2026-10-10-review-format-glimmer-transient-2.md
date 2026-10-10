# B-2026-10-10: transient-connectivity re-review 2

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repair. Personal project context was not used.

## Gate

Second targeted engineering re-review before resuming the EXP-019 coordinator. Unchanged scientific and engineering coverage remains valid.

## Coverage

- Exact range: `c7d8be4e0464de2ba6aad8013165a4cc39404177..7b97bd48ff75dda3f28ad7186d37a747dbf7cf6f`.
- Sole commit: `7b97bd4`.
- Reviewed the requested diffs in `src/evalaware/compute/spark.py`, `scripts/coordinate_exp019.py`, `tests/test_spark.py` and `tests/test_sft_coordinator.py`, plus the changed child CLI in `scripts/run_spark_sft.py`.
- Read STATUS, AGENTS, review-step, relevant plan/authorisation context, the prior review and batch log’s last entries. Inspected unchanged helpers only to trace the changed transport contract.
- Initial/final HEAD: `7b97bd48ff75dda3f28ad7186d37a747dbf7cf6f`. Initial `git status --short`: empty. Final `git status --short --branch`: `## main` only. No repository writes, staging or commits.

## Verification

**113 repository tests passed**, covering Spark access, coordinator, shared launcher and environment helpers. One unchanged environment smoke was deselected because it invokes Python directly rather than through the required wrapper. The secret-value consistency test was excluded. Ruff lint/format and range `git diff --check` passed.

**110 independent synthetic cases: 102 passed, eight failed**, all failures belonging to finding 1. Scratch evidence: `scratchpad/review9/work/test_transient_review2.py`, `synthetic-results.xml` and `nontransport-results.xml`.

Passing cases covered status poll/re-read, fetch deferral, both pending-stop branches, incident persistence, verified-stop requirements, S3 errors, durable launch intent and transport loss after detached submission. No duplicate launch, concurrent job, lost incident stop or retry after an unverified stop was found in those cases.

Prior finding 2 is resolved: reachable failures persist closed handling. Finding 3 is resolved: the first Spark retains `TimeoutExpired` for `run`, `probe`, `put_bytes` and `fetch_bytes`; `RuntimeError` catchability remains compatible. Identity discovery stays closed across repeated 255/timeouts and recovers with redaction intact. Prior finding 1 remains incomplete as follows.

## Findings

1. **Medium — engineering/recovery defect; blocks coordinator resumption.**
   Two launch preflight calls consume stdout without checking the remote result: the staged-code check at `scripts/run_spark_sft.py:123` and reservation at `:130`. Consequently, ssh exit 255 with empty stdout raises `SystemExit`, bypassing the new transport handler at `:434`. The child exits 1; `scripts/coordinate_exp019.py:315` then closes the persisted intent, counts a failure and stops with “launch refused.” If stdout already contains the expected marker, 255 is ignored and submission continues instead of deferring.

   Four integrated training/NLL counterexamples reproduce false refusal; four marker-output cases reproduce ignored transport failure. This is an incomplete repair of the reviewed child-transport risk, not a separate audit of unchanged launcher behaviour.

   **Required fix:** call `.check()` before consuming stdout at both sites, so 255 reaches the child’s exit-75 handler. Add integrated regressions for empty and marker stdout, retaining reachable-failure handling.

No separate nonblocking findings.

## Limits

No `.env` or artifact access, SSH/network, model loading, extraction, scoring or training. Script functions ran only with fakes and scratch paths. Python used repository `uv run --no-sync`, all requested environment settings, scratch caches and pytest without its cache provider. Guards blocked sensitive access, repository writes, network operations and unwrapped Python subprocesses. Live remote behaviour was not tested.

## Outcome

**Disposition: fix-before-use for `7b97bd48ff75dda3f28ad7186d37a747dbf7cf6f`**

Full review: not due (targeted connectivity-risk re-review; accepted task-4 full coverage retained).

Keep the coordinator loop paused until finding 1 is repaired and re-reviewed.

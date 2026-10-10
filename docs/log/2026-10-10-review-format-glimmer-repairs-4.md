# B-2026-10-10: fourth targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code's repairs; personal project context was not used.

## Gate

Targeted engineering/integration review before measured training. The three previously reported mechanisms are repaired, but two new interruption/finalisation defects still block use.

## Coverage

- Exact range: `ea0bda08d6296c4695f048379a62996a39d1def6..536b84f95bdfbf8b3a9d6b407eb51196fb788e5f`.
- Sole commit: `536b84f95bdfbf8b3a9d6b407eb51196fb788e5f` — durable incident stop, end snapshot before exit code, non-finite status.
- All six changed files: `scripts/coordinate_exp019.py`, `src/evalaware/sft/spark_run.py`, `tests/test_sft_coordinator.py`, `tests/test_sft_spark_run.py`, the batch log and `docs/log/2026-10-10-review-format-glimmer-repairs-3.md`.
- Read the last batch entry, review-step skill and applicable STATUS/AGENTS/Stage 2/authorisation context. Traced relevant coordinator and first Spark launch/progress consumers; unchanged scientific coverage retained.
- Initial/final HEAD: `536b84f95bdfbf8b3a9d6b407eb51196fb788e5f`. Initial/final `git status --porcelain=v1`: empty, clean. No repository writes, staging or commits.

## Verification

**131 focused repository tests passed:** `test_sft_coordinator`, `test_sft_spark_run`, `test_spark`, `test_capability`. Changed Python files passed Ruff lint and format checks; range `git diff --check` passed.

**104 synthetic cases passed, including assertions reproducing the defects below:** interruptions before/after both incident saves, during stop/fetch/end-time work, running/ended incidents, training/NLL jobs, 60 non-finite status variants, a base-versus-HEAD restart comparison, and generated detached wrappers polled during a blocked end snapshot on both Spark configurations with fake exits 0/7.

The ended-incident ledger never became retry-eligible; non-finite readings persisted an unreadable-status stop. Completion publication preserved the command's exit code and followed the complete end snapshot. First Spark progress also parsed correctly after completion. Existing tests lack the two recovery interleavings below.

Scratch evidence: `synthetic_review.py`, `synthetic-results.json` and `guard/sitecustomize.py` in this session's `scratchpad/review5/work`.

## Findings

1. **High — new engineering/integration defect; durable stop prevents pending container termination on restart.** Interrupt after the incident save (`scripts/coordinate_exp019.py:163`) and before termination (`scripts/coordinate_exp019.py:164`). The attempt remains open and its container running, but `next_action` prioritises `ledger.stopped` (`src/evalaware/sft/coordinator.py:434`); the actual restarted `step` returns 3 before creating Spark access (`scripts/coordinate_exp019.py:262`). Differential reproduction: base performs one termination and stops the container; HEAD performs zero, leaving it running after a host-memory incident. **Required before measured training:** persist pending termination and reconcile/verify that cleanup on restart while retaining the batch stop and prohibition on retry/admission. Add a running-incident interruption regression.

2. **Medium — new engineering/integration defect; finalisation is recorded as a lost run.** The wrapper now waits for the end snapshot before publishing completion (`src/evalaware/sft/spark_run.py:333`). During that interval, the container has exited but `exit_code` is absent; after startup grace, polling returns `lost` (`src/evalaware/sft/coordinator.py:483`). The actual coordinator persists a failed, closed attempt (`scripts/coordinate_exp019.py:178`) and selects `wild-free-seed0-retry1`, even when the fake command subsequently publishes exit 0 with complete counters. Reproduced on both Spark configurations; first Spark progress temporarily reports `running 0`. **Required before measured training:** recognise bounded finalisation/reconcile completion before recording loss, preserving complete-snapshot publication and fail-closed handling of genuinely missing/stale records. Add a concurrent producer/consumer regression.

Both findings block measured training; no additional nonblocking finding was identified.

## Limits

No `.env` access, SSH/network, model loading, extraction, real scoring or training; no restricted item text quoted. Python used repository `uv run --no-sync`, all requested environment settings and scratch caches; pytest used `-p no:cacheprovider`, with the secret-value consistency test excluded. A Python audit guard rejected repository writes, `.env` reads and network access. `make check` was not run because its secret scan reads `.env`. Host snapshots/Docker were simulated; unchanged scientific artifacts were not re-reviewed.

## Outcome

**Disposition: fix-before-use for `536b84f95bdfbf8b3a9d6b407eb51196fb788e5f`**

Full review: not due (targeted changed-risk audit; unchanged task-4 scientific coverage retained).

Return both defects to the authorised writer and re-review the changed recovery paths before measured training.

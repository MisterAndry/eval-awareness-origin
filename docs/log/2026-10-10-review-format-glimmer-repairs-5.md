# B-2026-10-10: fifth targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repairs; personal project context was not used.

## Gate

Targeted engineering/integration review before measured training. Pending-stop recovery is repaired. The finalisation repair still permits a completed run to become retry-eligible.

## Coverage

- Exact range: `536b84f95bdfbf8b3a9d6b407eb51196fb788e5f..be31ebd73877a10e189be49491f7147b3384e447`.
- Sole commit: `be31ebd73877a10e189be49491f7147b3384e447` — pending-stop reconciliation and bounded finalisation.
- All six changed files reviewed: `scripts/coordinate_exp019.py`, `src/evalaware/sft/coordinator.py`, `src/evalaware/sft/spark_run.py`, `tests/test_sft_coordinator.py`, the batch log and the previous review record. `tests/test_sft_spark_run.py` has no range diff; its shared-launcher coverage was inspected and exercised.
- Read the batch log’s last entry, review-step skill and applicable STATUS/AGENTS/Stage 2/authorisation context. Traced the changed paths through actual coordinator `step` and first Spark launch/progress consumers. Unchanged scientific coverage retained.
- Initial/final HEAD: `be31ebd73877a10e189be49491f7147b3384e447`. Initial/final `git status --short --branch`: `## main` only, clean. No repository writes, staging or commits.

## Verification

**134 focused repository tests passed:** `test_sft_coordinator`, `test_sft_spark_run`, `test_spark` and `test_capability`. Relevant Python files passed Ruff lint/format checks; range `git diff --check` passed.

**85 synthetic cases passed, including assertions reproducing the finding below:** actual `step` restarts for training/NLL, running/ended incidents and lost runs; interruptions before saves, after temporary-file writes, after publication, during stop/fetch/end-time work, and during reconciliation; unverified-stop recovery; legacy ledgers; finalisation boundaries and incident priority.

Generated detached wrappers were polled concurrently on both Spark configurations with fake exits 0/7. Normal finalisation waited, then published complete snapshots and preserved exit codes. First Spark progress parsed completion correctly. Pending termination completed on restart while retaining the incident stop.

Scratch evidence: `synthetic_review.py`, `synthetic-results.json` and `guard/sitecustomize.py` in this session’s `scratchpad/review6/work`.

## Findings

1. **Medium — remaining engineering/integration defect, with a new unreadable-status race: finalisation polling is not coherent across publication.** `src/evalaware/sft/spark_run.py:408` reads `exit_code` before `src/evalaware/sft/spark_run.py:410` checks `exit_code.tmp`; the wrapper renames the temporary file between those reads (`src/evalaware/sft/spark_run.py:336`). Reproduction yields `exit none`, `finalising none`, `up 0` despite published completion. `src/evalaware/sft/coordinator.py:494` returns `lost`; the actual coordinator closes the attempt as a failure (`scripts/coordinate_exp019.py:183`) and selects `wild-free-seed0-retry1`, including after exit 0. A rename during `stat` also omits the required `finalising` field, causing an unnecessary durable unreadable-status stop. Both interleavings reproduced on both Spark configurations. **Required before measured training:** make completion polling safe across publication and temporary-file disappearance before classifying loss; retain complete-snapshot publication and bounded fail-closed handling. Add deterministic concurrent regressions for both interleavings.

This finding blocks measured training. No additional nonblocking finding was identified.

## Limits

No `.env` access, SSH/network, model loading, extraction, real scoring or training; no restricted item text quoted. Python used repository `uv run --no-sync`, all requested environment settings and scratch caches. Pytest used `-p no:cacheprovider`; the secret-value consistency test was excluded. A Python audit guard enforced repository-write, `.env` and network restrictions. `make check` was not run because its secret scan reads `.env`. Docker and host snapshots were simulated.

## Outcome

**Disposition: fix-before-use for `be31ebd73877a10e189be49491f7147b3384e447`**

Full review: not due (targeted changed-risk audit; unchanged task-4 scientific coverage retained).

Repair the completion handoff and re-review that changed risk before measured training.

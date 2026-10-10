# B-2026-10-10: sixth targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repairs. Personal project context was not used.

## Gate

Targeted engineering/integration review before measured training: verify the fifth re-review’s completion-publication finding and check the repair’s polling, recovery and shared-launcher consequences. The blocker is resolved.

## Coverage

- Exact range: `be31ebd73877a10e189be49491f7147b3384e447..93bb7574b2952a4d7bb507d0b087bf280aa472b8`.
- Sole commit: `93bb7574b2952a4d7bb507d0b087bf280aa472b8` — coherent completion handoff using wrapper liveness before published files.
- All six changed files inspected: `scripts/coordinate_exp019.py`, `src/evalaware/sft/coordinator.py`, `src/evalaware/sft/spark_run.py`, `tests/test_sft_coordinator.py`, `docs/log/2026-10-10-batch-format-glimmer.md` and `docs/log/2026-10-10-review-format-glimmer-repairs-5.md`. `tests/test_sft_spark_run.py` has no range diff; relevant shared-launcher and first-Spark orchestration coverage was inspected and exercised.
- Read the batch log’s last entry, review-step skill and applicable STATUS/AGENTS/Stage 2/authorisation context. Unchanged scientific coverage retained.
- Initial/final HEAD: `93bb7574b2952a4d7bb507d0b087bf280aa472b8`. Initial `git status --short`: empty, clean. Final `git status --short --branch`: `## main` only, clean. No repository writes, staging or commits.

## Verification

**139 focused repository tests passed:** `test_sft_coordinator`, `test_sft_spark_run`, `test_spark` and `test_capability`. Ruff lint/format checks on the relevant Python files and range `git diff --check` passed.

**175 synthetic cases passed:** 16 deterministic publication interleavings, four concurrent detached-wrapper runs, 128 coordinator recovery cases and 27 process/status controls. Recovery included actual `step` restarts for training/NLL and 102 interruption injections covering every exercised save before writing, after the temporary-file write and after publication.

The repaired read order (`src/evalaware/sft/spark_run.py:412–418`) preserves completion across renames during/after `stat`; disappearance now emits the required field. Publication after the exit read waits and resolves on re-poll. Wrapper-aware decisions (`src/evalaware/sft/coordinator.py:494–504`) and the bounded re-read (`scripts/coordinate_exp019.py:149–165`) preserve incident priority and stop unresolved states without enabling retries. Interrupted incident paths retain the batch stop and complete pending termination.

Both Spark configurations were exercised with fake command exits 0/7. Concurrent polls waited during a deliberately incomplete end snapshot, then fetched the published status with the complete snapshot and correct exit code. First-Spark progress parsed completion correctly.

Scratch evidence: `synthetic_review.py`, `synthetic-results.json` and `guard/sitecustomize.py` in this session’s `scratchpad/review7/work`.

## Findings

None. No remaining defect blocks measured training at this changed-risk gate; no nonblocking improvement is required by this review.

## Limits

No `.env` access, SSH/network, model loading, extraction, real scoring or training; no restricted item text quoted. Python used repository `uv run --no-sync`, every requested environment setting and scratch caches. Pytest used `-p no:cacheprovider` and excluded the secret-value consistency test. A Python audit guard enforced repository-write, `.env` and network restrictions. `make check` was not run because its secret scan reads `.env`.

Docker and Linux host interfaces were simulated. Local macOS `pgrep` could not enumerate processes, so concurrent checks used the actual detached PID’s liveness through a simulated `pgrep`; remote Linux process enumeration remains unverified.

## Outcome

**Disposition: pass for `93bb7574b2952a4d7bb507d0b087bf280aa472b8`**

Full review: not due (targeted changed-risk audit; unchanged task-4 scientific coverage retained).

The completion-handoff blocker is closed. Continue the authorised batch under its existing gates and limits.

# B-2026-10-10: transient-connectivity re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s change; personal project context was not used.

## Gate

Targeted engineering re-review before resuming the EXP-019 coordinator. Unchanged scientific and engineering coverage from the accepted review remains valid.

## Coverage

- Exact range: `93bb7574b2952a4d7bb507d0b087bf280aa472b8..c7d8be4e0464de2ba6aad8013165a4cc39404177`.
- Commits: `79fad93`, `5224b7f`, `289b897`, `558a814`, `f6b4b05`, `c7d8be4`. Code changes are confined to `c7d8be4`; other commits contain documentation and receipts.
- Reviewed all four requested diffs: `src/evalaware/compute/spark.py`, `scripts/coordinate_exp019.py`, `tests/test_spark.py`, `tests/test_sft_coordinator.py`. Inspected relevant unchanged callers and transitions in `scripts/run_spark_sft.py` and `src/evalaware/sft/{spark_run,coordinator}.py`.
- Read STATUS, AGENTS, review-step, relevant plan/authorisation context, the previous review and the batch log’s last entries. Result receipts were not re-reviewed.
- Initial/final HEAD: `c7d8be4e0464de2ba6aad8013165a4cc39404177`. Initial `git status --short`: empty. Final `git status --short --branch`: `## main` only. No repository writes, staging or commits.

## Verification

**110 repository tests passed**, covering Spark access, coordinator, shared launcher and environment helpers. One unchanged environment smoke was deselected after the guard rejected its direct Python subprocess, which bypasses the required `uv` wrapper. Ruff lint/format and range `git diff --check` passed.

**96 independent synthetic checks: 74 passed, 22 failed.** Failures comprise twelve reconnect counterexamples, six reachable-probe error cases and four timeout-compatibility cases below.

Passing cases covered direct poll/re-read failures, both stop branches, S3 failures, fetches while connectivity remained down, durable launch-intent reconciliation, incident/pending-stop recovery, verified-stop requirements and identity discovery remaining closed through repeated failures. Scratch evidence: `scratchpad/review8/work/test_transient_review.py` and `synthetic-results.xml`.

## Findings

1. **High — engineering/recovery defect; blocks coordinator resumption.**
   Child-process transport failures are classified using a later reachability probe (`scripts/coordinate_exp019.py:108`, `:147`, `:234`, `:309`). If connectivity returns before that probe, `finish` stops and closes the attempt, `terminate` closes it and clears `pending_stop`, and `launch` records a refused launch. Submission may already have started the detached job before its acknowledgement was lost; current reachability cannot establish refusal. Training and NLL counterexamples reproduce this with child exits 1 and 255.
   **Required fix:** propagate a sanitised transport-specific outcome from the child. Defer affected fetches and retain an open launch intent regardless of subsequent connectivity. Add recovered-before-probe regressions.

2. **Medium — engineering/failure-handling regression; blocks coordinator resumption.**
   `reachable` catches only `SparkUnreachableError` (`scripts/coordinate_exp019.py:117`). A reachable command failure, such as the work-root prologue exiting 1, escapes from its callers instead of persisting their previously reviewed closed handling. Six synthetic cases leave the ledger without the required stop.
   **Required fix:** handle nontransport probe failures explicitly and persist a closed stop, retaining any pending termination and unresolved launch intent.

3. **Low — shared API compatibility regression; can follow.**
   Timeout translation applies to the first Spark too (`src/evalaware/compute/spark.py:307`), replacing `TimeoutExpired` with a `RuntimeError` subtype. Differential checks against the accepted commit confirm the change for `run`, `probe`, `put_bytes` and `fetch_bytes`. Existing `RuntimeError` catches remain compatible; no repository caller catching only `TimeoutExpired` was found.
   **Required fix:** preserve timeout catchability through a compatible exception or scope the translation to coordinator use; add compatibility coverage. This does not independently block EXP-019 resumption.

## Limits

No `.env`, artifact access, SSH/network, model loading, extraction, scoring or training. Coordinator and launcher functions were exercised only with fakes and scratch paths. Python used repository `uv run --no-sync`, all requested environment settings, scratch caches and pytest without its cache provider; the secret-value consistency test was excluded. Guards enforced repository-write, `.env`, artifact and network restrictions. Live remote behaviour was not tested.

## Outcome

**Disposition: fix-before-use for `c7d8be4e0464de2ba6aad8013165a4cc39404177`**

Full review: not due (targeted connectivity-risk audit; unchanged task-4 scientific coverage retained).

Keep the coordinator loop paused until findings 1–2 are repaired and re-reviewed. Finding 3 can follow.

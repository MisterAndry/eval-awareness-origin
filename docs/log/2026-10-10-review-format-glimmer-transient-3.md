# B-2026-10-10: transient-connectivity re-review 3

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repair. Personal project context was not used.

## Gate

Third targeted engineering re-review before resuming the EXP-019 coordinator. Review-step applied within the owner’s read-only constraints; unchanged coverage retained.

## Coverage

- Exact range: `7b97bd48ff75dda3f28ad7186d37a747dbf7cf6f..72ccf8da4930fb436af3498f10e388a8bca3770a`.
- Sole commit: `72ccf8da4930fb436af3498f10e388a8bca3770a`.
- Changed files: `scripts/run_spark_sft.py`, `tests/test_sft_coordinator.py`, the batch log and transient re-review 2 record.
- Requested diffs for `src/evalaware/compute/spark.py`, `scripts/coordinate_exp019.py` and `tests/test_spark.py` are empty. Their relevant paths were traced only to verify the repaired transport contract.
- Read STATUS, AGENTS, review-step, relevant plan/authorisation context, prior review and latest batch entries.
- Initial/final HEAD: `72ccf8da4930fb436af3498f10e388a8bca3770a`. Initial `git status --short`: empty; final `git status --short --branch`: `## main` only. No repository writes, staging or commits.

## Verification

**116 relevant repository tests and 100 independent synthetic cases passed**, across corrected runs. Initial scratch-harness guard/path errors were corrected; no repository defect caused those failures. One unchanged environment smoke was deselected because it invokes Python directly. The secret-value consistency test was excluded. Changed-file Ruff lint/format and range `git diff --check` passed.

The prior blocking finding is resolved: `transport_checked` rejects 255 before consuming staged-code or reservation stdout (`scripts/run_spark_sft.py:107`, `:134`, `:141`), reaching exit 75 through `cli` (`:445`). Integrated training/NLL cases tested empty stdout, expected markers and transport exceptions.

Checks covered status poll/re-read, fetch in `finish` and `terminate`, both pending-stop reconciliation branches, S3 and child launch submission. Deferrals preserved ledger state; submitted launches retained one open intent. Confirmed incidents retained their durable batch stop and pending stop. Recovery required a verified stop before retry. No duplicate/concurrent launch, invented outcome or lost stop was found.

Reachable failures retained closed handling. Identity discovery remained closed through repeated 255/timeouts and recovered with redaction. First-Spark `RuntimeError` catchability and `TimeoutExpired` behaviour remained compatible across `run`, `probe`, upload and fetch.

Scratch evidence is in the supplied review10 working directory: `test_transient_review3.py` and repository/synthetic result XML files.

## Findings

None. No blocking defect or separate nonblocking improvement found.

## Limits

No `.env` or artifact access, SSH/network, model loading, extraction, scoring or training. Script functions ran only with fakes and scratch paths; the live coordinator was not run. Python used repository `uv run --no-sync`, all requested environment settings, scratch caches and pytest without its cache provider.

The documented recovery cost remains: transport loss after the S3 receipt can consume a run name; verified reconciliation records a lost attempt, and retry uses a fresh name.

## Outcome

**Disposition: pass for `72ccf8da4930fb436af3498f10e388a8bca3770a`**

Full review: not due (targeted transport repair; accepted task-4 full coverage retained).

Coordinator resumption is unblocked by this review. The existing result-review gate remains required.

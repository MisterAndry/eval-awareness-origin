# B-2026-10-10: third targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repairs. Personal project context was not used.

## Gate

Targeted engineering/integration review before measured training. Command provenance, Docker inspection failure handling and estimate floors pass. Incident-first polling works in ordinary execution, but its durable batch stop remains incomplete; the end-counter repair also introduces a completion race.

## Coverage

- Exact range: `3baaa98c94c56296ebf91f9dce32539986e2280e..ea0bda08d6296c4695f048379a62996a39d1def6`.
- Commit: `ea0bda08d6296c4695f048379a62996a39d1def6` — exact command builders, incident-first polling, fail-closed Docker inspection, admitted-only estimates.
- Reviewed all eight changed files: `src/evalaware/sft/{spark_run,coordinator}.py`, `scripts/{run_spark_sft,coordinate_exp019}.py`, `tests/test_sft_coordinator.py`, EXP-019’s README, the batch log and the stored second re-review.
- Read the batch log’s last entry, review-step skill, STATUS, applicable AGENTS/Stage 2/authorisation rules and EXP-017 command receipts. Traced relevant consumers only; unchanged scientific coverage was retained.
- Initial and final `git status --porcelain=v1`: empty, clean. Initial/final HEAD: `ea0bda08d6296c4695f048379a62996a39d1def6`. No repository writes, staging or commits.

## Verification

**128 focused tests passed:** `test_sft_coordinator`, `test_sft_spark_run`, `test_spark`, `test_capability`. Changed Python files passed Ruff; range `git diff --check` passed.

**348 scratch assertions** checked production admission/orchestration and synthetic recovery:

- Builders reproduce all ten EXP-017 training and ten adapter-NLL manifest commands byte for byte. All 43 recorded training/capability commands match both HEAD’s and the base’s CLI output, including base NLL, MMLU and IFEval.
- Production admission rebuilds expectations; training and NLL reject execution drift and whitespace-only differences. The NLL orchestration refuses a builder mismatch.
- Ended memory/OOM incidents normally persist a stop; post-run OOM increments are excluded. Docker discovery, stop and verification failures never certify absence; unverified termination leaves the attempt open and stops the ledger.
- Ordinary failures retain their failure count; launch interruption resumes polling; an overlapping step is refused. Estimates stay above defaults for both job types, including short admitted runs and failures.

Scratch evidence: `synthetic_review.py`, `recovery_checks.py`, their result JSON files, `incident-crash-ledger.json` and `guard/sitecustomize.py` in this session’s `scratchpad/review4/work`. The audit guard’s initial directory-relative deletion false positive was corrected before the final passing suite.

## Findings

1. **High — residual F2 engineering/integration defect; incident stop can be lost on restart.** The newly reachable ended-incident path saves a closed, failed attempt before persisting `ledger.stopped` (`scripts/coordinate_exp019.py:165`, `:170`, `:172`). Interrupting immediately after that first save leaves `stopped=null`; recovery treats it as an ordinary failure (`src/evalaware/sft/coordinator.py:434`, `:443`, `:451`). The actual coordinator restart submitted `--tag retry1` after a synthetic ended OOM incident. **Required fix before measured training:** persist the incident stop before fallible termination/fetch work and ensure closing the attempt cannot expose a retry-eligible ledger without that stop. Add an interruption/restart regression.

2. **Medium — new engineering integration defect; normal completion can stop the batch.** The wrapper publishes `exit_code` before completing `end.txt` (`src/evalaware/sft/spark_run.py:329`, `:331`). The new consumer immediately requires `oom_end` once exit exists (`src/evalaware/sft/coordinator.py:475`); its temporary absence becomes a persisted stop (`scripts/coordinate_exp019.py:153`). A barrier in the generated wrapper reproduced exit 0 with an unfinished end snapshot and action `unknown`. **Required fix before measured training:** publish completion after the end snapshot is complete, or handle bounded finalisation separately while continuing to reject genuinely unreadable records. Test the producer/consumer interleaving.

3. **Low — engineering robustness improvement; non-finite malformed status escapes persistence.** `int(float(value))` raises `OverflowError` for `inf` (`src/evalaware/sft/spark_run.py:424`), outside the repaired exception handler (`scripts/coordinate_exp019.py:142`). Reproduction leaves `ledger.stopped` unset. The open attempt still prevents another launch, so this can follow. **Required follow-up:** reject non-finite values consistently and persist the unreadable-status outcome.

## Limits

No `.env` access, network/SSH, model loading, extraction, real scoring, training or adapter scoring occurred. No restricted item text is quoted. Python used repository `uv run --no-sync`, every requested environment setting, scratch cache/temp directories and pytest `-p no:cacheprovider`; the secret-value consistency test was not selected. `make check` was not run because its secret scan reads `.env`. Host behaviour was simulated.

## Outcome

**Disposition: fix-before-use for `ea0bda08d6296c4695f048379a62996a39d1def6`**

Full review: not due (targeted changed-risk audit; unchanged task-4 scientific coverage retained).

Return findings 1–2 to the authorised writer and re-review those repairs before measured training.

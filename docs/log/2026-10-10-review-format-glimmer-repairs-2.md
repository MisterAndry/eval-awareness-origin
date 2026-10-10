# B-2026-10-10 “format glimmer”: second targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repairs; personal project context was not used.

## Gate

Targeted engineering/integration re-review before use. F3 is resolved. F4’s ordinary-failure fetch, durable intent and locking repairs pass; F5’s overhead, reserve and duration validation pass. F1 and F2 remain incomplete, and retry recovery exposes an additional budget defect.

## Coverage

- Exact range: `37082108d29e4273c82e2d8ebc3d78f3b974fcf1..3baaa98c94c56296ebf91f9dce32539986e2280e`.
- Commits: `f7fb8a98c8d657e6670f0cc93dfeac1fdd7b4759`, `ec27deeb391d015fcbf7666105e990d6463873f3`, `3baaa98c94c56296ebf91f9dce32539986e2280e`.
- Inspected requested diffs and integrated source: `src/evalaware/sft/coordinator.py`, `scripts/coordinate_exp019.py`, `src/evalaware/sft/spark_run.py`, `src/evalaware/compute/spark.py`, EXP-019’s README, `tests/test_sft_coordinator.py`, `tests/test_spark.py`. Read the other range changes: STATUS, batch log and prior repair-review record.
- Traced actual launch/capability/fetch orchestration in `scripts/run_spark_sft.py`, `evals/capability.admit_run`, command parsing, `sft/spark_run.container_command` and trainer arguments.
- Read the batch log’s last three entries, authorisation, applicable review-step instructions, STATUS, AGENTS, research-plan §4 and second-Spark rules. Unchanged task-4 scientific coverage is retained.
- Initial `git status --short` and final `git status --porcelain=v1`: empty, clean. Initial/final HEAD: `3baaa98c94c56296ebf91f9dce32539986e2280e`. No repository writes, staging or commits.

## Verification

**118 focused tests passed:** `test_sft_coordinator`, `test_spark`, `test_sft_spark_run`, `test_capability`. Changed Python files passed Ruff; range `git diff --check` passed.

Fifty scratch checks plus a separate budget-boundary reproduction exercised actual generated commands, synthetic fetched runs, shell polling/stopping, coordinator failure handling, crash reconciliation, locking and accounting. The command fixture genuinely uses the launch/capability CLI. Missing adapter use, wrong NLL digest and another training run’s adapter mount are rejected. Partial identity remains closed on repeated calls. Failed training is fetched without an adapter, durably recorded and retry-eligible; simulated interruption resumes polling; overlapping steps are refused. Fetch/admission overhead and cleanup reserve are charged.

Python used repository `uv run --no-sync`, all requested environment settings, a scratch UV cache and pytest `-p no:cacheprovider`. An audit hook blocked `.env` access, repository mutations, network and SSH. A scratch guard’s initial false positive on directory-relative deletion was corrected before the final passing suite. The secret-value consistency test was not selected.

Evidence: `review_repairs_2.py`, `budget_boundary.py` and `guard/sitecustomize.py` in this session’s `scratchpad/review3/work`.

## Findings

1. **High — numerical/integration defect; F1 remains incomplete: executable provenance still admits command drift.** Training checks mount suffixes and arguments after the image, leaving execution-affecting Docker settings unchecked (`src/evalaware/sft/coordinator.py:119`, `:127`). Synthetic complete runs remain admitted with another mount root, another working directory, a shadow mount over `/code/scripts`, or another `PYTHONPATH`. Newly reused capability admission checks the manifest image rather than the command’s actual image and also accepts another code-root suffix (`src/evalaware/evals/capability.py:857`, `:866`); integrated NLL admission accepts a wrong command image and omitted/wrong template options. **Required fix:** validate actual image position, exact mount sources, working directory, Python environment, template and producer options against the generated launch contract; reject extra mounts/options that alter execution. Add integrated rejection tests.

2. **High — engineering stop defect; F2: completed runs bypass incident handling.** `poll_decision` returns `fetch` before examining memory or OOM evidence (`src/evalaware/sft/coordinator.py:508`). Exit 0 or 137 therefore masks a recorded 7 GiB minimum or increased OOM count. The CLI reproduction with exit 137 records an ordinary failure and authorises a retry without stopping the coordinator (`scripts/coordinate_exp019.py:140`). The repository test explicitly expects this bypass (`tests/test_sft_coordinator.py:352`). **Required fix:** examine completed-run incident evidence before admission/retry, using start/end OOM evidence to delimit the run; persist the batch stop even when its container has already exited.

3. **High — engineering termination/recovery defect; F2/F4: failed inspection can certify absence.** Polling hides Docker failure as `up 0` (`src/evalaware/sft/spark_run.py:320`). Stop discovery treats failed `docker ps` as an empty result and returns successful `absent`; verification likewise ignores inspection status (`:356`, `:359`). Synthetic shell execution reproduces exit 0 while the container remains active. The CLI then records a retry-eligible failure with termination unverified (`scripts/coordinate_exp019.py:148`, `:158`). Malformed numeric poll output instead raises without invoking stop. **Required fix:** propagate inspection failures, distinguish confirmed absence from unavailable status, and handle malformed readings through a persisted closed outcome. Prevent retry until termination is verified.

4. **Medium — newly exposed resource-accounting defect; F4/F5: early failure prices a full retry as a short run.** The repaired failure path now reaches an estimator that uses every completed attempt, including truncated failures (`src/evalaware/sft/coordinator.py:425`). A five-minute first failure replaces the eight-hour training estimate. Boundary reproduction: environment 51.5 h permits the initial launch; after that failure, retry is authorised at predicted total 52.167 h, while the unchanged eight-hour estimate plus cleanup requires 60.083 h (`:489`). **Required fix:** retain the full-run estimate until an admitted complete run supplies a replacement; charge failed attempts as spent time without letting short failures lower the retry estimate.

## Limits

No `.env` was read. No network/SSH, 7B model loading, extraction, real black-box scoring, training or adapter scoring occurred. No restricted item text is quoted. Host behaviour was tested synthetically, not audited live. `make check` was not run because its secret scan is prohibited here. Unchanged scientific artifacts were not re-reviewed.

## Outcome

**Disposition: fix-before-use for `3baaa98c94c56296ebf91f9dce32539986e2280e`**

Full review: not due (targeted changed-risk audit; unchanged task-4 full-review coverage remains completed).

Return these repairs to the authorised writer, then re-review the changed risks before use.

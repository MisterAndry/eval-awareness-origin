# B-2026-10-10 “format glimmer”: targeted repair re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol`, xhigh (runtime selection not independently attested). Cross-family review of Claude Code’s repairs. Personal project context was not used as evidence.

## Gate

Engineering and numerical/integration re-review before scoring or measured training. **R2 and R5 are resolved; R1, R3 and R4 remain incomplete.** Unchanged task-4 coverage is retained.

## Coverage

- Exact range: `80b768755f6b5297f7bd520d4716d58587d62ae9..37082108d29e4273c82e2d8ebc3d78f3b974fcf1`; one commit, `37082108d29e4273c82e2d8ebc3d78f3b974fcf1`.
- Read all 11 range files: `src/evalaware/sft/coordinator.py`, `scripts/coordinate_exp019.py`, `src/evalaware/probes/glimmer.py`, `src/evalaware/compute/spark.py`, `configs/probe/glimmer-exp019.yaml`, both EXP-018/019 READMEs, `tests/test_sft_coordinator.py`, `tests/test_spark.py`, the batch log’s repair entry and the prior task-4 review record.
- Checked callers/consumers: `sft/spark_run.py`, `scripts/run_spark_sft.py`, `scripts/run_sft.py`, `sft/train.py`, `evals/capability.py` (including admission, `check_items` and `heldout_expectations`), extraction orchestration, configs and path handling. Governance: review-step skill, STATUS, AGENTS §5, research-plan §4, REGISTRY, batch authorisation and ADR-0021’s second-Spark rules.
- Initial and final `git status --porcelain`: empty (clean). Initial and final HEAD: `37082108d29e4273c82e2d8ebc3d78f3b974fcf1`. No repository writes, staging or commits.

## Verification

117 focused repository tests passed (`test_sft_coordinator`, `test_spark`, `test_sft_spark_run`, `test_glimmer`, `test_capability`); 28 independent scratch checks passed, including assertions reproducing the defects below. Changed Python files passed Ruff; range `git diff --check` passed. Python used repository `uv run --no-sync`, the requested offline/no-bytecode settings, a scratch UV cache and pytest `-p no:cacheprovider`. The secret-value consistency test was not selected.

R1’s training checks reject swapped arms, partial budgets, wrong declared commit/image/input and mismatched adapter weights. Extraction and analysis re-admit ledger runs. Actual launch/capability CLI names match `run_name_for`/`nll_tag` for initial attempts and both retry combinations; attempt directories are distinct. Serial decisions wait, and remote reservation/noclobber prevent reuse of an attempt. R2 refuses missing, extra, multidimensional, reordered and non-finite NLL rows and wrong/nonpositive counts. R5 preserves the headline rules: independent interval arithmetic confirms 95% per-time versus 98.33% change intervals; the corrected token formula gives approximately 7.8 h, and category wording now matches endpoint-based classification.

Scratch evidence: `review_repairs.py` and `sitecustomize.py` under `/private/tmp/agent/project/session-c8eb4f96ff0fbde7/scratchpad/review2/work`.

## Findings

1. **F1 — High; numerical/rule defect (R1): admission does not establish executable provenance.** Training and NLL gates (`src/evalaware/sft/coordinator.py:82`, `:142`) ignore the recorded command; NLL also omits mounted-code/lock validation. Synthetic NLL runs with a wrong code mount, omitted `--adapter`, or wrong `--sha256` are accepted; existing `src/evalaware/evals/capability.py:823` admission rejects all three. A six-slot synthetic ledger passes real `exp019_admitted` and produces an extraction plan despite malformed producer commands. **Required fix:** validate training commands against the declared code/image/input contract; reuse capability admission for NLL, bind adapter mount/use to the admitted training attempt, and retain coverage checks. Add integrated rejection tests.

2. **F2 — High; engineering stop defect (R3): a host-memory incident leaves the job running.** `scripts/coordinate_exp019.py:87` saves `stopped` and returns without stopping the active container; subsequent steps stop before polling (`:194`). A synthetic 7 GiB monitor triggers only a progress query and ledger write. Missing monitors are also ignored indefinitely (`:82`), disabling incident detection. **Required fix:** stop only the identified owned job, verify termination and record its outcome; bound startup grace and fail closed on missing/stale monitoring. Implement the ADR-0021 incident checks, including OOM events, or provide concrete authorised supervision.

3. **F3 — Medium; confidentiality/prospective gap (R4): partial identity output still fails open.** `src/evalaware/compute/spark.py:233` uses semicolon-separated commands and accepts any three nonempty lines. If `id -un` fails but home/short-host/FQDN succeed, overall exit is zero: identity is marked loaded and the undiscovered user leaks in both the next and later diagnostics. **Required fix:** verify each required identity field and command independently, with structured output and a sanitised failure; test missing user/home/host fields, not only empty output.

4. **F4 — Medium; engineering recovery defect (R3): ordinary failures and launch interruption break resumption.** Polling always fetches training with `--adapter` (`scripts/coordinate_exp019.py:99`); the real fetch CLI unconditionally checks the final adapter (`scripts/run_spark_sft.py:416`). A first failed training with no final `run.json` becomes a terminal fetch failure, never a recorded failure eligible for its retry. A crash after remote launch but before `:165`–`:166` leaves no persisted attempt; replay selects launch rather than reconciliation. `running 0` without an exit file also waits indefinitely (`:92`). **Required fix:** fetch failure diagnostics without requiring successful artifacts, record the first failure and allow the registered retry; persist launch intent before submission, reconcile uncertain outcomes and missing exits, and lock ledger updates against overlapping steps. Keep genuine fetch/admission uncertainty closed.

5. **F5 — Medium; resource-accounting defect (R3): the 60 h check omits required overhead.** `src/evalaware/sft/coordinator.py:279` sums environment plus launch-to-remote-end intervals; polling takes `ended` from the remote snapshot (`scripts/coordinate_exp019.py:109`). Fetch and cleanup have no ledger charges/reserve, although EXP-019 README `:81` includes both. A synthetic fetch leaves used time unchanged. `init --env-hours nan` also passes through and disables the comparison (`src/evalaware/sft/coordinator.py:350`). **Required fix:** account for all registered remote work and reserve cleanup overhead before launches; validate finite, nonnegative durations and estimates on init/load.

## Limits

Constraint deviation: initial test imports invoked `utils.paths`’ automatic repository `.env` loader without an explicit disable or access guard; I cannot certify no-`.env` compliance for those runs. No values were displayed. All reported checks were repeated with `PYTHON_DOTENV_DISABLED=1` and an audit hook blocking repository `.env` opens; explicit `SparkAccess` tests used synthetic environments.

No network/SSH, 7B model loading, activation extraction, real black-box scoring, training or adapter scoring occurred. No restricted item text is quoted. Coordinator checks used synthetic files and mocked remote calls; live-host behaviour was not audited. `make check` was not run because of its secret scan. No unchanged scientific result or design was re-reviewed.

## Outcome

**Disposition: fix-before-use for `37082108d29e4273c82e2d8ebc3d78f3b974fcf1`**

Full review: not due (targeted repair audit; the unchanged task-4 full review remains completed).

Return F1–F5 to the authorised writer, then re-review their changed risks before scoring or measured training. No new scientific choice is required by these repairs.

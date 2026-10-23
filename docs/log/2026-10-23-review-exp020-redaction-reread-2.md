# Review: EXP-020 redaction reread repair

## Who

Codex, GPT-6 family, high-effort independent review; fresh and cross-family from author Claude Code Opus 5.5.

## Gate

Targeted re-review under AGENTS.md §5 before resuming EXP-020 in B-2026-10-14. **The flush defect is repaired, but one material stop bypass remains in coordinator polling.**

## Coverage

Exact range: `ed6e1cc0bf96e68205b06b4504a3c81b24b1052f..43b3220f208e1000787792f141bfa7835ae82f7b`.

Commits: `c3efae88920d8dcdcee3f0d27ee930bf1b108029` (repair, tests and records), `43b3220f208e1000787792f141bfa7835ae82f7b` (docstring).

Read all six changed files: `src/evalaware/compute/spark.py`, `scripts/run_spark_sft.py`, `tests/test_spark.py`, `docs/TODO-for-human.md`, the batch log and the stored first review. Also read relevant implementations and tests in `scripts/coordinate_exp019.py`, `src/evalaware/sft/{coordinator,spark_run}.py`, `tests/test_sft_{coordinator,spark_run}.py`, repository-consistency tests, path handling, AGENTS.md, STATUS, Stage 2 plan excerpts, REGISTRY, EXP-020 instructions, ADR-0021 and the second-Spark configuration.

Executed:

- Spark, Spark-run and coordinator tests: **255 passed**.
- Repository-consistency tests: **4 passed, 1 deselected**, excluding the `.env` reader.
- Independent SCRATCH characterizations: **40 passed**, including **eight reproductions of finding 1**.
- Offline ledger inspection, local resume simulation, git boundary, whitespace and cleanliness checks.

Used the prescribed offline execution environment, disabled automatic dotenv loading and directed temporary files into SCRATCH. Confirmed `evalaware.__file__` points into REPO. REPO remained clean.

## Verification

- **Original flush reproduction is closed.** Before and after state checks each use one `run`. A post-flush HTTP 503 plus redacted memory produces exit **3**, receipt status `problems`, health **200 → 503**, one mutation, one post-check and no pause. The later healthy reply remains unconsumed. The new integration test faithfully exercises real `SparkAccess`, redaction and receipt handling.
- **Nonzero exits are preserved.** Tested exits **1, 2, 75, 137, 255 and −9**, both initially and following a redacted successful query. No failed reply was replaced or followed by another pause. Exit 255 reaches `check` as `SparkUnreachableError`; flush transport checks retain their handling.
- **Probe recovery is compatible with current-state S3 eligibility.** Earlier excess GPU processes or our processes/containers can disappear before the accepted reading; S3 permits waiting for a passing reading. In flush preflight, the final probe determines the memory-only failure before the single state check. The reread delay therefore precedes that decision; the former delayed state replacement is gone. The ordinary probe-to-state-to-mutation sampling gap remains.
- **Poll safety is incomplete:** published exit codes **0/137** and persistent memory/OOM incident fixtures survived rereading, but explicit query failures can disappear: finding 1. `progress` remains display-only.
- **Finding 2’s counts are corrected:** at most **three queries**, with **15 + 60 = 75 seconds** of added sleep; **15 unstarted jobs**, comprising five NLL boundaries at **40 GiB** and ten MMLU/IFEval boundaries at **56 GiB**. These are potential flush boundaries.
- The actual ledger remains **4,786 bytes**, SHA-256 `37014e6c5c4019e5caef2a68192174de9755746dff0b8debc94201111df4c762`: **23 jobs, seven admitted, one open, fifteen unstarted, zero failures**, no pending termination, pending flush or S3 wait. Used time at 09:43:42Z reproduces **87.0401 h**.
- `resume` and `resumes` are unchanged in this range. Tests retain refusal guards and old-ledger compatibility. Resuming a local copy changes only `stopped` and `resumes`; the next action polls `cap-ifeval-base-exp020`. Assuming successful completion/admission, the next launch is `cap-nll-wild-free-seed0-exp020`.
- The range changes no training/evaluation definition, registered scientific rule, threshold, metric, C, frozen recipe, redaction terms or repository `.env` check.

## Findings

1. **High — engineering stop policy — a replacement poll can erase an explicit query failure requiring inspection.**

   Evidence: `src/evalaware/compute/spark.py:499–504`; `scripts/coordinate_exp019.py:303–328`, `:336–338`; `src/evalaware/sft/coordinator.py:804–815`, `:824–825`; `src/evalaware/sft/spark_run.py:498–515`.

   A poll script can return exit **0** while reporting `up none` after failed Docker inspection. With an unrelated redaction collision in its timestamp, `read` discards that entire reply. A clean reply 15 seconds later reports `up 1`; the coordinator returns **0**, leaves `stopped` unset and records no inspection decision. The reviewed `poll_decision` classifies the first observation as `unknown`, which requires a persisted stop.

   Reproduced with real `SparkAccess` and fake subprocess replies for unreadable container state, wrapper state, start OOM counter and current OOM counter, through both the initial poll and its re-poll: **eight cases**. These failures can recover between readings, so the docstring’s assertion that poll stop evidence persists is insufficient. The nonzero-exit repair does not catch successful scripts containing failed subqueries.

   **Required fix:** preserve explicit poll query failures and other required stop evidence before replacing a redacted reply. Use conservative caller-specific recovery, or retain single reads where that evidence cannot be preserved. Add real-`SparkAccess` regressions for both poll call sites and correct the blanket safety claim.

## Limits

No `.env` file, network, SSH, live-machine command, model service or weights were used. No WildChat text was read or printed. Generated files stayed in SCRATCH.

Actual IFEval completion and admission remain unverified. The full suite, physical crash durability and excluded `.env` check were not exercised. The log’s rough **2–3%** collision-risk estimate remains heuristic.

## Outcome

The flush repair and corrected counts pass this re-review. The stopped ledger and recorded resumption sequence remain consistent. **Repair the remaining poll stop bypass before resuming the unattended chain.**

**Disposition: fix-before-use for `43b3220f208e1000787792f141bfa7835ae82f7b`**
Full review: not due (unchanged scientific construct, endpoint, identification design and stage gate; targeted operational re-review completed).

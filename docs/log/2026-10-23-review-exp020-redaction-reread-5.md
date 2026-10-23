**Who.**

Codex, GPT-6 family; fresh independent reviewer, cross-family from author Claude Code Opus 5.5.

**Gate.**

Targeted engineering review under AGENTS.md §5 before resuming EXP-020’s stopped coordinator in B-2026-10-14. **No material defect remains in the reviewed state.**

**Coverage.**

- Reversion: `2bfcbf3180354399e971238a0ad9fe91f7ea4ef9..69ac9fbeedc1a70e62a00b3affbb99ee2ca99793`, one commit.
- Net state since the stop: `c73599c38fe9233e707dbe4b9037480debdec6a3..69ac9fbeedc1a70e62a00b3affbb99ee2ca99793`.

Read the complete relevant diffs, AGENTS.md, all four preceding reviews, STATUS, the first two TODO items, batch authorisation and entries from 09:55Z onward, the repository’s review-step procedure, relevant plan/EXP-020/ADR-0021 provisions, implementations and tests. Inspected the actual coordinator ledger through the prescribed artifact override.

**Verification.**

1. **Tests:** coordinator, Spark and Spark-run: **256 passed**. Repository consistency: **4 passed, 1 deselected**, excluding the `.env` reader. Independent SCRATCH checks: **70 passed**. Ruff and both ranges’ whitespace checks passed. Confirmed `evalaware.__file__` points into REPO; final worktree clean.

2. **Reversion is exact apart from comments.** AST comparisons against `c73599c` matched the complete `poll`, `poll_decision` and `memory_incident` functions. Both poll sites use single `acc.run` calls (`scripts/coordinate_exp019.py:308`, `:322`). `poll_replaceable`, its constants and `keep_poll_reply` are removed. Defaults remain grace **900 s**, stale **600 s**, memory floor **8.0 GiB**, finalisation **600 s**.

3. **Regression is faithful.** `tests/test_sft_coordinator.py:723` uses real `SparkAccess`, synthetic redaction and fake subprocess replies at both sites; it verifies exit **3**, persisted unreadable status, retained `<redacted>` and an unconsumed clean reply. Independent coverage added **32 poll cases**, including either timestamp, stale monitoring, query failures, stalled finalisation, memory/OOM evidence and published exits. All stopped without replacement. All **41 pre-stop coordinator test functions** remain; the five deleted repair-test functions concern the removed replacement/whitelist path.

4. **Remaining replacement reads are appropriately confined.** The only production callers are the probe (`src/evalaware/compute/spark.py:513`) and display-only progress (`scripts/run_spark_sft.py:614`). Reads remain bounded at **three queries**, with **15 + 60 = 75 seconds** added sleep. Independent checks preserved **12 nonzero-exit cases** and **eight explicit `!unreadable` query failures**. A complete later probe remains acceptable for current-state S3 eligibility: ordinary resource shortfalls already permit waiting. Flush preflight derives eligibility from the final probe before its single state check.

5. **Flush and mutation safeguards remain intact.** State checks before/after flushing and every mutation retain single `run` calls. The retained integration regression preserves a post-flush **503** plus redacted memory: exit **3**, one flush, one post-check, no replacement. Pending-flush blocking still requires `resolve-flush`.

6. **Resume and saved state are consistent.** The ledger is **4,786 bytes**, SHA-256 `37014e6c5c4019e5caef2a68192174de9755746dff0b8debc94201111df4c762`: **23 jobs, seven admitted, one open, fifteen unstarted, zero failures**; no pending termination, pending flush or S3 wait. Used time at the stop reproduces **87.0401 h**. Refusal guards preserve object/file state; invalid notes are rejected. Resume preserves second-failure, ceiling and S3-wait policies. A scratch-copy resume changes only `stopped` and `resumes`; the next fake step polls **`cap-ifeval-base-exp020` exactly once**. Seven existing runner links agree with the ledger.

7. **Records and boundaries are accurate for this gate.** The standing authorisation is recorded narrowly: inspect a redaction-related unreadable stop; resume only when running or ended normally; otherwise await the owner. `resume` remains an operator command, with that authority enforced procedurally. The five corrected entry times match UTC commit timestamps. The probability estimate reproduces as **26.0–28.2%** for 60–66 polls, subject to its heuristic rate assumption. No training/evaluation definition, registered rule, threshold, metric, C, frozen recipe, redaction terms or repository `.env` check changes. Both declared execution versions remain `447cb70221fc6776a64fea95a0c41f5b83800227`.

**Findings, ranked.**

None requiring correction before use. No material defect remains.

**Limits.**

No `.env`, network, SSH, live-machine command, model service, weights or WildChat text was accessed. Dotenv loading was disabled; generated files stayed in SCRATCH. The actual ledger remained unchanged.

Actual IFEval completion/admission and current machine health remain unverified. Historical invocation hashes, the full suite, crash durability and the excluded `.env` check were not exercised.

**Outcome.**

The reversion and net state pass this resumption gate. Proceed through the recorded inspection, noted resume and normal polling/admission sequence under the standing authorisation.

**Disposition: pass for `69ac9fbeedc1a70e62a00b3affbb99ee2ca99793`**
Full review: not due (unchanged scientific construct, endpoint, identification design and stage gate; targeted operational review completed).

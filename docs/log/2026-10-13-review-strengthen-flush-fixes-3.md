# Review: B-2026-10-13 strengthen-flush fixes, third follow-up

## Who

Codex, GPT-6 family, high-effort review; fresh independent reviewer, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 of T1–T5 and the changed flush grammar, persistence and recovery paths, before EXP-020’s unattended chain is used.

## Coverage

Exact range: `a37688a451688fb9ceed6b4c0f3757223d889a9b..a4f94a8ecd9cfc6aa705de2d6ce79d0c83c948b6`.

One commit: `a4f94a8ecd9cfc6aa705de2d6ce79d0c83c948b6`.

Read the changes and relevant surrounding code in all eleven changed files:

- `docs/STATUS.md`
- `docs/decisions/ADR-0021-dgx-spark-compute-platform.md`
- `docs/log/2026-10-13-batch-strengthen-planning.md`, including 21:45Z and 22:30Z
- `docs/log/2026-10-13-review-strengthen-flush-fixes-2.md`
- `docs/methods/compute.md`
- `scripts/coordinate_exp019.py`
- `scripts/run_spark_sft.py`
- `src/evalaware/compute/spark.py`
- `src/evalaware/sft/coordinator.py`
- `tests/test_sft_coordinator.py`
- `tests/test_spark.py`

Supporting reads covered AGENTS.md, research-plan context, relevant REGISTRY and EXP-020 operational instructions, path overrides, Spark-run and repository-consistency tests, other probe consumers, stored S3 receipts and EXP-019’s existing ledger.

Executed the prescribed offline import check, targeted pytest commands, scratch reproductions and Git range/cleanliness checks. Shell probes used stub commands; flush and coordinator functions used fakes. All writes stayed in SCRATCH.

## Verification

- Repository tests: **174 passed, 1 deselected** across Spark, coordinator, Spark-run and repository-consistency tests. The `.env`-reading test was excluded.
- Additional scratch checks: **31 passed**, including assertions characterizing the remaining defects.
- T1/T2/T5 fixtures now reject malformed GPU zero messages, repeated PIDs and container IDs, repeated inspections, misordered sections, trailing output, failed UID lookup, inconsistent pgrep exit 1, garbage df output and URL-like driver output. Parser refusals and post-check problems used fixed diagnostics or validated numerical fields.
- **Eight** injected interruptions around pending/outcome saves and **two** around owner-resolution saves retained safe process-restart behavior. No restart launched or repeated a flush while its pending flag remained.
- Mutation-path checks returned only **0 or 3**, never 10. Existing tests also cover exits 1, 75 and −9, preservation of unrelated stops and owner recovery.
- All **19 stored S3 receipts**—13 from EXP-019 and six from EXP-021—had driver and derived-reading formats compatible with reconstruction through the new parser. Raw stdout is not stored. No plausible valid output rejection was identified for these machines.
- EXP-019’s existing **12-job ledger** loaded with empty flush fields; its plan retains `flush=False`.
- Instrumentation observed **zero fsync calls** before the flush child ran and during the subsequent stop publication.
- Stored third-review SHA-256: `7939660d8b259520af8e31f8f02b92ecc853ea3feb3f01449d58928770620a5b`. Removing its final newline gives `0137091be4d4cc385c35cd35636c2e66461730876c2825b77b8d949b4d31d1eb`. Both match the logged prefixes.
- No changes were found to experimental inputs/results, scientific thresholds, the metric, C, registered decision rules or frozen recipes. REPO remained clean; range whitespace checks passed.

## Findings

1. **High — engineering — the sole flush block is not durably published.**

   Evidence: `scripts/coordinate_exp019.py:109`, `scripts/coordinate_exp019.py:400`, `scripts/coordinate_exp019.py:163`; `src/evalaware/compute/spark.py:689`.

   `save()` closes a temporary file and renames it, without syncing either the file or its parent directory. The flush child starts immediately after this returns. Atomic rename protects readers from partial publication, but does not guarantee persistence across a controller operating-system crash or power loss.

   The new design removes receipts from admission decisions. Consequently, losing the pending ledger update can leave the previous valid ledger with `flush_pending=None` after a remote mutation whose outcome is unknown. A restarted coordinator could then launch or flush again. This failure requires no local-file tampering. The process-interruption tests do not establish storage durability.

   **Required fix:** publish ledger updates with file flush/fsync, atomic replacement and parent-directory fsync before returning. Fail closed on publication or sync failure. Add ordering and failure-injection tests establishing that no child runs before durable pending publication, and that interrupted outcome publication preserves the restart block.

2. **Low — engineering — synthetic inconsistent probe inputs still receive permissive readings.**

   Evidence: `src/evalaware/compute/spark.py:59`, `src/evalaware/compute/spark.py:65`, `src/evalaware/compute/spark.py:216`, `src/evalaware/compute/spark.py:306`.

   A stub pgrep returning exit 0 with no PID becomes readable zero. A 400-digit non-negative load decimal passes the grammar and converts to infinity. These qualify the closed-grammar claims, but ordinary procps output and plausible `/proc/loadavg` readings do not exhibit them; load is informational.

   **Required fix:** require nonempty PID output for pgrep exit 0 and check converted load values with `math.isfinite`. Add regressions for both cases. These residual cases alone would not block use.

## Limits

No network, SSH, live Spark, real mutation, external model calls or weight loading was used. No `.env` files or EXP-021 checkpoint scores were read.

Hardware crash durability was not exercised; finding 1 follows from publication ordering and the absence of sync operations. The original third-review output was unavailable, so its newline claim was checked against logged digest prefixes. The full suite and unchanged scientific results were not re-reproduced. Restart guarantees assessed here concern coordinator-mediated operation.

## Outcome

The third review’s listed fixtures are repaired, and process-restart recovery works in the tested paths. **One material defect remains:** the ledger now carries the only flush block without durable publication. Repair finding 1 within this batch and re-review that changed risk before unattended use.

Full review: not due (unchanged construct, endpoint, identification design and scientific gate; targeted re-review requested)
**Disposition: fix-before-use for `a4f94a8ecd9cfc6aa705de2d6ce79d0c83c948b6`**

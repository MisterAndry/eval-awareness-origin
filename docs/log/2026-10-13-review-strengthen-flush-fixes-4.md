# Review: B-2026-10-13 strengthen-flush fixes, fourth follow-up

## Who

Codex, GPT-6 family, high-effort review; fresh independent reviewer, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 of U1–U2: durable coordinator-ledger publication and probe validation, before EXP-020’s unattended chain is used.

## Coverage

Exact range: `a4f94a8ecd9cfc6aa705de2d6ce79d0c83c948b6..e5532f87d35bf9c0efd30c73ee38900aa4f139be`.

One commit: `e5532f87d35bf9c0efd30c73ee38900aa4f139be`.

Read the changes and relevant surrounding content in all eight changed files:

- `docs/STATUS.md`
- `docs/decisions/ADR-0021-dgx-spark-compute-platform.md`
- `docs/log/2026-10-13-batch-strengthen-planning.md`, including 22:25Z
- `docs/log/2026-10-13-review-strengthen-flush-fixes-3.md`
- `scripts/coordinate_exp019.py`
- `src/evalaware/compute/spark.py`
- `tests/test_sft_coordinator.py`
- `tests/test_spark.py`

Supporting reads covered AGENTS.md, Stage 2 research-plan context, REGISTRY, EXP-020 operational instructions, compute methods, coordinator ledger/decision logic, flush callers, path overrides, Spark-run and repository-consistency tests, and EXP-019’s existing ledger.

Executed the prescribed offline import check, targeted repository tests, independent scratch tests, and Git range/cleanliness checks. Coordinator and flush calls used fakes; shell probes used stubs. Writes stayed under SCRATCH.

## Verification

- **176 repository tests passed, 1 deselected** across Spark, coordinator, Spark-run and repository-consistency tests. The `.env`-reading test was excluded.
- **15 independent scratch checks passed**, including assertions reproducing the findings below.
- The ordinary publication path syncs the file before rename and the directory afterward. Native macOS `F_FULLFSYNC` succeeded on both scratch file and directory descriptors. The emulated Linux branch followed **file fsync → rename → directory fsync**.
- Pending publication failures injected at **three stages**—file sync, rename and directory sync—produced **zero child calls**. Directory failure occurred after the pending ledger had become visible.
- For each of **four injected `F_FULLFSYNC` errors** (`EIO`, `ENOSPC`, `EINTR`, `EINVAL`), ordinary `fsync` succeeded and the coordinator still ran **one flush**, despite two failed full-sync operations before it.
- Directory-sync failure during the later save cleared the visible pending flag for flush exits **0 and 10**; a restarted step launched. For exits **3 and 75**, the flag remained and restart stopped with **zero child calls**.
- Outcome-receipt directory-sync failure raised after one fake mutation, preventing a successful return.
- U2 is repaired: pgrep exit 0 without a PID is unreadable; overflowing decimal load values are rejected as non-finite. Existing valid-probe tests passed.
- EXP-019’s existing **12-job ledger** loaded with empty flush fields; its plan retains `flush=False`. Existing stop, admission and S3-wait tests passed.
- Stored fourth-review SHA-256: `0c8128cf6f16bf25acfe62c3bc6dac4aa47947fd14914529e5dca4fec5d368c9`. Removing its final newline gives `4d14285de3696afd47f0bde5cdd1fa26431f00afe6a050099af3db53ed480bff`; both match the logged prefixes.
- No range changes affect scientific thresholds, pre-registered rules, the metric, C, frozen recipes or EXP-017/019 inputs/results. Ledger persistence is the shared operational change. REPO remained clean; range whitespace checks passed.

## Findings

1. **High — engineering — failed macOS full sync silently becomes weaker durability.**

   Evidence: `src/evalaware/compute/spark.py:719`, `src/evalaware/compute/spark.py:723`, `scripts/coordinate_exp019.py:403`, `scripts/coordinate_exp019.py:404`; tests at `tests/test_spark.py:484`.

   `sync_fd` catches every `F_FULLFSYNC` error and accepts ordinary `fsync` instead. On the coordinator’s Mac, that fallback does not establish the drive-cache durability this repair requires. The injected errors therefore allowed the flush child to run without successful full synchronization of either the pending file or its directory.

   A subsequent power loss could recover an older non-pending ledger after the remote mutation. This requires no file tampering. Counting calls to `sync_fd` does not test this failure path.

   **Required fix:** require successful `F_FULLFSYNC` on macOS; propagate failures, with explicit retry of interruptions if desired. Use ordinary `fsync` on platforms without that operation. Add file- and directory-level full-sync failure tests proving that no flush runs after failed pending publication. Apply the same contract to receipt publication.

2. **Low — engineering — post-rename failure contradicts the stated rollback guarantee.**

   Evidence: `src/evalaware/compute/spark.py:753`, `src/evalaware/compute/spark.py:758`, `src/evalaware/compute/spark.py:762`, `scripts/coordinate_exp019.py:410`, `tests/test_sft_coordinator.py:1515`, `docs/log/2026-10-13-batch-strengthen-planning.md:313`.

   Once rename succeeds, directory-sync failure raises while leaving the replacement visible. Consequently, a failed clearing save can leave `flush_pending=None`, and restart can launch. The new test raises before that save begins, so it does not establish the claimed retention after every failed later publication.

   Exits 3/75 retained the block in these checks. The observed clearing followed verified success or explicit no-mutation status, which limits this finding’s consequence.

   **Required fix:** test actual post-rename directory failures and correct the unconditional “old content stays” claims. To satisfy the requested flag-retention contract, preserve a conservative restart block when clearing publication reports failure.

## Limits

No network, SSH, live Spark operation, external model call or weight loading was used. No `.env` files or EXP-021 checkpoint scores were read.

Physical crash durability was not tested. Linux synchronization was exercised through its code branch on macOS, not a native Linux filesystem. The original fourth-review output was unavailable; its newline claim was checked against logged digest prefixes. The full suite, reported `make check` count and unchanged scientific results were not re-reproduced.

## Outcome

U2 is repaired, and successful publication has the intended ordering. **One material defect remains:** macOS full-sync failures still permit a flush under a weaker storage guarantee. Repair finding 1 and re-review that changed risk before unattended use.

Full review: not due (unchanged construct, endpoint, identification design and scientific gate; targeted re-review requested)
**Disposition: fix-before-use for `e5532f87d35bf9c0efd30c73ee38900aa4f139be`**

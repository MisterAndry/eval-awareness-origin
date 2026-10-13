# Review: B-2026-10-13 strengthen-flush fixes, fifth follow-up

## Who

Codex, GPT-6 family, high-effort independent review; fresh and cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 of V1–V2 and the EXP-020 release packet, before unattended use on the second Spark.

## Coverage

Exact range: `e5532f87d35bf9c0efd30c73ee38900aa4f139be..a17b89d528a8e840f1286d4523cda1d85b31cf18`.

Commits:

- `a80f949edb399af3f40e12e2a5fba8c84f4d92a3`: release packet.
- `a17b89d528a8e840f1286d4523cda1d85b31cf18`: V1–V2 fixes and stored fifth review.

Read every range diff and relevant surrounding content in all nine changed files:

- `docs/STATUS.md`
- `docs/TODO-for-human.md`
- `docs/decisions/ADR-0021-dgx-spark-compute-platform.md`
- `docs/log/2026-10-13-batch-strengthen-planning.md`, including 22:40Z and 22:50Z
- `docs/log/2026-10-13-review-strengthen-flush-fixes-4.md`
- `scripts/coordinate_exp019.py`
- `src/evalaware/compute/spark.py`
- `tests/test_sft_coordinator.py`
- `tests/test_spark.py`

Supporting reads covered AGENTS.md; Stage 2 research-plan context; REGISTRY; EXP-020’s README; datasets §5.2.3; compute methods; coordinator and Spark-run logic; path overrides; `pyproject.toml`; Spark-run and repository-consistency tests; and EXP-019’s stored ledger.

Executed the prescribed offline import check, targeted repository tests, independent scratch tests, digest and cost computations, and Git checks. Coordinator and flush functions used fakes; shell checks used stubs. All writes stayed under SCRATCH, with test writes under `tmp_path`.

## Verification

- **178 repository tests passed, 1 deselected** across Spark, coordinator, Spark-run and repository-consistency tests. The `.env`-reading test was excluded. Import resolved to `REPO/src/evalaware/__init__.py`.
- **51 independent scratch checks passed** on macOS/Python 3.11.15.
- For **five full-sync errors** (`EIO`, `ENOSPC`, `EINVAL`, `EBADF`, `ETIMEDOUT`), failures at either pending-file or pending-directory synchronization produced **zero child calls**, with no ordinary-`fsync` fallback.
- Native macOS publication succeeded for files and directories. The emulated platform without `F_FULLFSYNC` followed **file fsync → rename → directory fsync**; an injected `fsync` failure propagated.
- EINTR retries succeeded after **1, 100 and 10,000 interruptions**, only upon successful full sync. The loop has **no retry cap or deadline**. After 10,000 interruptions followed by `KeyboardInterrupt`, pending publication aborted with **zero child calls**, unchanged ledger content and no temporary file left.
- Clearing-save failures at **eight points**, for flush exits **0 and 10**, restored the pending flag when restoration succeeded. This included actual temporary-write/flush failures, file sync, rename, directory open/sync and interruption immediately after rename. All **16 cases** stopped the restarted step with **zero child calls**.
- Receipt file/directory sync failures propagated at both intent and outcome publication. Failed intent publication caused **zero fake mutations**; failed outcome publication raised after **one**, without returning success.
- The stored fifth review’s SHA-256 is `4d25a4bf33aad10bb5f40f667dbdfd6cc404c966ed87bd46ebaeace2fcf50ebf`. Removing its final newline gives `6716ef6ed20c42feb0797a8fc1d53de65b816f7011cdd3a3ba5aee436272181e`. Both match the logged prefixes.
- Release cost arithmetic reproduces **122.35–128.05 Spark hours**, **42.5158 GB** of weights, **44.8 GB** of checkpoints, **6.22–14.64 hours** for their fetch and **82.1 GB** of Mac storage. Packet cost estimates match EXP-020, except the free-disk snapshot noted below.
- The packet preserves the acceptance interval **[.581, .696]**, exact **12 M** fill, D8 lower bound **≥ .80**, independent data review before training, five seeds, capability routing and registered Next branches. Its opening explicitly prevents any start before the flush-path review passes.
- EXP-019’s **12-job ledger** remains compatible; its plan retains `flush=False`. Its persistence now inherits mandatory full sync. No range changes alter EXP-017/019’s scientific behavior, a pre-registered rule, threshold, metric, C or frozen recipe. REPO remained clean; range whitespace checks passed.

## Findings

1. **Low — engineering — restoration failure before rename can still leave the flag cleared.**

   Evidence: `scripts/coordinate_exp019.py:415`, `scripts/coordinate_exp019.py:418`; unconditional retention wording at `docs/decisions/ADR-0021-dgx-spark-compute-platform.md:180` and `docs/log/2026-10-13-batch-strengthen-planning.md:331`.

   After the clearing rename, an injected directory-sync failure followed by an independent restoration file-sync or rename failure left `flush_pending=None`. A healthy restart launched in **four cases**, covering exits 0 and 10. Restoration directory-sync failure after its rename instead left the pending flag visible and restart blocked.

   Thus, the residual exception includes restoration failures **before** its rename. These cases require two failures and follow verified success or explicit no-mutation status; they are not material under the requested ranking.

   **Required fix:** qualify the ADR/log guarantee as conditional on successful restoration publication, and add coverage for failed restoration before rename.

2. **Low — editorial — release records contain minor inconsistencies.**

   Evidence: `docs/TODO-for-human.md:23`, `docs/TODO-for-human.md:26`, `docs/TODO-for-human.md:36`, `docs/STATUS.md:38`; EXP-020 `README.md:193`; `scripts/run_spark_sft.py:183`, `scripts/run_spark_sft.py:191`.

   The packet quotes **142 GiB free**, while EXP-020 and STATUS quote **141 GiB**. STATUS calls the release answer open although TODO records option 1. Operations also groups unreadable state/lost connection into an owner block without distinguishing failures before mutation: both independently reproduced preflight cases returned **10**, cleared pending state and entered S3 waiting without an owner stop.

   **Required fix:** align or separately date the disk snapshot, describe answer 1 as conditional on review, and distinguish no-attempt exit 10 from outcomes requiring owner resolution.

## Limits

No network, SSH, live Spark operation, external model call or weight loading was used. No `.env` file or EXP-021 checkpoint score was inspected.

Physical crash durability was not tested; Linux synchronization was emulated on macOS. Persistent EINTR can stall a step while retaining its lock, but does not permit mutation. The original fifth-review output was unavailable, so its newline-only claim was checked against logged digest prefixes. The full suite, reported 825-check count and unchanged scientific results were not re-reproduced.

## Outcome

V1 is repaired. V2’s single-failure clearing-save path now restores the restart block; its remaining restoration-failure limitation is low. **No material defect remains in the reviewed paths.** The targeted flush gate passes; the registered data and result gates remain applicable.

Full review: not due (unchanged construct, endpoint, identification design and scientific gate; targeted re-review requested)
**Disposition: pass for `a17b89d528a8e840f1286d4523cda1d85b31cf18`**

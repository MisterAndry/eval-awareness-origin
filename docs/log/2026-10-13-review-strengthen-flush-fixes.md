# Review: B-2026-10-13 strengthen-flush fixes

## Who

Codex, GPT-6 family, high-effort reasoning; fresh independent reviewer. Cross-family review of Claude Code Opus 5.5’s work. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 of the previous review’s findings 1–6, after owner answer 1, before consequential use of EXP-020’s automated chain.

## Coverage

Exact range: `01130788d13ee41efb3e2ecc95dd3375994affb7..e72eeb93d8089624697a57b5a2810a18b9666621`.

Every commit covered, in order:

- `2b3825ce6a00d578f0128657c7949e3787a41c6a`
- `baaba1ed762cc0da06eddcfcfbeb7b19c5e1bca7`
- `e72eeb93d8089624697a57b5a2810a18b9666621`

Read AGENTS.md; STATUS; the first TODO item and recorded answer; the batch log, including every entry from 20:50Z onward; the stored previous review; ADR-0021’s second-Spark addenda and amendments; EXP-020/021 READMEs; compute.md; REGISTRY; and research-plan §2.4.

Inspected all changed implementation and test files: `src/evalaware/compute/spark.py`, `scripts/run_spark_sft.py`, `scripts/coordinate_exp019.py`, `tests/test_spark.py`, and `tests/test_sft_coordinator.py`. Also inspected supporting coordinator logic, path overrides, repository-consistency tests, conftest, and relevant Spark-run tests. Read EXP-021 start/end snapshots and inspected EXP-017 seed-0 cache file sizes through the prescribed artifact override.

Executed:

- Repository tests: **129 passed, 1 deselected**.
- Three additional scratch pytest tests reproducing command failures, malformed output, interrupted resolution, coordinator restarts, record collisions and S3 query failures.
- Offline memory, disk and review-digest computations.
- Git range, whitespace, protected-path diff and final worktree checks.

Used the prescribed overrides, `uv run --no-sync`, offline flags, `-p no:cacheprovider`, scratch basetemp directories and the required `.env`-test deselection. Confirmed `evalaware.__file__` points into REPO. REPO remained clean.

## Verification

**R3:** The interrupted final-admission handoff test passes: the next step completes canonical links and retry provenance before reporting done. An occupied canonical directory remains intact and stops the coordinator. Retry JSON uses temporary-file replacement.

**R4:** compute.md now distinguishes EXP-019’s historical environment from EXP-020’s amended environment.

**R5:** Start-to-end available-memory changes reproduce:

| Job | Start GiB | End GiB | Drop GiB |
|---|---:|---:|---:|
| Training | 64.7314 | 39.3010 | 25.4304 |
| NLL | 64.7452 | 47.2682 | 17.4769 |
| Failed MMLU | 47.2841 | 32.6375 | 14.6465 |
| Repaired MMLU | 64.7320 | 29.7100 | 35.0220 |
| IFEval | 66.8438 | 36.6129 | 30.2308 |

The corrected summaries and 40/56 GiB comparisons agree with these snapshots.

**R6:** The four seed-0 cache files total **5,484,204,279 bytes = 5.484204 GB = 5.107563 GiB**. Five comparable caches imply **27.421021 GB**; the listed Mac components total **82.121021 GB**.

**Flush improvements:** Failed Docker enumeration, one failed inspection among successful inspections, failed NVIDIA queries and failed meminfo reads refuse the flush. Successful zero remains readable. Committed disconnect, malformed post-check, killed-process and consecutive-step recovery tests pass. Additional fixtures expose the remaining findings below.

**Records:** Stored review SHA-256 is `4f369c7bc6f5ca149df277272c036de5b7ccf2d56cda7933ccfa638274dee77e`. Removing exactly its final newline yields `00964800769e1fb41646df95c7a40235241984a46e00ca5813a0af7edeab8455`; both match the logged prefixes. The owner’s explicit answer 1, amendment and review handoff are recorded consistently.

No change to the metric, C, frozen recipe or scientific thresholds was found. EXP-019 retains `Plan.flush=False`; its admission, fetch and valid orchestration paths remain unchanged in the tested cases.

## Findings

1. **High — engineering — flush preflight still accepts failed or malformed state.**

   Evidence: `src/evalaware/compute/spark.py:365`, `:371`, `:382`, `:436`, `:470`, `:472`.

   A failing `awk` stub made both counting pipelines return **0**, with no unreadable marker; the script exited 0 and `flush_refusal` permitted the flush. Successful malformed inspection output for one of two containers silently omitted that container and also permitted the flush. Health output `200` followed by another line was accepted as healthy. Duplicate sections and malformed memory units are likewise accepted. A failed curl query refuses via HTTP `000`, but is not reported as unreadable.

   **Required fix:** check every counting stage’s status and validate inspection output before using its label to discard a container. Reject duplicate sections and malformed counts, memory records and health output. Report failed health queries as unreadable. Add regressions for these fixtures.

2. **High — engineering — incomplete or ambiguous records can clear an unknown/bad flush.**

   Evidence: `src/evalaware/compute/spark.py:575`, `:581`, `:597`; `scripts/run_spark_sft.py:125`, `:173`, `:177`, `:214`, `:227`, `:231`.

   An interrupted resolver left a **zero-byte resolution file**. Its presence cleared the block; retrying resolution returned 1, and a fresh coordinator step submitted **one training**. An intent paired with an outcome missing `status` also permitted one training because missing status defaults to `ok`.

   With an existing outcome but no intent at the same timestamp, the fake flush mutated once, detected a container restart, then failed to save its outcome with `FileExistsError`. The old successful outcome left **no unresolved block**. An existing intent collision correctly prevented mutation.

   A malformed recorded time remained selected after owner resolution and caused `flush_due` to raise `ValueError`, leaving recovery dependent on repairing the immutable record.

   **Required fix:** validate record schemas, timestamp/name agreement and complete resolution contents; require explicit status for outcomes paired with new intents, with deliberate legacy handling. Publish complete resolution records atomically and durably without overwriting. Reserve collision-free record identifiers before mutation. Make chronology recoverable from the record identifier when contents are unreadable. Add restart tests for these cases.

3. **High — engineering — the unchanged S3 probe bypasses the flush guard when queries fail.**

   Evidence: `src/evalaware/compute/spark.py:37`, `:42`, `:170`, `:177`; `scripts/coordinate_exp019.py:373`, `:384`, `:413`.

   With Docker and NVIDIA query stubs both failing, the probe exited **0**, parsed **0 project containers / 0 GPU processes**, and reported no S3 failures at **64 GiB**. The coordinator submitted **one training**, with **zero flush calls**. Therefore the stronger flush preflight does not protect this launch path.

   This is the explicitly requested, pre-existing residual, not a regression introduced by the range.

   **Required fix:** make S3 command failures and malformed measurements refuse launch, including pipeline failures. Preserve the thresholds and valid EXP-019 behavior; add failing-command launch regressions.

4. **Medium — engineering — malformed state can enter diagnostics verbatim.**

   Evidence: `src/evalaware/compute/spark.py:446`, `:489`, `:497`, `:539`.

   A synthetic unreadable-marker suffix and malformed health value containing a URL, user, host and port were reproduced verbatim in refusal diagnostics. The parser therefore does not enforce the required sanitized-diagnostic contract.

   **Required fix:** use fixed query identifiers and generic malformed-state messages. Validate health codes before interpolation; never copy arbitrary marker suffixes or remote values into diagnostics or receipts. Add synthetic identifier-leak tests.

## Limits

No live Spark, real flush, SSH, network, model execution or weight loading was used. No EXP-021 capability or endpoint score files were opened. Hardware power-loss durability was not exercised. Original review prompt/output/session-log files were unavailable; the stored-review digest comparison uses the batch log’s recorded prefixes. Unchanged scientific results were not re-reproduced.

## Outcome

R3–R6 reproduce and are addressed. Findings 1–2 are improved but remain incomplete; record parsing and publication still permit unsafe recovery. The explicitly scoped S3 residual also prevents clearance of the automated chain. Fix these within the batch and re-review the changed failure paths before use.

Full review: not due (unchanged endpoint, identification design and Stage 2 gate; targeted audit requested)
**Disposition: fix-before-use for `e72eeb93d8089624697a57b5a2810a18b9666621`**

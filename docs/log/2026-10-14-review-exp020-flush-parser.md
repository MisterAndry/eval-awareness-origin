# EXP-020 flush-parser and compressed-upload re-review

## Who

Codex, GPT-6 family; high-effort, fresh independent review, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 in B-2026-10-14, before renewed use of the owner-authorised agent flush for block-2 serving or EXP-020’s coordinator. The preceding flush gate passed at `a17b89d`.

## Coverage

Exact range: `620dc9a72c6e75903862a17e47ec842d5e57ee18..996e658d2526691bc9d289255a82d57b2fff7069`.

Commits: `6414c0a` (compressed upload), `77dae9f` (launch record), `996e658` (Docker label parser and handoff).

Read all eight changed files:

- `src/evalaware/compute/spark.py`, `src/evalaware/data/sft_pilot_run.py`, `tests/test_spark.py`.
- `docs/STATUS.md`, `docs/TODO-for-human.md`, and the whole `docs/log/2026-10-14-batch-exp020-run.md`, including 23:20Z and 13:05Z.
- EXP-020’s two `results/receipts/env-download-{gemma-4-26b-a4b-nvfp4,qwen3.6-35b-a3b-nvfp4-fast}.json` records.

Supporting reads covered AGENTS.md; ADR-0021’s second-Spark addenda and serving-flush amendment; ADR-0025; the sixth flush review; Stage 2 research-plan context; REGISTRY; relevant EXP-020 README sections; datasets §5.2.3; `run_spark_sft.py`, `build_spark_env.py`, `coordinate_exp019.py`; coordinator and path helpers; relevant tests and configuration.

Executed the prescribed offline import check, targeted pytest suites, independent scratch tests, metadata/digest computations, and read-only Git checks. Machine-facing functions used fakes; shell checks used stubs.

## Verification

- **184 repository tests passed**, with the `.env`-reading test deselected. A containment-corrected rerun passed **185 tests: the same 184 plus one temporary-directory check**. Import resolved to `REPO/src/evalaware/__init__.py`.
- **116 distinct independent scratch checks passed:** 74 parser/state checks, 38 upload checks, and four `send`/`launch` consumer checks.
- The exact base parser reproduced **two unreadable queries** on the reported output shape: health and malformed inspection. HEAD retained only **health**. The fake flush then returned **10**, with **zero mutations and zero intent/outcome receipts**.
- Label/count checks retained refusal for our labelled containers and count disagreements. Invalid label forms, inspection identities, duplicate rows, framing faults and failed queries refused. The shell stub now emits Docker’s reported `<no value>` form; legitimate empty-label fixtures remain covered.
- Seven fake post-flush cases verified unchanged marker/empty-label states or returned **3** for changed containers, restarts, labels or unreadable health/state.
- Twelve upload round trips preserved exact bytes, including empty/binary payloads, Unicode separators, delimiter-like content, missing final newlines and a 1 MiB payload. Twenty-six damaged-stream or command-failure cases failed. A missing gzip footer failed even when decompression wrote all original bytes. Both request consumers stopped before launching a client after failed upload.
- `flush_problems` consumes normalised container identities/statuses, not label text. S3 and the coordinator do not consume inspected labels. No corresponding parser amendment is needed there.
- Existing staging, manifest and environment-build callers retain `compress=False`. Added `pipefail` strengthens failure propagation without changing successful bytes.
- Stored request bytes: **271,967,568**, gzip **8,690,907**, SHA-256 `549692054d37c4dde6750a673d7fe9576b16975008d04ae7ef3ebe63a2df6f15`.
- Stored rewrite-result bytes: **42,302,759**, SHA-256 `1a9c74367b3504d7b088de378c282788cfd2c85498671756c4280bfc3fe30fe6`. Both match the log.
- Metadata confirms **25,000 unique originals**, ranks **35,321–61,664**, **zero block-1 overlap**, and **50,000 unique request keys**. Block-order digests match. Stored rewriter settings produce **zero mismatches**. Criteria requests exist; judge serving/results and congruence/report records are absent.
- The range changes no EXP-017/019/020 scientific computation, pre-registered threshold, metric, C, frozen recipe or serving settings. REPO remained clean; range whitespace checks passed.

## Findings

1. **Low — editorial — additional judge-start flush authorisation is ambiguous.**

   Evidence: `docs/TODO-for-human.md:10` proposes another guarded flush after the health correction and review. ADR-0021 `:170` and the batch log `:11` prohibit a second attempt for that start; the consumed attempt and resulting wait are recorded at batch-log `:97` and `:107`.

   TODO requests an owner choice, so this is not evidence that an unauthorised second attempt occurred.

   **Required fix:** make option 2 explicitly request fresh owner authorisation for one additional attempt. Otherwise describe waiting and memory rechecks without another agent flush.

## Limits

No network, SSH, live Spark operation, external model call, weight loading or `.env` read occurred. Historical outages, live memory readings, the health-value diagnosis and all 50,000 `ok` statuses were not independently verified; private request/reply/rendering text was not inspected.

The first repository test invocation allowed existing helpers to create self-cleaning system temporary directories outside SCRATCH. The rerun confined those helpers to pytest’s SCRATCH temporary area. Neither checkout was modified.

Local shell tests do not establish live Linux/SSH behaviour or crash durability. A failed upload can leave a partial destination file; its caller fails before client launch. The full suite and scientific scores were not re-reproduced.

## Outcome

**No material defect remains in the reviewed parser and upload paths.** The targeted engineering gate passes. The owner health-URL item remains open, and another agent attempt for the already-consumed judge start requires explicit renewed authorisation.

Full review: not due (targeted changed-risk review; construct, endpoint, identification design and scientific rules unchanged)
**Disposition: pass for `996e658d2526691bc9d289255a82d57b2fff7069`**

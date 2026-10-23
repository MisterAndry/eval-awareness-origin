# Review: EXP-020 redaction re-read and recorded resume

## Who

Codex, GPT-6 family, high-effort independent review; fresh and cross-family from author Claude Code Opus 5.5.

## Gate

Targeted review under AGENTS.md §5 before resuming EXP-020’s stopped coordinator. **One material engineering defect remains in flush verification.**

## Coverage

Exact range: `c73599c38fe9233e707dbe4b9037480debdec6a3..ed6e1cc0bf96e68205b06b4504a3c81b24b1052f`.

One commit: `ed6e1cc`, containing the code fix, tests and records.

Read all nine changed files, relevant surrounding implementations, AGENTS.md, STATUS, the first TODO item, the batch’s stop conditions and 06:40Z–10:40Z entries, all six earlier flush-path reviews, ADR-0021, relevant research-plan and EXP-020/021 instructions, Spark-run code/tests, path overrides and repository-consistency tests.

Executed:

- Coordinator, Spark and Spark-run tests: **254 passed**.
- Repository-consistency tests: **4 passed, 1 deselected**, excluding the `.env` reader.
- Independent scratch checks: **32 passed**, including characterizations reproducing the defect below.
- Offline ledger, accounting, cache-metadata, receipt and probability checks.
- Git range, whitespace and cleanliness checks.

Used the prescribed overrides and offline execution environment. Confirmed `evalaware.__file__` points into REPO. Disabled automatic dotenv loading and directed temporary files into SCRATCH. REPO remained clean.

## Verification

- Every `read` caller supplies a read-only script: probe, coordinator polls and their re-poll, flush state checks, and progress. Flushes, launches, reservations, stops, uploads, cleanup and staging retain `run`; no mutation was repeated.
- `read` makes at most **three queries**, with **15 + 60 = 75 seconds** of added sleep, excluding query execution time. Persistent redaction in required numerical/state fields remains closed. Redaction confined to stderr causes no re-read.
- A failed final re-read has no fallback to the earlier response. Pre-flush failures perform no mutation; post-flush failures return **3** after exactly **one mutation**. However, earlier failures or adverse observations can be discarded: finding 1.
- The flush mutation’s own redacted before/after number still produces an unverified outcome, exit **3**, without repeating the flush. The coordinator’s pending-flush block and owner-resolution requirement remain intact for that outcome.
- The actual EXP-020 ledger is **4,786 bytes**, SHA-256 `37014e6c5c4019e5caef2a68192174de9755746dff0b8debc94201111df4c762`. It contains **23 jobs: seven admitted, one open, fifteen unstarted**, zero failures, and no S3 wait, pending container stop or pending flush. Used time at 09:43:42Z reproduces **87.0401 h**.
- Local simulation of the owner’s resume changes only `stopped` and `resumes`. All four refusal cases preserve the ledger object and file. Second-failure and ceiling stops are re-derived; the S3 wait clock is preserved. Pending incident termination cannot be cleared by `resume`. A completed host-memory stop still requires its own explicit owner decision; `resume` is an operator command, not an automatic recovery policy.
- Existing EXP-019 and EXP-020 ledgers load with empty `resumes`. The field is validated as a list; its entries receive no further schema validation and do not affect scheduling.
- After resumption, the next action is to poll `cap-ifeval-base-exp020`. An ended-success fixture takes the normal fetch/admission/handoff path, then selects **`nll:wild_free:0`**, run `cap-nll-wild-free-seed0-exp020`. It creates no retry provenance. The stale unreadable-status attempt note remains historical text and does not control admission.
- Five training accounting records confirm **12,000,000 loss tokens**, **31,782 examples**, zero truncation and zero shortfall each. Ten extraction sidecars confirm **5,733 / 4,409 items** and the logged adapter identities. Both recorded coordinator flushes report successful, unchanged health/container checks.
- The quoted probability reproduces as an illustrative calculation: `1 − (199/200)^n` gives **26.0–28.2%** for **60–66 polls**. The approximate denominator and an independent, stationary collision rate were not independently established.
- The range changes no training/evaluation definition, registered scientific rule, threshold, metric, C, frozen recipe, redaction terms or repository `.env` check. Both declared execution versions remain `447cb70221fc6776a64fea95a0c41f5b83800227`.

## Findings

1. **High — engineering — a replacement read can erase a required flush stop.**

   Evidence: `src/evalaware/compute/spark.py:493–498`; `scripts/run_spark_sft.py:211`, `:218`; the required health-change stop at `docs/decisions/ADR-0021-dgx-spark-compute-platform.md:174`.

   Reproduced with a synthetic four-digit redaction term: the first post-flush reply contains **HTTP 503** and a redaction collision in its memory value. Fifteen seconds later, a clean reply contains HTTP 200. `read` discards the first reply; `flush` returns **0** and records health **200 → 200**, with no problems. Previously, the unreadable post-check stopped verification. The coordinator can therefore clear its pending block without an owner decision about the observed unhealthy state.

   The replacement policy also discarded return codes **2 and 255** when their stdout contained `<redacted>` and a later query succeeded. Separately, the delayed preflight retained an earlier memory-shortfall decision even when its replacement state showed memory above the **56 GiB** threshold; the added delay widens that existing sampling window.

   **Required fix:** preserve post-mutation failure evidence. Keep the post-flush check single-read, or evaluate observations conservatively so a later healthy reply cannot erase an adverse or failed check. Check non-zero exit status before considering replacement, and refresh flush eligibility after delayed preflight reads. Add an integration regression using the real `read` behavior.

   The new fakes delegate `read` directly to `run`: they are faithful for clean replies, but do not reproduce replacement behavior. Consequently, `reads == 2` verifies routing, not preservation of post-check stop evidence.

2. **Low — editorial — operational retry and residual counts need qualification.**

   Evidence: `docs/TODO-for-human.md:11`; `docs/log/2026-10-14-batch-exp020-run.md:585`; `configs/compute/dgx-spark-b.yaml:26`.

   TODO describes one re-read after a few seconds; the implementation permits two re-reads over 75 seconds. The residual estimate of approximately ten flushes counts the remaining MMLU/IFEval jobs, but five NLL jobs can also require a flush below their 40 GiB threshold.

   **Required fix:** describe the implemented query count and delays, and distinguish ten MMLU/IFEval boundaries from the fifteen remaining potentially flush-eligible boundaries.

## Limits

No `.env` file, network, SSH, live machine command, model service or weights were used. No WildChat text was read or printed. All generated files stayed in SCRATCH.

Actual IFEval completion and admission remain unverified until the authorized poll/fetch. Raw coordinator poll history was unavailable through the permitted overrides. Physical crash durability, the full test suite and the excluded `.env` check were not exercised.

## Outcome

The stopped ledger and normal resumption sequence are consistent. Mutation repetition and the documented single-read flush-result residual remain closed. **The new post-flush replacement-read path can nevertheless suppress a required owner stop.** Repair finding 1 and re-review that path before resumption.

**Disposition: fix-before-use for `ed6e1cc0bf96e68205b06b4504a3c81b24b1052f`**
Full review: not due (unchanged scientific construct, endpoint, identification design and stage gate; targeted operational review completed).

# Review: B-2026-10-13 strengthen-flush fixes, second follow-up

## Who

Codex, GPT-6 family, high-effort reasoning; fresh independent reviewer, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

Targeted re-review under AGENTS.md §5 of S1–S4 from the second re-review, before consequential use of EXP-020’s automated chain.

## Coverage

Exact range: `e72eeb93d8089624697a57b5a2810a18b9666621..a37688a451688fb9ceed6b4c0f3757223d889a9b`.

One commit: `a37688a451688fb9ceed6b4c0f3757223d889a9b`, the S1–S4 repair and stored review.

Read all ten changed files:

- `docs/STATUS.md`
- `docs/decisions/ADR-0021-dgx-spark-compute-platform.md`
- `docs/log/2026-10-13-batch-strengthen-planning.md`, including 21:10Z, 21:25Z and 21:45Z
- `docs/log/2026-10-13-review-strengthen-flush-fixes.md`
- `docs/methods/compute.md`
- `scripts/coordinate_exp019.py`
- `scripts/run_spark_sft.py`
- `src/evalaware/compute/spark.py`
- `tests/test_sft_coordinator.py`
- `tests/test_spark.py`

Also read AGENTS.md, research-plan §2.4, relevant REGISTRY rows, supporting coordinator/path logic, `test_sft_spark_run.py`, repository-consistency tests, conftest, and every other `SparkAccess.probe()` consumer in `check_spark.py`, `build_spark_env.py` and `data/sft_pilot_run.py`.

Executed the prescribed offline import check and pytest commands, Git range/whitespace/protected-path checks, and scratch reproductions. Shell state/probe scripts ran locally with command stubs; flush and coordinator functions ran with fakes. All writes stayed in SCRATCH.

## Verification

- Repository checks: **166 passed, 1 deselected** across Spark, coordinator, Spark-run and repository-consistency tests.
- Additional scratch checks: **32 passed**, asserting both repaired behavior and the remaining defects below.
- Earlier failing fixtures now refuse: failed counting commands, malformed inspection, extra health line, repeated sections before the terminator, malformed memory units, failed curl, missing outcome status and zero-byte resolution. Successful zero remains readable.
- Six raising-probe cases—ValueError, RuntimeError and transport failure, before and after a flush—submitted **zero launches**. Other consumers propagate probe errors without a permissive fallback.
- Two interrupted-publication fixtures and two identifier-collision fixtures performed **zero fake mutations**. Existing restart tests retain unresolved-flush stops.
- New malformed-state fixtures nevertheless allowed **three fake flushes**, each exiting 0. Malformed GPU output and three inconsistent/minimal record fixtures each submitted **one fake training**, with no flush.
- Stored second-review SHA-256: `f930977fe4e5b3e7d00f0c675bffbd9959011b05adc82b445b0ad73628ecca13`; removing exactly its final newline gives `692239d0d215a9a18fd7f26b76d391fc1ae705e064b71e77ec02dc9501154ebd`. Both match the batch log’s prefixes.

No change was found to scientific thresholds, the metric, C, frozen recipes, experimental inputs/results or registered decision rules. EXP-019 retains `flush=False`; tested valid orchestration behavior passes. REPO was clean before and after.

## Findings

1. **High — engineering — malformed flush state remains permissive.**

   Evidence: `src/evalaware/compute/spark.py:211`, `:548`, `:563`, `:568`.

   Any GPU line beginning “No running” is discarded, including a malformed query message, producing readable **0**. Sections following `@@end` are ignored: a stub health response containing `200`, an early terminator and a repeated unhealthy section passes. Repeated container identifiers with matching repeated inspections also pass; dictionary construction can overwrite a restart count of **1** with **0**. These states produced no refusal or post-check problem and permitted fake flushes.

   **Required fix:** reject repeated framing after the terminator and duplicate container identifiers/inspections. Accept only the exact supported zero-process response, exclusively, while preserving legitimate empty output. Add script and parser regressions for these cases.

2. **High — engineering — the S3 probe still accepts failed or malformed queries.**

   Evidence: `src/evalaware/compute/spark.py:44`, `:57`, `:248`, `:254`, `:256`.

   A failing `id -u` followed by pgrep exit 1 becomes **0** vLLM processes. Malformed df output containing a low reading of **1** followed by garbage and `625623633920` becomes the latter valid disk value. The broad GPU prefix handling also produces zero and permitted a coordinator training at **64 GiB**, without a flush. Non-finite and negative load readings parse successfully. The malformed probe fixtures satisfied both machines’ free-machine checks.

   **Required fix:** check and validate the UID query separately; validate complete df output rather than its last word; restrict zero-process syntax; reject non-finite/negative load values. Preserve valid readings and existing thresholds. Add admission regressions on both machine configurations.

3. **High — engineering — record validation can clear inconsistent history, and enumeration failure looks like no history.**

   Evidence: `src/evalaware/compute/spark.py:706`, `:720`, `:725`, `:727`, `:753`; `scripts/coordinate_exp019.py:172`.

   An `ok` outcome with an incorrect `id`, a run kind differing from its intent and recorded post-health **503** was accepted. Duplicate JSON keys changed a problem outcome into `ok`; a skeletal success outcome also counted as complete. Each permitted one fresh coordinator training.

   Separately, an unreadable receipts directory containing a pending intent returned **None** from both `unresolved_flush` and `last_flush_time`: glob enumeration silently omitted the history.

   **Required fix:** define complete schemas per outcome status, reject duplicate JSON keys, validate identifier/common-field agreement and success evidence, and explicitly fail closed on directory-enumeration errors. Extend restart tests beyond missing status and malformed JSON.

4. **Medium — engineering — malformed records lack immutable recovery, and invalid identifiers can break chronology after resolution.**

   Evidence: `scripts/run_spark_sft.py:240`, `:241`; `src/evalaware/compute/spark.py:659`, `:675`, `:759`, `:778`; `src/evalaware/sft/coordinator.py:564`.

   Zero-byte resolution, resolution-directory, unknown-name and legacy-receipt fixtures stayed blocked after `flush-resolve`, which returned **1** in all four cases. Inspection alone cannot recover them through the provided command.

   An identifier containing month **99** was accepted and resolved; the block cleared, but `flush_due` then raised ValueError. Reading time from a name protects against damaged contents, not an invalid name.

   **Required fix:** provide an append-only owner recovery record that can supersede an invalid resolution or identify unknown/legacy entries without modifying them. Validate calendar timestamps and provide explicit, recoverable chronology handling for malformed identifiers. Test recovery through consecutive coordinator steps.

5. **Medium — engineering — unvalidated probe text still enters receipts and diagnostics.**

   Evidence: `src/evalaware/compute/spark.py:258`, `:269`; `scripts/run_spark_sft.py:119`, `:124`.

   Driver output is checked only for non-emptiness and copied verbatim into `gpu_status`. A synthetic URL containing a user, host and port appeared unchanged in a passing, printed S3 receipt. The repaired health and unreadable-marker diagnostics passed their leak tests, but the receipt contract remains incomplete.

   **Required fix:** validate supported driver CSV forms and export only validated fields; reject malformed content with fixed messages. Add identifier-leak tests covering probe-backed receipts.

## Limits

No network, SSH, live Spark, real flush, model execution or weight loading was used. No `.env` contents or EXP-021 checkpoint scores were read. Hardware power-loss durability was not exercised. The original second-review output was unavailable; its newline claim was checked against logged digest prefixes. Unchanged scientific results were not re-reproduced.

## Outcome

The earlier fixtures are substantially repaired, but malformed-query and inconsistent-record paths still permit operation. Fix the findings within this batch and re-review the changed risks before use; update the implementation claims in the handoff documentation accordingly.

Full review: not due (unchanged construct, endpoint, identification design and Stage 2 gate; targeted re-review requested)
**Disposition: fix-before-use for `a37688a451688fb9ceed6b4c0f3757223d889a9b`**

# Review: B-2026-10-13 strengthen-planning fixes

## Who

Codex, GPT-6 family, high-effort reasoning; fresh independent reviewer. Cross-family review of work authored by Claude Code Opus 5.5. Date: 2026-10-13.

## Gate

Targeted re-review under AGENTS.md §5 of F1–F6, the lm-eval ceiling repair, agent flush, EXP-021 Results and EXP-020 cost estimate, before consequential use.

## Coverage

Exact range: `91eda7da8cd84d4a12ecdb74163dc1644917d9fb..01130788d13ee41efb3e2ecc95dd3375994affb7`.

All seven commits covered, in order: `46c525f`, `a3b006f`, `d82532d`, `8f16920`, `b23a0d1`, `906f472`, `0113078`.

Read AGENTS.md, STATUS, the combined review and subsequent batch entries; ADR-0021’s addendum and amendments, ADR-0024/0025; EXP-020/021 READMEs, REGISTRY and receipts; compute.md and datasets.md §5.2.3. Inspected the changed configurations, implementations and tests, plus the existing capability, runner, accounting and budget contracts. Read relevant EXP-017/019 timing/accounting records and the first bulk-block throughput record.

Executed:

- Targeted repository tests: **235 passed, 1 deselected**, covering coordinator, Spark orchestration, flush, capability, Stage 2, Strengthen and repository consistency.
- Six additional scratch fixtures: checkpoint CLI acceptance/refusal and four failure/recovery reproductions described below.
- Offline record, accounting, timing, memory, sample-count, digest, cost and file-size computations.
- Git range, whitespace and worktree checks; REPO remained clean.

Used the prescribed environment overrides and `uv run --no-sync`; confirmed `evalaware.__file__` resolves into REPO. All produced files stayed under SCRATCH. No `.env` contents, network, SSH, model execution or weight loading were used. EXP-021 lm-eval metric values were not decoded or scored.

## Verification

**Prior findings:**

| Finding | Verification |
|---|---|
| F1 | Training and evaluation commits are carried separately. Distinct-version admission tests pass. |
| F2 | Attempt directories, canonical links and retry reasons satisfy the runner’s normal path contract. Training/capability retries resolve correctly; occupied real directories are refused without replacement. Restart completion remains defective: R3 below. |
| F3 | Admission now checks complete task/item coverage and metric/instruction-list validity. Missing and partial samples are refused; targeted capability tests pass. |
| F4 | Mocked CLI invocation refuses `wild-free-seed0` before remote access and accepts `wild-free-seed1000-r128smoke`. |
| F5 | Final adapters and per-example records are fetched in-chain. Quarter-epoch adapters are explicitly deferred, retained remotely and fetched after the chain under documented instructions. This meets the preservation intent; `Plan.fetch_checkpoints=False` and the additional transfer cost are disclosed. EXP-019’s fetch behavior remains unchanged. |
| F6 | The initial reading is reconciled to approximately 07:20Z; STATUS reflects the completed smoke. Remaining documentation contradictions are R4. |

**EXP-021:**

- Twenty steps; all losses and gradient norms finite. Steps 2–20 give median **236.2371206 s** and **553.6488971 processed tokens/s**. Overall: **2,608,864 tokens / 4,711.8105707 s = 553.686096 tokens/s**.
- Peak allocated/reserved memory: **23.317781504 / 27.044872192 GB**. Observer time: **142.133955 s**; training wall time **5,011 s**, leaving **299.189 s** beyond logged steps.
- All **22 shared accounting fields** agree. Packed digest `96679044…`, **3,897 rows**, **122 accounted steps**, **6,000,000 loss tokens per pass**. Trainer/local digests differ as disclosed (`668ae8c6…` versus `7929770f…`); EXP-019 seed 0 independently shows the same record distinction (`d878685e…` versus `10ea18e3…`).
- Checkpoint configuration: **r 128, α 64, rsLoRA**, seven projections; file size **1,279,323,952 bytes**.
- Monitor minima, interpreting column 2 as bytes: training **35.0459 GiB**; NLL **45.7938**; failed MMLU **39.5993**; repaired MMLU **26.1206**; IFEval **34.2993**. Snapshot OOM-kill counters remain zero.
- Capability process durations: NLL **357.664390 s**, MMLU **5,789.052011 s**, IFEval **804.279910 s**; corresponding wrapper durations **361 / 5,790 / 806 s**.
- NLL contains **1,000 finite sums**, positive token counts and 1,000 item identities. MMLU covers **57 subjects / 14,042 items**, with complete IDs matching staged subject sizes. IFEval covers **54 items**; both instruction-outcome list lengths match each item’s instruction list. No outcome values were interpreted.
- The OOM log confirms **31.02 GiB allocated**, **80.15 MiB reserved but unallocated**, and a failed **1,002 MiB** allocation under **32 GiB**, at the PEFT LoRA projection. The ceiling repair is supported. **56 − 44 = 12 GiB** nominal headroom exceeds the 8 GiB incident floor; the observed MMLU host-memory drop was **38.61 GiB**. An allocator ceiling remains a launch safeguard rather than a total-host-memory guarantee.
- Eval freeze digest matches the pin; receipts report unchanged trainer packages and 29 additions. Both S5 local digests reproduce. Recorded job durations total approximately **3.41 h** before small cleanup/flush overheads, consistent with the 8 h envelope.
- “Pass after one repair,” the accounting deviation and README/REGISTRY status are supported.

**EXP-020 cost:**

- Serving arithmetic reproduces **19.1908 h**.
- Census mean/99.9% pair counts imply **7,823.63 / 7,920.14 packed rows**, **246 / 248 steps**, and **16.4029 / 16.5341 h** per training including the stated 0.26 h overhead: **82.0143–82.6706 h** for five runs.
- Capability arithmetic reproduces **19.5257–22.7090 h**. Summing the stated components gives **122.3900–128.0295 h**.
- Deferred checkpoint transfers reproduce **6.22–14.63 h** at 2.0–0.85 MB/s.
- Weight pins total **42,515,782,418 bytes**. The saved OLMo download receipt supports the throughput input; applying it gives **0.0315 h**, so the quoted approximately 0.05 h is conservative.
- The 130 h ceiling and defaults provide room for the quoted chain plus a training retry. Packing, full-run overhead and cross-checkpoint timing transfers remain estimates.
- Disk arithmetic has the unit error in R6. No change to W, C, scientific thresholds, the frozen recipe, or EXP-017/019 behavior was found in this range.

## Findings

1. **High — engineering — failed diagnostic queries can permit a flush.**

   Evidence: `src/evalaware/compute/spark.py:359`, `:360`, `:363–368`. Pipelines and command substitutions mask Docker/NVIDIA query failures; the final `echo` makes the state script succeed. The fixture returned a failed filtered `docker ps`, yet parsed **ours = 0**, **GPU processes = 2**, and `flush_refusal(..., 2)` returned no refusal. With an undetected project container, its GPU process can be counted within the allowance for others.

   **Required fix:** make every flush preflight diagnostic fail closed on command failure, including enumeration and inspection. Distinguish successful zero counts from unreadable state; sanitize diagnostic errors. Add failing-command fixtures, not only parsed-state fixtures.

2. **High — engineering — flush recovery does not durably enforce its boundary or stop conditions.**

   Evidence: `scripts/run_spark_sft.py:157–178`; `scripts/coordinate_exp019.py:150–156`, `:350–358`. The mutation precedes receipt creation. A successful mocked mutation followed by a disconnect left **no receipt**, and `flush_due` remained true. Additionally, after a simulated coordinator restart, an existing receipt containing a server restart problem was ignored and a training launch proceeded. Nonzero post-mutation failures other than exit 3 likewise lack durable stop handling.

   **Required fix:** persist flush intent before mutation; treat an incomplete outcome as pending verification rather than permission to flush again. On restart, inspect pending/problem outcomes before any launch and preserve the required stop. Add disconnect, malformed post-check and crash-after-receipt tests across consecutive coordinator steps.

3. **Medium — engineering — F2 handoff can be skipped permanently after final admission.**

   Evidence: `scripts/coordinate_exp019.py:198–208`, `:221–223`, `:449–451`. Admission is saved before links/retry provenance are installed. A fixture crashing at that boundary persisted the final job as admitted; after reload, `next_action` returned **done** without repairing the handoff. Interrupted direct writes can also leave a partial retries JSON.

   **Required fix:** reconcile runner inputs from the durable ledger before reporting done, and after restart; write retry provenance atomically. Add a final-job crash/restart fixture and retain occupied-path refusal.

4. **Low — editorial — compute.md contradicts the accepted amendment.**

   Evidence: `docs/methods/compute.md:46` states 44/56 GiB, then still says agents never flush, EXP-020 uses 32 GiB, and serving awaits the owner’s answer.

   **Required fix:** reconcile the paragraph with the accepted authorization and current thresholds; explicitly distinguish EXP-019’s historical environment from EXP-020’s.

5. **Low — numerical/rule defect — the memory-drop summary overstates its range.**

   Evidence: `experiments/EXP-021-s2-strengthen-r128-smoke/README.md:124`; `experiments/EXP-020-s2-strengthen-wildfree-r128/README.md:39`. “After every job” at 25–35 GiB is contradicted by start/end snapshots: NLL dropped **17.4769 GiB**, failed MMLU **14.6465 GiB**. The detailed Results table is consistent with the records.

   **Required fix:** add an explicit correction and update the summaries to the measured per-kind values; describe flush necessity relative to the next job’s S3 threshold.

6. **Low — numerical/rule defect — extraction-cache GB and GiB are mixed.**

   Evidence: `experiments/EXP-020-s2-strengthen-wildfree-r128/README.md:193`. The referenced EXP-017 seed-0 cache occupies **5,484,204,279 bytes = 5.484 GB = 5.108 GiB**, rather than 5.1 GB. Five comparable caches imply approximately **27.42 GB**, making the stated component subtotal approximately **82.12 GB**, rather than 80.2 GB. This does not exhaust the quoted free disk.

   **Required fix:** use consistent units and update the cache and Mac subtotals.

## Limits

No live Spark behavior, actual flush, model inference, block-2 generation or EXP-020 run was checked. Existing bulk/primary scientific reproductions were not repeated because their implementation and inputs are unchanged in this range. Hub sizes were checked against saved pins and receipts, not re-queried. Future packing, fully trained rank-128 generation lengths, shared-machine contention and transfer rates remain uncertain.

## Outcome

The smoke measurements and main cost arithmetic reproduce. F1, F3–F6 are substantially addressed; F2’s normal mapping works but its restart completion needs repair. Flush query and recovery defects prevent use of the automated chain. Fix these within the batch and re-review the changed failure paths.

Full review: not due (unchanged endpoint, identification design and Stage 2 gate; targeted re-review requested)
**Disposition: fix-before-use for `01130788d13ee41efb3e2ecc95dd3375994affb7`**

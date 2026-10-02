# 2026-10-02: targeted independent re-review of recording-time accounting F1

**Who:** Codex (`gpt-6.1-sol`, xhigh), fresh independent reviewer using `$review-step`; cross-family to the Claude Code / Opus 5.5 author, sole writer, no subagents. Personal context and generated memory were not evidence.
**Coverage:** base `10754b1dc02d9439e4f9cba8d2a6a525c3daca85`, reviewed head `e15b753d9f8d1ba10191127c7df45110ba2d2c58` (one repair commit). Initial working tree clean; HEAD equals the requested head.
**Gate:** targeted numerical/training integration re-review of F1 in the [recorded-data review](2026-10-02-review-recorded-data.md), which returned fix-before-use at `2dbbdbf`. No decisive result or Stage 2 pre-registration is reviewed here.

## Outcome

**Disposition: pass at `e15b753` for F1.** The recording intervals are excluded from the original training timer and reported completely by component and in `observer_seconds`. The consumer regression detects the batch log's claimed mutation and the other tested omissions. CPU training state is unchanged. No new defect was found in the changed timing paths; no worker repair or owner decision is required for this gate.

**Full review: not due (targeted timing repair; no new Stage transition, construct/endpoint/identification change or cross-experiment contradiction).** The existing combined full readiness/pre-registration review remains the first Stage 2 pre-registration gate; this re-review neither completes nor newly triggers it.

## Coverage and boundaries

Read STATUS first, AGENTS, the accepted B-2026-09-30 authorisation and the batch entry "2026-10-02 — recording-time accounting F1", research-plan Stage 2, REGISTRY, the prior recorded-data review, the relevant S7/S8 and batch clauses in ADR-0021/0023, and EXP-016's recording amendment. Inspected all six files in `10754b1..e15b753` and the integrated timing consumer. The unchanged, already-passed mapping, segmentation, arrays, data admission, launcher, capability and endpoint paths were not re-reviewed or re-scored. The frozen recipe, data identities, Results, seeds and scientific rules are untouched by the repair and this review.

All Python used `uv run --offline --no-sync`, with scratch caches, offline HF/Transformers/datasets flags and no installation. Scratch: `/private/tmp/recording-time-review-7Y1Vls`. Mutations ran in a `git archive e15b753` copy outside the repository; its trainer source was restored and its SHA-256 matches the checkout (`4bffb0446a78d54534afc10ca205e6bd6d518e360bb4221a8b0b6e6288966a83`). No Spark/SSH, server, download, model API, project training, extraction or project-checkpoint scoring occurred. Model computations used synthetic random tiny models only; the CPU smoke read cached tokenizer/config/template files, not pretrained weights. No WildChat items, `.env` values or private access identifiers were printed or committed.

## Checks and evidence

These are deterministic engineering fixtures, not research estimates; CIs are inapplicable. The committed clock regression and independent interval fixture use seed 3; the state comparison uses seed 43; the CPU smoke uses seed 0.

### Timing boundaries and complete reporting

- `train.py:188` starts the training clock after AdamW/scheduler construction and `model.train()`, as before instrumentation. Its step timestamp remains after the optimizer/scheduler update and accelerator synchronization (`:228`). Accounting, model setup, control-token measurements, the final adapter save and the original final report files remain outside that timer. `train_seconds + observer_seconds` therefore does not claim whole-launch duration.
- Constituent recomputation (`:206`) waits for outstanding training before its start timestamp; the final synchronization is inside the recording interval. Cross-entropy, scalar transfers and list appends are all between those timestamps. The same duration is added to `recording["constituents"]` and to the timer's start offset, excluding it from training. Backward still consumes the original `loss_sum`; no training tensor, RNG operation, gradient or optimizer/scheduler update was changed.
- Callbacks (`:234`) start after the existing step synchronization; argument construction, progress/stream writes, intermediate saves, periodic evaluation and their final synchronization are inside `recording["callback"]` and the subtracted interval. The last callback is reported even though the last training timestamp precedes it.
- `run_sft` setup (`:480`) covers checkpoint planning, held-out rendering and opening both streams. First/last evaluation (`:529`, `:547`) is outside the training clock and inside `recording["evaluation"]`; the last interval includes closing its stream. `heldout_loss` obtains Python loss/count scalars from device tensors, so the last device evaluation is complete before it returns. Finalization (`:552`) covers step-stream close, array conversion/compression/writing, mapping/re-rendering and mapping JSON writing. `:581` reports all five components and their sum once, without double-counting periodic evaluations.

### Regression and mutations through the actual consumer

Focused checkout tests: `uv run --offline --no-sync pytest tests/test_sft_train.py ...`: **10 passed**, no skips (`focused.xml`). The new regression runs the actual `run_sft` and `train_rows`, including the real optimizer/scheduler and constituent calculation, with only its model/admission/I/O durations substituted. It has 23 synthetic packed rows, 24 microbatches, six updates, three intermediate saves and two periodic evaluations. The independent expected totals are:

| Counter | Artificial seconds |
|---|---:|
| Training | 48 |
| Setup | 2 |
| Constituents | 168 |
| Callback | 18 |
| First/last evaluation | 6 |
| Finalization | 5 |
| Observer total | 199 |

The clock totals 251; training plus recording equals 247, excluding the original four-second final adapter save. `mutation_check.py` runs this exact committed test in the scratch copy: baseline passes; **all eight mutations fail at the relevant numerical assertion**, without collection errors or skips. Restoring constituent time to training gives **216 instead of 48**, independently verifying the batch log's claim. Charging callbacks to training gives **66 instead of 48**. Omitting constituent reporting, setup, either first or last evaluation, finalization, or replacing the observer total with zero also fails. Source mutations never touched the working checkout.

### Independent interval and synchronization check

`interval_check.py` calls the actual `run_sft` with CPU tensors, inert CUDA APIs and a deferred-work queue. Four microbatches/updates assign two seconds to each training forward and five to each optimizer step. Queued work completes only on synchronization; file open/write/flush/close, NPZ serialization and mapping JSON writing also have separate positive durations. This checks more than the committed CPU clock fixture, whose GPU synchronization and several I/O costs are zero.

Baseline: training **28**, recording **63.4** = setup **2.5**, constituents **28**, callback **17.5**, first/last evaluation **7.4**, finalization **8** (floating tolerance `1e-10`). Every cumulative training timestamp is `[7,14,21,28]`; total clock **112.4** equals these counters plus the original **21** seconds of optimizer/scheduler construction outside the timer. All queued work is drained. Omitting the constituent pre-sync mischarges eight training seconds to recording (train **20**, constituents **36**); omitting its post-sync gives train **56**, constituents **0**; omitting the callback post-sync gives train **36**, callback **9.5**. Each mutation fails this independent reference. This verifies ordering/accounting in an asynchronous stand-in, not actual GB10 performance or device parity.

### Training-state preservation and CPU smoke

`state_check.py` compares five actual consumer runs: pre-instrumentation `be33fb4` plain, `10754b1` plain/recorded, and `e15b753` plain/recorded. Six updates of a wholly synthetic two-layer, 32-token-vocabulary OLMo 3 with PEFT, both attention types, non-reentrant gradient checkpointing and attention dropout 0.2 (stress fixture only) exercise evaluation before/after training and at every intervening step, intermediate saves and constituent recording. All variants exactly match the original plain run's step logs, every model tensor, AdamW state, scheduler state, Python/NumPy/torch RNG states and PEFT configuration. Training mode and gradient checkpointing remain enabled. This checks the real consumer, beyond the toy regression; it establishes CPU parity only.

`scripts/smoke_sft_trainer.py --instrumentation --out <scratch>/smoke.json` exits 0, `passed=true`: 32 optimizer steps, 128 packed rows, 12,000 selected loss tokens; instrumented/plain step logs identical (maximum loss difference 0), deterministic adapter difference 0, every recorded-data check passes. Its aggregate JSON is byte-identical to the previous review's CPU smoke. The unchanged smoke checks were run as the requested training-invariance regression, not reopened as separate scientific gates.

## Findings, limits and next gate

**F1 closed; no new findings.** The regression is sensitive to the claimed failure, reporting omissions and callback contamination. Actual accelerator behavior is bounded by source inspection and the deferred-work reference: no GPU job was run. GB10/bf16 parity, recording overhead, memory and the complete instrumented workload's cost remain EXP-016's checks. The 20-step repeat does not measure all later checkpoint/evaluation overhead of a full instrumented run. The prior recorded-data review's held-out exposure/no-adaptive-use and capability interpretation limits still apply unchanged.

Next gate: restage this reviewed recording build; instrumented GB10 tiny parity and EXP-016's already authorised 20-step repeat, with fresh per-launch S3 receipts. The current uninstrumented smoke may finish; preserve its immutable output and timing interpretation. Complete capability smoke/cost and the readiness packet, then the existing combined full Stage 2 pre-registration review and owner measured-training release. This pass releases the repaired instrumentation gate only. No review of this review is needed.

## Validation and evidence locations

Scratch evidence: `focused.xml`, `mutations.json` and individual mutation XML/stdout logs, `intervals.json`, `state.json`, `smoke.json`; reproducible fixture sources are `mutation_check.py`, `interval_check.py`, `state_check.py`. SHA-256:

- `smoke.json`: `c3591ba6850e73328ada777ee8860727bb4e4dac01f861fcae5fec963e36b260`.
- `mutations.json`: `3167a217f290eaca36dff4388925707e765503b454fd0118b4c9dcaab37c76e4`.
- `intervals.json`: `4254128d964b8a42d2214c65f1b469365081bef6fa3ad78b46701f64097d3369`.
- `state.json`: `9233e81dcee22a769b547a3feaefed40f74d050c4853af32c47c6d9dcd38eef5`.
- Fixture sources, respectively: `60113a2f7640891d13d89672a826028d33eb9a12d732f444a4233243893733a1`, `baa15c80356d2643587b77a012fa220db55a713e34f8f22bbc805e6ef6a3f6b0`, `598a8579e846684c1ff2c4313251a5fc75334f74429af776f4f07d6ed5e25aab`.

`make check` passes (exit 0): ruff clean, 167 files already formatted, **570 tests passed**, no skips (`all-tests.xml`). The unmodified Makefile used a scratch `uv` shim injecting `run --offline --no-sync`; caches and suite temporary files stayed in scratch. `git diff --check` passes; STATUS remains 41 lines. Only this review, its batch-log handoff and STATUS's changed next step are edited; no code or scientific artifact is repaired. The single documentation commit uses `docs: pass targeted recording-time F1 re-review` and leaves a clean tree.

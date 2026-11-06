# 2026-11-05: durable recovery pre-use integration review

**Who:** fresh independent OpenAI Codex reviewer, requested `gpt-6.1-sol` / high.
**Scope:** combined engineering, numerical integration and EXP-039 pre-use design;
`373726a7e29bb90c778b91cbcb7f0496ca383471..ecabce74cf4caa866e9706f65b361e3c49849556`.

## What was done

The isolated `feat/spark-durable-recovery` checkout began clean at the exact reviewed head.
The parent paused writes here; reviewer writes are confined to this record, STATUS and the
active batch log. Read STATUS, linked owner authorization, AGENTS, relevant Stage 3 plan,
REGISTRY, ADR-0042, the recovery method and EXP-039 before reviewing the source diff. Applied
the local `.agents/skills/review-step/SKILL.md` procedure from the main checkout read-only.
Personal context/memory and worker conversation were not review evidence. No main-checkout
write, SSH/network, remote control/deletion, HF/model constructor, native7B run or new score.

The implementation worker was requested OpenAI `gpt-6.1-sol` / high; an OpenAI Codex parent
finished the build after its allowance limit. Reviewer is a fresh context, with the same
requested model/family/provider as the worker. This is independent evidence verification,
not cross-family validation; parent model identity was not independently established.

Prior EXP-038 scientific/legacy monitor/retry reviews remain in force for their unchanged
scope. This review does not replace or repeat them, admit the live legacy endpoint, or
release its source transition. It covers future source/recovery and native engineering gates.

## Independently verified evidence

- Actual legacy `4a2d6ba38430bdb318c99e8dad747489dc4a6323:src/evalaware/sft/train.py`
  and the committed snapshot both hash to
  `55969083bc2d02a0be970a51f008caf88590c7522b561654327eac32aaa4b295`.
- Selected offline tests of `test_sft_recovery`, `test_durable_training`,
  `test_durable_runner`, `test_recovery_retirement` and `test_recovery_smoke_admission` pass.
  They exercise actual legacy/new disabled/new checkpoint paths; stochastic CPU full
  trainable/buffer/AdamW/scheduler/Python/NumPy/CPU-RNG equality after discarded completed and
  partial work; wrong moments/cursors/identities; publication faults/quarantine; narrow
  retirement and canonical preservation; real CLI/factory with fake transport; unknown
  submission without resubmit; one logical Attempt/two physical segments; full244step
  admission/fresh final-analysis reproduction and original logical capability mounting;
  resident subprocess/fake-Docker safety and finite guarded resume flush.
- Reviewed CUDA state restoration order, opt-in default compatibility, append-only physical
  journals and raw logical-stream archive, source/producer mapping, resident deadline/RAM/OOM
  enforcement, one inspected continuation, unchanged full retry expenditure and20h/400h
  ceilings. A disconnected future controller pauses without a remote kill/new launch.
- Reviewed latest-two atomic publication and retirement scope. Existing measured bytes include
  quarantine/old attempts/native/code; resume currently reserves a fresh three-state ring on
  top of measured existing bytes, so the retained orphan is not subtracted from the forecast.
  The method's three-plus-orphan peak must continue to be covered after any resource repair.
- Native checker output and upgrade fields are compatible if the bridge embeds the complete
  actual checker receipt, hashes raw `native/summary.json`, and separately binds the actual
  legacy admission/old source contract. No future digest or successful native proof exists yet.

## Findings

### R1: native automatic admission does not verify physical rollback evidence (high)

`src/evalaware/sft/recovery_smoke.py:590` through its return at666 checks summary parity
booleans and retirement/canonical records but never reads `interruption.json`, native
`physical-segment-*.jsonl`, or verifies their declared hashes/event exposure. EXP-039's rule
requires physical rollback evidence, and the proposed conditional bridge relies on this
checker certifying the whole engineering gate.

Independent scratch reproduction used the actual positive native-admission fixture and
`admit_native`: it returned `pass=true` with **zero physical journals and zero interruption
records**. These are invented metadata, not native observations. Existing positive tests
therefore also accept this missing prerequisite.

Before use, make the fixed consumer require and hash/validate the precise uninterrupted and
interrupted/resumed physical histories, interruption/checkpoint3 identity, completed but
uncommitted update4, partial update5 and exact resumed suffix/exposure for both conditions.
Bind that proof to the numerical/retirement/source identities; add actual-consumer negative
tests for missing, altered, shortened and wrong-exposure histories. Ensure the concrete fetch
procedure supplies all required small evidence, rather than only summary and retirement files.

### R2: continuation omits remaining-family compute reachability (high)

Normal new-job `Runner.launch` calls `capacity` for the entire remaining family. A continuation
instead reaches `DurableRunner._resources` at325 through `continue_training`/`_submit_training`.
It forecasts whole-family storage but `admit_resources` at350 checks only the current suffix
plus recovery I/O against its remaining20h and cumulative400h allowance. Rollback, gap and
additional I/O can invalidate the earlier family time forecast without preventing this launch.

Independent scratch reproduction called the actual `_resources` using fake healthy transport,
adequate storage,395charged Spark hours and a1hour current suffix: it emitted an accepted
receipt for1.01hours including I/O while67pending jobs had361.95default hours remaining.
The fixture is intentionally exaggerated to expose the absent gate; it is not the current
family's measured remaining demand. A later initial-job capacity stop would not undo this spend.

Before continuation, recompute a conservative entire-family time forecast including charged
old attempts/physical work/gaps/overheads, the current remaining suffix and its recovery I/O,
all later training/capability jobs and required reserves. Reuse a shared estimator where
appropriate; ordinary `capacity` cannot simply be called unchanged while the preserved logical
Attempt remains active. Add a real continuation-path rejection test with a fitting current
suffix but an over-budget remaining family, and a fitting-family positive control. Preserve
the spent from-base retry and one-continuation rule.

## Outcome

**FIX-BEFORE-USE for `ecabce7`.** R1 and R2 block native use and rollout. No
`allow_native_smoke=true` receipt, automatic native-checker approval or prospective source
bridge approval is issued. The parent may repair within the existing bounded batch, then
request one targeted changed-risk re-review in this reviewer context. No owner choice is
needed for these implementation corrections, and no routine review of this review is due.

**Full review: not due (future-only operational integration; no changed construct, scientific
endpoint, identification design, Stage transition or new cross-experiment contradiction).**

EXP-039 is not run. Native CUDA determinism, actual7Bserialization bytes/time, watchdog/host
history and resource fit remain unproved. Native use still requires a new exact source/config
pre-use PASS, current legacy completion/admission, free-job boundary and fresh S3/cumulative
admission within the one2.5Spark-hour/35GBsmoke limit. Failure has no tolerance/retry rescue.
The precise source bridge must bind actual legacy admission, old/new contracts, reviewed
native checker receipt, native summary/config and measured resource/retention evidence.
Without explicit prospective checker/procedure approval, post-smoke changed-risk review is
required. All original EXP-038 scientific/final-result gates and historical caches remain.

## Handoff and checks

Disposition: **continue engineering; hold native/rollout**. Return sole isolated write ownership
to the parent after committing these records. Do not modify the live producer4a/monitorce47784,
the running legacy retry, owner hold, attempts or spent charges. Changed-risk review covers
R1/R2 and resulting exact source/config/native procedure, not an automatic full/Astra repeat.

Selected tests and scratch probes ran with isolated PYTHONPATH, shared existing venv,
`uv run --no-sync`, offline cache and no dependency synchronization. Scratch work remained
outside the repository. Record-only scoped `make check` and final git state are recorded in
the active batch log; no numerical/source code was silently repaired by the reviewer.

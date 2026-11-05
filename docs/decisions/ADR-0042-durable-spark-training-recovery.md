# ADR-0042: Spark-resident safety and full-state training recovery

**Date:** 2026-11-05
**Status:** accepted direction and narrow retention policy (owner 2026-11-05); implementation/native smoke/source-boundary execution require fresh independent pre-use PASS

## Context

The owner explicitly authorizes building resilience while the existing first training runs:
loss of the Mac connection must pause the controller rather than kill a healthy detached Spark
training, and subsequent jobs must save complete recovery state. The running
`open-seed0-retry1-exp038`, producer `4a2d6ba38430bdb318c99e8dad747489dc4a6323`, is unchanged.
Its sole from-base infrastructure retry is already consumed. The owner's main-checkout
[authorization and hold](../log/2026-11-03-batch-causal-training-design.md) are recorded by
commit `6efc356`; they authorize an implementation worker and a fresh OpenAI Sol/high review,
not a change to W, C, seed count, recipe or the EXP-038 frozen header.

## Decision

1. Future jobs use a Spark-resident, stdlib-only watchdog inside the existing detached wrapper.
   It enforces available RAM >=8GiB, unchanged kernel OOM counter, the admitted remaining job
   wall allowance and <=60seconds cleanup, checking the exact named project role before Docker
   termination. No service/network/other-user settings change. The Mac's unavailable connection
   creates a finite `paused-disconnected` disposition; reconnect polls the same persisted intent
   and verifies the complete host/watchdog history. Unknown submission is never resubmitted.
2. Save full recovery state only after completed optimizer steps, at the existing quarter
   adapter boundaries plus the final step (and initialization). Keep two latest managed states;
   a complete third generation is written/fsynced/checksummed/renamed and its latest pointer
   committed before retirement. No partial-accumulation checkpoint or adapter-only resume.
   Restore exact model/trainable identity, trainables/buffers, AdamW moments and flags, complete
   scheduler/global step/full packed schedule cursor, Python/NumPy/CPU/all-CUDA RNG, logs,
   constituent/timer/exposure records and canonical checkpoint bookkeeping. Initialize and
   verify the pinned base/model first, then restore RNG immediately before subsequent forwards.
3. One explicitly inspected full-state continuation per future logical job is permitted under
   the SAME cumulative20hour limit, never a new from-base retry. Preserve the original logical
   Attempt and every physical segment, failure, uncommitted completed update and partial
   microbatch. Before mutable result streams are reconstructed from the committed prefix,
   archive their old bytes. Physical row-index/loss-token/update journals remain append-only.
   All replay and segment/gap/I/O time is charged; no new nominal update, loss-token dose,
   warm-up, source, seed or platform choice. Nonfinite/identity/input/numerical/resource failures
   cannot be converted into infrastructure recovery. A second failure stops the family.
4. Owner explicitly adopts **two latest recovery states with rotation**. Retire ONLY older NEW
   managed generations after atomic publication; after successful final admission retire their
   optimizer/RNG payloads only once both latest weights have verified canonical quarter/final
   adapter counterparts. Preserve all historical/quarter/final adapters, headers/receipts,
   physical histories and full raw activation caches. Failed jobs retain full state. The build
   deletes no real artifacts. This narrowly authorized operation is distinct from general cleanup.
5. Keep400Spark/64local hours,133GBnew local writes with20GBfree reserve and200GBnew remote
   artifacts. Add checkpoint I/O and the three-generation peak to admission, and forecast the
   ENTIRE remaining family's retained adapters/metadata plus one active ring before launch.
   Native comparison optimizer states are newly managed and retire after certified parity,
   retaining only the required canonical native weights and hashes. A capacity stop is finite;
   neither keeping every optimizer state nor optimistic future deletion is assumed feasible.
6. Source changes occur only at a reviewed future-job boundary after unchanged legacy endpoint
   admission, no active intent/pending cleanup/flush, exact owner integration hold, native parity
   PASS and fresh resource/S3 checks. Persist exact old/new source contracts and per-job producer
   mapping. Only that hold is cleared; attempts, charges and spent retry stay intact. Capability
   mounting and final analysis resolve the same admitted logical adapter through this mapping.
   A resumed endpoint joins through its final physical metadata plus the verified shared logical
   result, preserving the original Attempt name. No new scientific experiment follows automatically.

## Validation and limits

[Method and exact rollout](../methods/durable-training-recovery.md) define the implementation
contracts. [EXP-039](../../experiments/EXP-039-s3-durable-recovery-smoke/) is a separately reviewed
engineering smoke, excluded seed1000, no W/capability/effect. It compares the actual pinned legacy
source, new uninterrupted recovery and interrupted/resumed paths on actual7B/bf16/PEFT/CUDA.
Its nonzero dropout is a declared smoke-only variant; production dropout remains0.0. Synthetic
short inputs test numerical recovery and actual full-state serialization, not packed throughput.
No native model is constructed before pre-use PASS/current-job completion/free S3 admission.

A checkpoint resumes from its last committed quarter boundary, not the exact interruption point.
That can replay roughly a quarter epoch; both physical compute and discarded updates are disclosed.
CUDA/backend nondeterminism is not waived by a tolerance selected after smoke observations.
An unreachable/unresponsive daemon or incomplete/corrupt history remains unverified and stops
new actions. Fresh result review and all original EXP-038 scientific gates remain required.

## 2026-11-06 implementation addendum: known pre-model startup failure

EXP-039v1 fails at host journal.open before guarded Popen/Docker/model construction. Preserve
old run/intent/gate/Result and all charges. This is not a numerical parity failure. AGENTS §5's
necessary-code-fix→build/version/review→resumption route applies only after independent review
of actual known zero exposure, remaining resources and exact new packet. The old receipt
cannot authorize another submission. No model/source-rollout permission is inferred here.

One prospective results/v2 resumes the UNEXECUTED native numerical procedure at a unique run,
separate operational config and exact new source/operator/gate. Original9000seconds is not
renewed: reserve600prior startup/diagnostic seconds and120new control, leaving7920native,
60cleanup and300shared fetch/check. Retain35GBpeak and unchanged family/local/storage ceilings.
Numerical inputs/algorithm/equality are unchanged. Old failed native run/code/archive enter
all future inventories/bridge. No further startup replacement/numerical rerun. If known zero
exposure/source/remaining resources or exact native equality fail, retain technical STOP.
Actual-native/retention/resource/concrete-bridge review still gates future measured training.
This is bounded implementation resumption, no new scientific/resource owner choice or
successor experiment. The latest owner continuation/next-training instruction retains its
original finite prerequisites; no permission question is needed for the build/review work.

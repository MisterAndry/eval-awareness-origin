# EXP-039-s3-durable-recovery-smoke: smoke of native full-state recovery

**Status:** done, v2 engineering PASS (run 2026-11-06, code 8fe2be7); v1 technical STOP retained
**Stage / plan step:** Stage3 engineering gate for ADR-0042; no scientific branch.
**Owner / session:** OpenAI implementation worker, 2026-11-05
**Git commit of the code used:** v1 host startup `1ccc5270f11c6f6ffdf192282c99b337c478b371`; v2 `8fe2be7707c8804ee38ee09c6a0c5e3cb5268023`

## Question

Does the exact new native producer preserve the actual legacy trainer's numerical trajectory,
and recover full optimization/RNG state after committed-step rollback while retaining raw
physical exposure and fitting the bounded recovery I/O/storage envelope?

## What is already known

EXP-037 validates the earlier graph/initialization/accounting/runtime path; it contains no
full optimizer recovery. Existing producer4a uses frozen dropout0.0. The
[descriptive byte census](results/storage-preflight.json) measures actual F32 adapter header
shapes/dtypes; full native state serialization and filesystem throughput remain unmeasured.
CPU synthetic integration checks are engineering tests, not CUDA/native proof. No new-arm W,
capability or primary comparison is read for this procedure.

## Hypothesis and design

Actual pinned OLMo3-7B base/image/PEFT rsLoRA128/bf16/SDPA/nonreentrant checkpointing, no new
weights download; excluded seed1000. Use exactly two synthetic7token rows from
`configs/compute/durable-recovery-smoke.yaml`, both open/blocked prompt-path masks. Two
microbatches per optimizer group, full244step cosine/warmup schedule, execute six nominal
updates. This tiny exposure is engineering-only and differs from the full packed training
schedule; it cannot estimate packed throughput or effects. Change ONLY smoke LoRA dropout
from frozen0.0 to configured0.2 so CUDA RNG restoration is exercised; production stays0.0.

Each condition runs four fresh processes: actual legacy4a source without recovery; new
uninterrupted training with full-state commits at3/6; new interrupted prefix with checkpoint3,
completed-but-uncommitted update4 and first microbatch of update5, then injected interruption
before its second microbatch; fresh initialized new model resumed from committed step3 through6.
Legacy source is the byte-pinned verbatim snapshot in the native config, verified before use.
The uninterrupted checkpoint trajectory is compared to legacy before managed optimizer/RNG
retirement; legacy reference remains available for the resumed comparison. All three final
trajectories must match exactly. Their canonical weight blobs are verified/deduplicated with
hardlinks; physical segment journals and headers persist.

## Metric and decision rule

Engineering rule only: PASS iff both conditions show exact final named trainables/buffers,
AdamW moments/flags/dtypes/global counters, scheduler state/LR, Python/NumPy/CPU/all-CUDA RNG,
full logical step/loss-token logs and original initialization identity across all three
trajectories; wrong-seed state is rejected; physical rollback evidence and complete healthy
host/watchdog histories exist; actual full-state bytes fit the admitted reservation; successful
managed cleanup preserves both canonical counterparts/receipts; total resources fit. Otherwise
STOP with original family hold retained; no repeated native fresh check or tolerance adaptation.
No Stage3 W/precision/capability decision rule applies. Source-bound rollout requires the fresh
reviewer's explicit pre-use/conditional checker or a post-smoke review.

The checker reads the actual three physical journals per condition and interruption record,
checks hashes/host time bounds/checkpoint3 identity, exact row/target/event order, completed
uncommitted update4, partial update5 and numerical replay4..6. Per condition:24logical versus
30completed physical target tokens, seven physical optimizer completions, one unfinished
microbatch. Every small proof path in `native_recovery_proof.native_metadata_files(config)`
is required alongside full normal host/launch/watchdog metadata; absent proof is STOP.

Pre-flight: branch PASS and STOP are reachable by exact/corrupt-state controls in offline
integration. There are two synthetic rows and one excluded seed per condition; all compared
paths use identical token IDs/labels/lengths. No effect estimate/CI is made (deterministic
engineering equality, not a statistical claim).

## Config and cost estimate

`configs/compute/durable-recovery-smoke.yaml` and `durable-recovery.yaml`. No download; pinned
base shards already staged, hashes checked before construction. Maximum2.5Spark elapsed hours
TOTAL including initialization, all eight fresh-process segments, full-state/canonical I/O,
checks and cleanup (inner8640seconds +60seconds outer cleanup +300seconds admission reserve). Current measured trainer must
finish and fresh S3 pass first; no concurrent own GPU. Maximum35GBnew remote peak reserved;
actual payload and retained bytes are measured. After success, only approximately5.12GBcanonical
native weights plus small histories/headers remain; forecast/actual inventory, not that estimate,
gates the remaining200GBfamily. Additional local build/tests/review <=2elapsed compute hours,
all within unchanged400Spark/64local ceilings and133GB/20GBfree local rules. No real artifact
deletion in the build; only newly managed native comparison/recovery payload retirement after
successful fixed parity is permitted.

## How to run

After fresh source/config-bound pre-use PASS and normal staging/S3/resource checks, the pinned
trainer container runs `scripts/smoke_durable_recovery.py --out /out/native --commit <full hash>
--review <mounted exact pre-use receipt>` under `guard_spark_command.py` with the declared wall,
RAM and owned-role limits. Review gate fields include `verdict=pass`, `allow_native_smoke=true`,
exact `source_commit` and `native_config_sha256`. The normal detached wrapper must preserve all
host snapshots/monitor/exit/watchdog records. Running the inner CLI alone is not native admission.

## Results

V1 stopped before watchdog journal.open: shell quoting passed literal `$HOME` to the host
Python path. The exception preceded guarded Popen/Docker/native construction; native output
and watchdog journal are absent. No numerical trajectory/checkpoint exists. Immutable
[launch evidence](results/native-launch-v1.json) and [technical stop](results/startup-stop-v1.json)
pin the retained host artifacts. No parity/throughput/effect result follows. Storage preflight
remains descriptive arithmetic.

V2 completes the once-only numerical procedure: [actual result/admission](results/v2/native-result-v2.json).
Both conditions match legacy, uninterrupted recovery and resumed full state exactly. There are
two synthetic rows, one excluded seed1000, six nominal updates per condition; this is a
deterministic engineering equality check with no statistical effect estimate/CI. Per condition,
24logical/30completed physical target tokens, seven completed physical updates and one unfinished
microbatch are independently checked from journals. Wrong-seed restore is rejected.

Native wall1093.906seconds, healthy resident1101.515seconds, fetch/check78.957seconds; host exit0,
container absent, kernelOOM unchanged0. Full serialized state3,838,476,881bytes per generation;
maximum checkpoint write7.451seconds, restore2.147seconds. Four canonical native adapters retain
5,117,480,335bytes; retired managed optimizer/RNG payloads are absent and canonical hashes match.
No packed throughput, production effect or 7B training-cost claim follows from this tiny input.

## Conclusion

V1 does not admit the integration. V2 passes its exact numerical/physical/host/retention rule
within the original finite budget. [Actual source-bridge review passes](results/v2/source-bridge-review-v2.json)
for the exact transition/charge arguments; fresh execution guards remain mandatory. Original
EXP-038 W/seed/recipe/Results remain unchanged.

## Next

Apply the reviewed [exact bridge gate](results/v2/source-bridge-review-v2.json) under lock after
source integration/checks, then fresh normal admission before the already authorized next
blockedseed0 training. Preserve all old charges/attempts/admissions;
no third startup/numerical rerun. Local full-cache allocation remains unconfirmed until its
fresh late guard, as explicitly accepted in ADR-0043.

## Reviewed v2 startup resumption (execution completed)

Separate operational config `configs/compute/durable-recovery-startup-resume.yaml` changes only
the host-path fix/source, unique physical run name and remaining resource allocation. Synthetic
rows/labels, two conditions/seed1000, six updates/full244schedule, stochastic dropout, comparisons
and exact-equality/stop rule are unchanged. Reserve600seconds conservatively for all prior
startup/diagnostics,120for new staging/launch,7920native,60cleanup and300shared fetch/admission:
total9000seconds, unchanged35GBpeak/400h/64h. Exact targeted independent pre-use PASS is
[recorded](results/v2/preuse-review-v2.json); actual fresh local/S3/resource guards still gate use.
Owner's subsequent resource-timing instruction has a separate
[exact rebind](results/v2/preuse-review-v2-deferred-cache.json). Use only its matching source,
config and operator; prior receipts retain their earlier source/guards. Future full allocation
is unconfirmed and must freshly pass the coordinator/direct-consumer local boundary.
Old failed run/code/archive stay in every future inventory/bridge. New records go to results/v2;
v1 stays immutable. Any failure after native exposure is terminal for this route.

## Artifacts

New managed native outputs under `artifacts/EXP-039/` locally (small receipts) and the named
Spark run directory recorded at launch. All native bytes and code archives enter cumulative
resource inventories. Preserve canonical native weights, hashes and physical histories.

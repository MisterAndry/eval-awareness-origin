# Durable Spark training recovery

Contract: [ADR-0042](../decisions/ADR-0042-durable-spark-training-recovery.md), supplementing
ADR-0040/0041 without changing the frozen recipe or scientific endpoint. Opt-in parameters live
in `configs/compute/durable-recovery.yaml`; default legacy commands have no recovery arguments.

## State and publication

`RecoveryStore` owns only `<logical-run>/recovery/`. Each `generation-NNNNNNNN` contains a full
`state.pt` and JSON header. A fsynced same-filesystem directory rename precedes the fsynced
`latest.json` replace. The latest checksum/identity/size/cursor must all match; corruption,
unknown publication state or an older externally requested step is never an older-state fallback.
A temporary/orphaned generation is inspected, not silently adopted or overwritten.
After validating the committed state, resume quarantines uncommitted publication directories
and stale temporary pointers with byte/hash receipts. Replayed steps can then publish under
their original generation names. Quarantined evidence remains retained and counted: peak
admission includes an additional orphan state beyond the ordinary three-state atomic ring.

Identity is canonicalized once to its JSON representation on store construction; tuple-valued
PackedSequence/asdict fields therefore compare identically with persisted/reloaded lists.
The caller's identity is not mutated, and its canonical digest is unchanged.

The model's ordered parameter signature and immutable base/package/input/recipe/source pins
bind trainables and buffers; optimizer groups/moments/dtypes and scheduler LR/counters are
validated before restoration. The cursor contains the full schedule and completed global step,
with zero pending accumulation; production identity also binds every step's epoch. RNG restore
follows initialization, tensor/optimizer restoration and observer reconstruction. No forward or
optimizer update occurs before this gate. Final logical logs contain exactly the original full
schedule, including the committed prefix, with unchanged target IDs, LR and loss-token counts.

Recovery commits follow existing quarter adapter saves, plus initialization/final. Canonical
adapter callbacks either create a new snapshot or verify existing PEFT keys/dtypes/tensors
exactly before reusing a callback interrupted before full-state publication. They bind each full
state's weights to a canonical file SHA and trainable digest. Final admission precedes managed
payload retirement; both latest weight counterparts must exist and match. Only `state.pt`
payloads are retired; headers, receipts, canonical adapters and physical histories remain.

Every physical segment has a separate append-only fsynced journal of row indices, microbatch
starts/completions, actual loss tokens/sums and completed optimizer updates. A started but
unfinished microbatch is unknown work, charged by the entire segment wall time. Before resume
opens logical step/evaluation streams for reconstruction it copies their prior bytes into
`recovery/physical-streams/segment-0000/` with hashes. Thus completed but uncommitted optimizer
steps and partial work are retained even when rolled back. No conversation/token content is
written to this engineering journal.

## Detached safety and finite continuation

The existing nohup host wrapper retains start/end snapshots, monitor and exit publication.
`guard_spark_command.py` adds a resident owned-role RAM/OOM/deadline watchdog. Startup and every
sample are fsynced; cleanup verifies named-container absence. A reconnect requires the complete
history, not a healthy tail. Paused Mac control cannot submit/retrieve/analyze; a healthy active
Spark job can continue within its already admitted wall cap. No VPN/server/service change.

`DurableJob` writes intent before invoking the existing S3/reserve/manifest/launch consumer.
An uncertain SSH outcome remains the same run. `DurableRunner` preserves the original logical
Attempt while mapping each physical container/run separately. On an ended failed segment it
fetches immutable host/raw result evidence and stops for infrastructure inspection. One explicit
`continue-training` can use the exact committed header after healthy complete host history,
source/input/numerical checks and fresh remaining-resource admission. It records the inspection
before submission, and polls that physical intent thereafter. No second continuation, generic
stop reset or from-base retry. Intersegment gaps are conservatively charged to the same20hour
logical allowance; all physical/fetch/admission/retirement work also enters400hour accounting.

After a successful resumed segment the final physical metadata is fetched separately. Its
`result` view resolves to independently fetched shared logical outputs; the failed segment's raw
files are preserved. Admission verifies every physical command/watchdog/platform/exit history,
then the full244step logical record and final adapter with the original initialization hash.
Capabilities mount the original logical run's final adapter. `runner_for` gives both the
coordinator and the final analysis the same per-job producer resolution; W/capability math is
unchanged. Final analysis freshly reproduces each admission before any new score.

## Resource admission

The measured engineering byte census is in [EXP-039 storage preflight](../../experiments/EXP-039-s3-durable-recovery-smoke/results/storage-preflight.json).
Production float32 trainables and two float32 moment payloads require a full-state reservation;
keep-two atomic publication reserves THREE states, in addition to the original job artifact
allowance. Native measured write/hash/read and physical-journal fsync overhead supply a
conservative per-training I/O estimate. Family capacity adds this overhead for every pending
training, then enforces the unchanged job and cumulative compute ceilings.
The shared `family_compute` forecast also runs before every continuation: charged physical
work/gaps/overhead plus the current suffix and measured I/O, every later training/capability,
and unchanged retry/fetch/launch/cleanup reserves must fit. The current active logical job is
replaced by its remaining suffix only; it is never omitted or counted as a second full job.

The remaining-storage forecast counts measured existing remote bytes (including both producer
archives, original failed attempt, native artifacts and every recovery segment), all remaining
canonical adapters/metadata/capability records and one atomic ring. New native full comparison
states are retired only after successful certified exact comparison with canonical counterparts.
Hardlinks deduplicate native trajectories' identical canonical weights; inventory counts actual
retained files, not an assumed sparse allocation. No old adapter/cache is removed to make room.
A failed forecast blocks BEFORE starting the remaining family; observed totals still gate each
completion. Disk, RAM, source, platform, images and inputs retain their existing checks.

## Reviewable rollout sequence

1. Finish/admit existing open-seed0-retry1 with its unchanged producer/monitor procedure and
   owner hold retained. No code/source rollout affects its remote process.
2. Fresh OpenAI pre-use review binds the complete future source/config and EXP-039 procedure.
   Stage that exact source into a new remote code directory only at the free-job boundary.
3. Fresh S3/resource admission then runs EXP-039 once under the resident watchdog, with the
   declared2.5Spark-hour TOTAL cap, no download and no concurrent own GPU. Fetch its complete
   histories, summary, canonical weight/header/retirement receipts; charge every segment and
   staging/check overhead. Failure or missing complete proof retains the hold.
   Fetch every small path returned by `native_recovery_proof.native_metadata_files(config)`
   in addition to the normal manifest/launch/host/monitor/exit/watchdog records. The checker
   requires the actual uninterrupted, interrupted and resumed journals, their declared hashes,
   checkpoint3/interruption identity and exact event/row/target order. It verifies completed
   uncommitted update4, partial update5 and replay4..6 against the uninterrupted numerical
   events. Per condition the fixed procedure has24logical versus30completed physical loss
   tokens, seven physical optimizer completions and one unfinished microbatch. These counts
   describe engineering exposure, not a scientific sample or effect. Missing journals cannot
   be replaced by summary booleans. The admission receipt binds all fetched metadata hashes.
4. An exact source-bound bridge gate binds legacy admission digest, old/new runtime contracts,
   native config/summary digests and resource/retention evidence. It may be a prospective
   conditional PASS only if the fresh reviewer explicitly authorizes the fixed native checker;
   otherwise obtain post-smoke changed-risk review. No reviewer choice is inferred.
5. Under the existing exclusive coordinator lock, run
   `scripts/coordinate_prompt_path.py upgrade-durable --review <gate> --native-summary <summary>
   --local-hours <actual additional> --additional-spark-hours <actual native/staging>`.
   Only the exact owner future-integration hold is cleared. `run` uses the upgraded factory,
   fresh full-family/I/O/storage/S3 gates and new resident watchdog for remaining jobs.
6. A future physical infrastructure failure stops with preserved logical intent. After exact
   inspection use `continue-training --header <actual latest header> --inspection <receipt>`
   once under the same coordinator lock; then `run` polls/adopts that intent. A missing/corrupt
   checkpoint, RAM/OOM/identity/numerical incident or exhausted remaining allowance stops.
7. Successful final adapter admission retires ONLY its new managed recovery binaries after
   canonical counterpart checks. Preserve all receipts, physical tails, legacy attempts and
   full activation caches. Complete original capability/full-cache/W/result-review gates.

No rollout, native model construction, remote mutation, W score or real-file deletion is part
of the implementation worker's build. Tests use isolated ordinary synthetic torch modules and
fake transport/Docker; native CUDA/PEFT proof remains explicitly gated by EXP-039.

## EXP-039 known startup stop and prospective v2

V1's literal journal $HOME argument fails before guarded Popen, Docker or model loading.
Preserve that technical STOP and the exact old source/run/artifact hashes. The journal path
is now shell-expanded inside explicit double quotes, exercised by real Bash argument tests.
A separate startup-resume config and results/v2 require independent zero-exposure/known-end/
remaining-resource/source/operator review before use. Numerical procedure is unchanged.
Original9000seconds includes600prior reserved diagnostics,120new prelaunch,7920native,
60cleanup and300shared fetch/check; no budget renewal or automatic third startup/numerical
rerun. All future bridge/inventory gates include v1's failed run and source/archive alongside
legacy scientific source and current native run. No old cleanup or implicit source rollout.

## Owner-deferred future cache headroom (ADR-0043)

The explicit operational flag defers full future local allocation during remote work. Each
remote admission still checks bounded next local writes +20GB and the133GBtotal artifact cap;
native metadata uses its configured100MBbound. Receipts must say future cache space remains
unconfirmed. Before ANY local extraction/analysis intent or process, freshly require the full
remaining allocation +20GB or stop. Default/nonopted launch behavior remains historical.
The owner will clean later; that promise is not a measured resource or a cleanup authorization.
The direct registered analysis consumer also requires the coordinator's local-phase admission
when deferral is enabled; invoking its CLI directly cannot bypass the late full-cache guard.

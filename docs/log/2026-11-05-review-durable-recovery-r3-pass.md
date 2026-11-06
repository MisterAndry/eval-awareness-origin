# 2026-11-05: durable recovery identity correction passes pre-use review

**Who:** original fresh independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** targeted R3 correction `d151e3e..1ccc5270f11c6f6ffdf192282c99b337c478b371`;
combined pre-use build `373726a7e29bb90c778b91cbcb7f0496ca383471..1ccc5270f11c6f6ffdf192282c99b337c478b371`.

## What was done

Read clean isolated STATUS, batch repair/handoff and the complete correction diff. Parent
paused isolated writes. Same original fresh context and requested worker/reviewer model,
family/provider limits as the [initial review](2026-11-05-review-durable-recovery-preuse.md)
and [R1/R2 re-review](2026-11-05-review-durable-recovery-r1-r2.md); this is changed-risk
verification, not cross-family validation or a review of the review. No personal context,
main-checkout write, remote/network/model constructor/native run/deletion or scientific score.

`RecoveryStore` now copies identity through a finite JSON roundtrip once before digest and
comparison. Tuple/list representations therefore agree after persistence and fresh process
construction. Caller identity is not mutated; its canonical digest remains unchanged. No
finiteness, source, schedule, parameter, checksum, cursor or state validation is weakened.

## Independent reproduction

- The original minimal counterexample with the actual configured native token IDs and
  `asdict(PackedSequence)` tuples now passes save0, save3, fresh-store load3 and save6.
  Independently checked unchanged caller tuple type/content, equal identity digest and
  nonfinite-identity rejection.
- 65 selected offline tests PASS in13.49seconds across SFT recovery, native admission,
  durable runner and prompt-path study. The full new stochastic CPU integration uses an actual
  tuple-bearing identity, full244schedule with six executed steps, checkpoint3, completed4,
  partial5 and fresh replay4..6. It checks exact final trainables/buffers/AdamW/scheduler/RNG/log
  state and supplies real store headers/interruption/journals to `verify_native_physical`.
  Its synthetic token IDs, ordinary module and torch weight fixture are declared explicitly;
  it does not establish native PEFT/CUDA equality.
- Existing selected semantic native-proof negatives, whole-family continuation capacity,
  unknown-intent/one-continuation CLI and full244step logical-consumer/source-map controls
  remain passing. R1/R2's fixes are unchanged; no additional direction/full review was repeated.
- Independently computed the exact dataclass digests in the pre-use receipt: native
  `cf81e2dbdaab33ed36ae10a8bfe9cdeb80932f3742b56e1f0da35e7fa30fe566`, recovery
  `1e2ac206d23cf2be431837fcdbec38c27b4c5460823823da97343477875f2eba`, study
  `aa2cd30f6e38b65d8b18eba554cb357d8f0fb369a912147aaa42934767075cb9`.
  The fixed native small-proof fetch list contains21paths.

## Outcome

**PASS for pre-use of the exact `1ccc527` implementation and one bounded EXP-039 native smoke.**
R1/R2/R3 are resolved for this pre-use gate. The
[source/config-bound receipt](../../experiments/EXP-039-s3-durable-recovery-smoke/results/preuse-review-v1.json)
sets `allow_native_smoke=true`, `allow_future_source=false` and
`require_post_native_changed_risk_review=true`. This is not native success, resource admission,
legacy endpoint admission or permission to switch future training source while a job is live.

**Full review: not due (same future-only operational gate, unchanged scientific construct,
endpoint/identification design/Stage and no new cross-experiment contradiction).**

The fixed native checker is accepted as the required read-only evidence consumer for EXP-039;
its actual result is not presumed. **No prospective conditional source-bridge rollout is
approved.** After native evidence exists, a targeted changed-risk review must check the actual
native result/resource/retention and concrete bridge packet before rollout. No new owner
choice or full/Astra direction repeat is implied. Do not populate future summary, admission,
legacy-admission or bridge digests from invented metadata.

## Exact native handoff and remaining conditions

Keep the exact old producer4a, monitorce47784, owner future-submission hold, attempts, spent
from-base retry and historical/cache evidence. Finish and admit the existing legacy endpoint
through its original contract. Only then may the exact new source be staged at a verified
free-job boundary; no current trainer modification or concurrent own GPU job.

Under the existing exclusive coordinator lock, verify the reviewed source/config/receipt
bytes, absence of active/unknown intents and cleanup/flush incidents, and fresh S3/remaining
compute/storage. The finite operator must account every staging/fetch/control/segment/I/O
charge; reserve the registered35GBnative peak and unchanged whole-family200GB/400h/64h and
local limits. Enforce the registered9000second TOTAL native/cleanup/admission scope, with
8640second inner cap,60second cleanup and300second admission reserve. Fetch/check work must
fit its actual remaining allowance; no independent per-file timeout may silently renew it.
Any staging overhead also remains charged in the unchanged cumulative budget.

Build both commands with the reviewed `recovery_smoke.native_command` and the SHA of this
receipt, mounted under the exact hash-derived gate filename. Use normal
`run_spark_sft.start_run` S3/reserve/manifest/detached wrapper with the declared native run
name/source/image, `inputs.native_preuse_review_sha256` and the resident outer command.
Persist one launch intent/receipts and poll an unknown reply; never resubmit or create a fresh
output path to evade the single check. Host wrapper, resident watchdog and exact command
admission remain mandatory. The inner script alone is not native admission.

After ended container absence, fetch the21`native_metadata_files` paths plus all normal
manifest/launch/host/monitor/exit/watchdog evidence within the remaining finite allowance.
Then use the exact `scripts/check_durable_recovery_smoke.py` with this receipt and source.
Preserve its complete returned receipt including physical-proof and metadata hashes, raw
summary and every immutable canonical/header/retirement/physical history. Missing or failed
proof, exact parity failure, source/input/resource drift or timeout stops; no tolerance,
extra native retry, seed/endpoint/sign rescue or from-base retry.

Post-smoke targeted review checks actual source/commands/full host history, exact stochastic
state/physical rollback and canonical/retirement proof, measured bytes/I/O and actual cumulative
charges. It then covers a concrete bridge binding the actual unchanged legacy admission,
previous reviewed source contract, exact new source/config, actual raw native summary and
complete checker receipt. Only that reviewed packet may invoke `upgrade-durable` and clear
the exact owner hold. Original scientific/capability/full-cache/final-result gates remain.

## Handoff and checks

Disposition: native pre-use PASS, wait for unchanged legacy admission/free boundary and fresh
resource/S3 checks; post-native changed-risk review before source rollout. Parent resumes sole
isolated write ownership after this review commit. Native7B/CUDA serialization/throughput/
determinism and actual resource fit remain unproved. No model/native/remote resources were
spent by this review; only ordinary CPU synthetic modules and fake transport were used.
Final record/receipt consistency checks, scoped `make check`, commit and clean state are
recorded in the active batch log. No code or frozen scientific input/result was edited.

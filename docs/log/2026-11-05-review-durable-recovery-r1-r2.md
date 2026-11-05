# 2026-11-05: targeted durable recovery R1/R2 re-review

**Who:** original fresh independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** changed-risk re-review `ce99209..56cb072b211a19ac3bfe6256f7f89a6cfea62777`;
combined pre-use build `373726a7e29bb90c778b91cbcb7f0496ca383471..56cb072b211a19ac3bfe6256f7f89a6cfea62777`.

## What was done

Read clean isolated STATUS and the batch correction/handoff, then the complete correction
diff, real producer/store and new consumer/test paths. Parent paused isolated writes; only
review/status/log records are changed. Same requested model/family/provider disclosure and
independence limits as the [initial review](2026-11-05-review-durable-recovery-preuse.md).
This is re-review of changed implementation risks, not a review of the review. No personal
context, main-checkout writes, remote/network/model constructor/native run/deletion or score.
Ordinary synthetic torch CPU modules and fake transport are the only execution evidence.

## Outcome for the corrections

R1 now requires the real interrupted/resumed and uninterrupted physical journals, fixed
names/hashes, exact step/microbatch/row/target ordering, finite numerical events, host time
bounds, checkpoint3/interruption identity and completed4/partial5/replayed4..6 evidence.
The checker binds all required small files through `native_metadata_files`; method/EXP-039
state the fetch list. Its receipt fields match the upgrade consumer, including24logical versus
30completed physical loss tokens, seven physical optimizer completions and one unfinished
microbatch per condition. These are fixed engineering counts, not measured native results.

R2 now shares `family_compute` between initial capacity and continuation admission. It
replaces the active current logical job by its remaining suffix plus measured I/O while
reserving every later job and unchanged retry/fetch/launch/cleanup overhead. Already charged
physical work, gaps, attempts and overhead are supplied by the existing `used_hours` path.
The actual `_submit_training` adversarial case rejects before child submission/physical-run
mapping when only the current suffix fits; its fitting-family control submits once.

Independent selected tests PASS:53tests in12.90seconds across native admission, durable runner
and prompt-path study. They include semantic negatives with recomputed producer hashes,
actual stochastic CPU journal schema, actual continuation submission, original capacity
behavior and existing real CLI/unknown-intent/resume/full244step logical-consumer join.
Inspection finds R1/R2's specific initial counterexamples addressed, subject to the additional
actual-producer incompatibility below. Native/full conditional admission is not released.

## R3: native recovery identity cannot survive its own JSON roundtrip (high)

`recovery_smoke.run_segment` constructs `PackedSequence` rows with tuple fields, then puts
`[asdict(row) for row in rows]` directly in its recovery identity at173–184. `RecoveryStore`
retains that object unchanged, writes it to a JSON header, and `header()` at330 compares the
decoded identity directly against the original object. JSON converts input IDs, labels and
sequence lengths from tuples to lists. The digest remains equal, but structural equality does
not. On a later save, the previous-header validation therefore fails.

Independent full stochastic CPU producer-to-proof integration using the actual native row
schema stopped at `train_rows` checkpoint3: `RecoveryStore.save -> header` raised
`ValueError: stale/corrupt/incomplete/wrong-identity recovery checkpoint`. A separate minimal
reproduction using exactly the native `PackedSequence`/`asdict` schema confirms that save0
succeeds and save3 fails for this reason. No HF/model-loading call or native CUDA was involved.
Existing manually constructed proof fixtures use JSON lists, while the new actual CPU test
validates only each journal's shape; neither catches this producer identity mismatch.

Before use, normalize persisted recovery identity to a stable JSON representation once
(preserving its canonical digest), or equivalently repair the producer with the same complete
contract. Add a tuple-bearing identity save/load/next-save regression and a full actual-row-
identity stochastic producer-to-`verify_native_physical` integration, including uninterrupted,
partial interruption and fresh resume. Do not silently relax identity checks or parity.

## Outcome and next gate

**FIX-BEFORE-USE for `56cb072` due to R3.** No native gate JSON, automatic checker approval or
prospective source bridge approval is issued. Parent may perform the bounded identity repair
and tests, then request targeted changed-risk review in this same independent context.
R1/R2 need not be re-reviewed wholesale unless their risks change with that repair.

**Full review: not due (same future-only operational gate, unchanged scientific construct,
endpoint/identification design/Stage and no new cross-experiment contradiction).**

EXP-039 remains unrun. CUDA/backend parity, actual native serialization/I/O/resources and
host/retention proof remain unknown. The unchanged legacy producer/monitor, owner future hold,
spent retry, cumulative envelopes and all original scientific/final-result gates remain.
The corrected exact source/config requires a new pre-use PASS before native construction.
No new owner decision, full/Astra repeat or review of this review is needed.

## Handoff

Disposition: continue bounded engineering, hold native/rollout. Root receives sole isolated
write ownership after this records-only commit; main/live runtime was never touched. Final
record-only scoped `make check`, diff cleanliness and commit are recorded in the batch log.
No code, threshold, manifest, frozen Result or recipe was repaired by the reviewer.

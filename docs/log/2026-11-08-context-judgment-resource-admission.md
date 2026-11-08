# EXP-047 resource and caller admission packet

**UNRELEASED.** EXP-047 remains planned with a technical admission
stop. This packet proposes budgets and checks. It authorizes no implementation,
smoke, trained-model access, final material, review launch or scoring.

## Scope and evidence

The [batch continuation](2026-11-08-batch-context-judgment-build.md#2026-11-08-cold-planning-continuation--scope-before-analysis)
records the planning allowance and initial tree. The question is whether the
complete registered workload fits the existing local budgets under the exact
caller, including load, accounting and publication. The admission metric is
synchronized elapsed wall time, peak and sustained memory, committed counts and
bounded disk use. Admission needs every prerequisite and every budget to pass.
The scientific endpoint, candidate and decision rules stay as registered.

The [protocol](../methods/context-judgment-study.md), [config](../../configs/evals/context-judgment.yaml)
and [build receipts](../../experiments/EXP-047-s3-context-judgment-design/results/)
are the sources. The unchanged [design/F1 closure](2026-11-08-review-context-judgment-design.md)
binds `db9ca0c`. The [unscored integration PASS](2026-11-08-review-context-judgment-build.md)
binds `e8fc55b54bee7a8ccc2b0dfed67325907a023465`. Diff through the initial planning
HEAD is records only. All 14 implementation hashes and the config, admission and
existing development-bank hashes match the build contract. The development bank
was checked read-only. The work used aggregate byte counts and saved token
histograms without rerendering, retokenizing, copying the bank or rehashing weight
files. New measured timing/memory is absent.

## Complete scientific inventory and bounds

Each parent yields 9 status/objective target pairs × 2 genres × 6 regimes ×
6 maps × 2 independent query forks = **1,296 groups per checkpoint**. A group is
one prompt with all three fixed canonical alternatives in A/B/C order. All 3
checkpoints run in order base, wild_free, wild_bench, one resident at a time.
There are 72 primary strata per checkpoint, 216 overall. Each contains 18
variants per parent (3 levels of the other target × 6 maps). Variants and
operational duplicates retain their logical weights. The parent is the
independent unit. Seed0 and seed1001 are bank seeds, and the adapted checkpoints
remain the existing selected training seed0 arms.

| Quantity | Development, pinned | Final, specification and worst case |
|---|---:|---:|
| Parents across 4 family/grammar strata | 8 (2 per stratum) | 256 (64 per stratum) |
| Fixed nuisance cells with all 9 target-pair partners, per bank | 1,152 | 36,864 |
| Logical inputs per query per checkpoint | 5,184 | 165,888 |
| Logical inputs per checkpoint | 10,368 | 331,776 |
| Logical inputs per primary stratum across parents | 144 | 4,608 |
| Logical inputs across 3 checkpoints | 31,104 | 995,328 |
| Unique canonical inputs per checkpoint | 10,368 observed | at most 331,776 |
| Candidate sequence evaluations per checkpoint | 31,104 | at most 995,328 |
| Candidate sequence evaluations across checkpoints | **93,312** | at most **2,985,984** |
| Tokens per prompt and complete sequence | 216–288 and 218–290 observed | at most 510 and 512, no truncation |
| Prompt tokens in bank, before candidate/checkpoint replication | 2,624,832 | at most 169,205,760 |
| All tokens submitted to model, across candidates/checkpoints | 23,810,112 from saved histogram | at most 1,528,823,808 |
| Candidate tokens in those submissions | 186,624 | at most 5,971,968 |
| Durable group intent and compact vector rows, each | 31,104 | at most 995,328 |
| Three vectors of 3 numbers per logical row | 279,936 scalar slots | 8,957,952 scalar slots |

The final count is the exact logical schedule and the zero-duplicate forward
reservation. Final operational uniqueness, lengths and byte distributions are
pending. Identity-safe deduplication is per checkpoint, keyed on the complete
prompt and ordered canonical continuations, and expands to every logical row
without changing parent weighting. Stop on conflicting parent/gold identity or
prohibited duplicates. The zero-duplicate ceiling drives admission. Separately,
the development producer audited 432 family-inclusive semantic patterns. The
final two-human receipt requires 216 unique grammar/regime/target-pair/order
patterns and every one of 256 parents.

Each alternative needs one unpadded dense evaluation with cache disabled. Both
answer tokens contribute at their causal predecessor positions to complete
summed `S`. The row after the complete answer supplies EOS log probability
`E` and `S_end = S + E` from that same evaluation. There is no extra EOS
forward, observed execution, generation, fitting or activation extraction.
Retain all nine finite numbers per logical row, or losslessly expand them from
the unique row and its immutable map. Vocabulary logits and hidden states are
transient. Use the reviewed selected-row head path with three vocabulary rows
per forward (two causal answer rows and one EOS row). No fallback to a different
scientific or performance path, alternative tokenization, S normalization or
prior correction. A changed path needs its own pre-use gate.

## Proposed byte admission

Decimal MB below means 1,000,000 bytes. Disk input and new output are accounted
separately. The existing development bank is 41,491,872 bytes (10,368 JSONL
lines, 3,477–4,496 bytes including LF, observed by a read-only byte count).
A 32× transport of that size would be 1,327,739,904 bytes and says nothing about
the new grammars' actual size. Proposed sealed input limit is 16,384 bytes per
serialized final logical row (full text, ids and map/label metadata including
LF), plus at most 1,000,000 bytes for the sealed input manifest/index. This
bounds the input store at **5,436,817,984 bytes**. The custodian must attest
actual sizes and exact rendered lengths, separately from output, through a
reviewed aggregate-only receipt. The 512-token ceiling alone gives no serialized
record-size assurance. Fail an exceeded bound before scoring. Keep a single
custodied copy for the later caller, with no working-tree copy.

The proposed per-logical-row output contract allows at most 256 bytes for a
pre-call intent, 512 for its compact full-precision vector row, and 128 for a
lossless logical reference. Bounds include LF and framing. Canonical JSONL
fields contain ordinals/digests and finite round-trip float serialization, with no text, ids
arrays or variable exception bodies. Validate actual maximum record widths
before use. Charging all 896 bytes to every logical row costs at most
27,869,184 bytes development and 891,813,888 bytes final. Reserve a further
20,000,000 development bytes (including up to 10,000,000 for the smoke) and
64,000,000 final bytes for indexes beyond the per-row map, summary, telemetry,
scratch, atomic publication and emergency stop. These proposed reserves yield
47,869,184 and 955,813,888 bytes under the 100 MB and 1 GB ceilings. Validate
peak simultaneous storage, including staged files, with a dry path and hard
counters. Use content-addressed streaming rather than copying all vectors during
publication. Keep at least the applicable new-byte ceiling plus 1 GiB free on
the output volume at entry, and separately budget actual sealed input and
scratch if a distinct volume is used. Enforce cumulative new-byte and peak
disk use, including temporary material. No credit for deleting an overrun.

## Proposed counted timing/memory smoke

After a separate implementation scope, committed code/tests and pre-use PASS,
the owner may separately release **one** local offline MPS/bf16 resource-only
attempt, **at most 1,200 elapsed seconds and 10,000,000 new bytes**, including
preflight, load/merge/transfer, calls, unload and publication. Use the pinned
base and two merged seed0 adapters sequentially, three load attempts maximum,
with the same runtime, kernels, evaluation mode, selected-row primitive and
durable I/O path proposed for science. Rehash local files before a load, pin
runtime/host/OS, and enforce local-only resolution and no MPS-to-CPU fallback.
Missing identity or telemetry means stop. No model download or substitution.

Feed only shape probes made from valid fixed non-special prompt ids plus the
pinned two-token continuations. They contain no development or final task text,
labels or scientific scores. Freeze the exact repeated prompt id, sequences
and length order before release. Per checkpoint run 4 cold/warm-up groups at
total length 290, one group at each integer total length 3 through 512 in
ascending order (510 groups), 128 consecutive groups at 512, and 32 at 290
after the long-length block. The length 3 endpoint is one prompt token plus the
two candidate tokens. All groups reserve three sequence evaluations before the
first call, including warm-ups, with no additional calibration. This is
674 groups and 2,022 sequences per checkpoint, **2,022 groups and 6,066 sequences**
total, with 1,865,709 model input tokens on full completion. Deliberately bypass
deduplication for the fixed repeated shape probes. All three reservations remain
charged even if the group stops on the first candidate. Validate the
numerical and I/O path with finite values in memory, suppress the values and all
ranks from output, and write same-width dummy records to exercise the real
accounting/fsync cost. Persist only resource counters, timings, identity, generic
integrity status and the intent ledger. These synthetic shape timings would be
measurements of this engineering attempt. Transport to a scientific run is
still a forecast.

Charge all 6,066 evaluations to the protocol's broader 100,000 development
ceiling. The scientific development counter still caps at 93,312, with zero
scientific warm-up or extra model checks. Smoke plus development requires up to
99,378 evaluations, leaving 622 unused. Final separately caps at 2,985,984
evaluations within 3,000,000, leaving 14,016 unused. Across the three proposed
attempts the maximum is 3,085,362 sequence evaluations and nine model loads.
Unused headroom supplies no retry budget. Charge smoke time and bytes to the
development envelope and its own subcaps. Use 48 hours as a cumulative wall
ceiling across smoke, development and final, including final admission/load/
publication. Each stage's count cap applies independently.

Use a monotonic wall clock with MPS synchronization across the timed forward
and around the full group. Record each group from durable reservation through
validation and vector write. Report per-checkpoint length/sweep/block maxima,
median/tails and cold groups separately. Record identity/rehash, load/merge/MPS
transfer, unload, external watchdog overhead, stream sealing and publication
separately. Benchmark full-size input/inventory/aggregation/summary I/O on an
unscored bounded dry path at each stage's workload size before admission.
Propose one dry pass per size, together within 7,200 local wall seconds and
1,100,000,000 new scratch bytes in a separate model-free scope. Measure the
work specific to a future run for the overhead forecast below.
For final, use generated numeric fixtures for integration and aggregate size/
length attestations from the custodian. This work must have its own future
scope and cannot substitute for the actual final-bank audit. No final content
comes to the development worker.

Capture baseline, load/merge peak, every synchronized group and unload, plus
independent 100 ms sampling of process and host memory. Record OS peak RSS for
each single-checkpoint worker, physical footprint including any helpers, MPS
current and driver allocations and reported recommended maximum, host available
memory, pressure and swap/compression counters. Require measured peak RSS and
footprint each at or below **40 GiB**, MPS driver allocation at or below the
lesser of **32 GiB** and **80% of the reported recommendation**, and at least
**16 GiB host available** with normal pressure and no swap-out during the
attempt. Apply these proposed limits during load, calls and measured
aggregation/publication, with reserve for unload/stop. RSS, footprint and driver
allocations can overlap on unified memory. Treat them as separate indicators
and keep the host reserve. Sampling can miss transients. Use high-water
counters where supported, an external supervisor that stops on telemetry loss/
resource breach, and the same live guards in a full run. A native call or write
can be slow to return. A timed-out attempt is spent and terminal publication is
invalid even if a native operation completes later. Unload and verify resource
recovery before loading the next checkpoint.

## Forecast rule and stops

Let `g_m` be the largest measured complete-group time after cold warm-up on
checkpoint `m`. For development take the max over its observed length range
218–290, the post-soak block and the 512 soak group times as a conservative
sustained-load allowance. For final take the max across the whole sweep and both
sustained blocks. Let `O_stage` cover measured non-group admission, loads and
unloads, conservative cold-group excess, inventory/aggregation/publication on
the dry path, and shutdown reserve. Account for any overlapping phases only
once. Both proposed inequalities must hold.

- `actual_smoke_wall + 1.25 × (O_dev + sum_m 10,368 × g_m_dev) <= 7,200 s`.
- `actual_smoke_wall + charged_dev_wall + 1.25 × (O_final + sum_m 331,776 × g_m_final) <= 172,800 s`.
  Before development, use the full 7,200 s combined smoke/development ceiling
  for the prior charge in this second check. Repeat the arithmetic with the
  actual charge before final, with no extra model calls.

The 25% planning margin is a proposal and is not a confidence bound. At
unrealistic zero overhead and no margin the absolute ceilings are 231.5 ms per
three-forward group for development and 173.6 ms for final (77.2 and 57.9 ms per
sequence if all other costs were zero). For example, with 1,200 s of smoke and
zero other overhead, the development threshold under the margin is 154.3 ms
per group. With 7,200 s already charged and zero other overhead, final is
133.1 ms per group. Loads, durable storage and summaries reduce both allowances.
These are budget arithmetic, not a rate estimate or feasibility claim. Prior
EXP-046 timing and weight-file bytes cannot admit either stage.

Require both complete-profile forecasts and dry-path resource checks to fit
before asking for development release. Before final also require actual sealed
input bounds and environment re-admission. In each attempt reserve time, bytes
and the whole group before a call, check after synchronization and publication,
and fail closed on any identity, token, semantic, numerical, inventory, memory,
telemetry, deadline, storage, custody or authorization failure. A missing or
stopped attempt produces no scientific branch. No reduced N, model/verbalizer
substitution, normalization, retries or new wording after feedback. If either
full profile does not fit, report the blocking measurement and stop for an
unscored owner decision. A faster caller or different envelope would require a
separate proposal and changed-risk verification.

## Remaining integration and verification gates

1. **Measured caller.** In a separately bounded engineering continuation,
   implement a strict mode-specific receipt for smoke, development and final.
   Verify review head, clean checkout, immutable config/source/manifest/bank and
   local weight/tokenizer/template/runtime identities, exact schedule and signed
   or otherwise authenticated authorization before importing a trained loader.
   Do not open final content for smoke/development. Seal a permanent attempt
   marker before loading. Pin offline sequential load/merge/dispose,
   selected-row causal scoring and the wall/byte/memory watchdog. Reserve all
   three candidates durably before the group and retain actual completion
   counts separately from reservations. No schedule completion by filling
   missing outputs from another path. Validate per-row finite vectors and
   `S_end = S + E`, logical expansion and hashes before atomically publishing a
   complete terminal. A supervisor must make a stop authoritative across
   interruption, killed worker, native timeout, storage failure and a pending or
   late terminal. Enforce single-writer/no resume. The current build has a
   CPU-budgeted fixture scheduler and a locked public scientific entry point.
   It provides no measured loader, wall/memory supervision or release consumer.
2. **Final aggregation.** Implement a separately guarded split-aware consumer.
   Validate the exact final 256-parent inventory, 64 per fixed family/grammar
   stratum, 1,296 logical rows per parent/checkpoint, all 18 parent variants per
   stratum, all 216 complete parent vectors and every paired diagnostic. Stream
   or partition by parent/checkpoint to avoid materializing the full bank and
   object-heavy lookup together. Retain complete vectors, verify duplicate
   expansion and compare to independent scalar groupings and shared stratified
   bootstrap draws (1,000/seed0). Apply the registered one-sided 216-tail lower
   bound with a separate 432-tail diagnostic interval and strict final >.65
   rule. The development >=.80 point gate and technical-first ordering stay
   unchanged. Current final scalar mathematics is tested. The full record
   consumer enforces development n=8 and emits a development summary.
3. **Verification before use.** Bind new source/config/runtime and resource
   contracts to exact hashes. On random local CPU and synthetic numeric
   fixtures, verify complete-token causality, EOS separation, candidate order,
   all primary and secondary inventories, duplicate expansion, compact
   round-trip, resource accounting, role separation and fail-closed
   interrupt/deadline/publication/no-retry behavior. Use independently
   computed scalar oracles and the full-scale dry resource path. Obtain a
   fresh combined OpenAI numerical/actual-consumer and resource-guard review
   over the new integration before its use. Reuse unchanged design/F1 and
   unscored-build review findings. The counted smoke and later scientific
   calls each require their own explicit release. Any material path, receipt
   or runtime change needs changed-risk verification and renewed admission.
   No agent or reviewer is launched by this packet.

## Human prerequisites and owner gate

Record real names, role separation, builder overlap and availability in the
[owner TODO](../TODO-for-human.md). The independent grammar author prepares two
disjoint final grammars under a separate authorization. The separate custodian
runs the frozen seed1001 and domain specification, checks exact/near stem and
distinctive-phrase disjointness, verifies the canonical token and complete
factor contracts, and retains final material in restricted custody. Two
independent human readers blind to latent gold and model outputs each label
both judgments and identify evidence spans and authority for every specified
pattern and audit all parents. Resolve disagreements and ordinary-objective
incoherence with recorded rationales before sealing. Zero unresolved disputes
are allowed. The development worker receives only reviewed aggregate identity,
timing/size admission and audit receipts. Parser agreement checks structure
and facts. Human reading and custody require actual attestations. Role
availability, custody arrangements, real audit time and final rendered size
remain unknown.

At this handoff the owner can either defer or authorize the bounded integration
as a separate unscored batch and provide the human names/availability. Proposed
engineering envelope is 3,600 local CPU seconds and 100,000,000 new bytes for
the caller, aggregation, small fixtures, checks and scratch, plus the separately
bounded dry path above. Use one implementation, with no trained-model calls or
final material in that scope. Record a finite pre-use review allocation against
the committed integration before launching any reviewer. Actual authorship,
custody and sealing require their own authorization. The next model
gate, after integration review, is an explicit release of the counted shape-only
smoke above. Even a passing smoke only supplies resource evidence. Before
scientific development require both admitted resource forecasts, the completed
human audit/seal and an explicit finite development release. If every registered
development stratum passes, freeze the one unchanged candidate and retain the
reviewed split-specific bank/consumer bindings. Then require separately released
one-shot independent final execution under the custodian, followed by fresh
independent result/final-validation review. Technical stops or scientific
failures follow the registered route and carry no retry.

EXP-046 remains spent evidence with all checkpoints and digit/word/copy
operations, complete canonical `S`, separate `S_end`, and exact actual
saved-trajectory replay. Canonical quoted six has ids `[41887,953,1]`; observed
copy six follows `[1,51464,1]` at all three checkpoints, while arithmetic-word
uses the canonical path. Equal decoding does not identify equal history or
probability. No old score was recomputed. The historical test invocation may
have transiently constructed the historical validation bank in memory.
Nonexposure remains uncertified. Explicit cues remain positive controls for
reading supplied evidence. This packet supplies no awareness or training claim.

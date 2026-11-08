# 2026-11-08 EXP-047 measured caller and final aggregation pre-use review

**Verdict: FIX-BEFORE-USE** at `dfcdc9f181d65299ccf55054e1f10ae4b5ebac69`.
The complete synthetic numerical and compact inventory checks pass. Release
identity, stop and replay, resource admission and final parent custody have
blocking defects. The current checkout has no measured release or attempt.
EXP-047 stays planned and technically locked. No scientific branch was taken.

## Coverage and authorization

Read STATUS first and verified clean main at
`f5cc4064ff0374b489ec8b83e2f1dbe356dfbc1e`, the records-only review release.
Reviewed `9b83bd8d5d48e89bb599af00942f5d5c66924dc5..dfcdc9f181d65299ccf55054e1f10ae4b5ebac69`
against the [batch](2026-11-08-batch-context-judgment-integration.md),
[resource packet](2026-11-08-context-judgment-resource-admission.md),
AGENTS and the local review-step skill, ADR-0031/0051, Stage 3 plan, protocol,
configuration, README, REGISTRY and TODO. Reviewed the complete changed range,
with dependency tracing through the model-free identity checks, selected-row
primitive, adapter merge and parent reducer. Verified all 14 implementation
file digests from the prior build contract and its pin. Existing design/F1 and
build PASS cover the unchanged artifacts. No fresh design or build rerun.

Fresh OpenAI reviewer, requested gpt-6.1-sol/high Standard. Worker and reviewer
backend, actual effort and speed are independently unattested. Shared OpenAI
provider and possible model family limit independence. No worker conversation
or personal memory served as evidence. Coordinator paused all writes. One
reviewer, no delegation. Local synthetic evidence and scratch only. No trained
inputs, model load or forward, shape smoke, scientific score, release receipt,
prepare/seal, final or historical material access, download, external/paid/remote
science, SFT or EXP-038. No full dry rerun.

## Blocking findings

1. **Release origin and actual loader inputs are underbound.** At
   [context_judgment_measured.py:149](../../src/evalaware/blackbox/context_judgment_measured.py#L149)
   and [293](../../src/evalaware/blackbox/context_judgment_measured.py#L293),
   a matching HEAD blob, claimed PASS, ancestor and path diff suffice. A normal
   repository writer can self-commit both a PASS and a release. There is no
   trusted signer, protected ref or separately authenticated attestation of
   the reviewer and mode authorization. The current missing-release guard
   works. Before a future release, tie actual approval to the reviewed code
   and exact authorized mode/inputs independently of the worker's write
   authority. Likewise, [local_identity:275](../../src/evalaware/blackbox/context_judgment.py#L275)
   hashes the absolute paths from the old manifest, while the measured loader
   resolves by repo/revision again at
   [measured:583](../../src/evalaware/blackbox/context_judgment_measured.py#L583).
   A changed local HF cache can resolve different snapshot files after the old
   paths pass. The [adapter helper](../../src/evalaware/activations/extract.py#L52)
   checks the tensor file at the potentially overridden artifact location,
   while PEFT also consumes the adapter configuration there. The worker drops
   the returned tokenizer/template identity at
   [measured:482](../../src/evalaware/blackbox/context_judgment_measured.py#L482).
   Pin the actual consumed paths, adapter configuration, tokenizer/template
   and runtime, including resolution policy. Scientific bank hash, preflight,
   scoring and replay reopen the path separately
   [at 430](../../src/evalaware/blackbox/context_judgment_measured.py#L430),
   [539](../../src/evalaware/blackbox/context_judgment_measured.py#L539) and
   [646](../../src/evalaware/blackbox/context_judgment_measured.py#L646).
   Require the same immutable admitted object across passes.

2. **Terminal acceptance is fail-open across late publication or loss of the
   stop write.** The exclusive mode directory and pre-call fsynced three-unit
   intent work on the normal and tested worker-timeout paths. At
   [measured:741](../../src/evalaware/blackbox/context_judgment_measured.py#L741),
   the supervisor rehashes the three streams. It does not verify their counts
   and widths against the completion receipt, compare shared counters or verify
   the scientific summary digest before acceptance. A scratch inert process
   with zero calls, empty valid-hash streams and RSS high-water over the cap
   was accepted. At [769](../../src/evalaware/blackbox/context_judgment_measured.py#L769),
   acceptance becomes visible before the post-write deadline check. A later
   stop file is the only invalidation, and the same supervisor can block on
   hashing or native publication. Inert fault injection completed the acceptance
   write late and failed the stop write. The resulting terminal replayed.
   [The prerequisite reader at 183](../../src/evalaware/blackbox/context_judgment_measured.py#L183)
   checks no attempt marker, stream or summary bytes and accepts a replacement
   charge as long as it exceeds the pre-terminal wall value. A scratch
   development prerequisite with those artifacts absent replayed twice with
   different charges under the same expected hash. An existing stop wins.
   Bind one durable, irrevocable acceptance decision to validated complete
   evidence and the accountable deadline. Test interruption, native stall,
   write failure and replay of missing or modified evidence. The permanent
   mode lock also needs durability of a newly created attempt root in its
   parent before any load.

3. **Forecast and live resources do not cover the complete measured path.**
   At [measured:208](../../src/evalaware/blackbox/context_judgment_measured.py#L208),
   per-arm maxima use the correct portions of the 674-group profile, and the
   25% margin, full logical counts and conservative cumulative wall arithmetic
   are correct. The overhead floor omits preflight and repeated scientific bank
   reads/token checks, the supervisor's second full stream hash, publication
   and the explicit shutdown reserve. The dry producer's numeric jobs have no
   such bank preflight or measured-host supervision
   [at context_judgment_dry.py:50](../../src/evalaware/blackbox/context_judgment_dry.py#L50).
   The forecast ignores dry stream/summary byte totals and full I/O wall time.
   A scratch fixture with 2 GB stage output fields and 172,800 seconds of final
   dry I/O passed with overhead just .001 seconds above the implemented floor.
   Retain both stage forecasts with substantiated transport and bytes, then
   re-admit under the actual prior charge before final. The sampler checks
   instantaneous RSS and footprint for two PIDs
   [at measured:704](../../src/evalaware/blackbox/context_judgment_measured.py#L704).
   The worker high-water RSS is only guarded during the model phase
   [at 571](../../src/evalaware/blackbox/context_judgment_measured.py#L571).
   High-water RSS in aggregation is later recorded and can be accepted over the
   cap. No physical-footprint high-water is taken even though the local Darwin
   SDK exposes it. The output-volume free reserve is checked only at entry.
   Cover admission, model loading and unload recovery, aggregation, hashing
   and publication with the prescribed telemetry and hard resource bounds.
   Preserve fail-closed handling of missing telemetry.

4. **Final parent allocation is not bound to the custodian's bank attestation.**
   [measured:352](../../src/evalaware/blackbox/context_judgment_measured.py#L352)
   binds the final bank SHA to the human receipt. The separate parent SHA is
   only supplied in the final release and checked at
   [525](../../src/evalaware/blackbox/context_judgment_measured.py#L525).
   The bank metadata comparison uses IDs and factors without family/grammar
   membership at [437](../../src/evalaware/blackbox/context_judgment_measured.py#L437).
   A synthetic swap of parent IDs 0 and 192 across family/grammar groups
   passes [check_parents](../../src/evalaware/stats/context_judgment_final.py#L23)
   and leaves all expected row metadata identical for each ID. That can assign
   the wrong parent strata to the common bootstrap despite correct marginal
   counts. Bind the exact ID-to-stratum inventory to the sealed custody
   identity before development, and carry it through the unchanged candidate
   freeze and final release. The present receipt schema's structural checks
   cannot supply real separate custody or attest human work.

## Independent reproduction and sizing

Read the existing synthetic dry receipt at
`/private/tmp/exp047-integration-bJWT3Y/full-dry`, SHA-256
`543341e06904621bb808a6fe153ba359f1695ee1652549b7ff6d18014f7578ec`.
The independent oracle used raw JSONL and enumerated the factors and six maps
without importing the package scheduler or reducer. It checked every intent
ordinal, running reservation, reference, checkpoint, digest, vector, 18-variant
within-parent count and all six stream SHA-256s. Development has 31,104 rows
and 93,312 fixture completions with n=8 parents. Final has 995,328 rows and
2,985,984 fixture completions with n=256 parents. Widths are 256/512/128 bytes
and stream totals are 27,869,184 and 891,813,888 bytes, respectively.

Independently reproduced all 216 primary and 9,828 secondary key sets, parent
vectors, points and descriptive percentile intervals for each split. These
are deterministic fixture profiles with one synthetic generation seed per
split (0 and 1001) and 1,000 shared within-stratum parent draws at seed 0.
The synthetic primary point is .75 throughout. Development's descriptive
interval is [.50, 1.00]. Final's descriptive interval is [.69912109375,
.8046875], its 216-tail radius .12786567262871326 and lower
.6221343273712867, and its separate 432-tail diagnostic interval
[.6169457504480806, .8830542495519194]. Both synthetic branches fail their
registered thresholds. The paired genre/status-minus-objective values are
zero, both own-dimension change and other-dimension stability match the
fixture correctness vector, and confusion, unknown choice, nuisance
agreement, S/S_end margin and EOS checks reproduce. These synthetic
quantities exercise the implementation.

Worst-case compact JSON widths are bounded by 120/337/84 bytes, counting
a 24-character round-trip finite float, maximum ordinal/counter and longest
checkpoint name. For summary sizing, 8,964 categorical parent vectors use
bounded rates with denominators 1, 3, 6 or 18 and a maximum of 20 characters
per parent value. Allow 24 for all continuous parent values and all scalar
fields. The full-failure key list bounds the decision section. Conservative
summary bytes are 3,350,464 and 56,763,815 respectively, below the packet's
output allowance with the 262,144-byte publication reserve. The stream and
summary bound is 31,481,792 development and 948,839,847 final before other
runtime/input costs. This bounds logical serialized output, not actual
loader, watchdog, working-memory or final-input costs.

## Darwin telemetry and outcome

Read-only actual Darwin arm64 tests reproduced `Operation not permitted`
for `sysctl -n kern.memorystatus_vm_pressure_level`. This sandbox restriction
blocks the exact telemetry implementation before the worker. `memory_pressure
-Q` and `vm_stat` returned the expected text format. Over 20 repetitions
their combined maximum was about 19 ms under the observed load.
`proc_pid_rusage` returned positive RSS and footprint for this process and
an inert child. These partial successes do not prove the complete 100 ms
watchdog, host reserve under load, native pressure semantics or MPS timing and
memory. No escalation, substitute pressure reading, trained input or device
inference was attempted. Restore verified host telemetry separately from
the code repairs.

Evidence is in `/private/tmp/exp047-preuse-review-XIor8tM5` (scripts,
compact receipts, safe test output and inert fixtures only):
- `oracle.json` SHA-256 `49c3fa72572222c94f5a76b780b0bb2fee7c5f497c7ff5cfd98d60769fac97d0`.
- `probes.json` SHA-256 `5631e555467f2e453074b538f4e8d7a769809ec0c47b8e40554893db04793ef1`.
- `publication.json` SHA-256 `cceb5ef938c3edf3a4c529ca2cccd996d4f6cff34e3083de80b545de13e30a4f`.

After source inspection, offline/no-sync scoped `make check` passed Ruff and
25 tests in the integration, configuration and repository-consistency files.
The checked paths were explicit via `PYTEST_ADDOPTS`. Whitespace checks passed.
Timed oracle, probes and checks consumed under 20 CPU seconds in aggregate.
Conservative total use including static and record work was under 60 CPU
seconds and 2 MB of new review material, within the 600-second and 40 MB cap.

The prior EXP-046 complete canonical S, separate S_end, actual saved-token
execution and canonical-versus-observed quoted-six distinction remain spent
evidence. Historical validation-bank nonexposure stays uncertified. Human
authorship, separate custody and two blind human audits remain unavailable
per the owner, independently blocking development and final. AI readers
cannot meet the adopted gate. A separately authorized counted shape-only
smoke would require the changed-risk review PASS and usable host telemetry.
Both full resource forecasts, actual custody/audit and separate finite
development release follow before science, then the single-candidate freeze,
separate one-shot final release and fresh final-validation/result review.
There is no retry or automatic successor.

**Full review: not due (the unchanged construct and F1 design gate already
closed, and this is numerical integration and resource/receipt review).**
Disposition is a records-only handback to the authorized engineering worker.
Material fixes return for changed-risk follow-up by this reviewer. No extra
reviewer, repeat full dry or new release receipt follows from this verdict.

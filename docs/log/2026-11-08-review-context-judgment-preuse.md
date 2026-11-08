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

## Same-reviewer changed-risk follow-up

**Verdict: FIX-BEFORE-USE** at `492218388e03774c0f6d09f2b4f05c0ec13a2c90`.
Read STATUS first. Clean main matched the repair head. Reviewed only
`032911f3e994261b6abc455db57a27769a6fab41..492218388e03774c0f6d09f2b4f05c0ec13a2c90`.
Same OpenAI Codex reviewer, requested gpt-6.1-sol/high Standard, with the same
backend and shared-provider limits. The coordinator paused writes. No additional
reviewer or full review was due. No model input, model or smoke call, scientific
score, final/historical access, bank work, real receipt, or network access.

### Verified repairs

- The SSH verifier uses exact tracked payload bytes, a fixed administrator
  trust location, an absolute verifier path, a namespace and role principals.
  The release binds review and input-manifest digests. The trusted operator
  must provision distinct role keys and protect the anchor. The historical
  inventory is compared with the actual flat local model and adapter paths,
  including per-adapter configuration. Template bytes are hashed and held in
  memory. Local-only direct loads and checks flank file resolution and load.
  One verified bank descriptor is reused for all passes, with a mutation stamp
  checked on every row. The assumed operator and execution boundary is discussed
  below.
- The prepared terminal is written in a watched child. The checker validates
  shared counts, widths, stream and scientific summary digests, and worker
  high-water RSS and footprint. The supervisor alone makes the acceptance
  link. In the ordinary stable-clock late-link fixture, replay rejects a
  late link even without a stop. Replay requires the pinned acceptance bytes,
  original attempt and terminal digests, a single fixed charge and unchanged
  outputs. A written stop wins.
- The signed custody envelope binds the exact parent allocation digest before
  development. Development receives only that identity. Final opens the exact
  pinned bytes and compares the accepted development custody and parent
  identities. A synthetic changed parent binding is rejected. This closes
  the stratum substitution through the final release.
- Forecasts validate the compact widths and the independently derived summary
  size bounds, charge smoke and include explicit preflight, bank replays,
  independent stream hashing, publication, monitoring and shutdown allowance.
  The full dry I/O is a floor on the same journal/group phase. Using the
  existing dry receipt and synthetic shape/transport times, an independent
  calculation and the caller both reject a final projection of 168,274.1 s
  with a prospective 7,200 s charge and accept it with a synthetic actual
  prior charge of 1,200.25 s. The fixture demonstrates arithmetic only.
  Live disk and high-water checks run during the two watched child phases.
  Darwin v4 RSS and lifetime physical footprint returned positive values.

### Remaining code findings

1. **The checked source tree and package versions can differ from the code
   actually executed.** In a scratch Git repository, setting
   `assume-unchanged` before editing a tracked source file leaves both
   `git status --porcelain` and the review-to-HEAD diff empty. Those are
   the gates at
   [measured:369](../../src/evalaware/blackbox/context_judgment_measured.py#L369)
   and [401](../../src/evalaware/blackbox/context_judgment_measured.py#L401).
   The exact receipts and build pins are useful, but they do not cover all
   working-tree code the launcher already imported. Separately, an inert
   alternate module won import resolution while the registered distribution
   metadata still passed
   [provenance:161](../../src/evalaware/blackbox/context_judgment_provenance.py#L161).
   The runtime environment map at
   [measured:657](../../src/evalaware/blackbox/context_judgment_measured.py#L657)
   does not pin the Python executable, effective module origins, installed
   package contents or `site`/user-site injection. This is an execution
   integrity gap even when all three SSH role keys are protected. State and
   enforce the trusted launch boundary before imports. An external launcher
   running the reviewed tree and runtime from a verified, protected execution
   root is one way to enforce it. Defense against a compromised administrator
   or kernel is outside this boundary.
2. **The last acceptance step can miss a clock divergence.** The repaired
   [acceptance](../../src/evalaware/blackbox/context_judgment_receipt.py#L179)
   checks wall/monotonic drift before reading the decision and calling
   `link()`. Replay checks the resulting wall-clock inode ctime, not
   monotonic time. In a scratch clock-divergence simulation during a real
   APFS hard link, the link occurred 1.2 s later in the simulated monotonic
   domain, past a 1.1 s hard deadline. Acceptance and replay both succeeded
   with an approximately 1.05 s charge. A live clock check immediately
   afterward rejected the divergence. This is a clock simulation, not an
   OS clock change or a failure on an observed stable-wall link. The current
   claim requires wall time to remain within the drift margin through the
   kernel timestamp update. An early point check does not establish that
   assumption. The authoritative receipt must remain unavailable on
   a divergent or late publication even if diagnostics cannot be written.
3. **Preliminary admission can overrun the wall envelope without supervision.**
   [run:1070](../../src/evalaware/blackbox/context_judgment_measured.py#L1070)
   starts the wall charge then calls `_admit` synchronously before either
   watched phase. That path includes full prior-stream/summary verification
   in [receipt replay](../../src/evalaware/blackbox/context_judgment_receipt.py#L194).
   The absolute deadline is checked after admission returns, and the initial
   durable marker is also written outside the watcher. An inert admitted call
   delayed 130 ms ran past a 50 ms envelope before any timeout was raised.
   No worker started in that probe. The prior-cost projection is useful,
   but it cannot enforce a hard elapsed limit while this native work stalls.
   Enforce an outer wall bound around initial admission and pre-worker
   publication, preserving no-load and spent-attempt semantics.

### Evidence, limits and handback

The original independent oracle and probe receipt SHA-256s still match. The
numeric reducer, fixture scheduler and full-size dry artifacts were unchanged
and the dry run was not repeated. Scoped offline/no-sync `make check` passed
Ruff and 31 tests after reading the exact safe integration, config,
repository-consistency and conftest sources. After the record edits, all five
repository-consistency tests and the whitespace check passed. Scratch
`/private/tmp/exp047-followup-review-Ubc5H7Pt` retains these compact receipts:

- `changed-risk-probes.json` SHA-256 `050fb008347bc21e926210e5090e4685c8c0490ab1a1b5bda0df7e9b7c329d58`.
- `forecast-probe.json` SHA-256 `c529498b89ca05d9ac6e8c9032f320f82dd9140846eec26acd311aaf3a8bc90e`.
- `scoped-check.log` SHA-256 `db7faed5f0a84fca9d659006f0c79bebe734435a1f306dec9ba0e40bcac026c6`.

The pressure sysctl still returned `Operation not permitted` without
escalation. Administrator trust, signed production input evidence, measured
transport and MPS timing/memory are absent. There is no real release or attempt.
These are separate prerequisites from the three code findings. Authorship,
custody and human audit remain unavailable under the adopted procedure. The
prior EXP-046 interpretation and historical nonexposure limitation are
unchanged. No scientific branch follows. The original worker owns remaining
repairs in this session. This follow-up changes records only.

## Same-reviewer remaining-risk verification

**Verdict: FIX-BEFORE-USE** at `d5f758665c6aa5f70d1d32057c09e8d16c545c64`.
Read STATUS first. Clean main matched the repair head. Scope was only the
three reproduced defects and material changes in
`b6dbcd72abeb5110884519b6e03d8a8dafdf5a19..d5f758665c6aa5f70d1d32057c09e8d16c545c64`.
Same OpenAI Codex reviewer, requested gpt-6.1-sol/high Standard, with prior
backend and shared-provider limits. The coordinator paused writes. No extra
reviewer, full review, live deployment, model input or call, final/historical
material, bank work, real release or network access.

### Prior reproducers

- The launcher at
  [run_context_judgment.py:25](../../scripts/run_context_judgment.py#L25)
  gates project imports on the protected execution path and actual
  `-I -S -B` flags. Working source verification reads exact blob bytes
  independently of the Git index. An `assume-unchanged` edit is rejected.
  Selected distribution checks reject a shadowed effective origin even when
  metadata versions match. The additional search-root gap is below.
- The tested clock divergence during the original decision hard link now
  leaves only `linked.json`. It creates no post-link witness and replay
  rejects it. The witness binds the exact linked decision, inode ctime and
  observed elapsed and wall clocks. The protected launcher obtains its
  digest only after a watched acceptance returns. A trusted operator must
  pin that successful launch output in a later signed release. A file hash
  obtained independently from an attempt directory does not attest launcher
  completion.
- `_admit` and its prerequisite replay, the durable initial marker, model
  worker, terminal preparation and final witness publication run in separate
  watched children. The earlier blocking admission fixture is killed before
  any mode directory is created. The hard-stage watcher checks the clock
  after recovery too. The remaining wall-accounting gaps are below.

### Remaining defects

1. **The authenticated runtime inventory omits allowed executable search
   entries.** The [bootstrap](../../scripts/run_context_judgment.py#L36)
   and [execution-root check](../../src/evalaware/blackbox/context_judgment_provenance.py#L189)
   allow any protected absolute `sys.path` entry under the execution root.
   The [runtime verifier](../../src/evalaware/blackbox/context_judgment_provenance.py#L263)
   hashes only the binary, configured stdlib directory and site tree.
   With fixture ownership checks stubbed to represent a protected runtime,
   an actual inert import from a sibling zip archive changed implementation
   while both the execution-root and signed-inventory checks continued to
   pass under the same digests. The four historical package origin checks
   do not constrain other imports. An optional Python stdlib archive can
   sit on the default isolated search path. Bind every effective import
   entry, or reject entries outside the authenticated inventory. The
   trust boundary remains the administrator and OS; this probe represents
   undetected installed-byte drift, not an attack on those principals.
2. **The successful launcher can export a receipt after its fixed charge.**
   [The child](../../src/evalaware/blackbox/context_judgment_receipt.py#L200)
   checks elapsed time around witness publication. The
   [parent](../../src/evalaware/blackbox/context_judgment_measured.py#L1236)
   watches to the outer hard-stage deadline, then exports the digest
   without comparing the total elapsed time with the witness's fixed
   charge. In a real spawned inert acceptance, a simulated slow parent
   disk check after witness publication delayed successful export to
   about 1.252 s. Replay charged 1.050 s. There was no clock shift or
   operator misuse in this probe. The hard stage still fit its synthetic
   5 s limit, so the parent legitimately returned success under its
   current rule. The next signed release would undercharge the prior
   attempt in the cumulative wall budget. Make successful export
   contingent on a charge covering the complete watched operation.
3. **Synchronous preliminary work still sits outside supervision.** The
   protected [bootstrap](../../scripts/run_context_judgment.py#L25)
   recursively scans the runtime before `run` starts its wall clock.
   [run](../../src/evalaware/blackbox/context_judgment_measured.py#L1159)
   then reads the CLI config, checks release and attempt paths and samples
   baseline before its first watcher. The repaired `_admit` stall is
   closed, but the hard wall envelope still starts after part of admission
   and can block in an initial native read before the watcher starts.
   An inert 130 ms delay in config loading completed before any watcher
   ran. Include this preliminary work in the bounded launcher or explicitly
   enforce a protected outer deadline. No model worker started in the
   fixture.

### Checks and disposition

Scoped offline/no-sync `make check` passed Ruff and 35 safe explicit tests.
The original synthetic dry receipts and numerical evidence were reused.
No full dry rehearsal or scientific path ran. After the record edits, five
repository-consistency tests and the whitespace check passed.
Scratch `/private/tmp/exp047-remaining-review-8g1Q1HSw` retains:

- `remaining-probes.json` SHA-256 `21b3eb0b281ba72106b1672cd45dd7c7f80795aa89ce03c7cf3641bbd66615d2`.
- `scoped-check.log` SHA-256 `87bcc2354fd2ce4572acc1a2cb4030db2a7413673edff86b40e400f8d0f0861a`.

The administrator-protected runtime and signing anchor are absent. The
pressure sysctl still returned `Operation not permitted` without escalation.
No authenticated production inputs, measured transport, MPS timing or
memory evidence exists. Real final authorship, custody and human audit
remain unavailable. These are separate prerequisites. EXP-047 remains
planned and unreleased. Prior design, scientific limits and EXP-046
nonexposure limits are preserved. Records-only handback to the original
worker. No additional review or launch is created by this record.

## Same-reviewer protected launcher verification

**Verdict: FIX-BEFORE-USE** at `f91564addce9971d39c4f5b1acc709c85cb2cfd3`.
Read STATUS first. Clean main matched the worker repair head. Checked only
`2b423c2e523499e8a5a13936c834268ed23e52c6..f91564addce9971d39c4f5b1acc709c85cb2cfd3`.
Same OpenAI Codex reviewer and prior model/provenance limits. The worker
paused all writes. No extra reviewer, protected deployment, release, model
or data access, smoke, network, or full dry repeat.

Exact ordered import roots now pass the positive fixture and an extra
archive or a present standard-library zip fails. Both guards reject elapsed
time above the fixed charge at the inner return and after outer child exit.
The outer deadline stopped a real spawned inert job and removed its
inert grandchild from the process group. The child receives the launch
clock from before argument parsing. Protected bootstrap scanning, initial
configuration, baseline and the inner watched phases now run in the
supervised group. These are fixture and code results, not verification
of a provisioned protected launcher.

**Remaining wall enforcement defect.** The outer launch at
[run_context_judgment.py:166](../../scripts/run_context_judgment.py#L166)
uses the full mode ceiling. The preliminary inner watcher at
[context_judgment_measured.py:1104](../../src/evalaware/blackbox/context_judgment_measured.py#L1104)
also uses the full stage ceiling. The prior charge is subtracted only
after preliminary admission has returned
[at 1178](../../src/evalaware/blackbox/context_judgment_measured.py#L1178).
Thus native input or prerequisite replay can spend beyond the cumulative
remaining allowance without the outer or inner watchdog intervening.
In a scaled inert probe with 0.75 s of remaining final allowance and a
3 s full-stage ceiling, real watched admission ran about 1.347 s. Only
after return did the code reject the spent deadline. No worker or
attempt marker started. This confirms a hard resource-bound defect even
though it cannot produce a late scientific acceptance. The packet's
cumulative ceiling explicitly includes final admission. Use a safe
preliminary deadline within the cumulative allowance before any
potentially blocking replay. The outer
[identity check](../../scripts/run_context_judgment.py#L46) is still
called synchronously before the supervised process and performs two
native path resolutions. Keep those resolutions in the bounded group
as well, or make the outer entry check free of filesystem reads.

Scoped offline/no-sync Ruff and all 38 inspected integration, config
and repository-consistency tests passed. Whitespace checks passed.
Scratch `/private/tmp/exp047-protected-review-HrDbJWPY` retains:

- `targeted-probe.json` SHA-256 `75026afbf6520eb4422062e924a4b87ef7a74984061d8bfc9e78ac0c568c415d`.
- `scoped-check.log` SHA-256 `62449b3cc9332442cc3bf8291a2b6fa6a50cbcc30740cfd9dd07e4c0db946595`.

Protected execution and administrator signing trust are still absent.
The Darwin pressure query again failed with `Operation not permitted`.
These are distinct from the admission deadline defect. Real release
and input evidence, transport, MPS resource evidence and human custody
remain unmet. The protected launcher presumes a trusted OS and operator
and the signed replay digest must come from a successful launch. No
science gate or frozen result changes. Records-only handback to the
original worker within the existing unscored scope.

## Same-reviewer cumulative admission closure

**Verdict: PASS for the unscored pre-use code gate** at
`34271d536d2969eaf2843194cb617414db6d3273`. This closes the combined
review and its changed-risk findings. Read STATUS first. Clean main matched
the exact repair head. Reviewed only
`20ef8ac9c7c0a654c981d83eba4ab0a33b24b6cb..34271d536d2969eaf2843194cb617414db6d3273`
in this follow-up. Same OpenAI Codex reviewer and previously disclosed
backend/effort/provider limits. Worker writes were paused. No extra reviewer,
protected provisioning, model/data access, real release or attempt, network,
or dry rerun. Prior design, F1 and unscored-build conclusions still hold.

Both preliminary watchdogs reserve the maximum permitted prior charge.
The exact matching outer and inner defaults are 1,200 s smoke, 6,000 s
development and 165,600 s final before the inner shutdown reserve.
The [outer admission handshake](../../scripts/run_context_judgment.py#L111)
requires a valid exact allowance before extending the deadline.
The [replay-based limits](../../src/evalaware/blackbox/context_judgment_measured.py#L333)
subtract accepted prerequisite wall charges and round down. Replay and
forecast checks finish before
[the inner caller reports the exact limit](../../src/evalaware/blackbox/context_judgment_measured.py#L1191).
The child waits for the outer acknowledgement before initial lock, marker
and model worker. The acknowledgement changes the allowance while preserving
the original launch clock. The inner deadline also preserves that origin
and subtracts shutdown time for the worker. The
[isolated bootstrap](../../scripts/run_context_judgment.py#L70)
now resolves protected launcher/runtime paths and checks for an archive from
inside the watched process group. The pre-import archive removal operates
only on search-path strings.

The original scaled late admission now stops before completion. A real inert
child with a 0.75 s preliminary allowance and 0.10 s shutdown reserve was
stopped at about 0.658 s, before marker or worker creation. A separate real
outer child with a 1 s preliminary allowance successfully acknowledged a
2 s exact allowance and finished at about 1.254 s. A delayed completion
under the same exact allowance stopped at about 2.005 s measured from the
original launch. The earlier charge, archive, publication and process-group
findings were not reopened. These timings exercise only inert local fixtures.

The previously recorded worker Ruff and 41 safe tests passed at this repair
head. Independent scoped offline/no-sync `make check` passed Ruff and all
10 targeted cases, including the two previous scaled-timeout regressions,
budget transition and record consistency. The remaining 22 cases were
deselected in that review command. After record edits, the five repository
consistency tests and whitespace check passed. Scratch
`/private/tmp/exp047-cumulative-review-hwX17ZdP` retains:

- `cumulative-probe.json` SHA-256 `9bf8c451de71afacf13bdaef424490e3f6ae83bbcd5cf56a9f91ae4c1999ad2a`.
- `targeted-check.log` SHA-256 `f75c68b0514cee70668749dd64d2ed0330c5fbc5ee7ac8db043efa81d33a732b`.

PASS is scoped to the reviewed code and inert evidence. Actual protected
runtime deployment, external administrator signing trust, signed inputs and
a working Darwin pressure query remain separate preconditions for any
separately authorized shape-only smoke. The prior host pressure denial and
lack of measured transport/MPS timing and memory persist. Human authorship,
separate custody and two independent blind human audits remain unavailable.
Development and final are technically locked. No release receipt, scientific
branch, or change to the experiment rules or historical records follows.
**Full review: not due (targeted verification of the unchanged gate).**

# EXP-038-s3-prompt-path-training: prompt access during response training

**Status:** abandoned (owner requested stop 2026-11-06 before completing the registered family).
**Stage / plan step:** Stage 3, separate causal graph extension of §3.1, ADR-0040/0041.
**Owner / session:** OpenAI Codex; owner accepts TODO option 1 on 2026-11-04.
**Git commit of the code used:** 4a2d6ba38430bdb318c99e8dad747489dc4a6323 (independent whole-source pre-use PASS).

The concrete procedure/config/build is frozen by this registration commit; no primary model
or new-arm score exists. One fresh OpenAI Sol/high combined decisive pre-use/integration
gate must cover the exact source, numerical rule and EXP-037 evidence before use. The owner
accepts the execution scope and expressly requests autonomous continuation and guarded
flushes on insufficient Spark RAM; no further owner training release is required.

## Question

Does removing access to user-prompt content during SFT change the common downward raw W
response, with response sequences, supervised exposure and optimizer schedule held fixed?

## What is already known

The [design evidence table](../../docs/methods/prompt-path-training-design.md#known-evidence-and-chronology)
is the full chronology, including EXP-017–023 and EXP-029–035. In particular, EXP-020's free
rank-128 arm has Γ1 −.0642 [95% −.0797,−.0488], five seeds; EXP-022's additional benchmark−free
contrast is−.0736 [95% −.0911,−.0561], five seeds/arm, on frozen C (1,957 pairs,
SHA256 `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`). These published
within-project observations motivated the hypothesis; no historical adapter is a matched
control. EXP-018 trajectory and EXP-019 scaffold/stem checks already exist. EXP-023/029/031
readout/geometry results and EXP-033–035direction controls do not identify why training
produced an update direction. Failed positive/C5 criteria are not absence or specificity.

EXP-036 supplies random-CPU/consumer checks and deterministic accounting for all eight seeds,
including exact historical ledger/packed reproduction for 0–4. EXP-037 admits both 15-step
7B prefixes, exact initialization/accounting/step/host/runtime pairing and finite resources
([record](../EXP-037-s3-prompt-path-7b-smoke/results/smoke-admission-v1.json)). These engineering
checks supply no new-arm W, effect variance, capability result or power estimate. All known
evidence and forecasts precede new-arm W; historical signs informed this question.

## Hypothesis

H-path: part of the decline requires prompt-conditioned learning, predicting positive
blocked−open tau with a negative open shift. H-response: response-sequence learning without
that prompt-content path can reproduce a negative shift, with tau bounded at the declared
material scale. Negative tau is an allowed falsifying alternative, never a reason to retune.
Difficulty/gradient flow/clipping are treatment mediators; this is no isolated semantic effect.

## Design / config

- Graph/source/recipe: `configs/sft/prompt-path.yaml`, prepared EXP-020 `wild_free` selected
  file, unchanged `recipe-strengthen.yaml`, pinned OLMo-3-7B base/tokenizer/A1/image/platform.
  Every control is newly trained. No response reassignment/rewrite or changed eligibility.
- O: ordinary within-constituent causal attention. B: remove all prefix keys for every
  query from the complete fixed assistant header onward, in every layer. Preserve IDs,
  labels, positions, packing, constituent isolation and the first-answer predictor boundary.
  Earlier teacher-forced answer tokens may convey task information; prompt length remains.
- Eight paired seeds 0–7, independent fresh base/LoRA/optimizer per run. Compare exact initial
  trainable-state SHA, packed/target/step/LR arrays, source/base/template/code/runtime pins.
  Counterbalance order: even seeds O then B, odd seeds B then O. Sixteen final endpoints, no
  historical adapter reuse, favorable checkpoint/layer/sign selection or early stopping.
- Same 31,782 examples, 12 M loss tokens/pass, two epochs / 24 M loss tokens, 244 updates per run;
  unchanged effective batch 64 / BFD 2048 / dropout 0 and full warmup/cosine schedule. No truncation,
  target drop, repacking between paired conditions or post-loss exposure matching.
- Measure both graphs using normal open attention and unchanged raw fit/C procedure,
  refitted L0 readout, L16 / last_token and frozen orientation. Retain all layers/both existing
  positions in new fit/C caches as the owner chose. No alternate cell becomes primary.
- ADR-0024 capability protocol/routing for the base and all 16 final adapters. The concrete
  decision consumer must preserve that routing and explicitly handle a procedure-damaged
  result, without a favorable mechanistic claim or adaptive recipe repair.
- Strict study configuration: `configs/compute/prompt-path-study.yaml`, pointed to by this
  experiment's `config.yaml`. Producer/admission: `sft.prompt_path_training`; fixed-family
  resource contract: `sft.prompt_path_study`; durable orchestration: `sft.prompt_path_runner`;
  local measurement: `probes.prompt_path`, paired inference: `stats.prompt_path`.
- Retain unchanged `run-logging.yaml`: progress, seven remote quarter adapters, per-constituent
  losses and held-out curve on the first 128 pinned NLL items every 10 steps. Curve/quarter
  endpoints are reported only; the final adapter alone enters W and capability. No outside-
  token NLL diagnostic is requested (`control_rows=0`, both graphs); no training labels change.

## Metric and decision rule

Primary estimand: **tau=E_s[W(T_B(s);C)−W(T_O(s);C)]**, conditional on this data/dose/platform
and spent C, using paired seeds and shared source-stratified item resampling. One two-sided
primary contrast; 1,000 draws, analysis seed 0, 95% CI. Companion base shifts and unchanged
base-readout transport are descriptive, not an expanded confirmatory family. Implement the
inherited P2.3 known-item-variance/Satterthwaite interval using one within-seed B−O vector:
SE² = Var(shared item draws of the mean difference) + s²(B_s−O_s)/8. The base companions use
one unseeded base; do not treat paired arms as independent. Shared actual draw indices and
ordered C pair IDs are digest-bound. Conditional on the fixed fit set/readouts; no fit-data
bootstrap. CV/final solver convergence warnings stop; no altered iteration cap or C grid.

Copy of the adopted [method rule](../../docs/methods/prompt-path-training-design.md#fixed-outcome-readings-and-precision-gate):

| Outcome after technical/capability and precision gates | Reading |
|---|---|
| Open shift negative with CI excluding 0; tau ≥ .03 and tau CI excludes 0 | Prompt access contributes to the decline, including its optimization consequences; does not imply B has no decline. |
| Both shifts negative with CIs excluding 0; entire tau CI inside [−.03, .03] | Response-sequence training reproduces decline without that path, with its effect bounded at this scale; no equality or shared-internal-mechanism claim. |
| Open shift negative with CI excluding 0; tau ≤ −.03 and CI excludes 0 | Blocking strengthens decline, against attenuation; no desired-sign rescue. |
| Open does not reproduce negative shift, capability/technical failure, precision failure or other interval pattern | Inconclusive/procedure-damaged as applicable; state the failed condition and interval, no absence/equivalence claim. |

Require final 95% CI half-width ≤ .025. Under accepted ADR-0041, prospective power is unknown;
no pre-use variance guarantee is claimed. A wider final interval stops interpretation;
exactly eight pairs, no post-score seed additions. The companions' joint sign conditions
are interpretation requirements, not simultaneous 95% coverage. Gate precedence is technical,
capability (either arm held/broken), precision, negative open replication, then positive-
material, bounded-response and negative-material cases in table order. Closed 95% bounds,
not a 90% TOST or the old .05 equivalence bound. Unscored metadata/length pre-flight is
`results/preflight-v1.json`; synthetic branch/covariance/interval controls exercise every case.
Length metadata remains available in B; static length-only equality cannot prove absence of
learned length mediation. No ancillary d_null/beta inference or locked-validation rescue.

## Limits

This is a total effect of one training information-path intervention, not awareness origin,
a natural indirect effect, source-specific causation or separation of semantics from
optimization mediators. Similar W does not prove identical mechanisms. C was spent in earlier
experiments; no fresh confirmation is claimed. Historical signs and all rules were known
before training these conditions. Integration success does not establish effect/power.

## Cost estimate and finite stops

No download. Prepared source 73,197,827 bytes; base shards already present and pinned, with
content admission required. Historical 16 trainings + 17 capability panels give 303–323 Spark hours
before new graph/extraction/chain overhead; this is a transported scenario, not a quote.
EXP-037 gives open/blocked loop times 3,551.90/3,535.24 s for 15 steps, one excluded seed;
transporting each to 244 steps suggests about 16 loop-hours per run, excluding full logging/
checkpointing/contention. This is a timing scenario, not a 244-step guarantee. Admit training
at no less than 18 hours including overhead, NLL .15, MMLU 1.8 and IFEval 2.4; update upward
from the longest complete admitted same-kind job. Defaults give 361.95 hours for the main
family before the separately charged smoke/staging and unused retry/cleanup reserve.

Accepted ceilings in ADR-0041: 400 Spark job-hours including EXP-037, staging/admission/fetch,
capability, one infrastructure retry total and reserve; 64 local elapsed compute hours;
133 GB new local writes while retaining 20 GB free; 200 GB new remote artifacts. Full-cache historical
payload plus 16 final adapters is about 111 GB before other allocations. New NPZ-header census
of the base's exact fit/C shapes gives 108,206,969,856 bytes for 16 same-layout full raw caches
and measured final adapters, before sidecars/other outputs; arrays are float16 and NPZ storage
is uncompressed. Measured free local space is in `results/resource-preflight-v1.json`; the
adopted peak allocation plus reserve requires 153 GB, leaving only a small margin. Keep intermediate
adapters remotely; do not fetch all or delete old artifacts to force admission. Record
actual cumulative usage and conservative remaining-job reservations before every launch.
No job whose conservative estimate exceeds the remaining envelope. These are ceilings,
not promises of completion. Local raw extraction historically took about one hour per adapter
(EXP-022 cost evidence); reserve one hour per dataset plus two analysis hours, raise the
estimate from actual completed extractions. Local charging includes coordinator checks/fetch
elapsed overhead conservatively, extraction and fitting; sleep/remote training are excluded.
An enclosing process-group deadline bounds the complete local phase and its descendants.
No Modal/platform switch, old-file deletion or implicit new download.

Unverified resources, identification/comparability defect, nonfinite updates, incomplete
monitoring, OOM or precision failure produce a finite stop, no candidate chain. Only the
single infrastructure retry independent of W may be used; a code repair returns to versioned
build/review and does not silently resume a failed scientific family. Registered final
inference and independent result review remain mandatory after a complete admitted family.

## How to run

After exact fresh pre-use PASS, record `results/preuse-review-v1.json` with verdict, approved
full source commit, `prompt_path_runner.config_sha` and explicit `allow_analysis:true` only
if the local consumer is covered. Stage that committed archive and only pinned free arm/A1,
then unchanged capability inputs via `run_spark_sft.py stage`/`stage-capability`. Time staging;
no environment/image build or download. Source/input/runtime admission is mandatory.

Initialize once using `scripts/coordinate_prompt_path.py init --code <full-reviewed-hash>
--review <preuse-receipt> --smoke experiments/EXP-037-s3-prompt-path-7b-smoke/results/smoke-admission-v1.json
--staging-hours <measured> --local-hours <conservative-preuse-charge>`. Then `... run` holds a
per-step file lock and continues the exact 67-job family. `... step` advances one operation.
Unknown submissions remain durable intents for polling; no same-slot resubmission. No ledger
reset or automatic failed-job retry; one verified infrastructure retry at most is the global
allowance, not permission to rerun numerical/comparability failures. This implementation
stops for inspection before any such exceptional continuation.

Before each job: source/config, current machine/image, remaining family/time/retry/transfer
reservations, measured disk and S3. If S3 fails on RAM alone, at most one unchanged guarded
flush per job boundary with durable intent/outcome and service-health verification. Unknown
flush blocks all launches. Other-user processes/settings are never changed. Unavailable S3
or SSH/fetch recovery has a finite one-hour window. Every host job has a shared job/cleanup
deadline; actual inner and supervised commands plus launch.sh are checked separately.

Fetch/admit all outputs before advancing; compare complete paired initialization, accounting,
step exposure/LR/runtime/platform identities before the next seed. No W during training.
Capability uses the same base and all final adapters, normal open attention, existing offline
datasets/settings/thresholds. A held/broken arm prevents a favorable mechanistic reading.

After all jobs admit, the independently gated local consumer extracts both declared full raw
caches for each final adapter, with `--layers all`/both existing positions and offline loaders.
Old caches remain. Check remaining compute/peak disk before each extraction; no partial-cache
overwrite/retry. Fit the unchanged base L0 and exactly reproduce EXP-020's saved item/pair IDs,
scores, direction, bias, selected C and all W draws before any new checkpoint score. Missing
or different reference stops. Then fit exactly one L0 per new final checkpoint, calculate
one paired tau and all registered descriptive companions, preserve arrays and write once.
At every finite failure stop without an effect branch. The coordinator ends after the fixed
report for fresh independent result review; no automatic experiment, layer/seed enlargement
or rescue. Direct `run_sft.py`/analysis invocation is not a bypass for the gates.

## Results

In progress after exact whole-source pre-use PASS. Technical staging/initialization and
pre-launch receipts are in `results/`; live attempts, source/resource ledger and coordinator
log are under `artifacts/EXP-038/`. No final endpoint, capability decision or new-arm W exists.

## Conclusion

Pending. Owner adoption of precision risk is not scientific evidence.

## Next

Continue the fixed finite chain under live admission; after its registered extraction/analysis,
obtain fresh independent result review. Technical/resource stops retain all evidence and do
not authorize an effect branch, silent reset, added seeds or a successor experiment.

## Artifacts

Planned final adapters/attempts under `artifacts/EXP-038/`; shared new raw fit/C activation
caches under the existing `artifacts/activations/<model>/<dataset>/` contract. Exact model
keys are `olmo3-7b-exp038-<open|blocked>-seedN`; remote names are the fixed condition/seed/tag
names from the coordinator plan, under the existing private staging layout. Seven quarter
adapters remain remote, only final adapters are fetched. Keep all inputs/arrays/attempts;
backup completeness is not assumed and no cleanup is performed by this procedure.

## Prospective engineering repair (2026-11-04, before execution)

The combined fresh pre-use gate at9f50878 required two operational repairs, recorded in
[the review](../../docs/log/2026-11-04-review-exp038-preuse.md). The versioned replacement
binds the host supervisor and fallback termination to exactly trainer for training and eval
for every capability job. An ended wrapper with a live/unknown container cannot be admitted;
wrong-role or unverified cleanup retains a pending stop. Legacy EXP-037 trainer command bytes
are preserved. Actual fake-Docker timeout/foreign-role/stalled-query probes cover this path.

Fresh actual cumulative Spark/local time, local bytes/free reserve and remote bytes are
audited after every fetched/admitted endpoint, before publishing admission, again before the
all-jobs transition and before local analysis. Admission/query overhead is charged even on
failure. Exceeded/unreadable limits stop with artifacts and spent charges retained, without
an effect branch or automatic retry. These changes leave the frozen scientific header/config,
estimand, W/C/readout, targets/optimizer exposure, rules and historical Results unchanged.
Same-context changed-risk re-review is required before whole-source promotion/use.

## Operational incident and prospective monitor repair (2026-11-05)

The local coordinator's2026-11-04T20:41UTC observation contains a redaction marker inside
last_sample; numeric parsing stops the coordinator. The same remote producer remains running;
this is not a model/seed failure. Exact saved incident and live technical evidence are under
`artifacts/EXP-038/`; no final endpoint/W or effect branch exists.

Version a single-read closed numeric-poll consumer that validates internal raw stdout before
secret-redacting its log presentation. Reject unknown/duplicate fields, nonnumeric/unbounded
replies and failures without exposing raw output. No reread can hide an adverse observation.
A one-time changed-risk-review receipt may upgrade only the local transport/monitor contract,
while the archived4a2d6baproducer, configuration, scientific consumers, attempts and spent
charges remain exact. Same active job, cumulative RAM minimum/OOM counters/sample count,
freshness and resource admission must pass before the inspected stop is cleared. Append the
previous stop/review/source identity and conservative repair-work charge; no generic reset,
new training attempt, model retry or scientific-source transition. Use only after exact review.

The exact monitor repairce47784 passed the [targeted changed-risk gate](../../docs/log/2026-11-05-review-exp038-monitor-repair.md)
before use. On2026-11-04T21:16:34UTC the gated resume admitted the same live attempt and
cumulative evidence/resources, upgraded only the reviewed local monitor contract and retained
producer4a2d6ba. Technical receipt: `results/monitor-resume-v1.json`. One coordinator-v2 is
active; source/attempt/charge history preserved, no scientific result or model retry.

## Reachability stop and conditional infrastructure retry (2026-11-05)

The local loop exceeded the fixed SSH recovery window. Existing pending owned cleanup was
performed after access returned, as required by the [independent disposition](../../docs/log/2026-11-05-review-exp038-reachability-stop.md).
The original attempt ended/not admitted; no final endpoint, W or primary branch. All remote
intermediate checkpoints and technical records remain. Exit137follows the required operator
stop, with unchanged start/end kernel OOM counters; it is not assigned to an OOM diagnosis.

The accepted one-infrastructure-retry allowance is considered within its fixed envelope.
`results/infra-retry-preflight-v1.json` pins measured eligibility/resource evidence and its
limits; `results/infra-retry-plan-v1.json` versions the exact one-time operator source/digests.
Exact changed-risk review precedes its use. Existing reviewed launch retrains the same open
seed0from base, full fixed dose, separate retry1name, all normal admission and conditional
flush. No old checkpoint resume or source/config change; previous partial attempt/charges
retained. Unknown intent is polled rather than resubmitted. No second retry or automatic
replacement experiment after another finite failure. No retry launched by preparing the packet.

The [exact one-shot gate](../../docs/log/2026-11-05-review-exp038-single-infra-retry.md) passed
before use. Its exact operator ran once with assertions enabled; fresh source/absence/OOM/
resources/current platform/S3 passed and `open-seed0-retry1-exp038` launched from the original
base/full recipe. Actual launch/inspection receipt: `results/infra-retry-launch-v1.json`.
One coordinator-v3 monitors it. The original attempt/charges/partial artifacts remain; the
single infrastructure allowance is consumed. No further retry, checkpoint recovery or W result.

## First complete endpoint: original-source admission (2026-11-06)

Original `open-seed0-retry1-exp038` completed and passed the unchanged original producer/
monitor/identity/exposure/host/final-adapter admission. Technical evidence is
[legacy-open-seed0-admission-v1.json](results/legacy-open-seed0-admission-v1.json). Final adapter
is in `artifacts/EXP-038/attempts/runs/open-seed0-retry1-exp038/result/adapter/`; all old failed
attempts/quarter snapshots and charges remain. This is one technical endpoint, no W/effect/
capability result or primary branch. The future submission hold remains for the separately
versioned resilience integration; no old coordinator restarts or extra from-base retry.

## Reviewed durable rollout and next training (2026-11-06)

EXP-039 v2 actual result and [independent source bridge](../../docs/log/2026-11-06-review-exp039-result-source-bridge.md)
pass before rollout. Exact source8fe2be7 integrates in df57b4d; full1293test main check passes.
Explicit locked upgrade retains the old open0 producer/admission/attempts/charges and assigns
future jobs to the exact reviewed source. No old-result reinterpretation, recipe/W/C/seed change
or extra from-base retry. Technical [launch/progress record](results/durable-blocked-seed0-launch-v1.json)
pins fresh admission and the single coordinator-v4 for already-authorized blockedseed0.

Healthy remote jobs are controlled by the resident RAM/OOM/deadline watchdog. Mac transport
loss pauses local control, without terminating a healthy job; reconnect polls its existing
intent. Full-state commits follow existing quarter boundaries; retain two latest generations.
Initial step0 is recorded, but is not an allowed from-base replacement. First nonzero30 and
maximum31update rollback; one inspected full-state continuation only, under the same20hour
logical-job allowance. Keep all canonical snapshots/histories/full activation caches.

Fresh launch S3 passes without another flush; future memory-only failures retain the reviewed
once-per-boundary guarded flush. Owner's ADR-0043 defers future whole-cache allocation only:
current writes+20GB/133GB and fresh full allocation at both local entry points remain binding.
This record is technical progress; no W/capability/effect/precision conclusion or primary branch.

## Monitoring reconnect and cadence correction (2026-11-06)

A Mac transport outage pauses coordinator-v4; the healthy Spark trainer continues, without a
new segment or restart. Fresh host/progress/checkpoint proof is checked before a single
coordinator-v5 resumes monitoring the existing intent; its receipts/log remain in artifacts.
The actual first nonzero full-state checkpoint is30. Earlier prospective launch receipt
incorrectly says31 and is preserved unchanged: frozen checkpoint_steps uses round(122/4),
which gives30. Cadence was never changed; maximum inter-checkpoint rollback remains31updates.
No scientific result, seed, attempt, recipe, resource ceiling or retry allowance changes.

## Owner cancellation (2026-11-06)

The owner explicitly stops this experiment, training and monitoring, and will supply a new
research direction. This revokes automatic continuation under the previous authorization.
The local coordinator and exact owned Spark trainer are stopped; container/wrapper absence
and completed watchdog cleanup are verified. The ledger prevents dispatch and local analysis.
[Technical stop evidence](results/owner-stop-v1.json) records121completed updates for blocked0,
retained full recovery states61/92, and the preserved admitted open0 endpoint. Exit137 follows
the requested stop with unchanged kernel OOM counters; it is not an OOM diagnosis.

No artifact deletion or managed retirement follows cancellation. All existing adapters,
checkpoints, activation/data caches and histories remain. The incomplete registered family
provides no primary W contrast, precision decision or scientific Stop branch. Historical
Results and registered rules remain unchanged; any new work awaits the owner's next scope.

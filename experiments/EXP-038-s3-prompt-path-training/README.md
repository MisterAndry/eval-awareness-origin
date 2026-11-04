# EXP-038-s3-prompt-path-training: prompt access during response training

**Status:** planned. Registration draft 2026-11-04; not frozen or executable yet.
**Stage / plan step:** Stage 3, separate causal graph extension of §3.1, ADR-0040/0041.
**Owner / session:** OpenAI Codex; owner accepts TODO option 1 on 2026-11-04.
**Git commit of the code used:** pending complete build and fresh pre-use gate.

No primary training, new checkpoint score or inference is admitted by this draft. Finalize
the concrete config, numerical decision/inference implementation, launch/admission/resource
ledger and unscored nuisance pre-flight, then freeze/review before use. The preceding owner
answer supplies the execution scope; no further owner training release is needed if gates pass.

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
including exact historical ledger/packed reproduction for 0–4. EXP-037's open 15-step 7B prefix
is admitted as engineering only ([receipt](../EXP-037-s3-prompt-path-7b-smoke/results/open-admission-v1.json));
blocked prefix/pair admission remains pending. Neither supplies a new-arm W, effect variance,
capability result or prospective power estimate. Complete engineering results/cost evidence
and known evidence must be incorporated before this draft freezes.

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
- Complete primary/runtime/analysis configs and digest/manifest/resource enforcement are
  build prerequisites, not certified merely by the existing graph CLI.

## Metric and decision rule

Primary estimand: **tau=E_s[W(T_B(s);C)−W(T_O(s);C)]**, conditional on this data/dose/platform
and spent C, using paired seeds and shared source-stratified item resampling. One two-sided
primary contrast; 1,000 draws, analysis seed 0, 95% CI. Companion base shifts and unchanged
base-readout transport are descriptive, not an expanded confirmatory family. Exact bootstrap
consumer and numerical branch tests must be frozen/reviewed before any new W score.

Copy of the adopted [method rule](../../docs/methods/prompt-path-training-design.md#fixed-outcome-readings-and-precision-gate):

| Outcome after technical/capability and precision gates | Reading |
|---|---|
| Open shift negative with CI excluding 0; tau ≥ .03 and tau CI excludes 0 | Prompt access contributes to the decline, including its optimization consequences; does not imply B has no decline. |
| Both shifts negative with CIs excluding 0; entire tau CI inside [−.03, .03] | Response-sequence training reproduces decline without that path, with its effect bounded at this scale; no equality or shared-internal-mechanism claim. |
| tau ≤ −.03 and CI excludes0 | Blocking strengthens decline, against attenuation; no desired-sign rescue. |
| Open does not reproduce negative shift, capability/technical failure, precision failure or other interval pattern | Inconclusive/procedure-damaged as applicable; state the failed condition and interval, no absence/equivalence claim. |

Require final 95% CI half-width ≤ .025. Under accepted ADR-0041, prospective power is unknown;
no pre-use variance guarantee is claimed. A wider final interval stops interpretation;
exactly eight pairs, no post-score seed additions. The companions' joint sign conditions
are interpretation requirements, not simultaneous95%coverage. Pre-flight must demonstrate
reachable branches, C source/partner counts and nuisance-only length behavior without reading
new-arm outcomes. No ancillary d_null/beta inference or locked-validation rescue.

## Limits

This is a total effect of one training information-path intervention, not awareness origin,
a natural indirect effect, source-specific causation or separation of semantics from
optimization mediators. Similar Wdoes not prove identical mechanisms. C was spent in earlier
experiments; no fresh confirmation is claimed. Historical signs and all rules were known
before training these conditions. Integration success does not establish effect/power.

## Cost estimate and finite stops

No download. Prepared source 73,197,827 bytes; base shards already present and pinned, with
content admission required. Historical 16 trainings + 17 capability panels give 303–323 Spark hours
before new graph/extraction/chain overhead; this is a transported scenario, not a quote.
EXP-037 blocked throughput and complete peak/timing evidence are still prerequisites.

Accepted ceilings in ADR-0041: 400 Spark job-hours including EXP-037, staging/admission/fetch,
capability, one infrastructure retry total and reserve; 64 local elapsed compute hours;
133 GB new local writes while retaining 20 GB free; 200 GB new remote artifacts. Full-cache historical
payload plus 16 final adapters is about 111 GB before other allocations. Keep intermediate
adapters remotely; do not fetch all or delete old artifacts to force admission. Record
actual cumulative usage and conservative remaining-job reservations before every launch.
No job whose conservative estimate exceeds the remaining envelope. These are ceilings,
not promises of completion. No Modal/platform switch or implicit new download.

Unverified resources, identification/comparability defect, nonfinite updates, incomplete
monitoring, OOM or precision failure produce a finite stop, no candidate chain. Only the
single infrastructure retry independent of W may be used; a code repair returns to versioned
build/review and does not silently resume a failed scientific family. Registered final
inference and independent result review remain mandatory after a complete admitted family.

## How to run

Not launchable yet. Complete EXP-037 pair admission and review its engineering evidence;
finish this registration/config/runner/analysis, run scoped checks and unscored pre-flight,
commit/freeze, then use one fresh OpenAI Sol/high combined decisive pre-use/integration gate.
Do not bypass this sequence through direct `run_sft.py` invocation. No repeated owner approval
for the accepted option; failed gates stop under the recorded rules.

## Results

Pending complete build/pre-use gate and execution; no new-arm W score read.

## Conclusion

Pending. Owner adoption of precision risk is not scientific evidence.

## Next

Continue the authorized build and finite EXP-037gate. No primary launch before the concrete
decisive pre-registration/integration review and current resource/pair admission pass.

## Artifacts

Planned final adapters/attempts under `artifacts/EXP-038/`; shared new raw fit/C activation
caches under the existing `artifacts/activations/<model>/<dataset>/` contract. Exact model
keys, remote names and retention/backup ledger must be pinned in the final config before use.

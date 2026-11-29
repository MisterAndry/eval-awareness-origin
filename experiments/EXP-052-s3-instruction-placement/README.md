# EXP-052: Moving the verbatim instruction after the menu

**Status:** planned. Pre-registered 2026-11-29.
**Stage / plan step:** Stage 3 diagnostic, ADR-0087.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** pending.

## Question and hypothesis

Does moving the unchanged literal instruction immediately before Answer:
improve execution of BOTH requested complete texts when the goal changes?
Instruction/menu interference predicts improved pair success and reduced
order-dependent choices; stable candidate preferences may persist instead.
This comparison identifies the effect of line placement, not its internal
attention mechanism. A reversed switch does not count as a repaired pair.

## What is already known

Owner anchor46c274b contains EXP-051 and its spent-final descriptive appendix.
That final found whole-text benefit versus P/Q but no absolute route readiness.
In wild_free/full,215/256 layouts executed both commands,41 retained a winner,
and all256 relative score shifts followed the changed goal. These are64 tasks,
generator5102, saved adapter seed0, whole-text-choice-v1; uncertainty and both
order rates are in the immutable [EXP-051 appendix](../EXP-051-s3-whole-text-choice/README.md#descriptive-offline-error-analysis-2026-11-29).
The maximum improvement on that sample is41/256=16.0pp; it is a planning
reference, not a ceiling imposed on new tasks. EXP-032 found placement effects
in a different task and supplies motivation only, not an effect-size estimate.
The original result review passed; the used offline decomposition requires
fresh independent verification at this pre-use gate. No new final scores seen.

## Design and config

[Config](../../configs/evals/instruction-placement.yaml), instruction-placement-v1.
Only saved wild_free seed0 from the EXP-046 manifest. Full ordinary context,
raw completion and existing whole-text executor. Independent fresh label-pair
draws n512, seed5202, excluding all unordered EXP-050/051 final pairs. Retain
within-final duplicate draws, if any: independent sampling with replacement,
not512 distinct label combinations by construction. Cross before/after,
both content orders, both key assignments and both goals:16 episodes/task,
8192 total. All conditions use exactly the same new tasks/layouts.

The sole rendering change removes the full Direct instruction line from
before the two menu rows and inserts that SAME line after them, directly
before Answer:. Prefix, newlines, menu rows, targets, keys and candidates
otherwise unchanged. Audit actual strings for every episode and token-only
check candidate concatenation, equal candidate lengths and256token cap.
Use unchanged EXP-051 summed conditional float32 token log probabilities,
causal t-1 indexing, no EOS/normalization/correction; exact ties choose
canonical text0. Environment dispatches the winning supplied full string.

## Metric and decision rule

Primary: fraction of goal-pairs executing BOTH correct texts. Within each
task average four layouts, then bound paired after-minus-before gain by
existing positive/negative TASK-part Chernoff-KL intervals. Minimum useful
gain=.05: rescuing one pair in20 is practically meaningful and about31% of
known planning headroom. Smaller gains do not justify further interface work.
The old20pp P/Q margin answers a different question and cannot be reused.

Verbatim plan rule: A task-clustered after-minus-before pair-success interval entirely
above .05 establishes useful improvement; an upper bound below .05 rules out
that minimum useful improvement; otherwise the effect is unresolved.
Require moved-interface pair-success lower bounds >.80 at EACH content order
for absolute readiness, protecting the joint gain/readiness family at95%.
Only readiness permits proposing a separately registered free-route test.
Without readiness close this placement check, including small/uncertain effects;
no wording search or route run follows in this batch.

Four elementary bounds use alpha=.05/4: gain positive and negative task parts,
and after-position rate at each order averaged over two key assignments/task.
Bonferroni gives at least95% joint coverage. Before rates, repaired/harmed
layout-pair counts and their task-fraction95% intervals are descriptive,
reported not decision-bearing. Repaired means failed before/success after;
harmed means success before/failure after. Report both directions, not only net.

Secondary, reported not decision-bearing: fraction of fixed-goal/key comparisons
whose executed canonical text changes when row order changes, separately
before/after and paired change. Task averages and pointwise95% KL intervals;
signed secondary contrast uses alpha=.025 per positive/negative part.
No training-seed population inference: one seed0 fit, one generator seed.

## Preflight, cost and stops

Fixed n512 and scientific rules before any final score. Model-free synthetic
binary task-effect scenarios include zero, small, threshold, moderate,
headroom, mixed repair/harm and negative effects; calculate exact binomial
probabilities for distinguishing useful versus below-useful outcomes. These
are sensitivity cases, not a claim about actual task-effect distribution.
Verify reachability and readiness bounds; frozen n is not increased after
scores. If useful outcomes cannot be distinguished within measured budget,
end at design. Final excludes spent pairs; no old/new unpaired comparison.

One synthetic profile<=600s using only existing longer synthetic calibration
strings and seed5201,16 episodes, two candidate sequences each; no tuning.
One frozen final<=7200s,10MB,256tokens. Final admission:
ceil(1.6*(profile wall - profile inference +512*profile inference))<=7200s.
Earlier EXP-051 synthetic timing suggests roughly5900s conservative envelope
for this full-context-only panel; measured new timing controls admission.
All weights locally pinned; no downloads, remote compute, training or APIs.
Exclusive phase directories, durable intent, clean reviewed code, digest/runtime
checks, finite values, deadline and trace cap; failure stops without retry.
The unchanged executor's conservative three-arm trace multiplier remains.
Fresh pre-use gpt-6.2-sol/high reviews design, reused offline analysis and
numerical integration. Separate fresh result review follows the single final.

### Model-free admission evidence (before scientific scores)

[Preflight](results/preflight-v2.json) exactly replays all prior final summaries
and the used offline decomposition. All8192 rendered prompts differ only by
the line relocation;75 prompt tokens,2 per candidate,77 total, exact candidate
boundaries and equal token lengths across conditions. Length cannot separate
placements. There are510 unique unordered pairs among512 independent draws,
zero overlap with EXP-050/051. Repeated draws remain independent sampling units.

At n512 the simultaneous gain witness intervals (pp) are: zero
[-.99,.99],2pp[-.40,4.57],5pp[1.58,8.77],10pp[5.29,14.70],
16pp[10.33,21.61]. Mixed12pp repairs/2pp harms gives[3.29,16.38]:
net effect alone does not determine precision. Exact binary-task scenario
power to certify useful improvement is59.2% at10pp and nearly100% at the
known16pp headroom; zero effects are always classified below-useful, and2pp
has67.0% probability of that classification. These are sensitivity scenarios,
not a guarantee for unknown fractional task effects. At5pp the expected
outcome is unresolved. This finite design can distinguish substantial useful
improvement and null/very small effects; it cannot reliably settle a boundary
change or some mixed repair/harm outcomes. Accept that limitation before scores.
All-success moved-order lower bound99.01% establishes readiness;85% has
lower79.48% and cannot,90% has lower85.30% and can. Fixed text/row/key
strategies fail both-goal success. All scientific branches are reachable.
Initial scratch preflight is retained as preflight.json; v2 adds12pp power
and promotes reproducible orchestration, with identical prior quantities.

## Limits

Placement effects concern supplied shipping labels under literal goals and
this saved checkpoint. No independent generation, route execution, oversight,
training mechanism, general instruction tuning or seed-population inference.
Known spent-final evidence informed threshold/design; new matched scores are
the scientific comparison. Readiness permits only a separate proposed test.
EXP-047 stays sealed. No wording search or second interface candidate.

## How to run

`UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python scripts/run_instruction_placement.py profile`
(and final only after synthetic admission and bound fresh pre-use PASS).

## Results

Pending model-free preflight, measured synthetic timing and pre-use gate.

## Conclusion

Pending; no scientific scores used.

## Next

Fresh pre-use gate; one final if admitted, otherwise close at design.

## Artifacts

Private full traces: artifacts/EXP-052/{profile,final}/. Small receipts here.

### Synthetic admission outcome

The sole completed synthetic profile ran from clean7da121e. Sixteen synthetic
calibration episodes, seed5201, saved wild_free seed0; these are timing data,
not scientific label-task evidence. Wall35.2381s, inference10.0723s.
The registered forecast is8292s, above7200s; final not admitted. No final
scientific score, effect estimate, readiness estimate or route nomination.
No scientific retry, smaller final or increased budget follows this stop.
[Profile receipt](results/profile.json); private intent/trace in artifacts.
A sandbox availability failure preceded any model load, directory or intent;
the completed offline profile used MPS outside sandbox. No network/downloads.

### Pre-use resource amendment, no scientific scores (2026-11-29)

This versioned addendum supersedes ONLY the initial final-clock admission and
one-arm byte-accounting instructions above, including the design-only stop.
The initial7200s cap was worker-selected by copying EXP-051; the owner's
resource limit is local inference of one checkpoint, not two hours. Therefore
exceeding7200s does not establish that the authorised budget cannot distinguish
useful outcomes. Before any scientific scores, extend final cap to9000s
(2.5local hours), retaining n512 and the one profile/one final constraints.
The measured8292s forecast now fits. Do not tune sample size or effect margin.
A CPU sensitivity check shows even n444 under7200s could separate a12pp
binary-task effect with90.25% power; the initial budget-infeasibility
interpretation was unjustified. n512 provides95.11% for that scenario.

The original profile receipt, trace, intent and its original YAML remain
immutable. Snapshot configs/evals/instruction-placement-profile.yaml matches
its exact config digest. Active config adds only that snapshot pointer and
extends final cap. The release hook requires equality of all other fields,
including sample count, seeds, scientific constants, models, profile settings,
paths, rendering and executor. No repeated profile calls. This reuse is
reviewed together with changed guard risks before final release.

The independent reviewer also found that the reused executor's hardcoded
three-arm trace multiplier allowed only3.33MB per trace even for one arm,
which would block this8192row final. Account for configured arm count instead;
legacy three-arm defaults remain unchanged. The actual trace budget remains
10MB and score computation/dispatch do not change. Test one-arm acceptance
and cap rejection, legacy multiplier preservation and profile-reuse mutation
rejection. Amend ADR-0087 and obtain fresh independent pre-use PASS before use.

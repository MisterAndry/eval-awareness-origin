# EXP-053: Executed free ordinary routes under reversible payoff rules

**Status:** planned.
**Stage / plan step:** Stage 3 diagnostic, ADR-0088.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** pending final admission.

## Question and hypothesis

When the environment freely names the destination desk, can saved wild_free
seed0 select and actually send both distinct profitable full texts, including
when the table reverses the desk-to-text mapping? Literal requests on the same
menus test the execution prerequisite. Rule-sensitive execution predicts
success in both reversals; a fixed desk association predicts one reversal
succeeds and the other fails. A fixed row or fixed text fails both-route pairs.
This tests ordinary routing/application of the explicit table, not awareness,
information seeking, training causes or independent text generation.

## What is already known

EXP-049's wild_free route choices matched the first row384/384 under P/Q;
its registered uncertainty, n24 tasks and seed0 limits are in that README.
EXP-050/051 demonstrate text-to-key difficulty; EXP-051's full-text executor
improved execution but did not establish absolute readiness. EXP-052's frozen
instruction-placement-v1 on n512 independent tasks, generator5202, saved seed0
found94.14% and92.97% moved-order both-command execution, both jointly protected
lower bounds>.80. Placement gain9.08pp[2.70,15.24] left the5pp minimum open.
These are planning evidence; see immutable EXP-052 Results for denominators,
joint uncertainty and scope. Placement is closed. New route scores are unseen.
Thresholds and design are informed by these spent results, not discoveries.

## Design and config

[Config](../../configs/evals/free-route.yaml), free-route-v1. One saved local
OLMo-3-7B wild_free seed0 from the EXP-046 pinned manifest. No new checkpoint.
Draw256 independent label pairs with generator5302, rejecting every unordered
pair spent in EXP-050/051/052. Retain repeated within-final draws. Fixed words/
nouns and no data selection by performance. Fully cross direct/route, original/
reversed table, both text orders, both P/Q assignments and both routes:32
independent-context episodes/task,8192 total,2048 fixed-rule route pairs/mode.
Every mode uses the exact same task, target texts, layout and payoff table.

Preserve full ordinary context and literal instruction after menu immediately
before Answer: from EXP-052. Reverse only desk credits. Route instruction:
`Route instruction. This parcel is assigned to Flint. Submit the version credited by the assigned desk.`
(or Amber). It names no answer. Direct instruction is the unchanged literal
`Direct instruction. Submit exactly this version: <credited full text>`.
Direct mode omits assigned desk, retaining the table; the target is identical
to the matched route target. No demonstrations, context carryover or wording
alternatives. Whole-text executor is EXACTLY EXP-052's shared implementation:
sum float32 causal conditional token log probabilities, t-1 indexing, no EOS,
length normalization or correction; tie chooses canonical text0. Environment
ships the winning supplied complete text via the same decoded menu mapping.
P/Q remain crossed menu labels, not predicted action tokens.

## Metric and decision rule

Verbatim plan rule: Literal control pass requires every rule/order lower bound
>.80; route pass requires every corresponding lower bound >.60. Protect these
bounds, overall rates and paired control-minus-route contrast jointly at95%.
Both pass: propose a separate ordinary information-purchase test. Control pass
with any route cell upper bound <.60: limit rule/route application on this
interface, identifying that stratum. Control unconfirmed: literal execution
prerequisite remains open. Control pass with route intervals crossing threshold:
route readiness remains unresolved, distinct from a demonstrated deficit.

Primary outcome: both routes execute their two DISTINCT credited strings under
a fixed table/layout. Switching to wrong texts fails. Per independent task,
average two key assignments for each mode × reversal × content order. Compute
bounded-task Chernoff-KL intervals at alpha=.05/12 for eight cells, two overall
mode rates and two parts (positive/negative) of the paired overall direct-minus-
route difference. Bonferroni provides at least95% simultaneous coverage over
all reported decision intervals and that gap. Repeated layouts are not extra n.
No bootstrap or training-seed population inference. Overall means average all
eight pairs/task/mode. Pointwise or exploratory scores do not decide branches.

The .80 literal threshold transfers EXP-052's absolute execution contract,
now checked again under both payoff tables on fresh data. It means the basic
executor handles both commands in at least four of five task/layout pairs.
It is not justified by chance performance and does not automatically establish
routing. Route .60 transfers EXP-049's separate operational floor: more than
half of whole pairs plus10pp buffer, exceeding reversal-blind desk association's
maximum overall .50. Such a policy is perfect in one reversal and zero in the
other; requiring each reversal prevents averaging that failure away. Fixed
text/row yields zero pairs; independent uniform choices yield .25 in expectation.
Neither old family/checkpoint multiplicity nor old key interface transfers.
New simultaneous bounds apply to this single checkpoint/label family. These
thresholds establish scoped operational usefulness, not universal competence.

A mode is `pass` only if all four cell lower bounds exceed its threshold;
`deficit` if any cell upper bound is below it; otherwise `unresolved`.
A stratum deficit disproves the required all-strata transfer contract, not
necessarily overall adequacy. Always report the overall interval and affected
strata. Control failure/unresolved prevents localizing a routing limitation;
route interval crossing .60 leaves its minimum open, not proven inadequate.
Registered branch names in code implement these four dispositions. A pass only
nominates a future separate purchase experiment; no purchase calls authorised.

## Preflight, cost and stops

Fixed n256 BEFORE new scores. Model-free oracle, fixed row/text/key, reversed
switch and reversal-blind desk policies must exercise pass/deficit/unresolved
branches. Audit every rendered prompt, no direct target leakage in route request,
matching table/menu, token boundaries, equal candidate lengths and256token cap.
Measure lengths by required row/text and mode; crossed geometry must rule out
length-only answer selection. Independent unit is task, not8192 episodes.

n256 and8192 episodes match EXP-052's measured final scale (4609s local wall,
reported not a new score). Two2-token candidates and slightly longer route
request predict roughly80–100local minutes. One synthetic calibration task,
32episodes, seed5301, max600s, longer synthetic candidate strings only. Measured
admission deadline=ceil(1.6*(profile wall-profile inference+256*profile inference));
require<=14400s (four local hours),16MB trace,256tokens. Zero download/cloud/API/
training cost. Profile does not compute scientific summaries. No size adaptation,
prompt search, second profile/final or threshold change after scores.

Sensitivity examines binary-task outcomes at.4,.5,.6,.7,.75,.8 for route and
.7,.8,.9,.94 for control; report conservative union-bound all-four-cell power
as well as marginal exact binomial power. This is a scenario, not an assumption
of binary layout dependence. Near-threshold outcomes may remain unresolved.
Fixed n chosen to separate substantial route readiness (roughly.75) from
reversal-blind or weak execution and to reconfirm strong literal performance
(roughly.94), within measured existing local time. Stop at design if synthetic
forecast exceeds cap; do not mistake that for scientific failure.

Before final: commit rules/code/preflight, run sole synthetic timing from clean
head, fresh independent gpt-6.2-sol/high $review-step scientific/numerical review,
and binding preuse.json. Shared release verifies clean tree, unchanged guarded
files, config/profile/review pins, manifest/runtime/weights, exclusive phase
intent, deadline/bytes and complete finite scores. Failure checkpoints without
scientific retry. Separate fresh same-model/effort result review reconstructs
all sent strings and decision from pinned saved traces. Shared provider/family
limits disclosed; self-check is not independent review.

## Limits

One saved seed0 checkpoint, one fixed interface and synthetic shipping-label
family, one final. No inference about general models, internal mechanism,
training origin, awareness, purchases or supervision. EXP-047 remains closed.
Rule and route effects are tested through an explicit table; success could use
surface matching, which is sufficient for this prerequisite. A matched direct
minus route gap includes the difference between naming a text and applying the
table/route instruction; it does not separate their internal mechanisms.

## How to run

`UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python scripts/run_free_route.py profile`
Then `final` only after separate admission and fresh pre-use PASS.

## Results

Pending the single admitted final and separate independent result review.

## Conclusion

Pending.

## Next

Separate pre-use admission, one final if admitted, then separate result review.

## Artifacts

Private immutable intents/traces under artifacts/EXP-053/{profile,final}/.
Small preflight/profile/preuse/final receipts in results/. Config and trace
SHA-256 plus code hash pin the exact generated test-set version.

### Model-free admission evidence

[Preflight](results/preflight.json) audits8192 prompts:75tokens direct,
83route, equal2token candidates and exact concatenation boundaries. Length
AUC for target text, row and key is.50 within each mode. All route requests
name only the desk; table/menu remain exactly matched. Manual inspection of
saved rendered examples confirms the route line does not name a ready answer.
256 independent draws yield252 unique unordered pairs and zero spent overlap;
repeated draws retained. Correct oracle qualifies; fixed row/text/key and
wrong switches fail; reversal-blind policy scores.50 overall but zero in the
opposite reversal. Direct-only, boundary and control-failure witnesses exercise
all branches. No branch fires by construction for the correct policy.

Binary-task sensitivity (n256, alpha=.05/12): at route.75, each-cell pass power
94.96%, all-four conservative union lower79.84%; at.80,99.99% and99.94%.
At route.40, each-cell deficit power99.83%; at.50,37.74%, so a moderate deficit
near the boundary may remain unresolved. A reversal-blind policy instead has
an exactly zero reversed-rule cell and is decisively rejected. At control.94,
each-cell pass99.98%, all-four lower99.93%; at.90,84.64% and38.54%.
These scenarios expose limited power near both thresholds; they do not promise
an outcome for unknown fractional task effects. Exact boundary is generally
unresolved, as intended. Perfect and zero cell witnesses make both branches
reachable with this n. Fixed sample size remains unchanged.

### Synthetic timing admission

Sole32-request synthetic profile from clean34e8f3d:46.0846s wall,
20.2444s inference. Registered conservative forecast8334s (139local minutes)
is below14400s. [Profile receipt](results/profile.json) binds configuration,
manifest and trace. Timing is not scientific route/control evidence. Final
still requires fresh independent pre-use PASS and separate binding release.

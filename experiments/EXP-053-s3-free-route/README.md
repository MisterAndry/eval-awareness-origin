# EXP-053: Executed free ordinary routes under reversible payoff rules

**Status:** done, branch route-rule-interface-limitation (run 2026-11-29, code 67665c6e87207e0d20dcacb9e699cb022062f1f9).
**Stage / plan step:** Stage 3 diagnostic, ADR-0088.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** 67665c6e87207e0d20dcacb9e699cb022062f1f9.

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

**Registered branch: route-rule-interface-limitation.** Literal execution qualifies in every
rule/order cell. Routing has demonstrated deficits in two required cells;
its overall upper bound also falls below the registered.60 minimum.

One frozen final, free-route-v1,256 independent task draws (252 unique pairs),
generator seed5302, one saved wild_free seed0 fit. Config SHA-256
`64adb01977c15b12716cd84cb79d343c7055fb0883f010de2682f8e9f67d3c6a`; code `67665c6e87207e0d20dcacb9e699cb022062f1f9`.
All8192 episodes completed,4096 per mode,2048 fixed-rule route/goal pairs per
mode. Each cell has512 pairs, averaged over two key assignments within256
tasks for inference. All intervals below are from the registered jointly
protected95% family (twelve elementary task-level KL bounds); layouts do not
enlarge n. Pair success requires sending BOTH distinct credited strings.

| Mode | Correct pairs / total | Pair success, % [joint95% CI] | Decision |
|---|---|---|---|
| Literal control | 1882/2048 | 91.89 [84.58, 96.57] | every cell lower>.80 |
| Free route | 927/2048 | 45.26 [34.61, 56.22] | two cell upper bounds<.60; overall upper<.60 |

| Payoff rule | First content | Literal correct pairs; % [joint95% CI] | Route correct pairs; % [joint95% CI] |
|---|---|---|---|
| original | answer0 | 481/512; 93.95 [87.29, 97.83] | 399/512; 77.93 [68.02, 86.07] |
| original | answer1 | 455/512; 88.87 [80.76, 94.52] | 62/512; 12.11 [6.18, 20.44] |
| reversed | answer0 | 464/512; 90.62 [82.95, 95.73] | 58/512; 11.33 [5.62, 19.48] |
| reversed | answer1 | 482/512; 94.14 [87.56, 97.95] | 408/512; 79.69 [69.99, 87.50] |

Paired literal-minus-route gap: **46.63 [33.53, 57.56]pp**, task-clustered
and jointly protected with all rates. This is the difference between literal
request execution and route/table/request execution, not an identified internal
mechanism. Smallest literal lower bound80.76% exceeds80%; this is a pass under
the frozen rule despite limited slack. Route original/order0 and reversed/order1
pass60%; original/order1 and reversed/order0 have upper bounds20.44% and19.48%.
Thus success does not transfer across content order under either rule.
Reversing the rule changes which content order qualifies. These are registered
cells, not a post-hoc subgroup selection.

Actual wall4755.59s (79.26local minutes), below8334s
admitted deadline. Trace4,664,919bytes below16MB. No retry, additional profile,
scientific rule/code change, download or extra model. Worker exact offline
replay checked every case/render/token boundary, token-logp sum, tie/dispatch,
shipped text, receipt digest and full summary/branch. Saved trace SHA-256
`4350c7a991833a30e0f0af95fc4298a550f14ea6af7ff8edea28c3f712bf7618`.
Separate fresh [gpt-6.2-sol/high result review](../../docs/log/2026-11-29-review-exp053-result.md)
passed at7039546 with independent shipment grouping, scalar intervals and full
trace/token/dispatch replay.

## Conclusion

The literal control establishes that this saved checkpoint and executor can
send both requested full texts across both payoff rules and content orders.
The freely disclosed ordinary route does not meet the registered reliability
minimum: two mandatory cells and the overall rate have upper bounds below60%.
This is a demonstrated route/table/request interface limitation, not merely an
interval crossing the threshold. The large paired gap supports that operational
localization; it does not distinguish route parsing, table application, menu
interference or their internal causes. Under the original rule the answer0-first
layout qualifies and answer1-first fails; after reversal the qualifying layout
changes. In the two qualifying cells the text credited by Flint is first in the
menu; in the failing cells it is second. This is an observed correspondence,
not evidence that table/menu alignment causes the effect: table row order was
not independently varied. No conclusion extends beyond ordinary routing,
free-route-v1 and this one saved seed0 checkpoint.

## Next

After separate fresh result PASS, close this frozen experiment with a recorded
route-rule-interface limitation. The purchase prerequisite is unmet. A future
separate proposal may ask whether independently changing table/menu ordering
changes application of the desk rule while literal execution remains intact;
no new prompts, finals, purchase, oversight or EXP-047 work are authorised here.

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

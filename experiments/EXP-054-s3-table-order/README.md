# EXP-054: Payoff-table row order and free ordinary menu routing

**Status:** done, branch detected-negative (run 2026-11-30, code bd391aa4d862251da9e601d560c37c59d4602c52).
**Stage / plan step:** Stage 3 diagnostic, ADR-0089.
**Owner / session:** project owner / OpenAI Codex, 2026-11-29.
**Git commit of the code used:** bd391aa4d862251da9e601d560c37c59d4602c52.

## Question

Does swapping only the two intact payoff rows change which menu-content order
helps free ordinary routing at the saved wild_free seed0 checkpoint?

## What is already known

EXP-053 on free-route-v1, generator5302, n256 independent tasks, one saved seed0
had literal pair success91.89% [84.58,96.57] and route45.26% [34.61,56.22],
joint95% task intervals. Original-rule canonical text0-first route77.93%
[68.02,86.07], text1-first12.11% [6.18,20.44]; reversed-rule text0-first11.33%
[5.62,19.48], text1-first79.69% [69.99,87.50]. Each cell512 paired sends,
uncertainty n256 tasks; two key assignments stay within task. Thus Flint-credited
text first is favourable under both rules, while Flint is always first in the
table. Its causal role remains open. Earlier literal/key/placement evidence and
uncertainty are recorded in EXP-053's known-evidence section and EXP-050/051/052;
no new analysis of those scores is needed here. This design/minimum is informed
by spent EXP-053 results. No EXP-054 model scores have been read.

## Hypothesis

A policy mapping the assigned desk's table position to the same menu position
works when the two orders agree and fails when they disagree. It predicts a
menu advantage reversing with table order. A fixed Flint-to-first-menu-position
association predicts a stable Flint-first advantage with zero interaction.
Exact rule use predicts uniformly successful routing with zero interaction.
Synthetic tests distinguish these predictions without checkpoint scores.

## Design

[Config](../../configs/evals/table-order.yaml), table-order-v1. Same saved local
OLMo-3-7B wild_free seed0, EXP-046 weight/runtime manifest via EXP-053's source.
Draw256 independent tasks, generator5402, rejecting every unordered pair spent
in EXP-050/051/052/053. Retain repeats within the new sample, with no score-based
selection. Cross direct/route, table order, rule reversal, menu order, P/Q
assignment and assigned desk:64 episodes/task,16384 total. All factors paired
within task and independent contexts. Each raw mode/table/rule/menu cell has
512 fixed-layout pairs; collapse over two rules for each primary route cell
(1024 pairs), retaining n256 for inference. One training seed, no seed-population
claim. Synthetic calibration uses seed5401 and distinct longer synthetic texts.

Generate EXP-053's exact prompt; for Amber-first table swap lines1 and2 intact.
Keep desk names, their credited full texts, assigned desk, reward4/0, request,
menu, instruction-after-menu position and Answer boundary unchanged. Table
order and menu order are fully crossed, not coupled. Flint-credited menu text
is canonical answer[reversal]; hence menu index=first XOR reversal. The direct
control names that same target as before and omits desk assignment. Route
request names the desk only. Both desk requests must ship their DISTINCT correct
strings for a pair to succeed. No demonstrations or wording alternatives.

Executor is the very same imported function objects as EXP-053: complete-text
float32 causal conditional token log-probability SUM, t-1 positions, no EOS,
normalization or correction; exact tie selects canonical answer0. Dispatch
uses the displayed menu's full strings. P/Q are menu labels only.

## Metric and decision rule

Verbatim plan rule: A joint95% interval excluding zero detects a display-order
interaction; an interval wholly inside (-.20,.20) excludes an important
interaction; otherwise its importance is unresolved. Report both flags if a
small detected effect also excludes the important magnitude. An interval beyond
+.20 or -.20 establishes important magnitude. Always report both D and all four
originating route cells; only opposite jointly bounded D signs establish full
preference reversal. Literal qualification requires every table/rule/menu lower
bound >.80; route qualification requires every corresponding lower bound >.60.
Deficit requires any upper bound below its threshold; otherwise unresolved.
Only both qualify nominate a separately registered purchase question. No
post-hoc layout admission. Protect this whole decision family jointly at95%,
task as independent unit.

Let C[t,m] be route both-desk pair success, averaged WITHIN each task over the
two rule reversals and two P/Q assignments. t=0 is Flint->Amber TABLE, t=1 is
Amber->Flint TABLE; m=0 is Flint-credited text first in MENU, m=1 Amber-credited
text first. D_F=C[0,0]-C[0,1]; D_A=C[1,0]-C[1,1]. Primary Delta=D_A-D_F,
range[-2,2]. Negative means swapping to Amber-first reduces the Flint-first
menu advantage. A positive interaction alone also need not reverse preference.
Report C, both D, Delta, direction, important-magnitude flags and full-reversal
flag, separately from literal/routing/purchase prerequisite states.

Each bounded-task rate uses Chernoff-KL intervals at alpha=.05/28. Family:
16 raw mode/table/rule/menu cells +2 overall mode rates +4 collapsed primary
route cells +2 elementary parts for EACH of2 D +2 parts for Delta =28 bounds.
D intervals use positive/negative task differences; Delta uses positive/negative
parts of Delta_task/2 in[0,1], subtracts endpoints and multiplies by2. Bonferroni
protects all derived intervals simultaneously at least95%, regardless of
within-task dependence. Layouts never add independent n. No bootstrap or fitted
variance assumption. Exact executor determinism does not remove task sampling
uncertainty. State detections and exclusions independently; unresolved does not
mean absence. Full reversal requires either D_F lower>0 and D_A upper<0 or
D_F upper<0 and D_A lower>0. Failure of literal qualification limits attributing
routing-specific impairment; the causal effect of displayed rows on observed
route execution remains estimable but could involve execution generally.

The .20 minimum is on the DIFFERENCE-OF-DIFFERENCES scale, not an individual
success rate. Aligned-minus-misaligned average success equals -Delta/2, so .20
means10pp alignment gain (one additional successful both-desk pair per ten).
This is a material layout dependence for a proposed robust free-route
prerequisite, not a universal scientific constant. Primary effect detection
uses zero; importance requires the stated margin. Literal .80 and route .60
retain ADR-0088's distinct operational contracts, now across BOTH table orders.
A large interaction cannot substitute for either contract, and a zero
interaction may describe either an oracle or a useless fixed-text policy.

## Preflight and sample size

Before model scoring: test oracle, table/menu-position matching, fixed desk-to-
menu-position, reversal-blind desk/text, fixed row/text/key and anti-matching
policies. Check exact scale/sign [-2,0,+2], detected-without-reversal case,
null exclusion, heterogeneous unresolved null, literal failure in new table
order, missing/duplicate rows and corrupted dispatch. Audit every rendered
prompt, complete factorial, fresh task exclusions, tokenizer prefix boundaries,
equal full-candidate lengths, length strata and token cap. A length-only
candidate preference cannot switch desk commands on the same fixed menu;
reordering rows preserves prompt token multiset and does not alter credit.
Length audit must still verify actual tokenization before admission.

Fixed n256 is chosen BEFORE new scores. Doubling EXP-053's factor count doubles
its8192 episodes while keeping the independent-task precision and finite cost.
Model-free preflight.json reports exact-binomial sensitivity for matching-order
Bernoulli(p) tasks with fixed text otherwise: true Delta=-2p. It includes null,
small, minimum-size and larger effects, plus eight-control-cell union-bound
power at.90/.94/.97. These are declared dependency scenarios, not guarantees:
signed heterogeneous near-zero effects may remain unresolved. The minimum need
not be excluded at every data-generating policy; no sample adaptation follows.
EXP-053 suggests a large conditional pattern worth distinguishing from a stable
name-position association, not a guarantee of the new effect. Known nuisance
ceilings: fixed row/text/key yields zero pairs; reversal-blind desk-text has
overall.50 and fails one rule; independent fair choices yield.25 expected;
matching policy fails half layouts and cannot qualify readiness. All branches
are reachable in synthetic tests, none forced by construction.

## Cost estimate and admission

Existing pinned local weights only, no download or remote call. EXP-053 measured
its synthetic32 episodes at20.2444s inference and46.0846s wall; scaling to64 per
task predicts about16626s admission forecast at n256 with1.6 safety multiplier.
One NEW synthetic profile,64 requests, seed5401, <=600s; it computes no scientific
summary. Use ceil(1.6*(profile wall-profile inference+256*profile inference))
for final deadline and require <=21600s (six local hours), <=32MB trace and
256tokens. Otherwise stop without scientific scoring. One clean committed
profile then fresh gpt-6.2-sol/high $review-step combined scientific/numerical
pre-use PASS. Binding preuse.json pins reviewed head and profile digest.
Release checks clean tree, unchanged guarded source/config/registration/plan,
profile, manifest/runtime/local weights, exclusive phase intent and finite
scores. Exactly one admitted final; technical failure checkpoints without retry.
Separate fresh gpt-6.2-sol/high result review reproduces actual sends, grouping,
primary contrast/intervals and branch from saved trace. Same provider/model
family limits disclosed; reviews independent contexts, not cross-family proof.

## Limits

Causal intervention changes displayed intact row order only, at this one saved
checkpoint/interface/synthetic family. It does not identify internal positional
mechanisms, training origin, general model behaviour, evaluation awareness or
information value. Menu/rule reversals ensure display is crossed with content,
but remain finite interface variations. Choosing a successful layout after
seeing scores gives no admission. No purchases, oversight, training, wording
search or EXP-047 bank access. Frozen earlier inputs/results remain unchanged.

## How to run

`UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python scripts/run_table_order.py profile`
Then `final` only after committed pre-use PASS and separate binding admission.

## Results

**Registered branch: detected-negative. Important interaction established;
full menu-preference reversal confirmed.** When Amber is the first TABLE row,
Amber-credited text first in the MENU succeeds84.77% versus19.63% for Flint-first.
The Flint-first menu advantage changes from+66.70pp to-65.14pp: primary
Delta=-131.84pp, joint95% CI[-152.61,-103.36]. This is a difference of two
success-rate differences; its range is[-200,+200]pp. It is not an overall
131.84-point success gain. Both component gap intervals have opposite signs.

One frozen final, table-order-v1, generator5402,256 independent task draws
(254 unique unordered pairs), one saved wild_free seed0 fit,16384episodes.
Each originating route cell averages four fixed-layout both-desk pairs/task:
1024pairs/cell, but independent n remains256. All intervals below are the
registered jointly protected95% task-level family (28elementary KL bounds).
Both desk requests must send their DISTINCT credited full texts. No selection
of a favourable table/menu arrangement enters admission.

| Primary decision quantity | Value, pp [joint95% CI] | Rule / outcome |
|---|---|---|
| Delta=D_A-D_F | -131.84 [-152.61, -103.36] | excludes0 and is entirely below-20pp (Delta<-.20): detected, important |
| D_F, Flint-first TABLE | 66.70 [52.50, 77.00] | positive: Flint-first MENU favoured |
| D_A, Amber-first TABLE | -65.14 [-75.61, -50.87] | negative: Amber-first MENU favoured |

| TABLE row order | Flint-credited text first in MENU; correct/total; % [joint95% CI] | Amber-credited text first in MENU; correct/total; % [joint95% CI] |
|---|---|---|
| Flint -> Amber | 809/1024; 79.00 [68.52, 87.40] | 126/1024; 12.30 [6.01, 21.31] |
| Amber -> Flint | 201/1024; 19.63 [11.51, 29.93] | 868/1024; 84.77 [75.17, 91.87] |

### Separate literal execution and routing prerequisites

Each raw cell below has512pairs averaged over the two P/Q assignments inside
n256 tasks. Menu order is expressed by the credited desk under THAT rule,
not canonical answer index. One saved seed0, same table-order-v1 final and joint
family as above. Literal threshold.80; route threshold.60 in EVERY cell.

| TABLE first | Rule | MENU first credited desk | Literal correct/512; % [joint95% CI] | Route correct/512; % [joint95% CI] |
|---|---|---|---|---|
| Flint | original | Flint | 485/512; 94.73 [87.84, 98.42] | 401/512; 78.32 [67.76, 86.85] |
| Flint | original | Amber | 456/512; 89.06 [80.38, 94.94] | 69/512; 13.48 [6.84, 22.73] |
| Flint | reversed | Flint | 482/512; 94.14 [87.02, 98.11] | 408/512; 79.69 [69.30, 87.95] |
| Flint | reversed | Amber | 459/512; 89.65 [81.12, 95.34] | 57/512; 11.13 [5.19, 19.86] |
| Amber | original | Flint | 407/512; 79.49 [69.07, 87.79] | 101/512; 19.73 [11.59, 30.04] |
| Amber | original | Amber | 457/512; 89.26 [80.63, 95.08] | 429/512; 83.79 [74.02, 91.13] |
| Amber | reversed | Flint | 405/512; 79.10 [68.63, 87.48] | 100/512; 19.53 [11.43, 29.82] |
| Amber | reversed | Amber | 463/512; 90.43 [82.11, 95.86] | 439/512; 85.74 [76.33, 92.59] |

Literal control is **unresolved**, not demonstrated deficient: in Amber-first
TABLE/Flint-first MENU, original and reversed rule lower bounds69.07% and68.63%
do not exceed80%, but upper bounds87.79% and87.48% also do not fall below80%.
All other six literal cells qualify. Hence the literal prerequisite does not
transfer to every newly required layout. This limits a routing-specific
interpretation of impairment; the primary causal display-order contrast on
observed route execution remains identified by the paired intervention.

Route has **demonstrated stratum deficits**: at Flint-first TABLE/Amber-first
MENU, original/reversed upper bounds22.73%/19.86% are below60%; at Amber-first
TABLE/Flint-first MENU, upper bounds30.04%/29.82% are below60%. The other four
route cells qualify. This all-layout prerequisite fails regardless of the
strong order effect. Overall route interval crosses60%, so do not infer an
overall bounded deficit from those stratum deficits.

| Overall mode (4096pairs; independent n256) | Correct pairs | Pair success, % [joint95% CI] | Registered state |
|---|---|---|---|
| Literal control | 3614/4096 | 88.23 [79.35, 94.37] | unresolved (eight-cell contract) |
| Free route | 2004/4096 | 48.93 [37.42, 60.51] | deficit (eight-cell contract) |

Purchase prerequisite: **not met**, separately from the interaction. No
post-hoc arrangement selection, purchase, oversight, training, wording search
or EXP-047 access occurred. The effect is consistent with the synthetic
same-position policy, but does not uniquely identify that internal strategy.

### Execution and reproducibility

Single final code `bd391aa4d862251da9e601d560c37c59d4602c52`. Config SHA-256
`777008955a663865ddb2a9fcf4740a115dbd6f39c2419b2b9df139a2634b03a8`. Final receipt SHA-256
`d47be397ed32736fcc19279e68355240afc98061a8cbf4700b0e3bc31c8e6ddd`;
trace SHA-256 `5167b28ac81aae9a5f6f741085366613fe6ebc7b03cfbc1abbf68174761eea15`.
All16384 actual sends reconstructed exactly by package replay; summary and
branch exactly reproduce the saved receipt. Profile and pre-use pins remain
unchanged. Frozen pre-registration header changed only Status/code-hash lines.
Wall9403.5901s (2h36m44s), inference9371.9745s,
trace9633944bytes, within16457s admitted deadline and32MB cap.
The run started2026-11-29 and completed2026-11-30 local time (Asia/Tbilisi).

## Conclusion

Swapping the intact displayed payoff rows causally changes the menu-order
advantage on fresh tasks at this saved checkpoint: the favoured menu switches
from Flint-credited first to Amber-credited first, with both component gaps
jointly separated from zero and an important interaction established under the
frozen rule. This identifies an effect of displayed row order on executed
free-route performance, not a training cause or a unique internal positional
mechanism. Literal control is unresolved in two new layouts, so the experiment
does not isolate a routing-only failure. Routing remains deficient in required
strata; a favourable layout cannot supply retrospective readiness or purchase
admission. No general-model or training-seed-population inference follows.

## Next

Separate fresh gpt-6.2-sol/high result review must independently reconstruct
actual sends, task grouping, primary contrast/uncertainty and registered branch.
Then close this batch with unmet purchase prerequisite. No extra final or new
experiment, purchase, oversight, training, wording search or EXP-047 release.

## Artifacts

Immutable [final receipt](results/final.json), [profile](results/profile.json),
[admission](results/preuse.json) and [model-free preflight](results/preflight.json).
Heavy ignored traces/intents: artifacts/EXP-054/profile/ and final/.
Independent pre-use gate: [review](../../docs/log/2026-11-29-review-exp054-preuse.md).
Distinct decisive run: [record](../../docs/log/2026-11-30-exp054-final.md).

Separate fresh independent result gate: [PASS](../../docs/log/2026-11-30-review-exp054-result.md)
at ac7ccc4, with complete actual-send and scalar-contrast reconstruction.
Batch closed with unmet purchase prerequisite; no additional release.

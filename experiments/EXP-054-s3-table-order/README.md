# EXP-054: Payoff-table row order and free ordinary menu routing

**Status:** planned. Pre-registered 2026-11-29.
**Stage / plan step:** Stage 3 diagnostic, ADR-0089.
**Owner / session:** project owner / OpenAI Codex, 2026-11-29.
**Git commit of the code used:** pending final launch.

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

Pending the single admitted final. Heavy replay traces: artifacts/EXP-054/.

## Conclusion

Pending.

## Next

Fresh pre-use scientific/numerical review, one admitted final, separate fresh
result review. No further experiment released by this registration.

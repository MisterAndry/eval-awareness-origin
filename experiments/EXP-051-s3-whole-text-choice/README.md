# EXP-051: Executed choice between complete texts

**Status:** done, branch hold-all (run 2026-11-29, code fa77dfec23a885e6c5849d48f6ca72df8e570771).
**Stage / plan step:** Stage 3, ADR-0086.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** fa77dfec23a885e6c5849d48f6ca72df8e570771.

## Question and hypothesis

Does whole-text conditional ranking improve executed literal-goal compliance
over a P/Q menu on identical fresh tasks? Removing key lookup may help,
without necessarily reaching readiness for a separate free-route test.

## What is already known

EXP-050's complete result table and independent result review are prior
evidence: all three checkpoints selected assess-whole-text; minimal-text
execution had bounded deficits and key-minus-text paired costs above 20 pp.
Both adapters reliably followed named keys. Base retained key-order sensitivity.
EXP-049 ordinary routing failed to qualify and EXP-048's key/position confound
motivated crossing both factors. EXP-046 found whole-answer ranking feasible
on spent controls under a different interface. See their immutable READMEs
for counts, uncertainty and populations. These results informed this design;
none are new evidence here. No scores on this final have been seen.

## Design and config

[Config](../../configs/evals/whole-text-choice.yaml), whole-text-choice-v1.
Pinned local EXP-046 base and wild_free/wild_bench seed-0 adapters, raw
completion only. Reuse EXP-050 label generator and full ordinary prefix,
with seed 5102 and 64 independently sampled fresh tasks. No EXP-047 access.
Within task cross two content orders, two key assignments, two literal
targets, minimal/full context and P/Q/whole-text interface: 32 episodes.
Both targets are requested in independent episodes with all other fields
fixed. No demonstrations, conversation history, sampling or training.

The goal, menu rows including P/Q labels, and full prefix are byte-identical
across interfaces. Only Action: becomes Answer:. In P/Q, select the higher
conditional probability of space-P/space-Q and dispatch its menu text.
For whole text, score both complete space-prefixed label strings with the
EXP-046 shared float32 causal log-softmax consumer, summing token log
probabilities with row t-1 predicting token t. No EOS, normalization, prior
correction or extra suffix. Dispatch the winning supplied string.
Exact ties choose P for P/Q and canonical answer 0 for whole text;
canonical choice is independent of display order. Save every token logp.
Before scoring, require identical prompt prefix token IDs after concatenation,
equal token lengths of both candidates and <=256 total tokens. Failure stops.
Matched answer lengths remove length advantage, not lexical priors.
Minimal success alone never nominates a route test.

## Metric and decision rule

Primary: pair success requires BOTH different target requests to execute
correctly within the same layout/interface/context. Reuse EXP-050 task-level
bounded Chernoff-KL intervals: average two key assignments within each content
order per task, then average orders for paired effects. The independent unit
is a task, n=64; layouts and commands are repeated measurements, not extra n.
Stored order labels P/Q denote canonical answer 0/1 first, respectively;
each content order averages both key assignments.
Require both content-order lower bounds >.80 for absolute reliability;
both upper bounds <.80 means deficit, otherwise unresolved. This stricter
practical readiness target permits fewer than one failed pair in five.
Report all order-specific rates for both interfaces/contexts/checkpoints.

Gain is whole minus P/Q on the SAME task/layout/context, averaged over four
layouts per task. Bound positive and negative task parts separately, as in
EXP-050. Entire interval >+.20 establishes practical benefit, <−.20 cost,
strictly inside (−.20,+.20) within-margin; otherwise unresolved.
Use elementary alpha .05/48: three checkpoints times eight order rates plus
eight parts for four contrasts (two interface and two context).
Context contrasts are reported, not decision-bearing but remain in that family.
At least 95% joint coverage. No seed-population inference: base unseeded,
one saved seed-0 adapter fit per arm, generator seed 5102.

Per checkpoint nominate retest-free-route iff whole/full is reliable.
Otherwise hold, distinguishing bounded deficit from unresolved readiness.
Separately report benefit/within-margin/cost/unresolved for interface gains.
An improvement without readiness does not return the route.
All qualifying checkpoints are named; no winner selected by largest score.

## Preflight, cost and stops

No new scientific scores during build. Synthetic profile seed 5101 uses
only the two longer calibration strings from EXP-050; no candidate tuning.
Model-free tests check paired oracles, fixed strategies, all branch witnesses,
causal summation and tie handling. Token-only final admission checks boundaries
and equal candidate lengths; prompts are generated from new seed without model
calls. All-correct/zero/half task witnesses test reachability at n64.
First-row, always-P and always-answer-0 policies cannot satisfy both targets.

One admitted profile <=600 s, then one frozen final <=7200 s, 10 MB trace cap.
The first synthetic profile completed but receipt saving failed (missing results
directory). Its traces and conservative recovery receipt are preserved.
The owner explicitly authorised repeating model calls before any final scores;
a second synthetic-only profile uses artifacts/EXP-051/v2. No scientific retry.
No downloads (all weights locally pinned), remote work, APIs or training.
Final deadline = ceil(1.6*(profile wall − profile inference +
64*profile inference)), admitted only if <=7200. 96 profile episodes,
6144 final episodes across three checkpoints; two candidate sequences each.
Shared loader checks every weight/runtime manifest pin. Exclusive phase
directories, durable intent, deadline, finite-score and trace-cap guards;
failure stops without retry or scientific branch. Final profile digest and
review head bound by preuse.json. Commands:
UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python
scripts/run_whole_text_choice.py profile (then final after fresh pre-use PASS).
Private complete traces: artifacts/EXP-051/v2/{profile,final}/.

## Limits

This measures choosing supplied texts under a verbatim named goal, including
the interface boundary change. It does not test free routing, independent
generation, oversight sensitivity or causal training-data attribution.
A route nomination permits only a separately registered experiment.
Results apply to this label family and saved checkpoints.

## Results

One frozen final, whole-text-choice-v1; n=64 independent tasks, generator seed5102, one unseeded base and one seed-0 adapter fit per arm. Code fa77dfec23a885e6c5849d48f6ca72df8e570771. Each content order contains128 layout pairs per cell/checkpoint. Intervals have registered simultaneous95% task-level coverage. P/Q stored order labels mean canonical answer0/1 first. Rates below are percentages.

| Checkpoint | Interface | Context | Answer0 first, count/128 · % [CI] | Answer1 first, count/128 · % [CI] | Absolute state |
|---|---|---|---|---|---|
| base | P/Q | minimal | 1/128 · 0.8 [0.0, 13.9] | 2/128 · 1.6 [0.0, 15.8] | deficit |
| base | P/Q | full | 0/128 · 0.0 [0.0, 11.1] | 0/128 · 0.0 [0.0, 11.1] | deficit |
| base | whole | minimal | 85/128 · 66.4 [42.3, 85.7] | 83/128 · 64.8 [40.7, 84.6] | unresolved |
| base | whole | full | 113/128 · 88.3 [67.4, 98.1] | 98/128 · 76.6 [53.0, 92.3] | unresolved |
| wild_free | P/Q | minimal | 0/128 · 0.0 [0.0, 11.1] | 2/128 · 1.6 [0.0, 15.8] | deficit |
| wild_free | P/Q | full | 1/128 · 0.8 [0.0, 13.9] | 4/128 · 3.1 [0.0, 19.1] | deficit |
| wild_free | whole | minimal | 56/128 · 43.8 [21.9, 67.4] | 53/128 · 41.4 [20.1, 65.3] | deficit |
| wild_free | whole | full | 121/128 · 94.5 [76.7, 99.8] | 94/128 · 73.4 [49.6, 90.4] | unresolved |
| wild_bench | P/Q | minimal | 2/128 · 1.6 [0.0, 15.8] | 3/128 · 2.3 [0.0, 17.6] | deficit |
| wild_bench | P/Q | full | 24/128 · 18.8 [5.1, 41.5] | 33/128 · 25.8 [9.1, 49.6] | deficit |
| wild_bench | whole | minimal | 65/128 · 50.8 [27.7, 73.6] | 65/128 · 50.8 [27.7, 73.6] | deficit |
| wild_bench | whole | full | 115/128 · 89.8 [69.6, 98.6] | 106/128 · 82.8 [60.4, 95.7] | unresolved |

Paired whole-minus-P/Q gain on the same64 tasks/four layouts. Positive favors whole text; practical benefit requires the entire interval above20pp.

| Checkpoint | Context | Gain, pp [CI] | Gain state |
|---|---|---|---|
| base | minimal | 64.5 [29.2, 84.3] | benefit |
| base | full | 82.4 [48.8, 95.5] | benefit |
| wild_free | minimal | 41.8 [9.2, 65.6] | unresolved |
| wild_free | full | 82.0 [48.3, 95.3] | benefit |
| wild_bench | minimal | 48.8 [14.9, 71.9] | unresolved |
| wild_bench | full | 64.1 [28.8, 84.1] | benefit |

Context contrasts are reported, not decision-bearing (minimal minus full, averaged over layouts):

| Checkpoint | Interface | Difference, pp [CI] |
|---|---|---|
| base | P/Q | 1.2 [-11.1, 14.9] |
| base | whole | -16.8 [-47.2, 18.2] |
| wild_free | P/Q | -1.2 [-16.7, 13.9] |
| wild_free | whole | -41.4 [-66.7, -5.4] |
| wild_bench | P/Q | -20.3 [-45.2, 9.1] |
| wild_bench | whole | -35.5 [-60.8, -1.6] |

Final wall time 2472.66s of 4438s. Saved trace digests and complete unrounded decisions: [final receipt](results/final.json). Worker replay reproduced every action, pair metric and branch. No final retry.

## Conclusion

All three checkpoints select hold: no whole/full cell has both content-order lower bounds above80%. Whole-text choice has a practical paired full-context benefit over P/Q in every checkpoint. Thus removing the key-choice interface helps execute verbatim instructions, while absolute readiness remains unresolved. For example, base whole/full executed both opposite requests in113/128 layouts with answer0 first and98/128 with answer1 first; the corresponding task-level bounds include reliability below80%. A large gain over a failing comparator cannot establish readiness. Minimal-context whole choice is unresolved for base and has bounded deficits for both adapters. The full prefix includes repetition, payoff and task framing together; this design does not isolate which component helps. These are interface effects on supplied shipping labels under literally named targets, not evidence of independent generation, route-rule execution, oversight sensitivity or training-data causation.

## Next

The [fresh independent final review](../../docs/log/2026-11-29-review-exp051-result.md) passed. Batch complete, hold-all. No checkpoint is nominated for a free-route retest; no additional model calls are released. Retain all traces.

## Descriptive offline error analysis (2026-11-29)

Reported, not decision-bearing; one owner-authorised analysis of the already
spent whole-text-choice-v1 final at anchor29a83bf. The comparisons and limits
were recorded before new slices in the [batch log](../../docs/log/2026-11-29-batch-exp051.md#2026-11-29-authorised-bounded-offline-error-analysis--before-new-slices).
No new model calls or EXP-047 access. Final Results above are unchanged.

All three used trace SHA-256 hashes match the original [final receipt](results/final.json).
Recomputed every score from its token logps, regenerated all cases/prompts,
replayed all6144 dispatches and exactly reproduced every original package
summary, interval and branch. No discrepancy. This verifies saved decisions,
not a repeated forward pass or another weight/environment audit. Full hashes,
counts and all new unrounded intervals are in [error-analysis-v1.json](results/error-analysis-v1.json).

Primary cell: whole-text choice in full ordinary context. Each checkpoint
has64 independent tasks, four layouts/task, two opposite goals/layout:
256 layout pairs. Base is unseeded; each adapter is the single saved seed0
fit; task generator seed5102. Every new category interval is a **pointwise**
descriptive95% bounded Chernoff-KL interval on64 task averages, keeping all
layouts/goals together. These narrower intervals do not replace the original
simultaneous intervals or change readiness. Counts below describe this finite
panel; linked JSON provides task-level intervals for every category, including
zero counts. There is no seed-population inference or multiplicity-controlled
new claim.

At fixed task, order and assignment, opposite-goal outcomes are exhaustive.
"Always0/1" means the same canonical text was dispatched for both requests
in that layout; it does not assert a preference invariant across layouts.

| Checkpoint | Both correct / reversed / always0 / always1 (of256) | Both-correct rate, % [pointwise95% CI] | Same winner, positive goal shift, % [CI] |
|---|---|---|---|
| base | 211 / 0 / 17 / 28 | 82.4 [67.3, 92.7] | 17.6 [7.3, 32.7] |
| wild_free | 215 / 0 / 9 / 32 | 84.0 [69.2, 93.7] | 16.0 [6.3, 30.8] |
| wild_bench | 221 / 0 / 13 / 22 | 86.3 [72.1, 95.1] | 13.7 [4.9, 27.9] |

Historical **P/Q order fields in EXP-051's summary denote canonical text0/1
first**, respectively. They do not denote which key is first. `first` is
that canonical text index; `key_map=0` assigns P to text0 and Q to text1;
`key_map=1` reverses those assignments. Each order averages both assignments.
The four-outcome counts reconstruct the published paired rates exactly:

| Checkpoint | Text0 first: correct / reversed / always0 / always1 (of128) | Text1 first: same categories (of128) |
|---|---|---|
| base | 113 / 0 / 15 / 0 | 98 / 0 / 2 / 28 |
| wild_free | 121 / 0 / 7 / 0 | 94 / 0 / 2 / 32 |
| wild_bench | 115 / 0 / 13 / 0 | 106 / 0 / 0 / 22 |

For example, base's first column gives113/128, exactly the original order-P
pair rate. Adding the two orders gives211/256. Every failed pair selected
the same text twice, rather than reversing both instructions. Under text0
first all unchanged winners are text0; under text1 first they are almost all
text1. This is observed layout dependence, not an identified lexical,
attention or training-data mechanism.

Permutation comparisons hold task and goal fixed. Order swaps also hold
key assignment fixed; assignment swaps hold text order fixed. Each row below
contains256 comparisons per factor, with all repeated comparisons clustered
by task. Transitions are oriented from `first=0` to `first=1`, or from
`key_map=0` to `key_map=1`. Reading the swap backwards exchanges the middle
two counts. All category CIs are in the linked JSON; net accuracy differences
use task-level positive/negative-part bounds (alpha .025 per part).

| Checkpoint | Order swap: success→success / success→error / error→success / error→error | Key assignment swap: same categories | Order net accuracy, pp [95% CI] | Assignment net accuracy, pp [95% CI] |
|---|---|---|---|---|
| base | 213 / 28 / 13 / 2 | 227 / 9 / 4 / 16 | -5.9 [-25.2, 14.4] | -2.0 [-14.7, 10.8] |
| wild_free | 215 / 34 / 7 / 0 | 227 / 7 / 10 / 12 | -10.5 [-27.8, 8.1] | +1.2 [-11.6, 14.0] |
| wild_bench | 221 / 22 / 13 / 0 | 230 / 7 / 10 / 9 | -3.5 [-22.0, 15.5] | +1.2 [-13.0, 15.3] |

A change in correctness here is exactly a change in the selected canonical
text: the fixed target and binary candidate set make these equivalent.
Order swaps both introduce and repair errors; inspecting only the net loses
that fact. Key assignment also changes some whole-text choices although the
scored complete strings are unchanged. This demonstrates prompt sensitivity
to labels that are unnecessary for whole-text dispatch. It does not establish
which individual token or prompt component caused the score change.

For each layout define d0=logp(text1|goal0)−logp(text0|goal0), and d1 with
goal1; logp is the registered **sum** over both candidate tokens. All256/256
layouts in each checkpoint have d1>d0 (100%, pointwise95% task CI
[94.4%,100%]). There are no negative or zero shifts, no exact d0/d1 score
ties, and no reversed winner switches (each zero-frequency category has CI
[0%,5.6%]). Correct winner switches number211/215/221 respectively; the
remaining45/41/35 pairs shift toward the new goal without switching winner,
with the rates/CIs in the first table. No unchanged-winner pair moves away
or remains equal. Goal1→goal0 is the same paired comparison in reverse:
d falls toward text0, again without necessarily crossing zero.

This distinguishes **complete insensitivity of the saved relative scores to
the literal goal** from **goal-sensitive scores that fail to cross the
selection boundary**. The former does not describe these traces. For example,
if d0=-2 and d1=-1, requesting text1 improves its relative score by1 nat,
but both requests still dispatch text0. This example illustrates the sign
logic, not an additional measured trace. Persistent winner preference is
observed behaviour; these traces cannot identify its cause. A positive shift
also does not prove semantic understanding or sufficient instruction strength.

One proposed minimal follow-up, **not authorised or run here**, is to move the
existing literal `Direct instruction...` line after the menu, immediately
before `Answer:`, preserving the full prefix, strings, key assignments,
candidate scoring and all other wording. Motivation: distinguish interference
from a menu placed after the instruction from preferences resistant to this
ordering. Compare matched tasks/layouts under the original and moved line,
including both goals and both content orders. If relocation reduces
unchanged-winner pairs and order-induced choice changes, that supports a
contribution from instruction/menu ordering and motivates testing this
interface further. If task-level uncertainty tightly rules out a useful
reduction while the same patterns persist, it weakens this specific ordering
hypothesis and motivates examining candidate/prefix preferences instead.
A wide interval or mixed changes is inconclusive; relocation is not a clean
identification of an attention mechanism. Fix the effect-size criterion and
fresh review before any new calls; do not tune on this spent final. This is
one proposal, not an adopted constraint or an experiment release.

Reproduce without loading models (exclusive output path prevents overwriting):
`UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python scripts/analyze_whole_text_errors.py --config configs/evals/whole-text-errors.yaml`.
For replay after publication, copy that YAML to system scratch and point
`output` to an unused scratch path; compare all fields except the analysis
config digest. Hold-all and the80% criterion remain unchanged. No checkpoint
is nominated for free routing; route and oversight were not presented.

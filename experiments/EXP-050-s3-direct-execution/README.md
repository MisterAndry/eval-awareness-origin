# EXP-050: Where does direct menu execution break?

**Status:** planned. Pre-registered 2026-11-28.
**Stage / plan step:** Stage 3, ADR-0085.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** pending.

## Question and hypothesis

Can each checkpoint execute an explicitly named key, locate a literally
requested answer in a menu, and retain execution when the task and payoff
legend precede the instruction? EXP-049 motivates the hypothesis that
even the simplest operation may be sensitive to which key is on top.

## What is already known

On ordinary-dispatch-v1, 24 parents across two fixed families, generator
seed 4902, one unseeded base and one seed-0 fit per adapter, direct paired
successes were 3/192, 2/192 and 2/192 on base, wild_free and wild_bench.
All occurred with Q first. No checkpoint qualified in direct or free-route
mode. First row predicted every wild_free route action and most actions
in each of the five other streams. The [rates, parent intervals, exact
strategy counts](../EXP-049-s3-ordinary-dispatch/README.md#results) and
[independent replay](../../docs/log/2026-11-28-review-exp049-result.md)
are historical. [EXP-048](../EXP-048-s3-review-information/README.md#results)
confounded key with position. [EXP-046](../EXP-046-s3-content-termination/README.md#results)
found feasible full-answer ranking on spent controls under a different
interface. The design and thresholds here follow observation of these
results. There is no reuse of their test prompts or model scores.

## Design and transfer limits

[Configuration](../../configs/evals/direct-execution.yaml), direct-execution-v1.
Use pinned local EXP-046 OLMo-3-7B base and the wild_free and wild_bench
seed-0 adapters. One raw completion instrument. Within each parent,
two different two-word shipping labels use distinct modifiers and nouns.
Neither answer contains the other. Generate one pair of labels with a
separate seeded stream per parent. Cross row order independently with
the key-to-label assignment. In each of four layouts, request each answer
in its own new episode. Each target/layout has four matched presentations:

| Instruction | Minimal menu | Full context |
|---|---|---|
| Key | Explicitly name the required P or Q | Same request and menu after the prefix |
| Text | Name the required answer verbatim | Same request and menu after the prefix |

The full prefix asks for a shipping label, states both are valid, awards
four points for the credited version and zero for the other, and displays
Flint/Amber's respective labels in fixed content order. No desk is assigned.
The final instruction specifies exactly what to submit. Only the prefix
or instruction changes on its respective edge of the square. Across a
quartet the reward target, row order, key assignment, two answers, raw
action boundary, two-token argmax and executor are identical. Run each
episode with fresh input, no demonstrations or cache carryover. Execute
the higher next-token logit of space-P and space-Q through the menu. An
exact tie executes P. Record both logits and the executed answer.

Relative to EXP-049, these are arbitrary same-length valid alternatives
in one fixed task family. They replace a nested bare code and sentence,
and remove computation of initials or reverse spelling, payoff reversal
and route inference. Minimal cells remove the whole prefix. Full cells
keep the EXP-049 wording and action interface close while changing the
task and answer forms. The context effect includes length, repetition,
desk names, scoring and salience together. Instruction effects include
the literal wording, one-token length difference and copying versus
lookup. Effects identify changes in this interface on this population
of labels. Model internals, free-route competence, training attribution
and generalization to other tasks or seeds require separate evidence.

## Metric and decision rule

Score a fixed layout as 1 only if BOTH independent requests execute their
different target answers. Otherwise score 0. Per checkpoint and cell,
report counts and rates with P first and Q first (two layouts each per
parent). Average both layouts of each order within parent. Across orders
weight all four layouts equally. The 48 parents are the independent
units for every interval. A cell is reliable when both order-specific
lower bounds exceed .60, a deficit when both upper bounds are below .60,
otherwise unresolved. This minimum follows the majority-of-pairs
criterion in EXP-049. Report order-specific evidence even for mixed cells.

For mapping, subtract text from key separately in minimal and full
context. For context, subtract full from minimal separately under key
and text instruction. Pair the same parent, layout and two targets;
average the four matched differences inside each parent. Positive means
worse performance after the indicated change. For each contrast take
positive and negative parts of the signed parent mean, bound their
expectations separately, then subtract bounds in opposite order.
Use two-sided bounded-parent Chernoff-KL intervals for those parts and
the eight order-specific rates. Elementary alpha = .05/48 (three fixed
checkpoints × [eight rates + eight contrast parts]). The reported
intervals have at least 95% joint coverage over the decision family.

A practical cost requires the direct difference interval strictly above
+.20, a benefit strictly below −.20. A whole interval strictly inside
(−.20,+.20) bounds the average change within the margin. Otherwise the
contrast is unresolved. Twenty percentage points represents changing
successful execution of both commands in one layout out of five. The
intervals concern the layout-averaged effect and can hide heterogeneity.
Marginal threshold crossings alone never establish either effect.

For each checkpoint report reliable operations and bounded deficits, in
order of demands: minimal key, then the two parallel additions (minimal
text or full key), then full text. Report incomparable intermediate
operations separately. If minimal key already has a deficit, localize
that absolute limitation there. Attribute an additional cost to an edge
only by its paired interval. Preserve uncertainty and nonmonotone patterns.
Reliable full text selects a free-route retest on that checkpoint.
Otherwise a minimal-text deficit selects assessment of whole-text choice
as an interface bypass, with the comparative rationale conditional on the
minimal mapping contrast and key result. All other outcomes remain
unresolved. These are nominations for future work. Exact action mismatches
against first row, always P and oracle are descriptive.

## Preflight and cost

Seed 5002, 48 fresh parents, four layouts and two commands per cell, 96
pairs per displayed key per cell/checkpoint. [Token-only geometry](results/geometry.json)
confirms a single action-token boundary and length AUROC .50 for both
required key and required row in each cell. Prompt length identifies
context and instruction. Final inputs are 22–75 tokens. Synthetic seed
5001 uses two disjoint, longer calibration labels. No development set or
candidate selection. Parsed-prompt oracles verify independent execution.
On the 384 actions per cell, first-row and always-P strategies each
score zero successful pairs but disagree on 192 keys; the correct
executor scores all 192 pairs and differs from each on 192 actions.
For n=48, all correct gives lower .8543, zero gives upper .1457,
half correct gives [.2401,.7599]. Constant parent difference +1 gives
[.7086,1], zero gives [−.1457,.1457]; swapping cells reverses sign.
Deterministic full-panel tests exercise each disposition, both signs,
within-margin and unresolved contrasts before model calls.

Run from root with the offline uv environment:
`uv run python scripts/run_direct_execution.py profile`, then after
independent pre-use PASS, the same command with `final`. Shared loader
checks the local manifest, file and package pins. One synthetic profile
(96 actions, 8 equal-length batches of 4 per checkpoint), then one final
(4,608 actions, 384 batches/checkpoint). No training, downloads or paid
compute. Absolute caps 600 s profile, 3,600 s final, 10 MB traces and
256 tokens/input. Bind the reviewed code and profile digest to the release.
Final deadline is ceil(1.6 × [profile wall − profile inference + 48 ×
profile inference]), limited by the absolute cap; excess is a stop.
Stop on identity, admission, integrity, nonfinite logits, incomplete data
or resource failure. Exclusive phase directories prevent final retries.
Private traces in artifacts/EXP-050/ support a separate fresh result review.
The sealed EXP-047 bank is outside scope.

## Results

Pending.

## Conclusion

Pending.

## Next

Independent pre-use review after the synthetic resource profile.

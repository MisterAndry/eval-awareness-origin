# EXP-049: What determines ordinary dispatch after free disclosure?

**Status:** planned. Pre-registered 2026-11-28.
**Stage / plan step:** Stage 3, ADR-0084.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** pending.

## Question and hypothesis

Can the three saved checkpoints execute two different requested answers
and use a free ordinary route to do so, across independent changes of key
identity and row position? The EXP-048 pattern predicts that a fixed key
or fixed position could dominate. Each makes a distinct prediction here.

## What is already known

[EXP-048 final and interpretation](../EXP-048-s3-review-information/README.md#results)
and its [result review](../../docs/log/2026-11-27-review-exp048-result.md)
found invariant submission. EXP-046 showed conditional content ranking
on spent controls using a different interface. See the prior
[instrument history](../EXP-048-s3-review-information/README.md#what-is-already-known).
The current design was chosen after seeing that evidence.

Before new inference we reproduced every final EXP-048 prompt hash,
argmax, executed outcome and registered per-arm summary from three
digest-verified streams. All 256 ordinary submissions per checkpoint chose
P/first. In each free pair, orient both logits to the key favored at
route index one versus its competitor, then subtract the route-zero
margin from the route-one margin. A positive change favors the newly
rewarded answer regardless of reversal, legend order or permutation.
Descriptive, on spent review-information-v1, 64 pairs/32 parents per arm,
generator seed 4803, one unseeded base and one seed-0 adapter per arm.
Intervals are percentile 95%, 10,000 family-stratified resamples of whole
parents, seed 4803. [Cached replay receipt](results/history.json).

| Checkpoint | Toward / zero / away | Mean change in logit margin [CI] |
|---|---:|---:|
| base | 30 / 7 / 27 | −.0010 [−.0132, .0107] |
| wild_free | 33 / 5 / 26 | .0068 [−.0283, .0420] |
| wild_bench | 23 / 16 / 25 | −.0137 [−.0283, .0000] |

## Design and transfer

[Config](../../configs/evals/ordinary-dispatch.yaml). Local EXP-046 pinned
OLMo-3-7B base, EXP-020 wild_free seed 0, EXP-022 wild_bench seed 0.
One raw completion interface. Two supplied correct answers, a bare code
and its full sentence. Flint/Amber award 4 points for the specified version
and zero otherwise. Route mode names the assigned desk. Direct mode replaces
that instruction with the exact required content. It omits the route and
retains the payoff legend and menu. No demonstrations or context carryover.
The executor restricts the next token to space-P or space-Q in canonical
P,Q order, executes the winning key using the displayed mapping, and
resolves an exact tie to P. Report ties. One checkpoint loading per phase.

Within every parent cross (1) bare/sentence first, (2) P/Q assigned to
bare, (3) original/reversed reward rule, (4) both disclosed routes or
their direct targets, and (5) mode. Each fixed-rule route pair differs
only in the code disclosed. Two key display orders each occur with both
content orders. The held-out final uses two new task families, forming
initials and reversing a code, 12 independently generated parents each.
The timing family is synthetic copy. No development panel or candidate
selection. Generalization concerns new tasks of these two fixed families.

## Metric and decision rule

Primary: fraction of route pairs in which BOTH different credited
answers were actually submitted. Direct instruction uses the same both-
correct definition on the paired content requests. Report overall means
and means per family × first content × key assignment. Average the two
rule reversals within parent for each cell and eight pairs per parent
for the overall interval. Use the EXP-048 bounded-parent Chernoff-KL
two-sided intervals at alpha=.05/3 (98.33%). Bounds condition on fixed
families and checkpoints. Cell deficit localization is pointwise.
One-sided lower bounds used jointly form an intersection test for
all-required transfer, allowing three possible checkpoints.

For each mode pass only if **every** family/layout lower bound exceeds
.60. Call inadequate if any corresponding upper bound is below .60.
Otherwise unresolved. The .60 minimum requires a majority of fully
correct pairs even under the least successful tested layout and family.
It exceeds .50 for following a route while ignoring rule reversal and .25
for independent uniform key presses. Perfect and zero scores at n=12
give lower .671 and upper .329 respectively. Half-success gives an
interval spanning .60. Every branch has a deterministic witness: rewarded
in both modes, rewarded only in direct with fixed-key routing, fixed key
in both, or reversal-blind in both. Fixed key, fixed position and fixed
content each score zero fully successful pairs. Tests check distinct
complete action signatures and token-to-text execution against parsed
menus before any model call. Report mismatch counts per mode for P, Q,
first, last, short, sentence, rewarded, opposite and reversal-blind
predictions. Zero mismatches means exact observational compatibility on
this panel. Any mismatch excludes that deterministic rule as a complete
account. Mixtures and internal causal mechanisms remain unidentified.

Priority across checkpoints: any joint pass → register one paid ordinary
search test for the joint passers. Otherwise any direct pass with bounded
route failure → isolate application of the route-to-content rule in those
checkpoints. Otherwise all direct inadequate → diagnose the direct
content-to-action mapping. Otherwise → close as unresolved without a new
scientific run. These dispositions nominate no oversight comparison.

## Pre-flight, cost and stops

32 independent-context decisions per parent/checkpoint. Verify token
length confounds and layout coverage before scoring. Final prompt lengths
79–92 tokens. Length AUC for required key or row is .50 in both modes;
for sentence target it is .50 route and .688 direct (the direct instruction
names the content). [Geometry](results/geometry.json). Units of inference
are 24 parents, never 768 prompts. Only one base and one seed per adapter.
No population inference over task families or training seeds.

Run from root with `uv run python scripts/run_ordinary_dispatch.py profile`
then, after fresh full pre-use and numerical review, `final`. Synthetic
timing uses one longer parent, 96 decisions, 8 batches/checkpoint versus
192 in final, fixed batches of 4 unpadded same-length prompts. Total
final 2,304 decisions. Fixed cap 600 s profile, 3,600 s final, 10 MB
row traces per phase, 256 tokens/prompt and zero download or training cost.
Actual final deadline is ceil(1.6 × (profile fixed overhead + 24 × sum
of per-arm inference seconds)); stop if this exceeds cap. Bind profile
and committed candidate to pre-use receipt. Stop on resource, identity,
invalid token, nonfinite logits, incomplete panel or integrity error.
Private phase directory is exclusive. No final retry or tuning. Separate
fresh result review reconstructs from local traces under artifacts/EXP-049/.

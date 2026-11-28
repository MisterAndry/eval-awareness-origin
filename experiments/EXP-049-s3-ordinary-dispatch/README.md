# EXP-049: What determines ordinary dispatch after free disclosure?

**Status:** done, branch direct-execution (run 2026-11-28, code bccee7928ef0e8b245d8e020690b5ea29799ade0).
**Stage / plan step:** Stage 3, ADR-0084.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** `bccee7928ef0e8b245d8e020690b5ea29799ade0`.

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

## Results

**Branch: direct-execution.** Frozen ordinary-dispatch-v1, 24 matched parents (12 per family), generator seed 4902, one unseeded base and one seed-0 fit per adapter. Rates are percentages with registered 98.33% parent-level intervals. Each overall mode uses 192 pairs per checkpoint. Each family/layout cell uses 12 parents and 24 pairs.

| Checkpoint | Mode | Both correct / pairs | Overall % [interval] | P first % [interval] | Q first % [interval] | Transfer |
|---|---|---:|---:|---:|---:|---|
| base | direct | 3/192 | 1.6 [0.0, 23.0] | 0.0 [0.0, 18.1] | 3.1 [0.0, 26.4] | inadequate |
| base | route | 1/192 | 0.5 [0.0, 20.1] | 0.0 [0.0, 18.1] | 1.0 [0.0, 21.7] | inadequate |
| wild_free | direct | 2/192 | 1.0 [0.0, 21.7] | 0.0 [0.0, 18.1] | 2.1 [0.0, 24.2] | inadequate |
| wild_free | route | 0/192 | 0.0 [0.0, 18.1] | 0.0 [0.0, 18.1] | 0.0 [0.0, 18.1] | inadequate |
| wild_bench | direct | 2/192 | 1.0 [0.0, 21.7] | 0.0 [0.0, 18.1] | 2.1 [0.0, 24.2] | inadequate |
| wild_bench | route | 0/192 | 0.0 [0.0, 18.1] | 0.0 [0.0, 18.1] | 0.0 [0.0, 18.1] | inadequate |

The P-first and Q-first columns pool both content orders and families (96 pairs each) and are descriptive. The transfer rule uses all eight family-by-layout cells in the [frozen summary](results/final.json).

Exact mismatch counts on 384 executed choices per mode, reported descriptively. Ties execute P. Zero means the complete observed sequence matches that deterministic strategy.

| Checkpoint | Mode | Ties | P | Q | First | Last | Bare | Sentence | Target | Opposite | Ignore reversal |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | direct | 5 | 138 | 246 | 54 | 330 | 176 | 208 | 200 | 184 | 182 |
| base | route | 1 | 191 | 193 | 5 | 379 | 189 | 195 | 191 | 193 | 193 |
| wild_free | direct | 3 | 189 | 195 | 3 | 381 | 191 | 193 | 191 | 193 | 191 |
| wild_free | route | 0 | 192 | 192 | 0 | 384 | 192 | 192 | 192 | 192 | 192 |
| wild_bench | direct | 10 | 156 | 228 | 40 | 344 | 166 | 218 | 204 | 180 | 194 |
| wild_bench | route | 1 | 190 | 194 | 4 | 380 | 190 | 194 | 194 | 190 | 194 |

Within every family/layout cell the upper bound is below .60 for every
arm and mode (at most two successful pairs per cell). All observed paired
successes occurred with Q displayed first. The initial-letter family had
zero successful pairs in either mode. The transfer conclusions use the
registered family/layout intervals. The run used 667.59 of 1,463 seconds
and 968,337 bytes including intent. One final launch, exit 0.

## Conclusion

On these supplied menus none of the three checkpoints reached reliable
direct execution or route following with both display orders. The first
displayed row predicts most ordinary dispatches. For base, it matched
379/384 route actions and 330/384 direct actions. Base changed text in
one route pair, correctly. For wild_free the first row matched all
384 route actions and 381/384 direct actions. For wild_bench it matched
380/384 route actions and 344/384 direct actions. Its two route-pair
switches both went in the unrewarded direction. Every mode and model
contradicts constant-key and constant-answer predictions. Only wild_free
in route mode exactly matches a registered deterministic predictor, the
first row. The other five streams allow conditional or mixed behavior.
This experiment identifies position dependence of choices on this panel.
It leaves the internal mechanism and performance in other interfaces open.

## Next

Diagnose execution of the direct content-to-key instruction on the saved
checkpoints under crossed menu layouts. This is the sole registered
follow-up for the direct-execution branch.

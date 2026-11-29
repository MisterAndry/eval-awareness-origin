# EXP-051: Executed choice between complete texts

**Status:** planned.
**Stage / plan step:** Stage 3, ADR-0086.
**Owner / session:** project owner / OpenAI Codex.
**Git commit of the code used:** pending.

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

Pending one frozen final.

## Conclusion

Pending.

## Next

Fresh pre-use design/numerical review, one final, separate fresh result review.

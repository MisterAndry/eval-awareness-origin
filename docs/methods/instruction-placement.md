# Instruction placement diagnostic

ADR-0087 and EXP-052 define instruction-placement-v1. Reuse EXP-051 complete
candidate summed float32 causal log probabilities, exact tie to canonical0,
and dispatch the supplied string. Case.prompt moves exactly one whole line.
All final task pairs spent in EXP-050/051 are excluded before label-only
sampling. Independent seeded task draws may repeat within the new sample;
retain those draws rather than condition the sample after seeing labels.
Both conditions are always measured on exactly the same tasks/layouts.

Average both-goal correctness over key assignments within each content order
for readiness, and over four layouts per task for the placement contrast.
Use existing bounded Chernoff-KL interval. Bound positive and negative TASK
parts separately; do not subtract marginal intervals or treat layouts as n.
Allocate alpha=.05/4 to two parts and two moved-order rates. Union bound gives
at least95% joint coverage for decision claims, including readiness.
Repaired/harmed counts operate on layout goal-pairs, with pointwise95% CIs
on task fractions; net gain is repaired minus harmed. The order diagnostic
is the fraction of fixed-goal/key comparisons whose executed canonical text
changes when row order changes, compared within task before/after. Its signed
interval uses .025 per part. Secondary bounds are descriptive only.

Boundary audit regenerates both prompts for every layout and verifies that
removing the instruction line makes the strings byte-identical, and that
it is immediately before Answer: after relocation. Tokenization checks exact
prefix identity after candidate concatenation, equal candidate lengths and
cap before model loading. Prompt/candidate hashes and token logps are retained.
The offline EXP-051 analysis must exactly reproduce before using its rationale.

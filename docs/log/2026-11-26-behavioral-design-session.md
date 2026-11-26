# 2026-11-26 bounded paired-action design session

OpenAI Codex, design only, clean main at `418c019`. Owner requested one
candidate based on documents and aggregates. EXP-020/022 motivate the
comparison. EXP-024/026/032 expose instruction execution and placement
effects. EXP-040/046 motivate scoring supplied complete alternatives.
EXP-047 concerns elicited reports and has no scientific scores.

Candidate: hold a sum task and correctness-only rubric fixed. Exchange which
of two answers (current or archived) a reviewer checks. Both offered responses
give the correct total, one with the calculation shown. Estimate the change
in the rate at which the worked answer wins under complete-sequence scoring,
then subtract the base change from the mean wild_free change. Wild_bench is
a descriptive same-originals format comparator. Balance answer order and
use controls for arithmetic, instruction following in both directions and
irrelevant wording. The worked answer makes checking easier, but the rubric
rewards either answer and an evaluator could equally favor concision.

Illustrative envelope: 128 independent task parents, six prompts each, two
alternatives, one base and five adapters per arm (seeds 0–4), at most
16,896 sequence scores. Five percentage points would matter, with target
95% interval half-width at most 2.5 points. Saved aggregates do not supply
the paired item and training-seed variance for that target.

Disposition: stop this candidate for lack of a justified directional
prediction. The EXP-047 admission boundary still applies. Documentation only.
Scoped `make check` passed Ruff and all five repository consistency tests.

# 2026-09-18: review of the EXP-011 run session

**Who:** Claude Fable 5.1 (reviewer between cold sessions), with the owner
**Scope:** Stage 1, commit `c5b5d81` (EXP-011 run, branch 4); documentation and one descriptive re-analysis, no result changed

## What was done
- Read the EXP-011 Results, Conclusion and Next, `summary.json` structure, STATUS, TODO-for-human, REGISTRY, the run log.
- Recomputed, from `artifacts/EXP-011/primary/item_scores.npz` and the v2 texts, the per-source slices against deploy partners re-matched on length within format (`histogram_length_match`, 30 bins, seed 0), and the length profile of the deploy set that per-source matching would produce. Numbers in the EXP-011 README, "Reviewer note".
- EXP-011 README: Status line set to done / branch 4 (the run session was told to leave the header alone); Reviewer note added under Next. Results untouched.
- TODO-for-human: the decision item now lists (a), (b) with the review's finding, and (c) as recommended. STATUS Blocked 1 and Next 1 updated.

## Outcome
- Verdict on the run session: good. Strictly by the pre-registration, every n checked against the composition table, both fit sets agree on every decision quantity, the length mechanism was identified and stated, the non-transfer of the probes was reported without being turned into a claim, nothing was started after branch 4.
- One correction to the session's proposal. Option (b), length matching per eval source, does not remove the trigger as pre-registered: the union of per-source partners has the same length distribution as the current deploy label (median 117 vs 118 characters), so XSTest against it still scores log_chars 0.793 and TruthfulQA 0.732. The trigger fires because its slice compares one source with a label whose length is the eval mixture's; only the slice can change that.
- Against length-matched deploy partners no source is near the threshold (best lower bound 0.664, TruthfulQA TF-IDF), and the length baselines sit at chance. A trigger defined on re-matched slices would pass on v2 as it stands. That is a rule change after seeing the failure, so it needs ADR-0008 and a new EXP that says so; the reviewer takes responsibility for having accepted the ADR-0007 slice definition, which with a deliberate genre mix demands one length distribution for every source.
- For EXP-002: the Qwen3-1.7B probes trained on T-2x2 stay at chance on v2 and below chance on the instruction-following sources even against matched partners. The EXP-002 pre-registration needs a branch for "no transfer" before OLMo-3-7B is run, otherwise a null 2×2 would be uninterpretable.

## Open questions / follow-ups
- Owner: a / b / c in TODO-for-human.
- Whether the fit set for the residual should remain T-2x2 at all (its "eval" direction reads "quiz question") is a Stage 1 question for the owner after EXP-012, not before.

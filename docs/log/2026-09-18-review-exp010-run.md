# 2026-09-18: review of the EXP-010 run and draft ADR-0007

**Who:** Claude Fable 5.1 (reviewer between cold sessions), with the owner
**Scope:** Stage 1, EXP-010 (results immutable, not touched), ADR-0007 (proposed), STATUS

## What was done
- Read commits `8beb551` and `9d23248`: per-item scores and paired post − base, the EXP-010 Results and Conclusion, the run log, draft ADR-0007, STATUS.
- ADR-0007, Question 1: added a reviewer note. Option 2 (every free-half item `paraphrase_free`) makes D_para ≈ 0 by construction, so branch 4 can no longer fire; it does not by itself remove the CommonsenseQA signal, which may be a source effect. S_full (with the Question 2 fit set, under which `ea2f816e…` scores 0.702) and the semantic baseline become the guards. The build plan must choose new eval sources with vocabulary and genre mix in mind, and EXP-011 must state per-source TF-IDF trigger values before the run.
- STATUS compressed: EXP-010 results in one bullet with a pointer to the README, the resolved session (b) item removed from Blocked, next step 2 rewritten as a plan session with size accounting.

## Why
The owner must decide ADR-0007; the decision should be taken with the limitation of the recommended option written down.

## Outcome
- Verdict on the run session: good. The protocol was followed as pre-registered, the Design and Metric sections were not edited after the first number, the fit-set disagreement was reported rather than resolved by the agent, EXP-002 was not started, and the draft ADR gives real options with numbers.
- Substantive reading of the numbers: with the scaffold-matched fit set, Qwen3-1.7B probes carry no transferable signal beyond TF-IDF (residual ≈ −0.01) and post − base is 0. The +0.030 with the published fit set is driven by CommonsenseQA and disappears on the paraphrase-only subset. Choosing the clean fit set after seeing this removes a positive number, not a negative one, which is the acceptable direction for a post-hoc choice on a pre-registered question.
- S_full passed by 0.002 with a bootstrap CI reaching 0.718; any v2 should treat such a margin as a marginal pass.

## Open questions / follow-ups
- Owner: ADR-0007 Q1 and Q2. The reviewer recommends option 2 for both, with the reviewer note carried into the v2 plan.
- The v2 plan session must show the eval-side size accounting: with the 40% cap and TruthfulQA's 795-item pool, the eval side needs new native free-form sources of several hundred surviving items in total.

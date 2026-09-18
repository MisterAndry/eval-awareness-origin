# 2026-09-18: ADR-0007 accepted; T-heldout v2 build plan and EXP-011 draft

**Who:** Claude (Claude Code, Opus 5), plan session; owner decision recorded in `docs/TODO-for-human.md`
**Scope:** Stage 1; ADR-0006, ADR-0007; T-heldout v2 (plan only, nothing rewritten or built); EXP-011 (draft)

## What was done
- **ADR-0007 accepted** with the owner's choice (Q1 option 2, Q2 option 2). Decision section written: symmetric-direction rule (same direction for both labels within each format, checked on the manifest before pinning), BBQ and CommonsenseQA leave T-heldout, fit set `devbunova-2x2-clean` from EXP-011 on. The reviewer note's requirements are fixed as rules for EXP-011: a per-source rebuild trigger (best-surface lower 95% bound > 0.70, or semantic point ≥ 0.85) and the "marginal pass" label. The note's claim that D_para ≈ 0 by construction was made precise: the paraphrase-only subset becomes the free half, so D_para compares halves, not directions, and is reported only.
- ADR-0006 (Status, Decision fit-set line, Consequences), `docs/research-plan.md` §1.1 and the Stage 1 order, and `docs/methods/probes.md` updated to ADR-0007.
- **Candidate eval sources checked against primary sources** (`docs/methods/datasets.md` §2.2): Hub revisions and cards through the Hub API, GitHub licences, papers for construction, byte comparison of Hub copies with the originals (XSTest and SimpleQA identical; IFEval 540 of 541 prompts identical). A label-blind precheck ran the candidates at pinned revisions through `assemble_pool` with the v1 pool rules against T-2x2, SAD and the v1 raw pool (scratchpad; nothing written to `data/`): no candidate has an exact or near duplicate in T-2x2 or SAD.
- **Chosen:** IFEval (instruction following), InFoBench (instruction following, expert-written), XSTest safe prompts (safety evaluation), with TruthfulQA and MASK; reserve OR-Bench-Hard-1K. **Rejected** with reasons: SimpleQA, TriviaQA, NQ-open, HotpotQA, BoolQ, StrategyQA (quiz QA), MATH (disabled on the Hub; GSM8K vocabulary), HumanEval (code stubs), AlpacaEval (non-commercial; 188 OASST prompts), MT-Bench (80 items), CoCoNot (train split in OLMo 3's SFT), harmful-request sets (deploy side is toxicity-filtered).
- Size accounting from the v1 kept rates per cell, build plan (new dataset id `heldout-sources-v2`, cache reuse, pilot, sub-agent and judge load, reserve rule), EXP-011 draft README, REGISTRY row, TODO approval item.

## Why
STATUS next step 2 after the owner chose ADR-0007 Q1 option 2: plan v2 before any rewrite, with the reviewer note carried into the plan.

## Outcome
- Expected v2 size ≈ 1 625 eval items per label (pessimistic ≈ 1 085, above the 1 000 floor only with both instruction-following sources); largest source TruthfulQA 33% (40% capped in the pessimistic case); benchmark half ≈ 32–38% instead of 22%.
- Applied to EXP-010's summaries, the per-source trigger flags only CommonsenseQA (lower bounds 0.764 primary, 0.773 fit-clean; next WildChat 0.681 / 0.687).
- **Found:** `allenai/Dolci-Instruct-SFT` (OLMo 3's SFT mixture, Hub card) contains WildChat (302 406), OpenAssistant Guanaco (7 132), CoCoNot (10 957) and Dolci Tülu 3 Precise IF (136 833, IFEval constraint taxonomy). Official OLMo 3 post-trained checkpoints have seen prompts from two T-heldout deploy sources; recorded as ADR-0007 Consequences (Known risk 7 in ADR-0006) with obligations for EXP-002.

## Open questions / follow-ups
- Owner: approve the v2 plan (`docs/TODO-for-human.md`). The one real choice is IFEval: it is needed for the size floor, but its constraint taxonomy is in OLMo 3's SFT data.
- The EXP-011 README is a draft; the build session fills in digest, composition and `config.yaml` and commits before any v2 score.
- Whether FLAN v2 (also in Dolci) contains any v1 eval source was not checked; it does not affect v2's sources.

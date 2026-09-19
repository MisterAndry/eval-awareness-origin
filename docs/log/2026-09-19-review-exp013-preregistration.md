# 2026-09-19: review-exp013-preregistration

**Who:** agent (Claude Code, reviewer session, `/review-step`)
**Scope:** review of `b8101ed` (ADR-0010 proposed; EXP-013 pre-registered); EXP-002 extraction checked only

## What was done
- Read the commit: ADR-0010, the EXP-013 README and config, `stage1_rules`, `leave_pair_out`, the changes to `linear.py` and `protocol.py`, STATUS, TODO and the session log.
- **Reproduced in the scratchpad:**
  - `run_leave_pair_out.py --models qwen3-1.7b-base qwen3-1.7b --out <scratchpad>` (CPU, 2 threads, `nice`). The model-free pre-flight matched `preflight.json` exactly; the script stops otherwise. `preflight`, `models` and `model_pairs` equal `lpo-qwen3-1.7b-descriptive.json`: 0.644 / 0.638, residuals +0.082 / +0.075 (surface) and +0.027 / +0.021 (semantic), no signal.
  - EXP-012 `summary.json`: TF-IDF selected (CV 0.968), zero-shot 0.53152; semantic 0.57708. So rule B's condition means AUROC < 0.5515, and rule A's AUROC ≥ 0.65 is binding.
  - Dolci exact overlap from the cached hash sets: Instruct 2 of 3 114 (oasst2 1, WildChat 1, both through the final text); Think-SFT files 0–5: 231 of 473 WildChat items, all through the original (pre-rewrite) text, no final text (159 `paraphrase_free`, 72 `to_benchmark`).
  - Qwen LPO by deploy source (descriptive, from the committed per-fold numbers): WildChat folds are not special on an unexposed model; without them the mean is 0.637 / 0.641.
- `make check` passed before the edits (198 tests); nothing under `data/` or `artifacts/` is tracked beyond READMEs; no user text, benchmark item or endpoint in the diff.
- **Edits:**
  - ADR-0010: the Dolci risk now says "original (pre-rewrite) text"; the BH condition that EXP-013 adds to rule A is recorded as sub-decision (b), with its effect;
  - TODO item for ADR-0010: sub-decision (b) keep / drop, with effects and a recommendation;
  - EXP-013 README: Reviewer note (reproduction, the Dolci hit type and a reporting duty if branch 4 rests on WildChat folds of the Think chain, BH, the plan session's Qwen scores, best of ten);
  - AGENTS.md §5 and an ADR-0009 addendum: a plan session reads no score of the models under test; other models' stored scores are allowed when an owner option needs them;
  - STATUS: Dolci wording, the blocked item, a stale "no OLMo activation exists yet".

## Why
`/review-step` on the plan session's report; the session asked the reviewer to judge its reading of Qwen scores.

## Outcome
- **Verdict: good.** The rule is quoted verbatim and operationalised in tested code that reads stored summaries. The pre-flight shows every branch can fire and none fires by construction. The six items of EXP-012 Next are covered. Every number I recomputed matched exactly.
- Gaps, now fixed or sent to the owner:
  - the BH condition in rule A changes a Stage 1 threshold without an ADR (AGENTS.md §8). It is now sub-decision (b) of ADR-0010, recommended keep;
  - "trained on the exact text" of WildChat items overstated the exposure: the hits are upstream prompts; the test texts are rewrites;
  - the plan-session rule conflicted with the owner-decision rule. The session followed the owner-decision rule, which was right, and the rule is now explicit.
- Not a repeat of an earlier review's correction.
- Not checked: `exposure.py` streaming over the 156 Think files (only its tests and the exact counts); the cross-set additions (`pair_tests`, `direction_cosines`, compact summary) beyond their tests and the session's reported smoke; the secondary-run cost.
- EXP-002 loop (PID 46679) alive at 18:07, downloading `olmo3-7b-think-sft`.

## Open questions / follow-ups
- Owner: ADR-0010 (a) accept / reject, (b) keep / drop.
- If branch 4 fires only in Think checkpoints, the WildChat-free point mean decides how the Conclusion reads it (Reviewer note 2).

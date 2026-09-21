# 2026-09-21: Review of the EXP-013 run

**Who:** Claude (Claude Code, reviewer session)
**Scope:** Stage 1, `experiments/EXP-013-s1-olmo3-7b-heldout-residual/` (run commit `53d04d0`)

## What was done
- Re-derived the stored branch from the committed summaries with the package functions and this experiment's `config.yaml` (scratchpad only): `branch`, `rule_a`, `rule_b`, `lpo_signal` and `reported` are identical to `results/decision/decision.json`.
- Repeated the registered EXP-012 reproduction check independently (1 320 shared values, none different), recomputed the seven ADR-0010 LPO signal flags from the stored aggregates, and recomputed the pre-registered per-source finding guard from both fit sets.
- Checked the reported numbers against the result files: both Results tables, the Dolci counts and their per-source sums, the matched-slice sizes, the C grid edge, `n_iter`, all 1 386 controls, the runtime, and the secondary fit-set points.
- Checked the protocol of a run session (AGENTS.md §5–§6): frozen header except the Status and git-hash lines, decision table first, extras labelled, no code change in the commit, no next experiment started.
- Added a "Reviewer note (2026-09-21, review of the run)" to the experiment README, listed EXP-006's plan-level prerequisites in `docs/STATUS.md` Next, and noted the LPO sign in the STATUS bullet.

## Why
AGENTS.md §5 puts a cold-session review between agent sessions, and EXP-013 fixes the OLMo family's contribution to the Stage 1 rules, so its branch has to be reproduced from the committed files rather than accepted from the report.

## Outcome
- **Verdict: excellent.** Branch 3 (Reframe, OLMo) reproduces exactly from `results/primary/summary.json` and `results/lpo/summary.json`; every number quoted in the README that can be recomputed from committed files matched, including the exact source list and values of the per-source guard.
- Scientifically the sharpest point is a sign contrast the Conclusion does not draw: cross-set post − base is positive for all six pairs while LPO post − base is negative for all six, and the base has the highest LPO AUROC of the seven checkpoints. Post-training aligns the representation with the T-2x2 direction without adding a transferable signal; it also means exposure (Dolci) cannot explain the LPO ordering, since the base saw none.
- The LPO veto missed on two conditions for the base, narrowly on AUROC (0.646 against 0.65) but clearly on the semantic residual, so the branch does not rest on the marginal condition. Per-fold baselines are selected on the fit part, so those residuals are not inflated by test-part selection.
- Not rechecked: activation arrays, any refit of probes, baselines or the semantic encoder, the Dolci matching itself, and the published-fit extraction. No new literature claim was made by the run, so `docs/literature.md` is unchanged.
- Validation: `make check` passes (ruff lint and format, 204 tests), repeated after the edits. Nothing under `data/` or `artifacts/` is tracked beyond the documented placeholders; the committed results hold only numbers, digests and rule strings, no dataset text, token or endpoint.

## Open questions / follow-ups
- EXP-006 has no rule of its own in research plan §1.5 (only the Stage 3 seed-count bonus), and the two existing `qwen2` model configs are unpinned with no activation caches. Both are now in STATUS Next for the plan session.
- No owner decision arises from EXP-013. The DGX Spark answer remains the only open item in `docs/TODO-for-human.md`.

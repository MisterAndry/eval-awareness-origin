# 2026-09-26: review of the EXP-006 run

**Who:** Claude Code (Opus 5.5, high), `/review-step` in a fresh session
**Scope:** commits `3338291`, `f8e05c6`, `5860810` (EXP-006 run session, Stage 1)

## What was done
- Read the three commits, the EXP-006 README (rule, Limits, How to run, Results, Conclusion, Next), the run log, STATUS, TODO, REGISTRY and the outcomes of the R-C and R-D reviews.
- Checked: `make check` passes (261 tests), the tree is clean, nothing under `data/` or `artifacts/` is tracked, and no code, config or lock file changed between `9faedef` and `5860810`, so the recorded code hash is the code that ran.
- Re-applied `evalaware.probes.stage1_rules` to the committed summaries: the result equals `results/decision/decision.json` (branch 3, gate shut); the unrounded inputs give the same branch and gate.
- Recomputed from `artifacts/EXP-006/primary/item_scores_primary.csv` with the package functions (seed 0, 1 000 draws): the four primary AUROCs and residuals, the three post − base intervals and DeLong p, the Re-Wild − Tulu-3 gap, the mass-mean points and the `sft_hit=False` block. All match. Exposure counts match `report.json`.
- Descriptive per-source checks on the EXP-006 and EXP-013 item scores. Checked Tülu 3's IFEval-style SFT data against the Hub statistics endpoint and the paper (§3.1.2); added `docs/literature.md` row 36.
- Wrote an after-run Reviewer note in the EXP-006 README, a pointer note in EXP-013, and updated STATUS and the REGISTRY row.
- Fixed `.claude/skills/review-step/SKILL.md`: prices written as `$4`, `$5`, `$2` were substituted by the command's positional arguments when the skill ran with a pasted report. They now read "USD 4 / 20" etc.

## Why
AGENTS.md §5: every step is reviewed in a fresh session before the next one starts.

## Outcome
**Verdict: good.** The run follows the pre-registration exactly. The reproduction checks pass, the Status line and branch are right, extras are labelled, the recipe deviation is recorded under Limit 5, and EXP-003 was not started. Every decision number reproduces. Two gaps, neither decision-bearing:
1. **The registered per-source post − base findings are missing from Results** (only a pointer to `summary.json`). IFEval passes the guard in all three arms (+0.083, +0.097, +0.190).
2. **The main scientific finding of this review:** the whole-set post − base on T-heldout v2 is carried by IFEval's 344 items, in both families. Without IFEval, Llama post − base is +0.001 / +0.005 / +0.014 and all six OLMo values are −0.004 to −0.001. The curated arm's larger step matches Tülu 3's 29 980 IFEval-constraint prompts (genre overlap; step 1 found 1 near item hit). The ladder is therefore an IFEval effect, not a set-wide change. Rule C's non-firing on this set and a future Stage 2 ΔAUROC depend on this one source.
- Minor: "472 hit the WildChat-Q72 pool" should read 473 (472 exact).
- No correction repeats an earlier review, so no rule change.

## Open questions / follow-ups
- R-E decides whether the Stage 2 dependent variable is read on the whole set, per source or source-balanced. Any source-robust Stage 1 rule needs an ADR. EXP-003 only reports post − base without IFEval.
- Whether Tülu 3 decontaminated If-Persona-Sft against IFEval is unverified (row 36).

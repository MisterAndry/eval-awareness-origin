# 2026-09-26: review-adr-0014-adoption

**Who:** Claude Code (Opus 5.5, xhigh), `/review-step`
**Scope:** step review of `29c29e1` (ADR-0014 accepted, plan and method edits) and of the unreviewed workflow commit `d51bb6d` (review skill model table)

## What was done
- **Commits read.** `d51bb6d` changes only the review skill's model table and the Stage 1 decision review's independence note: Fable 5.1 is not on the owner's plan, so the independent Stage-level review goes to Codex. It changes no rule, number or experiment. `29c29e1` is the adoption session.
- **Claims checked against the files:**
  - The owner's ticks, (a) = 1 and (b) = 1, are committed, and ADR-0014 records them under Decision. Every quoted clause in "Superseded clauses" occurs verbatim in ADR-0002, ADR-0006 or ADR-0012.
  - Research plan §1.5 and §8 are byte-identical to `d51bb6d`. No numeric token is removed from §§2.2–3.4 (own tokenizer in the scratchpad). §1.4, the preamble notices and the stage map changed as the log says.
  - **Scorer archive (plan §1.4).** The fit set of EXP-013, EXP-006 and EXP-003 is `devbunova-2x2-clean`, all 5 733 rows (configs; EXP-013 `results/primary/summary.json` `fit.n`). The C of every cell is stored in the summaries. The "train+dev" fit of the old §1.4 would indeed be a different scorer.
  - No text still calls for a fixed reference classifier except the historical ADR clauses that the table supersedes.
- **Descriptive check** (`load("heldout-sources-v2")`, version `5de33831`, n = 3 114): the format is balanced within each label, 625 benchmark and 932 free per label.
- **Edits:**
  - `methods/sft-recipe.md` "Calibration of intervention strength" still said "below 50% all later effects are called lower bounds (ADR-0002)". That is the reading ADR-0014 withdrew. It now names the common metric, R-E and the intervention-strength limitation.
  - `methods/stats.md` Power: added that EXP-006's gate stayed shut and that five seeds is a historical default; R-E sets seed power.
  - ADR-0014: a reviewer addendum on the role of the T-heldout AUROC among the candidates (below).
  - ADR-0012 Status line: a missing final period.
  - STATUS: Next step 1 is the full review before R-E, which the owner may skip. Next also points to the new addendum. Known gaps now say that the 131 GB of activation caches are the archive's only exact input and have no recorded off-machine copy.

## Why
The owner asked for the step review of the ADR-0014 adoption. The previous review (`4551708`) asked this reviewer to say whether a full review is due before R-E.

## Outcome
**Verdict: good.**
- The decision is recorded as the owner gave it, the superseded clauses are exact, and the Stage 1 texts and thresholds are untouched.
- The scorer-archive description is correct and honest about what the scorers are not.
- The session left nothing for the owner that was not theirs to decide.
- Two misses keep it from excellent:
  - **Consistency miss.** Consequence 1 (plan consistency) did not reach `methods/sft-recipe.md`, which still carried the withdrawn lower-bounds rule, or `methods/stats.md`, which still called five seeds the default without the new caveat. Fixed here.
  - **Candidate role.** The adoption lists the zero-shot T-heldout AUROC as a candidate endpoint of a *format-sensitivity* pilot. On T-heldout v2 a score that depends on format alone has AUROC exactly 0.5, because each label has 625 benchmark and 932 free items. The AUROC can be a secondary measure of format-independent signal, but not the response to a format manipulation. Recorded as a descriptive, non-decision-bearing reviewer addendum in ADR-0014. R-E states each candidate's role; no endpoint is chosen here.

**Checked:** the claims above. **Not checked:** the "13 of 17" LPO count (verified by `4551708`) and the rendering of the mermaid stage map (its syntax matches the other nodes).

**Review independence.** The model table asks for Codex when a Stage-level ADR written by Opus 5.5 is reviewed. This review ran on Opus 5.5, the author's model family, so it is not independent. The Stage 1 decision (`beeecf3`), its review (`4551708`) and this adoption were all written and reviewed by Opus 5.5.

Full review: due (Stage gate: the next session, R-E, is a Stage-level design ADR, and no full review is dated after the Stage 1 decision gate `beeecf3`; 3/12 step reviews since `9710acb`). `9710acb` was scoped to the Stage 1 gate and the Stage 2 prerequisites, so the new review can be narrow: `9710acb..HEAD` plus R-E's prerequisites, by Codex. Since the trigger is a Stage gate, R-E waits for that review or for the owner's decision to skip it.

## Open questions / follow-ups
- Serialising fitted scorer objects is still undecided; see STATUS Known gaps. If the owner frees disk, `artifacts/activations/` should not be deleted before that is decided.
- The ADR-0006 Reframe gloss ("probes learn corpus/format but nothing transferable → H-format supported") predates ADR-0012 R1(a). The operative reading is research plan §1.5(B) and ADR-0014's "How Reframe is read", so the gloss was left unedited. The full review may decide whether a pointer is needed.

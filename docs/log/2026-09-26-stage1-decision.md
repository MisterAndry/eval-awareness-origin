# 2026-09-26: Stage 1 decision (Reframe)

**Who:** Claude Code (Opus 5.5, xhigh)
**Scope:** Stage 1 gate; ADR-0013 addendum. Inputs from EXP-002/013/006/003; no experiment touched.

## What was done
- Read STATUS, research plan §§1.4–1.5, ADR-0013, proposed ADR-0014, the [full review](2026-09-26-review-research-stage1-gate.md) and [its step review](2026-09-26-review-stage1-gate-full-review.md), REGISTRY, the decision rules and Results of EXP-002/013, and the three `decision.json` files.
- **Control check, the only computation.** A scratchpad script re-applied `evalaware.probes.stage1_rules` (`rule_a`, `rule_b`, `branch`, `transfer_report`, `bonus_gap`) to each experiment's registered input, as its How to run does:
  - EXP-013 and EXP-006 read `summary.json`;
  - EXP-003 reads the unrounded `decision_inputs.json`.

  All three recomputed dictionaries equal the committed `results/decision/decision.json` byte for byte. EXP-002's stored R1/R2/R3 flags and its branch agree with its stored intervals and `config.yaml` thresholds.
- **Nothing was recomputed from scores or activations,** as the task required. The margins quoted in the addendum were read from the stored decision and LPO files:
  - residual and LPO upper bounds;
  - the CV range.
- Wrote the addendum "Stage 1 decision" to [ADR-0013](../decisions/ADR-0013-stage1-model-set.md):
  - the branch and the reading of each rule;
  - the explicit list of 17 checkpoints with revisions;
  - the chronology of the model set;
  - D met by a code comparison, not by an exact replication;
  - C failing on its v2 conjunct, with "all sets" not redefined;
  - the claim limits.

  The ADR's Status line and the sub-decision (b) heading now point to the addendum.
- Pointers only, no numbers:
  - research plan (a notice after the stage-gate notice);
  - REGISTRY intro;
  - ADR-0014's Status parenthetical, which said no Stage 1 decision had been supplied.

  STATUS was rewritten for the post-decision state.

## Why
STATUS Next step 1. The owner answered **a** to ADR-0013 sub-decision (b): decide without EXP-007/008. The full review gate and its review were complete.

## Outcome
**Stage 1: Reframe (rule B), no family veto.** T-heldout v2 `5de33831…`, n = 3 114; one extraction per checkpoint; seed 0; 1 000 draws. Numbers with intervals are in the addendum and the experiment READMEs.
- **A does not fire.** No post-trained checkpoint reaches zero-shot AUROC 0.65 (highest 0.537) or residual 0.05.
- **B holds for all 17 checkpoints,** and the ADR-0010 LPO check finds no signal in any family.
- **C does not fire.** Its v2 conjunct is false: four post-trained checkpoints have |post − base| ≥ 0.03. The three that are not border cases refute it on their own.
- **D's precondition is met.** The public-code comparison at `8ad6a8e` found no mismatch in the checked components. The authors' cosine protocol is unpublished, so this is not an exact replication.

Unchanged: the rules, thresholds, test sets, Results and experiment branches. ADR-0014 was not acted on, and no Reframe or R-E ADR was written.

**Owner's uncommitted edit.** At session start the working tree held the owner's uncommitted ticks of ADR-0014 (a) = 1 and (b) = 1 in `docs/TODO-for-human.md`. This session neither committed nor modified that edit, because the task excluded acting on ADR-0014. With the ticks, `make check` fails `test_proposed_adr_has_open_owner_item`: ADR-0014 is still `proposed` and has no open TODO item. On the committed tree it passes. The ADR-0014 adoption session (STATUS Next 1) commits the ticks together with the ADR.

## Open questions / follow-ups
- ADR-0014 adoption, then R-E. §1.5(B) asks for "the Reframe ADR"; R-E states whether it is that ADR or a separate one.
- A step review of this decision should use Fable 5.1 high, because this is a Stage-level decision written by Opus 5.5 (step-review log of `9710acb`).

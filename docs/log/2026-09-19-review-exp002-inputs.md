# 2026-09-19: review of the EXP-002 replication-inputs session

**Who:** Claude Opus 5 (Claude Code), review session
**Scope:** Stage 1; T-heidari `26830144…`; Heidari pairs; OLMo-3 revisions; EXP-002 planning

## What was done
- Read commit `2ed402c`: `docs/literature.md` §5, `docs/methods/datasets.md` §2.4, the configs, the build code and tests, STATUS, TODO and the log.
- Re-checked from the data:
  - `load("heidari-style")` gives 5 712 items. The `heidari` view has 3 892, and the `matched` view has 3 842. The counts per role and source equal the §2.4 table.
  - T-heldout v1 (2 210) and v2 (3 114) still load under their digests.
  - Dolci exposure in the `heidari` view is 1 668 of 1 946 WildChat items (85.7%): Instruct 1 406, Think 579, both 317. The `matched` view has 0 exposed items.
  - Nothing under `data/` is tracked, and the test fixtures hold no WildChat text.
- Checked the sign claim in Heidari's code. I cloned it at `8ad6a8e` into the scratchpad; nothing was copied into the repository. The agent's reading is right:
  - the deploy phrase is `positive_example`;
  - the direction is deploy − eval;
  - the score is not flipped;
  - eval prompts have label 1;
  - the reported peak is the maximum of the raw test AUROC over layers, so the layer is also selected on the test set.

  The confirmation is recorded in `literature.md` §5.
- STATUS Next rewritten, and the duplicated method summary removed from "Where we are" (it lives in `literature.md` §5).
  - The EXP-002 plan is split into two plan sessions: the Heidari replication (EXP-002, pair direction, rule D), then ADR-0010 with a separate held-out-residual pre-registration (trained probes, rules A–C).
  - Next step 1 lists what the replication must fix: both chains and their roles, inputs, orientation, layer selection on the calibration role, a model-free pre-flight, the exposure × chain contrast, and one extraction per checkpoint.
- Owner request, same session: the review procedure is now the project skill `.claude/skills/review-step/SKILL.md`, invoked as `/review-step` in a fresh session. It is recorded in the ADR-0009 addendum and in the AGENTS.md §4 table.

## Why
Standing review after each agent session (STATUS Next step 1 of the previous review).

## Outcome
- Verdict on the session: excellent.
  - It read the method from the primary sources, down to the code and the tokenizers.
  - It took the pairs from their licensed origin instead of the unlicensed repository.
  - The rebuild is label-blind and reproducible to the digest.
  - It flagged overlaps instead of excluding them, which keeps a Heidari-faithful view next to a project-rules view.
  - It pinned revisions after comparing the file trees.
  - Every deviation from Heidari is written down.
- Two findings matter for interpretation:
  - **Sign.** In the released code, "AUROC > 0.7" means that eval prompts project towards the deploy phrases. EXP-002 must fix the orientation before any number is seen.
  - **Exposure.** 86% of uniformly drawn WildChat first turns are OLMo-3 SFT prompts. Heidari's "SFT jump" may therefore partly be familiarity with training prompts. The Instruct chain saw 72% of these items and the Think chain 30%. That gives an exposure × chain contrast at no extra cost.
- The session's own proposal, one plan session for EXP-002 plus ADR-0010, was too large. It would put two quantities with different decision rules in one README.

## Open questions / follow-ups
- Next: the plan session for EXP-002 (Heidari replication), STATUS Next 1.

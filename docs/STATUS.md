# STATUS: read this first

_Last updated: 2026-09-20 (review of EXP-002 completion; ADR-0010 adoption must precede the EXP-013 run)._

## Where we are

- Shared agent instructions are in `AGENTS.md`; Codex cold-session reviews use the local, gitignored `$review-step` skill (ADR-0009 portability addendum; `docs/log/2026-09-20-codex-workflow.md`).
- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B:** T-2x2 probes score 0.45–0.54 on v2 in the primary cell, and no cell reaches 0.65 (EXP-012 README). After the owner's (b), ADR-0010 proposes a leave-pair-out quantity trained within v2 that can only turn a Reframe into "instrument failure"; on Qwen3-1.7B it shows no signal (descriptive, EXP-013 README).
- **EXP-013 is pre-registered** (`experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md`): the ADR-0006 residual of the seven OLMo checkpoints on v2 (rules A–C, BH over six post − base looks), the ADR-0010 check, a Dolci exact and near-duplicate check of both labels, per-source post − base with DeLong and BH. It reuses EXP-002's caches plus a 7 h extraction of the published T-2x2. Dolci-Think-SFT-7B files 0–5 hold the original (pre-rewrite) text of 231 of v2's 473 WildChat items; no final v2 text (EXP-013 Reviewer note 2).
- **EXP-002** (`experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md`): the completion review reproduced the decision quantities and layer sensitivity. The after-run Reviewer note qualifies the base sign reversal and the limits of the public-code comparison; the comparison requirement is satisfied.
- **Dolci exposure:** 86% of uniformly drawn WildChat first turns (T-heidari `heidari` view) are exact Dolci SFT user turns (72% Instruct, 30% Think). OLMo 3's SFT data also hold OASST-derived prompts, CoCoNot and IFEval-style constraints (ADR-0007 Consequences).
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.
2. ADR-0010: (a) accept / reject; (b) keep / drop the BH condition in rule A. EXP-013's leave-pair-out steps, branch 4 and its rule A depend on it.

## Next step (Stage 1, in this order; one task per session)

1. **Owner:** answer both ADR-0010 items in `docs/TODO-for-human.md` (accept/reject the ADR; keep/drop rule A's BH condition).
2. **Plan session: apply the owner's ADR-0010 answers**, before reading EXP-013 scores. Update the ADR and affected plan pointers; verify the executable branch agrees with both answers (especially drop-BH: the current CLI still requires BH). See EXP-013's 2026-09-20 Reviewer note. Record that EXP-002 was already known when adoption occurred.
3. **Run session: EXP-013**, only after step 2. Recheck dataset loading/digests and all pinned caches; the review could not reload T-2x2 under restricted Hub access. The published-fit caches remain an extraction step in its How to run. EXP-002's comparison is complete; no run-session code changes.
4. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- C = 0.01, the lower edge of the pinned grid, is selected in most cells (EXP-012: 54 and 56 of 58; EXP-013 LPO on Qwen: 15 of 15). `n_iter` is recorded per cell from EXP-013 on.
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude, by id and `text_hash`, every SAD deploy item and every deploy item of T-heldout v1 and v2 and of T-heidari (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/` and `heidari-style/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- Dolci checks are exact-match only; near duplicates of Dolci prompts are unchecked (T-heldout v2, T-heidari).
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18. T-heidari is regenerable (`datasets.md` §2.4).

## In progress

- None.

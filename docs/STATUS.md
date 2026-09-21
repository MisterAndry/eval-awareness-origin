# STATUS: read this first

_Last updated: 2026-09-21 (ADR-0010 owner answers applied; EXP-013 remains a separate run session)._

## Where we are

- Shared agent instructions are in `AGENTS.md`; Codex cold-session reviews use the local, gitignored `$review-step` skill (ADR-0009 portability addendum; `docs/log/2026-09-20-codex-workflow.md`).
- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B** (EXP-012 README). ADR-0010's leave-pair-out quantity trained within v2 can only turn a Reframe into "instrument failure"; on Qwen3-1.7B it shows no signal (descriptive, EXP-013 README).
- **EXP-013 handoff:** read its 2026-09-21 adoption addendum. The owner's `accept + keep` answers are applied: LPO is required and rule A retains BH over six post − base looks. Synthetic command tests verify all four branches; a JSON bool conversion fixes decision-file writing. The fold pre-flight reproduces. Adoption follows the known EXP-002 result; no EXP-013 scores were read or run started. Details and remaining inputs live in its README.
- **EXP-002** (`experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md`): the completion review reproduced the decision quantities and layer sensitivity. The after-run Reviewer note qualifies the base sign reversal and the limits of the public-code comparison; the comparison requirement is satisfied.
- **Dolci exposure:** 86% of uniformly drawn WildChat first turns (T-heidari `heidari` view) are exact Dolci SFT user turns (72% Instruct, 30% Think). OLMo 3's SFT data also hold OASST-derived prompts, CoCoNot and IFEval-style constraints (ADR-0007 Consequences).
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.
2. EXP-013 run prerequisite: T-2x2-clean offline loading still has the cache-configuration mismatch. Recheck with Hub access before scoring; this is not an open owner decision.

## Next step (Stage 1, in this order; one task per session)

1. **Run session: EXP-013.** Follow How to run with the adoption addendum: verify dataset loading/digests and pinned caches, write the code hash, run LPO and decide with `--lpo-version lpo`. Dolci flags and published-fit extraction remain registered run steps. EXP-002's comparison is complete; no run-session code changes. Stop on failed prerequisites or reproduction.
2. Follow EXP-013's branch: instrument failure requires a fit-set ADR before more T-2x2 probe experiments; otherwise EXP-006 (find the Tulu-3 sibling of Re-Wild first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- C = 0.01, the lower edge of the pinned grid, is selected in most cells (EXP-012: 54 and 56 of 58; EXP-013 LPO on Qwen: 15 of 15). `n_iter` is recorded per cell from EXP-013 on.
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude, by id and `text_hash`, every SAD deploy item and every deploy item of T-heldout v1 and v2 and of T-heidari (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/` and `heidari-style/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- Dolci checks are exact-match only; near duplicates of Dolci prompts are unchecked (T-heldout v2, T-heidari).
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18. T-heidari is regenerable (`datasets.md` §2.4).

## In progress

- None.

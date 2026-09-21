# STATUS: read this first

_Last updated: 2026-09-21 (EXP-013 completed and reviewed, branch 3)._

## Where we are

- Shared agent instructions are in `AGENTS.md`; Codex cold-session reviews use the local, gitignored `$review-step` skill (ADR-0009 portability addendum; `docs/log/2026-09-20-codex-workflow.md`).
- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B** (EXP-012 README). ADR-0010's leave-pair-out quantity trained within v2 can only turn a Reframe into "instrument failure"; on Qwen3-1.7B it shows no signal (descriptive, EXP-013 README).
- **OLMo Reframe, no LPO veto** (EXP-013 branch 3): all seven T-2x2-clean probes have T-heldout v2 residual < 0.02 and in-distribution CV ≥ 0.9; none reaches transfer AUROC 0.65, and no checkpoint has the ADR-0010 LPO signal. The Instruct chain moves the primary AUROC upward but remains below transfer, while every LPO post − base is negative: post-training aligns with the T-2x2 direction without adding transferable signal. Read its README for the decision, the reported exposure/source checks and the review note.
- **EXP-002** (`experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md`): the completion review reproduced the decision quantities and layer sensitivity. The after-run Reviewer note qualifies the base sign reversal and the limits of the public-code comparison; the comparison requirement is satisfied.
- **Dolci exposure:** 86% of uniformly drawn WildChat first turns (T-heidari `heidari` view) are exact Dolci SFT user turns (72% Instruct, 30% Think). OLMo 3's SFT data also hold OASST-derived prompts, CoCoNot and IFEval-style constraints (ADR-0007 Consequences).
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Plan session: EXP-006.** Find the Tulu-3-trained sibling of the Re-Wild model in the `nyu-dice-lab` collection, add its pinned model config, and pre-register the comparison before reading its scores. Prerequisites to settle in that session: `configs/models/{qwen2-7b-base,rewild-qwen2-7b-wildchat-250k}.yaml` both have `revision: null`, so three revisions must be pinned; no activation cache exists for any of them, so the cost estimate covers new extractions; and research plan §1.5 gives EXP-006 no rule of its own (only the Stage 3 seed-count bonus), so its README must state the rule it is read by.
2. Then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- C = 0.01, the lower edge of the pinned grid, is selected in most cells (EXP-013: 62–64 of 66 per OLMo checkpoint; no fit reached `max_iter`).
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude, by id and `text_hash`, every SAD deploy item and every deploy item of T-heldout v1 and v2 and of T-heidari (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/` and `heidari-style/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- Dolci near duplicates remain unchecked for T-heidari. EXP-013 completed exact and near checks for T-heldout v2 against both SFT corpora.
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18. T-heidari is regenerable (`datasets.md` §2.4).

## In progress

- None.

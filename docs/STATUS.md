# STATUS: read this first

_Last updated: 2026-09-19 (review of the EXP-012 run: T-heldout v2 validated; EXP-002 inputs listed; owner decision on "no transfer")._

## Where we are

- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B:** T-2x2 probes score 0.45–0.54 on v2 in the primary cell, and no cell reaches 0.65. They rank IFEval, InFoBench and MASK below chance even on length-matched slices. The per-source sign of post − base flips with the fit set (EXP-012 README).
- **Dolci risk (ADR-0007 Consequences):** OLMo 3's SFT data holds WildChat and OASST-derived prompts, CoCoNot train and IFEval-style constraints. EXP-002 checks overlap for both labels and reports post − base per source; Arena is the deploy source Dolci barely touched.
- **EXP-002 inputs missing** (EXP-012 Reviewer note 2):
  - the Heidari replication data (`load_heidari_style` raises `NotImplementedError`; Heidari's direction comes from 16 contrastive pairs);
  - pinned OLMo-3 revisions.
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. How EXP-002 treats "no transfer": (a) or (b).
2. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Build session: EXP-002 replication inputs.** No probe on any test set.
   - Read Heidari et al. and their code as primary sources. Record in `docs/literature.md`, with verification status: what the direction is fit on, the test prompts, the layer and position, the per-stage metric, and which numbers are figure-only.
   - Then either build T-heidari (`load_heidari_style` per `configs/datasets/heidari-style.yaml`, with tests and a manifest digest) or record why Heidari's released data replace it.
   - Pin `revision` in all seven OLMo-3 model configs.
2. **Plan session: pre-register EXP-002.** It covers the six items in EXP-012 Next, plus the Heidari half and rule (D). If the owner chose (b), it also drafts ADR-0010.
3. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but never called; EXP-002 must use them. `n_iter_` is not recorded per cell (EXP-009 hit `max_iter`).
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude by id and `text_hash` every SAD deploy item and every T-heldout deploy item of v1 and v2 (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18.

## In progress

(nothing)

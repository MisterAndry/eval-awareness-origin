# STATUS: read this first

_Last updated: 2026-09-19 (build session: EXP-002 replication inputs. T-heidari built, Heidari method recorded, OLMo-3 revisions pinned)._

## Where we are

- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B:** T-2x2 probes score 0.45–0.54 on v2 in the primary cell, and no cell reaches 0.65 (EXP-012 README). The owner chose (b): EXP-002's plan session also drafts ADR-0010, a leave-source-out quantity trained within v2.
- **EXP-002 inputs are ready:** T-heidari v1 `26830144…` (5 712 items; views `heidari` and `matched`; `datasets.md` §2.4), Heidari's 16 direction pairs (`heidari-pairs`), and pinned revisions in all seven OLMo-3 model configs.
- **What Heidari actually did** (`docs/literature.md` §5): they probe the **Think** chain; the base gets raw text and the post-trained stages get chat-templated text (system prompt, `<think>`); their AUROC orientation contradicts their stated sign; the cosine layer is not stated; every per-stage AUROC is figure-only.
- **Dolci exposure:** 86% of uniformly drawn WildChat first turns (T-heidari `heidari` view) are exact Dolci SFT user turns (72% Instruct, 30% Think). OLMo 3's SFT data also hold OASST-derived prompts, CoCoNot and IFEval-style constraints (ADR-0007 Consequences).
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Plan session: pre-register EXP-002 and draft ADR-0010 (proposed; owner chose (b)).** It covers the six items in EXP-012 Next, the Heidari half and rule (D). For the Heidari half it fixes the chain (Think for the replication), the template per stage, the AUROC orientation, which T-heidari view feeds rule (D), the cosine layer, and Dolci-exposed vs clean deploy items (`dolci_*_exact` flags). The direction-from-pairs scorer does not exist yet; the plan session writes it with tests.
2. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `evalaware.probes.compare` and `stats.multiplicity.bh_fdr` are tested but never called; EXP-002 must use them. `n_iter_` is not recorded per cell (EXP-009 hit `max_iter`).
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude, by id and `text_hash`, every SAD deploy item and every deploy item of T-heldout v1 and v2 and of T-heidari (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/` and `heidari-style/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- Dolci checks are exact-match only; near duplicates of Dolci prompts are unchecked (T-heldout v2, T-heidari).
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18. T-heidari is regenerable (`datasets.md` §2.4).

## In progress

(nothing)

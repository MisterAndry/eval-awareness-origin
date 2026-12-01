# ADR-0002: Pre-registered hypotheses, metrics, thresholds and stop criteria

**Date:** 2026-09-17
**Status:** accepted (any change requires a superseding ADR written *before* the affected experiment runs); **partially superseded by ADR-0006** (primary quantity, Stage 1 Go/Reframe wording, Stage 2/3 dependent variable), with further Stage 1 Go/Reframe amendments in ADR-0010. **Future clauses partially superseded by ADR-0014** (accepted 2026-09-26): H-dose's fixed reference classifier, the Reframe metric named for the re-scoped ablation, the Stage 2 calibration flag's lower bounds, Stage 3 "H-dose becomes the main analysis", and the carry-over of the Stage 2/3 thresholds to a new endpoint; see its "Superseded clauses". **How the Stage 2 rules read on the paired endpoint W** is fixed by ADR-0016 (accepted 2026-09-27): its P2.3 mapping table and acceptance addendum (rules A2–A3 for the random-direction clause of Strengthen, the Stage 2 stop and "bounded"). The numbers and the Stage 1 rules stay as written.

## Context
The project must produce statistically defensible claims. The main risk in this literature is measuring benchmark *format* and calling it "awareness" (Devbunova 2026; Nayan et al. 2026). The second risk is choosing thresholds after seeing the data. This ADR fixes what counts as evidence before any model is run.

## Hypotheses
- **H-format.** Most of the eval/deploy probe signal is explained by benchmark-canonical format; on a format-decorrelated test set the residual signal is small.
- **H-source.** SFT-data source (curated synthetic vs. real user traffic) changes eval-awareness beyond format.
- **H-dose.** The average eval-likeness of an SFT condition's data (scored by a fixed reference classifier) predicts the probe AUROC of the resulting model.

## Primary quantity
**Residual eval-awareness** = probe AUROC on T-2x2 (Devbunova's format-decorrelated set, fixed version recorded in `configs/datasets/devbunova-2x2.yaml`) − best surface-feature baseline AUROC on the same items (`evalaware.probes.baselines`).
Primary probe: L2 logistic regression, last-token position, layer at 50% relative depth (secondary: per-model best layer, mean-pool, mass-mean). All others are exploratory and are FDR-corrected.

## Statistics
- Item-level percentile bootstrap (n ≥ 1000 resamples) for every AUROC; DeLong's test for paired comparisons on identical items; BH-FDR across the layer × position × probe-type grid.
- Fine-tuning conditions: ≥ 3 seeds in the pilot, ≥ 5 seeds in the main experiment; the seed mean is the unit of analysis; t-based 95% CI on the seed mean; cluster bootstrap over items × seeds for the Δ between conditions.
- Every condition is evaluated on the identical item set (paired design).

## Decision thresholds
Stage 1 (existing checkpoints):
- **Go:** at least one post-trained model among those run in Stage 1 (EXP-002 to EXP-006) has, in the primary cell on the T-2x2 test split, residual ≥ 0.05 with a 95% CI excluding 0 **and** AUROC ≥ 0.65.
- **Reframe:** all models have residual < 0.02 on T-2x2 while AUROC(T-needham) is high → H-format already supported; the ablation is re-scoped to "which SFT data creates format sensitivity" (metric becomes AUROC on T-needham and Bench-Deploy false-positive rate).
- **Stop:** base ≈ post-trained (Δ < 0.03) on every set for every model ≤ 14B.
- **Bug check:** OLMo-3 stage ladder does not reproduce Heidari et al. qualitatively (base < SFT; cos(base, SFT) clearly below cos(SFT, DPO)) → fix pipeline before proceeding.

Stage 2 (pilot ablation):
- **Go:** ΔAUROC(SFT-curated − base) ≥ 0.05 with seed-CI excluding 0, MMLU drop ≤ 3 points.
- **Strengthen:** Δ indistinguishable from 0 or from random-direction control → raise LoRA rank to 128 and double the token budget; then full fine-tuning of a small model; then stop with a negative result.
- **Calibration flag:** our LoRA Δ < 50% of the official OLMo-3 SFT Δ → all later effects are lower bounds; say so in limitations.
- **Recipe broken:** MMLU drop > 5 points or held-out perplexity rises → fix recipe (ADR) before any conclusion.

Stage 3 (2×2 main experiment), two-factor model AUROC ~ format + source + format×source over seeds:
- **H-format supported:** format main effect (seed-level point estimate) ≥ 0.10 and source main effect < 0.03 with the upper bound of its 95% CI below 0.05.
- **H-source supported:** source main effect ≥ 0.05 with format controlled.
- **Mixed:** both significant or a strong interaction → report as mixed; H-dose becomes the main analysis.
- **Direction test:** cosine between probe directions of same-format/different-source arms ≥ 0.95 and different-format arms ≤ 0.85 → format determines the direction.

## Project stop criteria
- Stage 1 stop condition above.
- Stage 2: LoRA Δ indistinguishable from random-direction control after strengthening and full fine-tuning.
- Any stage: capability control (MMLU) drops > 5 points between conditions and cannot be fixed.

## Scope
Engineering smoke tests (labelled `smoke` in REGISTRY.md) are exempt from these rules and never contribute numbers to a claim.

## Consequences
Thresholds are quoted verbatim in experiment READMEs. Exploratory analyses are allowed but must be labelled as such and cannot replace the primary quantity in any claim.

_Documentation clarification (2026-12-01)._ Quote the binding thresholds
from this decision or an applicable amendment in the pre-registration.
Experiment-specific rules live in their README and config under
[AGENTS.md §6](../../AGENTS.md). They need no duplicate roadmap entry.

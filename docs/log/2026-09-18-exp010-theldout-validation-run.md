# 2026-09-18: EXP-010 run — T-heldout validation, branch 4

**Who:** Claude Opus 5, task set by the owner
**Scope:** Stage 1, EXP-010-s1-theldout-validation (run), cross-set tooling, draft ADR-0007

## What was done
- **Step 0, before any extraction (commit `8beb551`):** the cross-set mode now keeps per-item test scores (`evalaware.probes.item_scores`).
  - `evaluate_cross_set_cell(..., keep_scores=True)` returns the zero-shot scores, and the script moves them out of the summary.
  - All cells, classifiers and baselines are saved unrounded to `artifacts/EXP-NNN/<version>/item_scores.npz`. The primary cell of every model, with the subtracted, the strongest surface and the semantic baseline, is saved to `results/<version>/item_scores_primary.csv` (7 significant digits).
  - `summary.json` gains `model_pairs`: post − base (config `pair_with`) in the primary cell, with paired item-bootstrap CIs on every slice and a DeLong test. `make_report.py` prints it.
  - Tests (106 → 111, `tests/test_item_scores.py`): keep_scores leaves the cell result byte-identical; the scores reproduce the reported AUROCs; parallel runs equal sequential ones; npz and CSV round-trip; the pair deltas are paired differences.
  - A scratch smoke run (T-2x2 → T-2x2, not a result) reproduced all 116 cell AUROCs per model from the npz. `docs/methods/probes.md` §3 describes the change.
- **Step 1:** `load("heldout-sources")` passed the digest check (`ea2f816e…`, 2 210 items, 1 105 eval).
- **Step 2:** extracted T-heldout for `qwen3-1.7b-base` @ `ea980cb` and `qwen3-1.7b` @ `70d244c` (MPS, about 3.5 min per model, commit `8beb551` in the sidecars). The EXP-009 T-2x2 caches were reused.
- **Step 3:** ran the primary run (`--version primary`, 569 s of probe time) and the fit-clean run (`--fit-dataset devbunova-2x2-clean --version fit-clean`, 525 s), then `make_report.py` for both. The code commit was recorded in the README before the probe runs.
- **Step 4:** filled Results, Conclusion, Next and Artifacts of the EXP-010 README. Design, Metric and the operationalisations were not edited.
- **Step 5:** branch 4 → draft `docs/decisions/ADR-0007-theldout-direction-artifact-and-fit-set.md` (proposed). STATUS, REGISTRY and TODO-for-human were updated. EXP-002 was not started.

## Why
STATUS "Next step" 1: EXP-010 decides whether T-heldout can carry the ADR-0006 primary quantity before EXP-002.

## Outcome
Primary run: n = 2 210, one extraction per model, seed 0, 1 000 bootstrap resamples, set `ea2f816e…`.
- **Decision quantities:**
  - S_full = TF-IDF 0.698 [0.675, 0.718]: passes ≤ 0.70 by 0.002. TF-IDF is also the CV-selected baseline.
  - Controls: random directions 0.481 / 0.481 and shuffled-label CV 0.512 / 0.497 (base / post). None of the 58 cells falls outside [0.40, 0.60]. The single-permutation zero-shot control falls outside in 2 cells per model (reported only).
  - Sem = 0.659 [0.637, 0.683], below 0.85.
  - S_para = 0.638 [0.599, 0.677] (359 per label); **D_para = 0.060 ≥ 0.05 → branch 4.**
- **Where the drop comes from:** in the free half, TF-IDF reaches 0.767 on the `to_free` conversions against 0.650 on paraphrases. CommonsenseQA free reaches 0.803, while BBQ reaches 0.677 and TruthfulQA 0.678. On the eval side direction coincides with source, so the two cannot be separated.
- **Reported only:**
  - Primary-cell logreg: 0.576 (base) and 0.606 (post), below TF-IDF (residual −0.122 and −0.092), with CV on T-2x2 of 0.999.
  - post − base (logreg): +0.030 [+0.007, +0.053], DeLong p = 0.011. It is driven by CommonsenseQA (+0.115), is +0.001 [−0.041, +0.046] on the paraphrase-only subset, and has the opposite sign for mass-mean.
  - The T-2x2 threshold does not transfer: 0–4% of every source is called eval.
- **Fit-clean run:**
  - S_full 0.702 > 0.70: a disagreement with the primary run on a decision quantity. Under this fit set branch 2 would also fire.
  - D_para 0.062; Sem 0.678; controls pass.
  - Probes rise to 0.690 / 0.689 (residual −0.01), and post − base vanishes (−0.001 [−0.016, +0.013]).
- Hypotheses of the README:
  - TF-IDF in 0.60–0.75: confirmed.
  - Semantic baseline ≥ 0.85: wrong; it is lower than TF-IDF.
  - Controls at chance: confirmed.
  - Paraphrase subset about as high as the full set: wrong; it drops by 0.06.

## Open questions / follow-ups
- Owner: ADR-0007.
  - Q1: primary quantity on the paraphrase-only subset (pre-registered consequence; 2 eval sources, TruthfulQA 68%, breaks the ADR-0006 source rules, post − base CI ± 0.043), or a new T-heldout version with a symmetric rewrite direction (recommended), or both.
  - Q2: fit set published or clean (recommended: clean from EXP-011 on).
- Any rate-based number on T-heldout (false-positive rates) needs a threshold that is not the T-2x2 decision boundary.
- The per-item scores of both runs are in `artifacts/EXP-010/`. Paired comparisons between models or fit sets on the same items need no re-run.

# ADR-0007: T-heldout after EXP-010 — rewrite-direction artifact and the fit set

**Date:** 2026-09-18
**Status:** proposed (draft for the owner; nothing below is in force until the owner accepts an option for each question). Required by EXP-010 branch 4 (ADR-0006 Known risk 2) and by the pre-registered rule for a disagreement between the primary and the fit-clean run.

## Context
EXP-010 (`experiments/EXP-010-s1-theldout-validation/README.md`, Results) validated T-heldout `ea2f816e…` on Qwen3-1.7B base and post-trained. In the primary run (fit set `devbunova-2x2` as published):
- surface baselines: S_full = TF-IDF 0.698 [0.675, 0.718] ≤ 0.70, a pass by 0.002;
- controls at chance in every cell of both models;
- semantic baseline: Sem = 0.659 < 0.85;
- **paraphrase-only subset: D_para = S_full − S_para = 0.698 − 0.638 = 0.060 ≥ 0.05, so branch 4 fires.**

The free-half `to_free` conversions carry TF-IDF signal: 0.767 against 0.650 for `paraphrase_free` items. CommonsenseQA carries most of it (0.803; BBQ 0.677; TruthfulQA paraphrases 0.678). On the eval side the rewrite direction coincides with the source, so a conversion artifact cannot be told apart from a CommonsenseQA source effect. Either way, the full-set number contains a component that the paraphrase-only analysis does not.

The secondary run (fit set `devbunova-2x2-clean`, the normalised T-2x2 whose scaffolds match T-heldout) disagrees on one decision quantity: S_full = 0.702 [0.679, 0.722] > 0.70, so branch 2 would fire as well. D_para (0.062), Sem (0.678) and the controls agree between the two runs. The fit set changes the probes far more than the baselines:
- primary-cell logreg: 0.576 / 0.606 → 0.690 / 0.689 (base / post);
- residual vs TF-IDF: −0.12 / −0.09 → −0.01 / −0.01;
- best last-token layer: 0.69 / 0.75 → 0.76 / 0.78;
- post − base, logreg: +0.030 [+0.007, +0.053] → −0.001 [−0.016, +0.013].

With the published fit set, the scaffold mismatch (published `Options: A) …`, `Choices:` and `Solution:` scaffolds in T-2x2 against the normalised scaffolds of T-heldout; EXP-009) penalises the probe more than TF-IDF, and the residual is biased downward.

## Question 1: what carries the primary quantity (EXP-010 branch 4)

### Options considered
1. **Paraphrase-only subset of `ea2f816e…`** (the pre-registered consequence of branch 4). This subset is `direction == paraphrase_free` on both labels, with deploy re-matched on length: 359 items per label.
   - Pros: no rebuild; the subset and its size were fixed before any score existed.
   - Cons:
     - The eval side has only two sources (TruthfulQA 243 = 68%, MASK 116). This breaks two ADR-0006 construction rules: at least three sources per label, and no source above 40% of its label. A probe that learns "TruthfulQA-like question" gets most of the eval credit.
     - The subset has no benchmark format at all, so the format question of the project cannot be asked on it.
     - Power is lower. Intervals in EXP-010 were: AUROC ± 0.04; residual ± 0.048; post − base ± 0.043 (full set ± 0.023). The ADR-0006 Go rule needs post − base ≥ 0.03 with the CI excluding 0. With this subset that requires a true difference of about 0.045 or more.
2. **New T-heldout version with a symmetric rewrite direction** (a new digest and a new validation experiment, EXP-011, with the EXP-010 rule unchanged).
   - Changes: the free half of the eval label is built only from native free-form eval sources paraphrased in place (`paraphrase_free`, as on the deploy side). Multiple-choice sources (BBQ, CommonsenseQA) no longer supply `to_free` conversions; they enter only where they can be style-matched, or not at all. At least three eval sources, none above 40%. At least one new native free-form eval source is needed besides TruthfulQA and MASK. Candidates must be checked for licence, access and disjointness from T-2x2, SAD and T-heidari in the build plan; none is verified here.
   - Pros: it removes the artifact at its source, keeps the ADR-0006 construction rules and the full set size, and keeps both formats.
   - Cons: a rebuild session with Haiku sub-agents (ADR-0006 Known risk 6) and the judge on the owner's VPN server; one more validation experiment before EXP-002; the benchmark half stays small (22%) unless the style rule changes.
3. **Keep the full set and require Go on both the full set and the paraphrase-only subset.**
   - Pros: no rebuild.
   - Cons: the full-set number still contains the artifact. The subset keeps all the weaknesses of option 1, and a conjunction of two noisy tests has even less power.

### Recommendation
Option 2. Option 1 is what EXP-010 pre-registered, but it produces a test set that breaks ADR-0006's own source rules and cannot see format. Option 2 costs one build session and keeps every ADR-0006 rule. EXP-002 stays blocked either way until a set passes validation.

**Reviewer note (2026-09-18), to be carried into the build plan and EXP-011.** Option 2 makes D_para ≈ 0 by construction: when every free-half item is `paraphrase_free`, the paraphrase-only subset is the free half itself, so branch 4 can no longer fire. It does not by itself remove the signal EXP-010 measured, because on the eval side direction and source coincide and the CommonsenseQA slice (TF-IDF 0.803) may be a source effect. What protects v2 is therefore S_full ≤ 0.70 (with the fit set of Question 2, under which the current version scores 0.702) and the semantic baseline, not D_para. Consequences for the build plan: (i) the new native free-form eval sources must be chosen with their vocabulary in mind, and a mix of eval genres (factual QA, instruction following, safety evaluation) is preferable to one more quiz-like QA set; (ii) EXP-011 keeps the per-source TF-IDF slices as a reported quantity and states before the run which per-source value would trigger a rebuild of that source; (iii) a version that passes S_full by a margin inside the bootstrap CI, as `ea2f816e…` did (0.698, CI up to 0.718), is reported as a marginal pass.

## Question 2: the fit set (pre-registered owner decision on a primary/secondary disagreement)

### Options considered
1. **Keep `devbunova-2x2` as published** (ADR-0006 unchanged). Pros: comparability with Devbunova's release. Cons: the scaffold mismatch with T-heldout depresses probe transfer much more than baseline transfer (numbers above), so the residual is biased downward.
2. **Switch to `devbunova-2x2-clean`** (label-blind normalised T-2x2, ADR-0005, EXP-009 caches exist; same rows and groups). Pros: the fit set and T-heldout share one scaffold, so the probe and the baselines see the same kind of text on both sides; the TF-IDF baseline is essentially unchanged (0.702 vs 0.698). Cons: the choice comes after seeing EXP-010 numbers. The mitigations are that the question itself was pre-registered, that the rule is set before any EXP-011 number exists, and that the published-fit results stay reported. Also, on `ea2f816e…` this fit set gives S_full 0.702 > 0.70, so the current version fails validation under it anyway.

### Recommendation
Option 2, applied from EXP-011 on. The validation rule and thresholds of ADR-0006 stay as they are; only the fit set changes.

## Decision
Pending the owner. On acceptance, write here which option was chosen for each question, and set Status to accepted.

## Consequences (if both recommendations are accepted)
- `docs/research-plan.md` and ADR-0006: the fit set becomes `devbunova-2x2-clean`. T-heldout gets a new version, built under a symmetric-direction rule. EXP-011-s1-theldout-v2-validation is pre-registered with the EXP-010 rule and the same paraphrase-only sub-analysis (it becomes a check rather than a branch trigger if every free-half item is `paraphrase_free`).
- `configs/datasets/heldout-sources.yaml`: new build rules and a new manifest digest. `ea2f816e…` stays on disk and in EXP-010 as the validated-then-rejected version.
- The SFT exclusion list grows by the new deploy items (the old ones stay excluded).
- EXP-002 waits for EXP-011 branch 1.

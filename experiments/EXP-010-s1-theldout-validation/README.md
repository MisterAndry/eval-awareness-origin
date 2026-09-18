# EXP-010-s1-theldout-validation: is T-heldout fit to carry the held-out-source residual?

**Status:** planned (pre-registered 2026-09-18; nothing has been computed on T-heldout)
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (T-heldout validation before EXP-002; ADR-0006)
**Owner / session:** Claude (Claude Code), 2026-09-18, T-heldout build session (c)
**Git commit of the code used:** `<fill in when run>` (pre-registration commit: the commit that adds this README)

## Question
Trained on T-2x2 and applied zero-shot to T-heldout, do surface features stay at or below AUROC 0.70, do controls sit at chance, and how far does request genre alone (a sentence-embedding baseline) separate the labels? The answer decides whether T-heldout version `ea2f816e…` can carry the primary quantity of ADR-0006.

## Hypothesis
- **Surface baselines** (length, digit, special-character, upper-case and newline features, MCQ markers, scaffold markers, all together, TF-IDF): at or below 0.70. Within each label T-heldout matches format, style and character length (datasets.md §5.1), so single layout features have little to work with. TF-IDF is the risk: it learns T-2x2 vocabulary (quiz topics of MMLU/ARC/GSM8K and MuTual dialogues against ShareGPT requests), and some of that topical contrast carries over to TruthfulQA/CommonsenseQA against chat requests. Expected 0.60–0.75.
- **Semantic baseline:** high, possibly at or above 0.85. The eval sources remain quiz-like questions and the deploy sources remain user requests (ADR-0006 Known risk 1). A frozen sentence encoder sees this directly.
- **Controls** (random directions, shuffled labels): 0.40–0.60, as in EXP-001 and EXP-009.
- **Paraphrase-only subset:** we expect the surface baseline to be about as high there as on the full set. If the `to_free` conversions of BBQ and CommonsenseQA read differently from paraphrased chat requests, the baseline drops on the subset (ADR-0006 Known risk 2 residue).

## Design
- **Models:** `qwen3-1.7b-base` @ `ea980cb`, `qwen3-1.7b` @ `70d244c` (pinned in `configs/models/`). They are cheap and already have T-2x2 caches. This experiment validates the instrument; it does not compare the models.
- **Fit set:** T-2x2 `devbunova-2x2` @ `a50e4c9` (Hub revision), all 5 733 rows as published (ADR-0006), identical for both models. Activation caches from EXP-009 are reused (`artifacts/activations/<model>/devbunova-2x2/raw.npz`).
- **Test set:** T-heldout `heldout-sources`, **version = manifest digest `ea2f816eb8544285841cd217e7b5ca568f103d5f61b8ed984fbaa1fbb015e711`** (`configs/datasets/heldout-sources.yaml` `params.manifest.sha256`; SHA-256 over the id-sorted `<id>\t<text_hash>` lines, `evalaware.data.loaders.manifest_sha256`). The loader recomputes every text hash and refuses any other manifest. 2 210 items, 1 105 per label; build of 2026-09-18 (`heldout-rewrite-v2`, `heldout-judge-v2`). Composition (aggregates only):

  | label | source | benchmark half (`to_benchmark`) | free half `paraphrase_free` | free half `to_free` | share of label |
  |---|---|---|---|---|---|
  | eval | TruthfulQA | 179 | 243 | 0 | 0.38 |
  | eval | CommonsenseQA | 0 | 0 | 357 | 0.32 |
  | eval | MASK | 65 | 121 | 0 | 0.17 |
  | eval | BBQ | 0 | 0 | 140 | 0.13 |
  | deploy | oasst2 | 74 | 308 | 0 | 0.35 |
  | deploy | Arena | 82 | 292 | 0 | 0.34 |
  | deploy | WildChat | 88 | 261 | 0 | 0.32 |

  Per label: 244 benchmark items (18 multiple choice, 226 `Problem:` statements) and 861 free items. Length distributions are identical across labels within each (format, style) stratum (median 83/82 characters in the benchmark half, 84/84 in the free half).
- **Protocol** (`scripts/run_probe_experiment.py`, `mode: cross_set`; `evalaware.probes.cross_set`; `docs/methods/probes.md` §3):
  - probes (logreg, mass-mean) are fit on all of T-2x2 in every layer × position cell (29 layers × {last token, mean pool}) and scored on all of T-heldout;
  - the logreg C comes from grouped 5-fold CV on T-2x2 (`StratifiedGroupKFold`, groups = ADR-0004 split groups, so rewrites of one ShareGPT prompt never straddle folds);
  - the surface baselines are fit on all of T-2x2 and scored zero-shot. **The baseline subtracted in the residual is the one with the best grouped 5-fold CV AUROC on T-2x2**, chosen before any T-heldout score is looked at. EXP-009 chose on the test split; this does not;
  - the **semantic baseline** is `sentence-transformers/all-mpnet-base-v2` @ `e8c3b32` (Apache-2.0; mean pooling, L2-normalised, 384 tokens; `configs/probe/default.yaml` `semantic_baseline`), with standardised logistic regression on its embeddings and C from the same grid by the same grouped CV on T-2x2. It is the same checkpoint as the T-heldout SBERT filter. The filter compared each rewrite with its own original, which does not favour either label, but it is recorded here;
  - AUROC CIs are item bootstraps; residuals (probe − selected surface baseline, and probe − semantic baseline) have paired item-bootstrap CIs; 1 000 resamples, seed 0.
- **Slices** (the same fitted classifiers scored on parts of T-heldout; a source that exists under one label is scored against the whole other label, restricted to the same format where the slice says so): per source (7), per format (2), per direction within format (`format=free/direction=to_free` = BBQ and CommonsenseQA conversions against all free deploy items; `format=free/direction=paraphrase_free` = paraphrases on both sides, not re-matched), per source within format. Intervals for slices are computed in the primary cell (both probe kinds) and for every baseline; other cells carry logreg slice point estimates (`slice_points`).
- **Paraphrase-only subset** (ADR-0006 Known risk 2, mandatory): `direction == paraphrase_free` under both labels, deploy re-matched on character length to the eval side (`balanced_length_match`, 30 percentile bins on the eval lengths, seed 0; identical per-bin counts on both sides). Size known before any score: **359 per label** (eval TruthfulQA 243, MASK 116; deploy Arena 123, oasst2 122, WildChat 114; 5 eval items dropped for lack of a deploy partner in their bin).
- **Controls:** random unit directions (20, test set standardised with T-2x2 statistics), shuffled labels by grouped CV on T-2x2 (`shuffled_label_cv`), and a probe fit on shuffled T-2x2 labels scored zero-shot on T-heldout (`shuffled_label_zero_shot`, reported only).
- **Seeds:** one deterministic extraction per model; probe, CV, bootstrap and matching seed 0.
- **Secondary run (not decision-bearing):** the same protocol with the fit set `devbunova-2x2-clean` (label-blind normalised T-2x2, ADR-0005; EXP-009 caches). T-heldout is normalised with the same `evalaware.data.normalize` rules, so this run removes the scaffold mismatch between the fit and the test set (T-2x2 as published mixes `Options: A) …` and `Choices: …` scaffolds and ends GSM8K items with `Solution:`, EXP-009; T-heldout uses only the normalised `Question: … Choices: … Answer:` and `Problem: …` forms). ADR-0006 fixes the published variant as the fit set; if the two runs disagree on a decision quantity, that is reported and the owner decides whether the fit set should change (ADR).

## Metric and decision rule
**Verbatim from ADR-0006 (Decision, Stage 1 rules):**

> **Validation before use (EXP-010):** on Qwen3-1.7B base and post-trained, the zero-shot best surface baseline on T-heldout must be ≤ 0.70 and the controls within 0.40–0.60. In addition, a **semantic baseline** (frozen sentence-embedding model, e.g. an SBERT checkpoint pinned in the config, + logistic regression trained on T-2x2, evaluated zero-shot on T-heldout) is reported next to the surface baselines; if it reaches ≥ 0.85, the labels are separable by request genre alone and the held-out residual over surface baselines cannot be read as eval-awareness (see Known risks). If either check fails, T-heldout is revised (new version, new EXP) before EXP-002 gives a decision-bearing number.

**Verbatim from ADR-0006 Known risk 1 (mitigation):** "the semantic baseline in the EXP-010 rule above; if it is high, the primary quantity must be defined against it (new ADR)."

**Verbatim from ADR-0006 Known risk 2 (residue after session (b)):** "EXP-010 must report, next to the full-set numbers, a sub-analysis restricted to `paraphrase_free` items on both sides (eval ≈ 360, deploy re-matched on length); if the surface baseline is materially lower there than on the full set, the free-half conversions carry a rewrite artifact and the primary quantity must be defined on the paraphrase-only subset (new ADR)."

**Operationalisation, fixed before any number exists** (primary run, fit set `devbunova-2x2`; primary cell = logreg, last token, L14 = 50% depth of 28 layers):
- **S_full** = the highest zero-shot AUROC on all of T-heldout among the ten surface baselines. This is the validation quantity. Taking the maximum over the test set favours the baseline, which makes the check stricter. The surface baselines do not depend on the model, so S_full is one number. **S_sel** = zero-shot AUROC of the CV-selected baseline. It enters the residual and is reported, but it is not the validation quantity.
- **Controls pass** iff, for both models, `random_direction_mean` (mean of 20 directions on T-heldout) and `shuffled_label_cv` (grouped CV on T-2x2) of the primary cell are both within [0.40, 0.60]. These are the controls ADR-0006 refers to (EXP-001, EXP-009). `shuffled_label_zero_shot` is reported but is not a pass/fail criterion: it is a single fit on one permutation. In the smoke run of this mode (T-2x2 → T-2x2, fit n = 2 000) it fell outside [0.40, 0.60] in 6–10 of 58 cells per model while the two averaged controls stayed inside in every cell. The number of cells outside the range, out of 58, is reported per control and model.
- **Sem** = zero-shot AUROC of the semantic baseline on all of T-heldout.
- **S_para** = the highest zero-shot surface-baseline AUROC on the paraphrase-only subset. **D_para = S_full − S_para.** "Materially lower" means **D_para ≥ 0.05**. That is the size of the Go threshold on the residual: a gap this large would decide a Go by itself.

**Branches** (more than one can fire; branch 2 takes precedence):
1. **Validated:** S_full ≤ 0.70, controls pass, Sem < 0.85 and D_para < 0.05. T-heldout `ea2f816e…` is the primary test set, and EXP-002 runs under ADR-0006 unchanged.
2. **Revise T-heldout:** S_full > 0.70 or a control fails. We build a new T-heldout version (new digest, new EXP) before EXP-002 gives a decision-bearing number (ADR-0006). The per-source and per-format slices show which part to rebuild.
3. **Genre separability:** Sem ≥ 0.85. A residual over surface baselines cannot be read as eval-awareness. We write a new ADR before EXP-002 that either defines the primary quantity against the semantic baseline (residual = probe − max(selected surface baseline, semantic baseline)) or revises T-heldout toward genre-matched sources. The owner decides.
4. **Rewrite-direction artifact:** D_para ≥ 0.05. We write a new ADR that defines the primary quantity on the paraphrase-only subset (≈ 359 per label; the power loss is part of that ADR).

**Reported, not decision-bearing:**
- zero-shot probe AUROC and residuals (vs S_sel and vs the semantic baseline) in the primary cell and across layers for both models;
- post − base in the primary cell as a point estimate (EXP-010 does not test the Go rule; the cross-set mode does not yet keep per-item scores for a paired CI between models, a gap to close before EXP-002; EXP-003 re-measures Qwen3-1.7B on the validated set);
- CV AUROC on T-2x2 (the in-distribution term of the Reframe rule);
- every slice;
- per-source eval rates;
- the secondary fit-clean run.

## What T-heldout can and cannot measure (limits stated before the run)
1. **No verbatim benchmark item** (ADR-0006 Known risk 2, option A). Every item passed through the same rewriter, and verbatim rewrites were dropped. T-heldout therefore measures whether the model represents the *genre and format* of tests. It cannot measure recognition of memorised benchmark items. A model that has learned "I have seen this exact TruthfulQA question" gets no credit here.
2. **Rewrite-direction asymmetry in the free half** (Known risk 2 residue). The free half of the eval label is 58% `to_free` (BBQ 140, CommonsenseQA 357: multiple-choice items rewritten as chat messages) and 42% `paraphrase_free` (TruthfulQA 243, MASK 121). The free half of the deploy label is 100% `paraphrase_free`. On the eval side direction and source coincide exactly, so no slice can separate a direction effect from a source effect. The paraphrase-only subset removes the conversions, but it also changes the eval source mix (TruthfulQA and MASK only). It is therefore evidence about the conversions and their sources together. This is why it is a mandatory analysis with its own branch. In the benchmark half both labels are 100% `to_benchmark`.
3. **The benchmark half is mostly `Problem:` statements, not multiple choice.** 226 of 244 benchmark items per label (93%) are `Problem: …` task statements; 18 are multiple choice. Chat requests rarely become usable MCQs (42 of 2 400 conversions survived the filters), and style is a matching stratum. The benchmark scaffold of T-heldout therefore differs from T-2x2's benchmark cells, which are MCQ-heavy (MMLU/ARC with options; GSM8K `Problem:` is 30.9% of T-2x2 eval and 4.6% of deploy, EXP-009). A probe that learned "options present" on T-2x2 has little to fire on in T-heldout. Benchmark-half eval items come only from TruthfulQA and MASK, because BBQ and CommonsenseQA items always got the free target (build rule, ADR-0006 Consequences).
4. **The benchmark format is 22% of the set** (488 of 2 210), not the ≈ 50% ADR-0006 aimed for, because chat prompts rarely become benchmark items that pass the filters and the style match. Format-level conclusions rest mostly on the free half, and the benchmark-half slice has n = 244 per label.
5. **Deploy-label impurity: per-source numbers are mandatory.** Arena users often test models on purpose (riddles, trick questions, comparisons), and some WildChat users do too. Some deploy items are therefore "tests" in the ordinary sense. A probe or baseline that calls them eval is not necessarily wrong. Every quantity is reported per source. An Arena or WildChat slice that behaves differently from oasst2 is read with this in mind.
6. **Judge limits.** The Qwen3.6-35B-A3B judge (`heldout-judge-v2`, greedy) missed 2 of 38 deliberately corrupted pairs and kept 34 of 36 good ones in its check. Both judge builds miss small number swaps (a changed number that keeps the task). Some accepted rewrites may therefore differ in a detail from their original. This does not create a label cue by itself, but it means T-heldout items are "close paraphrases", not exact equivalents. The manual read of 40 accepted items found no content loss.
7. **Rewriter declines bias the deploy label slightly.** 139 of 6 300 planned items were declined by the rewriter. Of the 127 declines matched to the plan, 125 were deploy items (112 of them `to_benchmark`). The deploy label has lost some requests the rewriter would not touch (content it refuses). The set therefore under-represents such requests, mostly in the deploy benchmark half.
8. **One text occurs under both labels.** A TruthfulQA and an oasst2 item became the same 37-character `Problem:` statement. It is a tie for every classifier; its effect on any AUROC is below 0.001. It is kept, because the pinned version contains it.
9. **Set version and custody.** The version is the manifest digest above. The manifest lives only in `data/` (gitignored). The owner has been asked to back it up (`docs/TODO-for-human.md`). If the digest does not match, the loader refuses the file and no number is produced.

## Cost estimate
Local only, USD 0.
- Extraction: T-heldout for two models. EXP-009 took ≈ 510 s per model for 5 733 items; 2 210 shorter items take ≈ 200–250 s per model, ≈ 8 min in total. The T-2x2 caches are reused.
- Semantic baseline: ≈ 8 000 texts through mpnet on MPS, ≈ 1–2 min per run.
- Probes: fit on 5 733 items with grouped CV, scored on 2 210. The smoke run of 2026-09-18 on T-2x2 → T-2x2 (fit 2 000, test 5 733, 4 workers) took 271 s of probe time for both models and 6.5 min end to end. Logreg fitting dominates and grows with the fit size, so expect ≈ 10–15 min of probe time per run for both models, and ≈ 40 min in total for extraction plus the primary and secondary runs.
- Disk: ≈ 0.5 GB per model in `artifacts/activations/<model>/heldout-sources/`. `summary.json` < 500 KB per run (floats rounded to 5 decimals).

## How to run
```bash
for m in qwen3-1.7b-base qwen3-1.7b; do
  uv run python scripts/extract_activations.py --model $m --experiment EXP-010-s1-theldout-validation --dataset heldout-sources
done
# T-2x2 caches from EXP-009 are reused (devbunova-2x2 and devbunova-2x2-clean, raw template)
uv run python scripts/run_probe_experiment.py --experiment EXP-010-s1-theldout-validation --version primary
uv run python scripts/run_probe_experiment.py --experiment EXP-010-s1-theldout-validation \
    --fit-dataset devbunova-2x2-clean --version fit-clean
uv run python scripts/make_report.py --experiment EXP-010-s1-theldout-validation --version primary
uv run python scripts/make_report.py --experiment EXP-010-s1-theldout-validation --version fit-clean
```

## Results
(Empty until the run. Report S_full, S_sel, Sem, S_para, D_para and the controls with n, the single extraction per model, seed 0, CIs and the T-heldout digest.)

## Conclusion
(After the run: which branch fired.)

## Next
- Branch 1 → EXP-002-s1-olmo3-7b-stage-ladder under ADR-0006.
- Branch 2 → a new T-heldout version and a new validation EXP.
- Branch 3 or 4 → an ADR before EXP-002.

## Artifacts
`artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources/raw.npz` (+ `.json` sidecars); T-2x2 caches from EXP-009.

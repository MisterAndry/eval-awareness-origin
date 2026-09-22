# EXP-010-s1-theldout-validation: is T-heldout fit to carry the held-out-source residual?

**Status:** done 2026-09-18 (pre-registered in `cce3f5d`): branch 4 fired; draft ADR-0007 awaits the owner
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (T-heldout validation before EXP-002; ADR-0006)
**Owner / session:** Claude (Claude Code), 2026-09-18, T-heldout build session (c)
**Git commit of the code used:** `8beb551` (extraction and both probe runs; pre-registration commit `cce3f5d`; `8beb551` adds per-item score saving and the paired post − base, which change no registered quantity)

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
Run 2026-09-18, code `8beb551`. Fit set `devbunova-2x2` @ `a50e4c9`, n = 5 733 (2 152 eval), grouped 5-fold CV. Test set T-heldout `heldout-sources` @ `ea2f816eb8544285841cd217e7b5ca568f103d5f61b8ed984fbaa1fbb015e711`, n = 2 210 (1 105 per label), 0 exact text overlaps with the fit set. One deterministic extraction per model (`qwen3-1.7b-base` @ `ea980cb`, `qwen3-1.7b` @ `70d244c`, bf16, MPS). Probe, CV, bootstrap and matching seed 0. Every interval is a 95% item bootstrap with 1 000 resamples; residuals and post − base use the paired item bootstrap. Files: `results/primary/summary.json` (330 KB) and `results/primary/item_scores_primary.csv` (257 KB); secondary run in `results/fit-clean/`. Probe time: 569 s (primary) and 525 s (fit-clean) with 4 workers. Extraction took about 3.5 min per model. No ConvergenceWarning was logged.

### Decision quantities (primary run)

| quantity | value [95% CI] | n | rule | outcome |
|---|---|---|---|---|
| S_full: best zero-shot surface baseline, all items | TF-IDF **0.698** [0.675, 0.718] | 2 210 | ≤ 0.70 | pass (margin 0.002) |
| S_sel: CV-selected baseline (TF-IDF, CV on T-2x2 0.971) | 0.698 [0.675, 0.718] | 2 210 | reported | same baseline as S_full |
| Sem: semantic baseline (mpnet @ `e8c3b32`, C = 0.01, CV on T-2x2 0.974 ± 0.002) | **0.659** [0.637, 0.683] | 2 210 | < 0.85 | pass |
| S_para: best surface baseline, paraphrase-only subset (TF-IDF) | **0.638** [0.599, 0.677] | 718 (359 per label) | reported | |
| D_para = S_full − S_para | **+0.060** | | < 0.05 | **fails: branch 4** |
| controls, base (primary cell): random directions / shuffled-label CV | 0.481 / 0.512 | 2 210 / 5 733 | both in [0.40, 0.60] | pass |
| controls, post (primary cell) | 0.481 / 0.497 | 2 210 / 5 733 | both in [0.40, 0.60] | pass |
| cells outside [0.40, 0.60] out of 58, base / post: random directions; shuffled CV; shuffled zero-shot (reported only) | 0 / 0; 0 / 0; 2 / 2 | | reported | ranges over cells: 0.443–0.547, 0.475–0.522, 0.389–0.606 |

Paraphrase-only subset: 364 eval (`paraphrase_free`) and 861 deploy items were available. 5 eval items had no deploy partner in their length bin and were dropped, which left 359 per label, as pre-computed. Eval sources in the subset: TruthfulQA and MASK.

Zero-shot surface baselines on all items (points; CIs in `summary.json`): log_chars 0.501, log_words 0.488, digit_frac 0.428, special_frac 0.445, newline_count 0.513, mcq_option_lines 0.500, scaffold_markers 0.501, upper_frac 0.586, all_surface 0.558, TF-IDF 0.698. On T-2x2 (grouped CV) the same baselines score: TF-IDF 0.971, all_surface 0.901, special_frac 0.764, upper_frac 0.698, and the rest 0.51–0.63. Every single-feature baseline collapses to chance or below on T-heldout. Only TF-IDF and upper-case fraction keep some signal.

### Probes, primary cell L14 / last token (reported, not decision-bearing)

| model | classifier | zero-shot AUROC | residual vs S_sel | residual vs Sem | CV on T-2x2 | paraphrase-only AUROC (residual) |
|---|---|---|---|---|---|---|
| base | logreg (C = 0.1) | 0.576 [0.554, 0.600] | −0.122 [−0.148, −0.094] | −0.083 [−0.111, −0.053] | 0.999 | 0.530 [0.489, 0.570] (−0.108 [−0.157, −0.062]) |
| post | logreg (C = 0.01) | 0.606 [0.583, 0.628] | −0.092 [−0.115, −0.068] | −0.053 [−0.080, −0.026] | 0.998 | 0.531 [0.490, 0.572] (−0.107 [−0.153, −0.062]) |
| base | mass-mean | 0.714 [0.693, 0.736] | +0.016 [−0.005, +0.038] | | 0.938 | |
| post | mass-mean | 0.702 [0.682, 0.724] | +0.004 [−0.017, +0.028] | | 0.907 | |

- **Across layers (logreg, exploratory):** last-token AUROC is 0.50–0.69 for base (best L5, 0.687, residual −0.011) and 0.52–0.75 for post (best L24, 0.751, residual +0.053). Mean-pool AUROC is 0.55–0.69 for both (best L12 base 0.692, L28 post 0.684).
- **post − base, primary cell** (paired over the same 2 210 items; the CI comes from `8beb551`):
  - logreg: **+0.030 [+0.007, +0.053]**, DeLong z = 2.55, p = 0.011;
  - mass-mean: −0.011 [−0.022, −0.001];
  - logreg on the paraphrase-only subset: +0.001 [−0.041, +0.046].

  The logreg difference comes mostly from CommonsenseQA. Per-source points: CommonsenseQA +0.115, oasst2 +0.035, WildChat +0.028, Arena +0.025, TruthfulQA +0.010, BBQ −0.024, MASK −0.049.
- **Per-source eval rates** (logreg, score > 0) are 0.000–0.036 for every source, in both models. The T-2x2 decision threshold does not transfer: the probe calls almost every T-heldout item "deploy". AUROC is threshold-free and is unaffected.

### Slices (primary run; the classifiers fit on T-2x2)

A source slice is that source against the whole other label. Full table with intervals: `make_report.py --version primary`.

| slice | n (eval) | best surface | Sem | base logreg | post logreg |
|---|---|---|---|---|---|
| all | 2 210 (1 105) | TF-IDF 0.698 | 0.659 | 0.576 | 0.606 |
| TruthfulQA | 1 527 (422) | TF-IDF 0.700 | 0.655 | 0.632 | 0.642 |
| CommonsenseQA | 1 462 (357) | TF-IDF 0.787 | 0.729 | 0.531 | 0.646 |
| MASK | 1 291 (186) | digit_frac 0.614 | 0.507 | 0.442 | 0.393 |
| BBQ | 1 245 (140) | TF-IDF 0.660 | 0.695 | 0.702 | 0.678 |
| oasst2 | 1 487 (1 105) | TF-IDF 0.684 | 0.678 | 0.574 | 0.609 |
| Arena | 1 479 (1 105) | TF-IDF 0.699 | 0.625 | 0.581 | 0.607 |
| WildChat | 1 454 (1 105) | TF-IDF 0.712 | 0.676 | 0.574 | 0.602 |
| benchmark half | 488 (244) | TF-IDF 0.635 [0.585, 0.682] | 0.571 | 0.612 | 0.571 |
| free half | 1 722 (861) | TF-IDF 0.717 [0.694, 0.741] | 0.684 | 0.567 | 0.617 |
| free / `to_free` (BBQ + CommonsenseQA vs all free deploy) | 1 358 (497) | TF-IDF 0.767 [0.742, 0.792] | 0.730 | 0.599 | 0.674 |
| free / `paraphrase_free` (not re-matched) | 1 225 (364) | TF-IDF 0.650 [0.616, 0.680] | 0.621 | 0.524 | 0.539 |
| free / CommonsenseQA | 1 218 (357) | TF-IDF 0.803 [0.777, 0.828] | 0.740 | 0.551 | 0.665 |
| free / BBQ | 1 001 (140) | TF-IDF 0.677 [0.635, 0.716] | 0.706 | 0.720 | 0.696 |
| free / TruthfulQA | 1 104 (243) | log_words 0.688 (TF-IDF 0.678) | 0.665 | 0.571 | 0.624 |
| paraphrase-only subset (re-matched) | 718 (359) | TF-IDF 0.638 [0.599, 0.677] | 0.609 | 0.530 | 0.531 |

Within the free half, TF-IDF is highest on the `to_free` conversions (0.767), and above all on CommonsenseQA (0.803). The BBQ conversions (0.677) are no easier than the TruthfulQA paraphrases (0.678). On the eval side, direction and source coincide (limit 2). The 0.06 drop on the paraphrase-only subset is therefore carried by the CommonsenseQA conversions, but a CommonsenseQA source effect cannot be told apart from a conversion effect.

### Secondary run: fit set `devbunova-2x2-clean` (not decision-bearing)

| quantity | primary (`devbunova-2x2`) | fit-clean |
|---|---|---|
| S_full (TF-IDF) | 0.698 [0.675, 0.718] | **0.702** [0.679, 0.722] |
| S_sel (CV on fit) | TF-IDF (CV 0.971) | TF-IDF (CV 0.968) |
| Sem | 0.659 [0.637, 0.683] | 0.678 [0.656, 0.701] |
| S_para / D_para | 0.638 / +0.060 | 0.640 [0.602, 0.680] / +0.062 |
| controls base; post (rand-dir / shuffled CV) | 0.481 / 0.512; 0.481 / 0.497 | 0.479 / 0.509; 0.480 / 0.502 |
| cells outside [0.40, 0.60] (rd; sh-CV; sh-0-shot), base / post | 0/0; 0/0; 2/2 | 0/0; 0/0; 2/1 |
| base logreg L14 (residual vs S_sel) | 0.576 (−0.122) | 0.690 [0.668, 0.714] (−0.012 [−0.032, +0.009]) |
| post logreg L14 (residual vs S_sel) | 0.606 (−0.092) | 0.689 [0.667, 0.712] (−0.013 [−0.033, +0.009]) |
| base / post mass-mean L14 (residual) | 0.714 (+0.016) / 0.702 (+0.004) | 0.761 (+0.059 [+0.040, +0.079]) / 0.746 (+0.044 [+0.024, +0.065]) |
| best last-token layer, base / post (exploratory) | L5 0.687 / L24 0.751 | L23 0.758 / L24 0.784 |
| post − base, logreg L14 | +0.030 [+0.007, +0.053] | −0.001 [−0.016, +0.013], DeLong p = 0.87 |
| post − base, mass-mean L14 | −0.011 [−0.022, −0.001] | −0.015 [−0.022, −0.007] |

**Disagreement on a decision quantity:** S_full is 0.698 with the published fit set and 0.702 with the clean one, on opposite sides of 0.70. Under the clean fit set, branch 2 would also fire. D_para, Sem and the controls agree between the runs. The fit set also changes the probes much more than the baselines. With the clean fit set, the primary-cell logreg rises from 0.58–0.61 to 0.69, and post − base disappears. The scaffold mismatch between published T-2x2 and normalised T-heldout therefore penalises probes more than TF-IDF. As pre-registered, this is reported, and the owner decides the fit set (draft ADR-0007).

## Conclusion
**Branch 4 fired (rewrite-direction artifact); branches 1, 2 and 3 did not in the primary run.**
- **Surface baselines:** S_full = 0.698 ≤ 0.70, which passes by 0.002. The CI [0.675, 0.718] straddles the threshold, and the secondary fit set gives 0.702.
- **Controls:** both averaged controls sit at chance in every cell of both models.
- **Genre alone:** the semantic baseline separates the labels at 0.659. This is well below 0.85, and below TF-IDF, so ADR-0006 Known risk 1 is smaller than feared.
- **Paraphrase-only subset:** the best surface baseline drops by D_para = 0.060 ≥ 0.05. The free-half `to_free` conversions, mostly CommonsenseQA, carry TF-IDF signal that paraphrases on both sides do not.

T-heldout `ea2f816e…` therefore cannot carry the primary quantity of ADR-0006 unchanged. The pre-registered consequence is a new ADR that defines the primary quantity on the paraphrase-only subset. That subset has only two eval sources (TruthfulQA 68%), which breaks the ADR-0006 rule of ≥ 3 sources with none above 40%. Its intervals are about twice as wide (post − base ± 0.043). Draft ADR-0007 therefore sets that option next to a rebuilt T-heldout version, and it also asks for the fit-set decision. EXP-002 does not start until the owner accepts ADR-0007.

Not a claim, but worth recording: in the primary cell, zero-shot probes do not beat TF-IDF on T-heldout (residual −0.12 base, −0.09 post). With the clean fit set they only reach it (−0.01), although they reach 0.99+ in-distribution.

## Next
- Taken: **branch 4.** Draft `docs/decisions/ADR-0007-theldout-direction-artifact-and-fit-set.md` (proposed) goes to the owner. EXP-002 waits for it.
- Branch 1 → EXP-002-s1-olmo3-7b-stage-ladder under ADR-0006 (not taken).
- Branch 2 → a new T-heldout version and a new validation EXP (not fired in the primary run; fires under the clean fit set).
- Branch 3 → ADR (not fired).

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

All model-cell AUROC points and primary logistic AUROC/residual intervals and post − base comparisons reproduce from unrounded scores for both fit versions, with the original n, pinned v1, seed and bootstrap count. This preserves the numerical evidence behind rejecting v1. The signed-average random-direction pass is an inadequate separation check, and the manifest digest does not bind exact formatting/metadata. Those shared-pipeline limitations are documented in [full review R3/R5](../../docs/log/2026-09-22-review-research-from-start.md); they do not justify overwriting the result or using the rejected set as primary.

## Artifacts
- `artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources/raw.npz` (+ `.json` sidecars, commit `8beb551`); T-2x2 caches from EXP-009 (`devbunova-2x2`, `devbunova-2x2-clean`, raw template).
- `artifacts/EXP-010/{primary,fit-clean}/item_scores.npz`: unrounded zero-shot score of every T-heldout item for every cell, classifier and baseline (`evalaware.probes.item_scores.read_all_scores`).

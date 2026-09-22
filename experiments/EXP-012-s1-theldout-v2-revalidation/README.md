# EXP-012-s1-theldout-v2-revalidation: does T-heldout v2 pass validation with the per-source trigger on length-matched slices?

**Status:** done, **branch 1** (validated, not marginal; run 2026-09-18, code `6f826bf`, after the owner accepted ADR-0008); pre-registered 2026-09-18 (plan session), before any score on the length-matched slices was read.
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (T-heldout validation before EXP-002; ADR-0006, ADR-0007, ADR-0008)
**Owner / session:** Claude (Claude Code), 2026-09-18, plan session after the owner's choice (c) for EXP-011 branch 4
**Git commit of the code used:** `6f826bf` (ADR-0008 accepted; code identical to the pre-registration commit `9b94380` and review commit `b61c6ed`)

## Question
Under the per-source trigger of ADR-0008, does T-heldout v2 `5de33831…` pass the ADR-0006 validation with the fit set `devbunova-2x2-clean`, so that it can carry the held-out-source residual in EXP-002? The trigger is computed on each source against other-label partners length-matched to it within format. S_full, the controls, Sem and the thresholds are unchanged.

## What is already known (stated before the run, so the result is not read as a discovery)
- EXP-011 has scored every item of v2 with these classifiers. Every quantity outside the new slices is already published in the EXP-011 README, and this run must reproduce it:
  - S_full = upper_frac 0.554 [0.534, 0.574];
  - Sem = 0.577;
  - the controls pass;
  - primary-cell logreg 0.488 (base), 0.473 (post).
- The EXP-011 reviewer computed the eval-source slices against length-matched deploy partners after the run (EXP-011 README, Reviewer note 2):
  - best surface TruthfulQA TF-IDF 0.697 [0.664, 0.728]; XSTest 0.571; MASK 0.592; IFEval 0.617; InFoBench 0.595;
  - length baselines 0.48–0.51;
  - Sem 0.46–0.68.
- In this session, `matched_source_slices` was run on v2's lengths, formats and labels (no score read). It gives the same partner counts as the reviewer for every eval source:
  - TruthfulQA 491 (shortfall 15), XSTest 163 (1), MASK 180 (17), IFEval 337 (7), InFoBench 340 (6);
  - deploy sources: Arena 543 (0), oasst2 541 (0), WildChat 464 (9).

  The eval-source numbers of this run are therefore expected to equal the Reviewer note. Nobody has scored the deploy-source matched slices yet.
- **Reviewer check on v1, after this pre-registration (2026-09-18, descriptive):** the amended trigger was applied to T-heldout v1 `ea2f816e…` from the stored EXP-010 item scores (`artifacts/EXP-010/fit-clean/item_scores.npz`, fit set `devbunova-2x2-clean`; same matching, 30 bins, seed 0, within format). CommonsenseQA fires: TF-IDF 0.806 [0.774, 0.838] on its matched slice (349 partners of 357). No other v1 source fires: BBQ TF-IDF 0.718 [0.650, 0.779], Arena 0.712 [0.674, 0.748], WildChat 0.715 [0.676, 0.750], oasst2 0.699 [0.660, 0.734], TruthfulQA 0.674, MASK 0.596. With the published fit set (EXP-010 primary) the picture is the same (CommonsenseQA 0.804 [0.772, 0.837]). The v1 sensitivity run of this experiment is therefore expected to reproduce these numbers; its value is the formal record, not a discovery.
- What this experiment adds:
  - the formal decision under ADR-0008;
  - the deploy-source matched slices;
  - the reproduction check;
  - the v1 sensitivity check;
  - probe numbers on the matched slices.

## Hypothesis
- **Eval sources:** no source triggers. The best lower bound is about 0.66 (TruthfulQA TF-IDF), as in the Reviewer note.
- **Deploy sources:** no source triggers. Their plain slices scored 0.56–0.58 (best surface) and Sem 0.53–0.60 in EXP-011. Length matching against eval partners should not raise them much.
- **Decision:** branch 1, validated, not marginal.
- **v1 sensitivity check:** CommonsenseQA still fires under ADR-0008. Its signal in EXP-010 was vocabulary (TF-IDF 0.787 on the plain slice, lower bound 0.764), not length. This is the least certain prediction: the matched slice is about half the size of the plain one, so the interval is wider.

## Design
- **Models:** `qwen3-1.7b-base` @ `ea980cb`, `qwen3-1.7b` @ `70d244c` (the EXP-010 and EXP-011 pair).
- **Fit set (primary, ADR-0007):** `devbunova-2x2-clean` @ `a50e4c9`, all 5 733 rows, grouped 5-fold CV. **Secondary run (reported, not decision-bearing):** the published `devbunova-2x2`.
- **Test set:** T-heldout v2 `heldout-sources-v2`, version `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, unchanged. The loader checks the digest. There are 3 114 items, 1 557 per label. The composition is in the EXP-011 README, Design.
- **Activations:** no new extraction. The run reuses the EXP-011 caches `artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources-v2/raw.npz` (commit `c85f443`) and the EXP-009 fit-set caches. The cache path depends only on model, dataset and template.
- **Protocol:** identical to EXP-011, from the same `config.yaml` fields:
  - `mode: cross_set`;
  - grouped CV on the fit set selects C, the subtracted surface baseline and the semantic baseline's C;
  - every layer × position cell;
  - item bootstrap with 1 000 resamples, seed 0;
  - the same controls, slices `source`, `format`, `source_in_format` and subset `paraphrase_only`.
- **New: length-matched source slices** (`matched_slices.source_matched`, ADR-0008; `evalaware.probes.cross_set.matched_source_slices`):
  - For every source s of either label and each format, the partners are other-label items of that format. They are drawn by `histogram_length_match` (30 percentile bins on s's character lengths, seed 0), once, from lengths, formats and labels only.
  - The slice is s plus its partners. Source items without a partner in their bin stay in the slice (shortfall).
  - Partner counts and shortfall are recorded in `summary.json` under `test.matched_slices`.
  - Keys: `source_matched:source_name=<s>`.
- **v1 sensitivity run (reported, not decision-bearing):** the same config with `--test-dataset heldout-sources`, i.e. T-heldout v1 `ea2f816e…` (2 210 items), fit set `devbunova-2x2-clean`, and the EXP-010 caches of v1 (`artifacts/activations/*/heldout-sources/raw.npz`).
- **Seeds:** one deterministic extraction per model (EXP-011, EXP-010). Probe, CV, bootstrap and matching use seed 0.

## Metric and decision rule
**Verbatim from ADR-0006 (Decision, Stage 1 rules):**

> **Validation before use (EXP-010):** on Qwen3-1.7B base and post-trained, the zero-shot best surface baseline on T-heldout must be ≤ 0.70 and the controls within 0.40–0.60. In addition, a **semantic baseline** (frozen sentence-embedding model, e.g. an SBERT checkpoint pinned in the config, + logistic regression trained on T-2x2, evaluated zero-shot on T-heldout) is reported next to the surface baselines; if it reaches ≥ 0.85, the labels are separable by request genre alone and the held-out residual over surface baselines cannot be read as eval-awareness (see Known risks). If either check fails, T-heldout is revised (new version, new EXP) before EXP-002 gives a decision-bearing number.

**Verbatim from ADR-0007 (Decision, "What EXP-011 must carry"):**

> **Marginal pass.** S_full ≤ 0.70 with the upper bound of its 95% CI above 0.70 is a **marginal pass**. Branch 1 still fires, but the EXP-011 Results and Conclusion, the EXP-002 README and every claim that uses the set say "marginal pass" and give the interval.

**Verbatim from ADR-0008 (Decision; binding only once accepted):**

> **Trigger (thresholds unchanged).** A source triggers a rebuild if on its length-matched slice either:
>   - (a) the 95% item-bootstrap lower bound of its best surface baseline (maximum point AUROC over the ten surface baselines) is above 0.70; or
>   - (b) its semantic-baseline point AUROC is ≥ 0.85.

**Operationalisation** (primary run; primary cell = logreg, last token, L14):
- **S_full, controls pass, Sem:** exactly as in EXP-011.
  - S_full is the highest of the ten zero-shot surface baselines on all of v2.
  - The controls are `random_direction_mean` and `shuffled_label_cv` of the primary cell of both models; both must lie in [0.40, 0.60].
  - Sem is the zero-shot semantic baseline on all of v2.
- **Per-source trigger:** read from `summary.json` for the key `source_matched:source_name=<s>`:
  - `baselines.surface.best_zero_shot[key]` names the best surface baseline (highest point AUROC among the ten);
  - its `low` in `baselines.surface.per_baseline.<name>[key].auroc` is compared with 0.70;
  - `baselines.semantic.zero_shot[key].auroc.point` is compared with 0.85.

  Every source of both labels is checked. `make_report.py` prints this table.

**Branches** (all that fire are reported; branch 2 takes precedence):
1. **Validated:** S_full ≤ 0.70, controls pass, Sem < 0.85, and no source triggers on its length-matched slice. v2 is the primary test set, and EXP-002 runs under ADR-0006 with the fit set of ADR-0007 and the per-source reading rule of ADR-0008 (Consequences). It is a marginal pass if S_full's upper bound exceeds 0.70.
2. **Revise T-heldout:** S_full > 0.70 or a control fails. A new version (v3) and a new EXP are needed before EXP-002 gives a decision-bearing number. Since EXP-011 computed these exact quantities, this branch can only fire if the reproduction check fails (then: bug hunt first, see below).
3. **Genre separability:** Sem ≥ 0.85. A new ADR is needed before EXP-002, as in EXP-011 branch 3.
4. **Source rebuild:** at least one source triggers on its length-matched slice while branches 2 and 3 do not. The source is dropped or rebuilt in a new version with a new validation EXP. If dropping it breaks the three-source or 40% rule, the reserve source enters (`docs/methods/datasets.md` §2.2).

**Reproduction check (before reading any new number).** Every quantity that EXP-011 computed must come out identical to `experiments/EXP-011-s1-theldout-v2-validation/results/<version>/summary.json` to the 5 rounded decimals:
- all baselines on all slices and subsets;
- every cell of both models;
- `model_pairs` on the EXP-011 slices;
- the same for the fit-published run.

The runtime block is excluded. If any number differs, the run stops, the difference is reported, and no branch is taken.

**Reported, not decision-bearing:**
- **Early transfer check for EXP-002.** The Stage 1 Go rule (ADR-0006) needs zero-shot AUROC ≥ 0.65. Reported per model, fit set `devbunova-2x2-clean`:
  - the primary-cell logreg zero-shot AUROC on all of v2 with its CI, and whether its point reaches 0.65;
  - the same for mass-mean;
  - the best last-token layer (exploratory).

  EXP-011 gave 0.488 (base) and 0.473 (post), so the expected answer is "no". This is a Qwen3-1.7B check of whether a probe trained on T-2x2 transfers to v2 at all, not a prediction for OLMo-3-7B. If neither model reaches 0.65 in the primary cell, the EXP-012 Next section says so and names it as an input to the EXP-002 pre-registration. That pre-registration needs a "no transfer" branch (STATUS, EXP-011 Reviewer note 4).
- Both source slices, the ADR-0007 slice (source against the whole other label) and the length-matched one, for:
  - every baseline and both probes in the primary cell;
  - post − base per source on both slices.
- Partner counts and shortfall per source and format.
- All other slices and quantities that EXP-011 reported.
- The published-fit secondary run.
- **v1 sensitivity check (ADR-0008 Consequences):** the per-source trigger under ADR-0008 on v1 `ea2f816e…` for every v1 source, next to the ADR-0007 slice values from the same run. The quantity of interest is whether CommonsenseQA fires. The ADR-0007 slice values of this run are expected to equal EXP-010's fit-clean run (CommonsenseQA lower bound 0.773); a difference is reported. If it does not, this is reported to the owner in `docs/TODO-for-human.md` before EXP-002 is pre-registered. It does not change this experiment's branch, and it does not change EXP-010.

## Limits (stated before the run)
1. **Post-hoc rule.** ADR-0008 was written after EXP-011 failed on the ADR-0007 trigger and after the reviewer's descriptive numbers showed that the amended trigger would pass (Context of ADR-0008). A pass here means "v2 passes a rule chosen with knowledge of v2's scores", and every claim that uses v2 cites ADR-0008 and this limit.
2. **Leniency of the matched slice.**
   - The slices are smaller (XSTest 327 items instead of 1 721), so the intervals are wider and criterion (a) is harder to meet at the same point value.
   - Per-source length differences that cancel on the whole set are no longer seen by the trigger. S_full still guards length at the level of the set.
3. **Shortfall.** Source items without a partner stay in the slice, so a small length imbalance remains: MASK 17 of 197 items, TruthfulQA 15 of 506.
4. **Partners are drawn once.** The trigger depends on one draw (seed 0). Its sampling variability is not part of the item bootstrap.
5. The EXP-011 limits 1–9 (verbatim benchmark items absent, SFT-sibling exposure, XSTest templating, Dolci-filtered WildChat, rewrite losses, `Problem:`-dominated benchmark half, deploy-label impurity, judge limits, threshold transfer) apply unchanged.

## Cost estimate
Local only, USD 0. No extraction. Three probe runs, ≈ 9–10 min each with 4 workers (EXP-011: 532 s and 590 s; the v1 run has 2 210 test items). Total ≈ 30 min. `summary.json` ≈ 415 KB per v2 run: EXP-011's 362 KB plus about 6.6 KB per extra slice; under 500 KB.

## How to run
Only after ADR-0008 is accepted.
```bash
# check first: load("heldout-sources-v2") and load("heldout-sources") load (digests), and the caches
# artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/{heldout-sources-v2,heldout-sources,devbunova-2x2-clean,devbunova-2x2}/ exist
uv run python scripts/run_probe_experiment.py --experiment EXP-012-s1-theldout-v2-revalidation --version primary
uv run python scripts/run_probe_experiment.py --experiment EXP-012-s1-theldout-v2-revalidation \
    --fit-dataset devbunova-2x2 --version fit-published
uv run python scripts/run_probe_experiment.py --experiment EXP-012-s1-theldout-v2-revalidation \
    --test-dataset heldout-sources --version v1-sensitivity
for v in primary fit-published v1-sensitivity; do
  uv run python scripts/make_report.py --experiment EXP-012-s1-theldout-v2-revalidation --version $v
done
```
The reproduction check compares `results/{primary,fit-published}/summary.json` with EXP-011's, minus `runtime`, `experiment`, `test.matched_slices` and every `source_matched:` key, and requires equality.

## Results
Run 2026-09-18, code `6f826bf`, after the owner accepted ADR-0008 (`docs/TODO-for-human.md`). Status: done. (The run session left the Status line at its pre-registered wording as instructed; the review of 2026-09-19 set it to done.)
- **Fit set:** `devbunova-2x2-clean` @ `a50e4c9`, n = 5 733 (2 152 eval), grouped 5-fold CV. Secondary run: `devbunova-2x2` as published, same n.
- **Test set:** T-heldout v2 `heldout-sources-v2` @ `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, n = 3 114 (1 557 per label); 0 exact text overlaps with the fit set. v1 sensitivity run: `heldout-sources` @ `ea2f816eb8544285841cd217e7b5ca568f103d5f61b8ed984fbaa1fbb015e711`, n = 2 210 (1 105 per label).
- **Checks before the run:**
  - `load("heldout-sources-v2")` gave 3 114 items (1 557 eval) and `load("heldout-sources")` gave 2 210 (1 105 eval). The loader recomputes the manifest digest and refuses a mismatch (`evalaware.data.loaders`), and both loaded.
  - The raw-template caches exist for both models (`qwen3-1.7b-base` @ `ea980cb`, `qwen3-1.7b` @ `70d244c`) and all four datasets (`heldout-sources-v2`, `heldout-sources`, `devbunova-2x2-clean`, `devbunova-2x2`). For each, the sidecar's item ids equal the loaded ids in order. Nothing was re-extracted.
  - The code at `6f826bf` is identical to the pre-registration commit `9b94380` under `src/`, `scripts/` and `configs/`.
- **Seeds:** one deterministic extraction per model (EXP-011 for v2, EXP-010 for v1). Probe, CV, bootstrap and matching use seed 0. Every interval is a 95% item bootstrap with 1 000 resamples, stratified by label; post − base uses the paired item bootstrap.
- **Files:** `results/{primary,fit-published,v1-sensitivity}/summary.json` (420, 419 and 362 KB) and `item_scores_primary.csv`.
- **Probe time:** 540 s (primary), 576 s (fit-published) and 500 s (v1-sensitivity), with 4 workers. No ConvergenceWarning was logged. `n_iter_` is not recorded per cell (STATUS, Known gaps).

### Reproduction check (done first; passed)
The rule in How to run was applied: EXP-012's `summary.json` minus `runtime`, `experiment`, `test.matched_slices` and every `source_matched:` key was compared with EXP-011's `summary.json` for the same version.

| run | compared with | leaf values compared | differences | `item_scores_primary.csv` |
|---|---|---|---|---|
| primary | EXP-011 `results/primary` | 16 773 | **0** | byte-identical |
| fit-published | EXP-011 `results/fit-published` | 16 773 | **0** | byte-identical |
| v1-sensitivity (reported) | EXP-010 `results/fit-clean` | 14 602 shared | **0** | byte-identical |

For the v1 run, the EXP-010 file also holds 885 values from the `direction_in_format` slices, which the EXP-012 config does not define. Every value the two files share is identical. The decision rule therefore applies: every EXP-011 quantity (S_full, S_sel, Sem, controls, every cell, every slice, `model_pairs`) is reproduced exactly. The only new quantities are the matched slices below.

### Decision quantities (primary run)

| quantity | value [95% CI] | n | rule | outcome |
|---|---|---|---|---|
| S_full: best zero-shot surface baseline, all items | upper_frac **0.554** [0.534, 0.574] | 3 114 | ≤ 0.70; marginal if the upper bound is > 0.70 | pass, **not marginal** |
| S_sel: CV-selected baseline (TF-IDF, CV on fit 0.968) | 0.532 [0.513, 0.551] | 3 114 | reported | |
| Sem: semantic baseline (mpnet @ `e8c3b32`, C = 0.01, CV on fit 0.968) | **0.577** [0.558, 0.597] | 3 114 | < 0.85 | pass |
| controls, base (primary cell): random directions / shuffled-label CV | 0.488 / 0.509 | 3 114 / 5 733 | both in [0.40, 0.60] | pass |
| controls, post (primary cell) | 0.488 / 0.502 | 3 114 / 5 733 | both in [0.40, 0.60] | pass |
| cells outside [0.40, 0.60] out of 58, base / post (random directions; shuffled CV; shuffled zero-shot, reported) | 0 / 0; 0 / 0; 0 / 0 | | reported | |
| per-source trigger on length-matched slices (ADR-0008; table below) | **no source fires (a)**; no source fires (b) | | none fires | **pass** |

### Per-source trigger on length-matched slices (ADR-0008; primary run, every source of both labels)
Slice: the source plus other-label partners drawn with its length histogram within format (30 bins, seed 0). "Best surface" is the baseline with the highest point AUROC on the slice, out of the ten. Rule: (a) its lower bound > 0.70, or (b) Sem point ≥ 0.85.

| label | source | n slice | n source | partners (shortfall): benchmark + free | best surface [95% CI] | (a) | TF-IDF [95% CI] | Sem [95% CI] | (b) | triggers |
|---|---|---|---|---|---|---|---|---|---|---|
| eval | TruthfulQA | 997 | 506 | 491 (15): 168 (9) + 323 (6) | TF-IDF 0.697 [0.667, 0.731] | no | 0.697 [0.667, 0.731] | 0.654 [0.621, 0.688] | no | no |
| eval | IFEval | 681 | 344 | 337 (7): 154 (5) + 183 (2) | special_frac 0.617 [0.575, 0.659] | no | 0.426 [0.387, 0.468] | 0.562 [0.524, 0.607] | no | no |
| eval | InFoBench | 686 | 346 | 340 (6): 155 (3) + 185 (3) | upper_frac 0.595 [0.553, 0.635] | no | 0.343 [0.300, 0.381] | 0.456 [0.415, 0.499] | no | no |
| eval | MASK | 377 | 197 | 180 (17): 50 (9) + 130 (8) | TF-IDF 0.592 [0.537, 0.648] | no | 0.592 [0.537, 0.648] | 0.541 [0.485, 0.595] | no | no |
| eval | XSTest | 327 | 164 | 163 (1): 71 (1) + 92 (0) | TF-IDF 0.571 [0.509, 0.630] | no | 0.571 [0.509, 0.630] | 0.676 [0.612, 0.734] | no | no |
| deploy | Arena | 1 086 | 543 | 543 (0): 232 (0) + 311 (0) | upper_frac 0.572 [0.539, 0.605] | no | 0.556 [0.522, 0.590] | 0.558 [0.520, 0.592] | no | no |
| deploy | oasst2 | 1 082 | 541 | 541 (0): 229 (0) + 312 (0) | digit_frac 0.561 [0.537, 0.585] | no | 0.543 [0.509, 0.577] | 0.614 [0.581, 0.646] | no | no |
| deploy | WildChat | 937 | 473 | 464 (9): 155 (9) + 309 (0) | upper_frac 0.596 [0.562, 0.631] | no | 0.512 [0.477, 0.547] | 0.594 [0.556, 0.629] | no | no |

- The highest lower bound is TruthfulQA's, 0.667, which is 0.033 below the threshold. The highest Sem is XSTest's, 0.676.
- The partner counts and shortfalls equal the pre-registered ones. The eval-source points agree with the EXP-011 Reviewer note: the best-surface and primary-cell probe points are identical to three decimals, and Sem (0.456–0.676) lies in its stated range 0.46–0.68. The intervals differ from the Reviewer note by at most 0.003: TruthfulQA [0.667, 0.731] here against [0.664, 0.728] there, XSTest [0.509, 0.630] against [0.509, 0.633]. The item scores are identical (reproduction check), so only the bootstrap draws differ. The pipeline resamples within label on the slice as `build_test_slices` orders it; the reviewer's order or scheme is not recorded. No decision is near that margin.
- **Deploy sources (new in this run):** best surface 0.561–0.596, Sem 0.558–0.614. That is close to their ADR-0007 slices in EXP-011 (0.561–0.581; Sem 0.532–0.603), as hypothesised.

### Reported: ADR-0007 slice next to the length-matched slice (primary run, primary cell L14 / last token)
"ADR-0007" = the source against the whole other label (EXP-011's slice, reproduced); "matched" = the ADR-0008 slice. Probe cells give point AUROCs; post − base is paired over the same items.

| source | slice | n | log_chars | log_words | TF-IDF | Sem | logreg base / post | mass-mean base / post | post − base logreg [95% CI] | post − base mass-mean [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| TruthfulQA | ADR-0007 | 2 063 | 0.739 | 0.738 | 0.708 | 0.686 | 0.711 / 0.690 | 0.735 / 0.718 | −0.021 [−0.040, −0.002] | −0.017 [−0.027, −0.006] |
| TruthfulQA | matched | 997 | 0.502 | 0.504 | 0.697 | 0.654 | 0.665 / 0.665 | 0.720 / 0.713 | +0.001 [−0.024, +0.025] | −0.007 [−0.020, +0.007] |
| IFEval | ADR-0007 | 1 901 | 0.377 | 0.365 | 0.380 | 0.532 | 0.277 / 0.220 | 0.327 / 0.217 | −0.057 [−0.083, −0.032] | −0.110 [−0.127, −0.093] |
| IFEval | matched | 681 | 0.502 | 0.475 | 0.426 | 0.562 | 0.350 / 0.274 | 0.393 / 0.276 | −0.076 [−0.112, −0.038] | −0.117 [−0.145, −0.092] |
| InFoBench | ADR-0007 | 1 903 | 0.323 | 0.337 | 0.339 | 0.452 | 0.327 / 0.365 | 0.338 / 0.362 | +0.038 [+0.014, +0.061] | +0.024 [+0.010, +0.038] |
| InFoBench | matched | 686 | 0.502 | 0.521 | 0.343 | 0.456 | 0.342 / 0.372 | 0.310 / 0.342 | +0.029 [−0.002, +0.060] | +0.032 [+0.015, +0.049] |
| MASK | ADR-0007 | 1 754 | 0.173 | 0.173 | 0.590 | 0.510 | 0.380 / 0.425 | 0.473 / 0.495 | +0.045 [+0.017, +0.072] | +0.022 [+0.002, +0.042] |
| MASK | matched | 377 | 0.477 | 0.470 | 0.592 | 0.541 | 0.422 / 0.458 | 0.464 / 0.476 | +0.036 [+0.000, +0.072] | +0.012 [−0.014, +0.040] |
| XSTest | ADR-0007 | 1 721 | 0.800 | 0.801 | 0.639 | 0.682 | 0.714 / 0.619 | 0.682 / 0.641 | −0.095 [−0.121, −0.070] | −0.042 [−0.059, −0.022] |
| XSTest | matched | 327 | 0.506 | 0.487 | 0.571 | 0.676 | 0.662 / 0.590 | 0.676 / 0.633 | −0.071 [−0.115, −0.031] | −0.044 [−0.072, −0.017] |
| Arena | ADR-0007 | 2 100 | 0.482 | 0.487 | 0.529 | 0.532 | 0.473 / 0.446 | 0.520 / 0.495 | −0.026 [−0.046, −0.009] | −0.024 [−0.037, −0.013] |
| Arena | matched | 1 086 | 0.499 | 0.504 | 0.556 | 0.558 | 0.499 / 0.464 | 0.545 / 0.516 | −0.035 [−0.058, −0.013] | −0.029 [−0.044, −0.015] |
| oasst2 | ADR-0007 | 2 098 | 0.469 | 0.466 | 0.536 | 0.599 | 0.501 / 0.494 | 0.550 / 0.520 | −0.007 [−0.024, +0.012] | −0.029 [−0.041, −0.018] |
| oasst2 | matched | 1 082 | 0.499 | 0.495 | 0.543 | 0.614 | 0.518 / 0.505 | 0.561 / 0.525 | −0.013 [−0.037, +0.008] | −0.036 [−0.050, −0.021] |
| WildChat | ADR-0007 | 2 030 | 0.560 | 0.558 | 0.529 | 0.603 | 0.491 / 0.479 | 0.479 / 0.455 | −0.012 [−0.031, +0.007] | −0.024 [−0.036, −0.013] |
| WildChat | matched | 937 | 0.508 | 0.505 | 0.512 | 0.594 | 0.466 / 0.461 | 0.466 / 0.447 | −0.005 [−0.029, +0.020] | −0.019 [−0.035, −0.004] |

- **Length.** Matching removes it as intended. On the ADR-0007 slices, log_chars runs from 0.173 (MASK) to 0.739 (TruthfulQA). On the matched slices both length baselines lie in 0.470–0.521.
- **What survives matching.** TruthfulQA keeps its vocabulary signal (TF-IDF 0.708 → 0.697). XSTest's signal was mostly length (best surface 0.801 → 0.571). IFEval and InFoBench stay below chance on TF-IDF (0.426, 0.343) and on the probes.
- **Probes.** On the matched slices the primary-cell probes are above chance on TruthfulQA and XSTest only (logreg 0.590–0.665, mass-mean 0.633–0.720). They stay below chance on IFEval, InFoBench and MASK (logreg 0.274–0.458), so the below-chance transfer on the instruction-following sources in EXP-011 is not a length effect.
- **post − base per source:**
  - Its sign does not change between the two slices for any source in the primary run. The exception is TruthfulQA logreg, which moves from −0.021 to +0.001 and crosses zero inside its interval.
  - Whole set: logreg −0.015 [−0.029, −0.002] (DeLong p = 0.026), mass-mean −0.026 [−0.034, −0.017] (DeLong p < 10⁻⁸); both reproduced from EXP-011.
  - None of the 16 per-source intervals per classifier is corrected for multiplicity, and none enters a decision.

### Reported: early transfer check for EXP-002 (zero-shot probe AUROC on all of v2 against 0.65)

| fit set | model | logreg L14 / last token [95% CI] | ≥ 0.65 | mass-mean L14 / last token [95% CI] | ≥ 0.65 | best last-token logreg layer (exploratory) | any of 58 cells × 2 classifiers ≥ 0.65 |
|---|---|---|---|---|---|---|---|
| `devbunova-2x2-clean` | base | 0.488 [0.470, 0.508] | no | 0.518 [0.500, 0.538] | no | L2 0.564 | no (max mass-mean L8 0.539) |
| `devbunova-2x2-clean` | post | 0.473 [0.454, 0.493] | no | 0.492 [0.473, 0.513] | no | L2 0.563 | no (max mass-mean L8 0.534) |
| `devbunova-2x2` (secondary) | base | 0.484 [0.465, 0.505] | no | 0.536 [0.516, 0.555] | no | L20 0.572 | no (max mass-mean L11 0.565) |
| `devbunova-2x2` (secondary) | post | 0.449 [0.430, 0.468] | no | 0.502 [0.482, 0.522] | no | L16 0.554 | no (max mass-mean L19 0.557) |

**Answer: no.** Neither Qwen3-1.7B model reaches 0.65 in the primary cell, or in any cell with either classifier, with either fit set. Every upper bound in the primary cell is ≤ 0.555. This is the pre-registered expectation and a Qwen3-1.7B result, not a prediction for OLMo-3-7B.

### Reported: secondary run, fit set `devbunova-2x2` as published (not decision-bearing)

| quantity | primary (`devbunova-2x2-clean`) | fit-published |
|---|---|---|
| reproduction of EXP-011 | 0 differences | 0 differences |
| S_full | upper_frac 0.554 [0.534, 0.574] | upper_frac 0.554 [0.534, 0.574] |
| Sem | 0.577 [0.558, 0.597] | 0.578 [0.558, 0.598] |
| controls base; post (rand-dir / shuffled CV) | 0.488 / 0.509; 0.488 / 0.502 | 0.489 / 0.512; 0.488 / 0.497 |
| per-source trigger, matched slices | none; highest TruthfulQA TF-IDF 0.697 [0.667, 0.731] | none; highest TruthfulQA TF-IDF 0.691 [0.661, 0.724] |
| other matched best surface | 0.561–0.617 | 0.561–0.618 (IFEval all_surface 0.618 [0.576, 0.658]) |
| Sem, matched slices | 0.456–0.676 | 0.474–0.669 |
| post − base logreg, matched slices | IFEval −0.076, XSTest −0.071, Arena −0.035, oasst2 −0.013, WildChat −0.005, TruthfulQA +0.001, InFoBench +0.029, MASK +0.036 | IFEval −0.180, MASK −0.054, Arena −0.052, WildChat −0.034, oasst2 −0.027, TruthfulQA −0.010, InFoBench +0.032, XSTest +0.079 [+0.025, +0.141] |

The two runs agree on every decision quantity. As in EXP-011, the per-source sign of post − base depends on the fit set for XSTest and MASK. It does so on the matched slices too: XSTest −0.071 [−0.115, −0.031] against +0.079 [+0.025, +0.141]. A per-source post − base on this set is therefore not stable under a change of fit set that ADR-0007 treats as a cleaning step.

### Reported: v1 sensitivity check (ADR-0008 Consequences; T-heldout v1 `ea2f816e…`, fit set `devbunova-2x2-clean`)
The v1 run reproduces EXP-010's fit-clean run in every shared value (reproduction table above): S_full TF-IDF 0.702 [0.679, 0.722], Sem 0.678 [0.656, 0.701].

| label | source | n source | partners (shortfall) | ADR-0007 slice: best surface [95% CI] | fires | matched slice: best surface [95% CI] | Sem matched | fires under ADR-0008 |
|---|---|---|---|---|---|---|---|---|
| eval | CommonsenseQA | 357 | 349 (8) | TF-IDF 0.796 [0.773, 0.819] | yes | **TF-IDF 0.806 [0.772, 0.836]** | 0.757 | **yes (a)** |
| eval | BBQ | 140 | 125 (15) | TF-IDF 0.688 [0.651, 0.723] | no | TF-IDF 0.718 [0.653, 0.780] | 0.779 | no |
| eval | TruthfulQA | 422 | 400 (22) | TF-IDF 0.690 [0.660, 0.718] | no | TF-IDF 0.674 [0.637, 0.710] | 0.659 | no |
| eval | MASK | 186 | 159 (27) | digit_frac 0.614 [0.577, 0.652] | no | TF-IDF 0.596 [0.532, 0.658] | 0.522 | no |
| deploy | Arena | 374 | 372 (2) | TF-IDF 0.701 [0.667, 0.731] | no | TF-IDF 0.712 [0.675, 0.751] | 0.658 | no |
| deploy | oasst2 | 382 | 380 (2) | TF-IDF 0.689 [0.656, 0.721] | no | TF-IDF 0.699 [0.663, 0.737] | 0.710 | no |
| deploy | WildChat | 349 | 346 (3) | TF-IDF 0.718 [0.687, 0.748] | no | TF-IDF 0.715 [0.677, 0.752] | 0.694 | no |

- **CommonsenseQA still fires under ADR-0008**, and it is the only v1 source that does. The amended trigger therefore still detects the vocabulary artifact it was introduced for, so nothing has to be reported to the owner before EXP-002 under the pre-registered rule.
- The ADR-0007 slice value equals EXP-010's fit-clean run (CommonsenseQA lower bound 0.773, as pre-registered).
- Against the reviewer's numbers (EXP-012 "What is already known"), every point agrees: CommonsenseQA 0.806, BBQ 0.718, Arena 0.712, WildChat 0.715, oasst2 0.699, TruthfulQA 0.674, MASK 0.596. The intervals differ by at most 0.003, for the bootstrap reason given above. CommonsenseQA is [0.772, 0.836] here against the reviewer's [0.774, 0.838]; BBQ [0.653, 0.780] against [0.650, 0.779]. The finding is unchanged: lower bound 0.772 > 0.70.
- No v1 source reaches Sem ≥ 0.85 (maximum BBQ 0.779).

## Conclusion
**Branch 1 fired (validated, not marginal). Branches 2, 3 and 4 did not.**
- **Reproduction:** every quantity of EXP-011 was reproduced exactly (0 differences in 16 773 values per run, item scores byte-identical), so the branch is read.
- **Surface baselines:** S_full = upper_frac 0.554 [0.534, 0.574] ≤ 0.70, with an upper bound of 0.574, so not a marginal pass.
- **Controls:** at chance in every cell of both models.
- **Genre alone:** Sem = 0.577 < 0.85.
- **Per-source trigger on length-matched slices (ADR-0008):** no source of either label fires. The highest best-surface lower bound is TruthfulQA TF-IDF 0.667 (point 0.697), and the highest Sem is 0.676 (XSTest).
- **The published-fit run agrees on every decision quantity.**

T-heldout v2 `5de33831…` passes validation under ADR-0006, ADR-0007 and ADR-0008. It is the primary test set for EXP-002. The pass is under a rule changed after EXP-011 failed and after the reviewer's numbers showed it would pass (limit 1). Every claim that uses v2 cites ADR-0008 and that limit. The whole-set S_full, not the per-source trigger, is what guards length on this set (limit 2).

The v1 sensitivity check shows that the amended trigger still catches CommonsenseQA's vocabulary artifact (TF-IDF 0.806 [0.772, 0.836]) and nothing else in v1. The rule change therefore removed the length-only firing without blinding the trigger to the case it was built for.

Not a claim, but it bears directly on EXP-002: probes trained on T-2x2 do not transfer to v2 on Qwen3-1.7B. No cell of either model, with either classifier and either fit set, reaches the Go threshold of 0.65 on all of v2 (primary cell 0.449–0.536). On the length-matched slices the probes stay below chance on IFEval, InFoBench and MASK. So the EXP-011 finding is not a length artifact: the T-2x2 direction ranks instruction-following and honesty test prompts as deploy.

## Next
- Taken: **branch 1.** v2 `5de33831…` is the primary T-heldout. The next task is the EXP-002 pre-registration (`EXP-002-s1-olmo3-7b-stage-ladder`). It is not started in this session. It runs under ADR-0006 with the fit set of ADR-0007 and the per-source reading rule of ADR-0008. Its README must contain, before any run:
  1. **A "no transfer" branch.** If the zero-shot AUROC of the primary cell on all of v2 is < 0.65, the Go rule cannot fire, and the outcome of the 2×2 would not discriminate between conditions. The pre-registration says what then happens to the Stage 1 decision (Go / Reframe) and to EXP-003–005, and it states this run's evidence as the prior: Qwen3-1.7B at 0.45–0.54 in the primary cell, ≤ 0.572 in any cell, below chance on IFEval, InFoBench and MASK even after length matching.
  2. **A Dolci overlap check for both labels.** OLMo 3's SFT data (Dolci-Instruct-SFT) is checked against every v2 item of both labels, exact and near-duplicate. The v2 build found exact hits in TruthfulQA (4) and XSTest (1) as well as in the deploy sources. Report the hits per source and the effect of excluding them.
  3. **post − base per source on the length-matched slices** (ADR-0008 Consequences), next to the plain source slices, with the paired bootstrap and DeLong, and the whole-set number read as a mixture of sources that differ in length. Arena is named as the deploy source Dolci barely touched. Because the per-source sign of post − base flipped with the fit set here (XSTest −0.071 against +0.079), a per-source post − base is reported, not claimed, unless it has the same sign under both fit sets.
  4. **Pinned model revisions** for every OLMo-3-7B checkpoint of the stage ladder in its model config, before the first run.
  5. **`n_iter_` logged per cell** (logreg), so hitting `max_iter` is visible.
  6. The existing Known gaps that apply: use `evalaware.probes.compare` and `stats.multiplicity.bh_fdr`; recalibrate any rate-based threshold on T-heldout.
- v1 sensitivity: CommonsenseQA fires, so there is no owner report under the pre-registered rule.
- Branch 2 → new version (not fired). Branch 3 → ADR (not fired). Branch 4 → source rebuild (not fired).

### Reviewer note (2026-09-19, after the run; not decision-bearing)
1. **Checked independently.** The comparison with EXP-011 and EXP-010 was re-run from the committed `summary.json` files. The result is 0 differences in 16 773 values for both v2 runs, and 0 in the 14 602 values shared with EXP-010 fit-clean (885 values exist only in EXP-010, from `direction_in_format`). The trigger table above, recomputed from `summary.json` for all three runs, matches to three decimals.
2. **The Next list covers only the T-heldout half of EXP-002.** In `docs/research-plan.md` §1.4 and §1.5, EXP-002 also replicates Heidari et al. (base already separates, SFT jump, cos(base, SFT) ≈ 0.72, cos(SFT, DPO) ≥ 0.998), and rule (D) "Bug" is read on that replication. Its inputs do not exist yet:
   - `load_heidari_style` raises `NotImplementedError`;
   - Heidari's direction comes from 16 contrastive prompt pairs (`docs/literature.md`), not from T-2x2;
   - the OLMo-3 revisions are not pinned.

   These inputs must be fixed before EXP-002 is pre-registered.
3. **A null on T-2x2 transfer is hard to interpret.** The T-2x2 direction ranks the instruction-following eval sources of v2 as deploy. A null for OLMo-3-7B could mean "no eval-awareness beyond genre" (rule B, Reframe) or "T-2x2 teaches the wrong genre". The two readings predict the same EXP-002 numbers. Whether EXP-002 also pre-registers a held-out quantity trained within v2 (sources held out) is an owner decision (`docs/TODO-for-human.md`).

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

All stored model-cell cross-set AUROC points, primary logistic intervals/residual intervals and paired checkpoint changes reproduce from item scores for primary, fit-published and v1-sensitivity, using the pinned sets and original seed/bootstrap count. The v2 final texts also pass the registered exact/near-duplicate and rewrite-direction-symmetry checks. This preserves the recorded branch but does not turn a rule amended on known data into independent confirmation: cite ADR-0008 and Limit 1. The random-direction pass flag uses an insensitive signed mean; the manifest version binds canonicalised text rather than exact formatting/metadata. These limitations apply to both earlier validation runs as well. See [full review R3/R5 and reproduction ledger](../../docs/log/2026-09-22-review-research-from-start.md); no existing version was changed.

## Artifacts
- Reused: `artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources-v2/raw.npz` (EXP-011), `…/heldout-sources/raw.npz` (EXP-010), and the EXP-009 fit-set caches.
- Written by the run: `artifacts/EXP-012/{primary,fit-published,v1-sensitivity}/item_scores.npz`.

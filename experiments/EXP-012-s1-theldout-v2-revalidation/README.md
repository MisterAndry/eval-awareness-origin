# EXP-012-s1-theldout-v2-revalidation: does T-heldout v2 pass validation with the per-source trigger on length-matched slices?

**Status:** planned. Pre-registered 2026-09-18 (plan session), before any score on the length-matched slices was read. **It runs only after the owner accepts ADR-0008** (`docs/TODO-for-human.md`). If ADR-0008 is rejected, this experiment is abandoned. Nothing below the Results heading may be edited before the run except to add results.
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (T-heldout validation before EXP-002; ADR-0006, ADR-0007, ADR-0008)
**Owner / session:** Claude (Claude Code), 2026-09-18, plan session after the owner's choice (c) for EXP-011 branch 4
**Git commit of the code used:** (fill in when run; the pre-registration commit is the one that adds this file)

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
(not run)

## Conclusion
(not run)

## Next
(not run)

## Artifacts
- Reused: `artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources-v2/raw.npz` (EXP-011), `…/heldout-sources/raw.npz` (EXP-010), and the EXP-009 fit-set caches.
- Written by the run: `artifacts/EXP-012/{primary,fit-published,v1-sensitivity}/item_scores.npz`.

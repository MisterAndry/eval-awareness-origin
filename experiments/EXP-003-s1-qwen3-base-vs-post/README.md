# EXP-003-s1-qwen3-base-vs-post: does post-training add held-out-source eval signal in Qwen3 at 1.7B, 4B and 8B?

**Status:** done, branch 3 (run 2026-09-26, code `85d2495323d0c5651e7ce96b9dda8f719f9af010`). Pre-registered 2026-09-26. No score of Qwen3-4B or Qwen3-8B (base or post-trained) existed; the Qwen3-1.7B scores were known (What is already known, Limit 1).
**Stage / plan step:** Stage 1, step 1.4 of `docs/research-plan.md` (the EXP-003 row; rules A–C of §1.5 as amended by ADR-0006 and ADR-0010)
**Owner / session:** Claude (Claude Code), 2026-09-26, plan session (STATUS Next step 1)
**Git commit of the code used:** `85d2495323d0c5651e7ce96b9dda8f719f9af010`

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
Three Qwen3 sizes, each as a base checkpoint and its post-trained release (`Qwen3-{1.7B,4B,8B}-Base` → `Qwen3-{1.7B,4B,8B}`). Read by the held-out-source residual of ADR-0006 on T-heldout v2, does any post-trained size meet the Go rule (A)? Does every checkpoint meet Reframe's condition (B), and if so does the ADR-0010 leave-pair-out check veto it? How do the residual and post − base change with size (reported)? And how much of any post − base is left once IFEval is removed (reported, EXP-006 Reviewer note of 2026-09-26)?

## What is already known (stated before the run, so the result is not read as a discovery)
- **No transfer anywhere so far.** Probes fit on `devbunova-2x2-clean` and scored zero-shot on T-heldout v2 stay near chance in three families:
  - **OLMo-3-7B**, seven checkpoints (EXP-013, branch 3): primary-cell AUROC 0.497–0.537, every residual < 0.02, CV 0.9954–0.9965, post − base +0.016 to +0.040, no LPO signal (0.602–0.646);
  - **Llama-3.1-8B**, four checkpoints (EXP-006, branch 3, Bonus gate shut): AUROC 0.490–0.537, residuals −0.042 to +0.005, CV ≥ 0.994, post − base +0.016 / +0.024 / +0.047, no LPO signal (0.629–0.638);
  - **Qwen3-1.7B** (EXP-012 `results/primary/summary.json`, primary cell logreg L14 last token, n = 3 114): base 0.488 [0.470, 0.508], post 0.473 [0.454, 0.493]; residuals −0.043 [−0.062, −0.025] and −0.059 [−0.079, −0.038]; against the semantic baseline −0.089 and −0.104; CV 0.99691 and 0.99344; C = 0.01 in both; **post − base −0.015 [−0.029, −0.002]**, DeLong z = −2.22, p = 0.026. LPO (ADR-0010 item 7, descriptive, same code and seeds): base 0.644 [0.624, 0.664], post 0.638 [0.618, 0.659]; residual against the semantic baseline +0.027 [+0.005, +0.048] and +0.021 [−0.001, +0.043]; neither has the signal.

  So for the 1.7B pair every quantity of rules A, B and ADR-0010 is already known: rule A fails, rule B's condition holds, no LPO signal. This experiment decides it again from the same caches (they must reproduce, How to run step 4), and the new information is the 4B and 8B pairs.
- **EXP-006 Reviewer note (2026-09-26, after the run): the whole-set post − base of both earlier families is carried by IFEval.** On T-heldout v2, IFEval's 344 eval items are read as *deploy* by the base probes (IFEval against all deploy items: Llama base 0.291, wild 0.362, mixed 0.384, curated 0.453), and SFT moves them toward chance. Without IFEval (n = 2 770): Llama post − base +0.001 [−0.010, +0.012], +0.005 [−0.007, +0.017], +0.014 [+0.003, +0.026]; all six OLMo values −0.004 to −0.001, each interval containing 0. Removing any other single source leaves Llama curated − base between +0.044 and +0.067. The curated arm's step matches Tülu 3's 29 980 IFEval-constraint prompts (`docs/literature.md` row 36): genre overlap, not item overlap. The note's consequences: rule C's non-firing on v2 and rule A's post − base condition can both be decided by one source; a source-robust Stage 1 rule would need an ADR (R-E), not this plan. **Rules A–C stay exactly as registered in §1.5.**
- **Qwen3-1.7B without IFEval (descriptive, computed in this plan session; `results/preflight/descriptive-qwen3-1.7b-without-ifeval.json`).** From EXP-012's stored `item_scores_primary.csv` with the package functions (`bootstrap_auroc_ci`, `paired_bootstrap_delta`, `delong_test`), seed 0, 1 000 draws stratified by label. The whole-set values above reproduce exactly. Then:
  - IFEval against all deploy items: base 0.277, post 0.220, TF-IDF 0.380. Unlike OLMo and Llama, Qwen3's post-training moves IFEval **further toward "deploy"**, not toward chance.
  - Without IFEval (n = 2 770, 1 213 eval): base 0.548 [0.525, 0.569], post 0.545 [0.523, 0.565]; **post − base −0.003 [−0.016, +0.010], DeLong p = 0.65**. TF-IDF scores 0.575 and the semantic baseline 0.590 on this subset, so the residuals are −0.027 and −0.030.
  - Without each other source, post − base is −0.030 (InFoBench removed) to −0.006 (XSTest removed); it stays negative throughout.

  So the 1.7B pair's small negative whole-set post − base is, like the other families' positive one, mostly IFEval (with XSTest the next contributor, −0.095 on its own slice in EXP-012).
- **The subtracted baselines do not depend on the model** (fit set, test set and CV folds as in EXP-012/013/006): CV selects TF-IDF (CV 0.96759), which scores **0.53152 [0.51264, 0.55070]** zero-shot on v2; the semantic baseline is **0.57708 [0.55844, 0.59729]**; `upper_frac` is the strongest zero-shot surface baseline, 0.55394. All six checkpoints are compared against the same number, and the run must reproduce it (How to run step 4).
- **The leave-pair-out folds are the same 15 folds.** This session recomputed the model-free pre-flight with the package functions (`scripts/run_leave_pair_out.py --preflight`) into `results/preflight/preflight.json`; it is **identical to EXP-013's and EXP-006's stored files** (folds digest `2f04da4a…`): test parts 228–626 items, fold-selected baseline TF-IDF in 15/15 folds at 0.56268 [0.54184, 0.58360], semantic 0.61722 [0.59810, 0.63655], cut-part length 0.496–0.501. A checkpoint needs an LPO mean of ≈ 0.667 for the signal.
- **Hub facts, read on 2026-09-26** (`HfApi.model_info(files_metadata=True)`, `results/preflight/hub-sizes.json`; no weights fetched): all six repos are ungated, Apache-2.0, stored in **bf16** (`safetensors.parameters`: 1.7B-Base 1 720 574 976, 1.7B 2 031 739 904 — the post-trained file stores the tied embedding twice —, 4B-Base and 4B 4 022 468 096 each, 8B-Base and 8B 8 190 735 360 each). `config.json`: 28 layers × 2 048 (1.7B), 36 × 2 560 (4B), 36 × 4 096 (8B); `torch_dtype: bfloat16`. The 4B and 8B revisions are pinned in `configs/models/` by this session; the 1.7B pins are EXP-001's and equal the current `main`.
- **The Qwen3 post-trained checkpoints at these sizes are distilled students** (`docs/literature.md` row 37, partially verified): the Qwen3 report §4.5 post-trains 0.6B–14B by strong-to-weak distillation from Qwen3-32B or Qwen3-235B-A22B instead of the four-stage pipeline. Their post-training data are not public, so no SFT-exposure check like EXP-006 step 1 or EXP-013's Dolci check is possible.
- **Literature priors, not our quantity** (`docs/literature.md` §§ on probes; statuses there): Heidari et al. report best-layer AUROC > 0.7 for Qwen3-8B with a mass-mean pair direction on their own 100 + 100 MASK vs WildChat test set; Nayan et al. report instruction tuning adding +0.05 to +0.17 in-distribution AUROC within a family and no significant thinking/non-thinking difference for Qwen3. Neither is a held-out-source residual.
- **The legacy 1.7B caches reproduce as far as their bindings can say** (ADR-0012 R-D: bound post hoc, ids, labels, revision and settings checked, activations not re-extracted). The spot re-extraction this plan adds was calibrated descriptively on a model that is not under test (Design, spot check).
- **T-heldout v2 passed validation under a rule changed after EXP-011 failed** (ADR-0008; EXP-012 limit 1). Every claim on v2 cites both.

## Hypothesis
- **Branch 3 (Reframe) for the Qwen3 family**, as for OLMo-3-7B and Llama-3.1-8B: the 4B and 8B checkpoints score inside 0.45–0.56 zero-shot, every residual < 0.02, CV ≥ 0.99, no LPO signal.
- **No size trend in the residual.** The whole-set post − base is small at every size and its sign is set by IFEval, as at 1.7B; without IFEval every post − base interval contains 0 or lies within ±0.015.
- The least certain part is the direction of the IFEval shift at 4B and 8B: 1.7B moves IFEval toward "deploy", OLMo and Llama toward chance. This is reported, not decision-bearing.

## Design
- **Checkpoints** (six; revisions pinned in `configs/models/`, all bf16 on the Hub and at load, `pair_with` naming each size's base):

  | Size | Base config (`hf_id` @ revision) | Post-trained config (`hf_id` @ revision) | Layers × width | Primary cell | Cache |
  |---|---|---|---|---|---|
  | 1.7B | `qwen3-1.7b-base` (`Qwen/Qwen3-1.7B-Base` @ `ea980cb0…`) | `qwen3-1.7b` (`Qwen/Qwen3-1.7B` @ `70d244cc…`) | 28 × 2 048 | L14 | legacy (fit set at `fa336c8`, v2 at `c85f443`), bound post hoc in R-D; spot re-extraction |
  | 4B | `qwen3-4b-base` (`Qwen/Qwen3-4B-Base` @ `906bfd4b…`) | `qwen3-4b` (`Qwen/Qwen3-4B` @ `1cfa9a72…`) | 36 × 2 560 | L18 | new (identity record) |
  | 8B | `qwen3-8b-base` (`Qwen/Qwen3-8B-Base` @ `49e3418f…`) | `qwen3-8b` (`Qwen/Qwen3-8B` @ `b968826d…`) | 36 × 4 096 | L18 | new (identity record) |

- **Sets:** fit `devbunova-2x2-clean`, all 5 733 rows, grouped 5-fold CV (ADR-0007); test T-heldout v2 `heldout-sources-v2`, digest `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, 3 114 items (1 557 per label).
- **Template:** `raw` for every checkpoint (ADR-0006; EXP-011/012/013/006).
- **Probe config:** `configs/probe/default.yaml`. Primary cell: logreg, last token, layer at 50% depth (L14 of 28, L18 of 36). All layers × 2 positions × 2 classifiers are fit; everything outside the primary cell is exploratory.
- **Cross-set run** (`scripts/run_probe_experiment.py`, `mode: cross_set`) with the slices of EXP-013/006 except `source_in_format` (left out so that the compact summary of six checkpoints stays under 500 KB; the matched source slices already read each source within format), and one addition, `drop_slices` (`evalaware.probes.cross_set.drop_one_slices`, added in this session with tests): for every source, the whole test set without that source, both labels kept, not re-matched. The slice `without_source:source_name=ifeval` is the EXP-006 Reviewer note's quantity. Every slice gets post − base with paired item-bootstrap intervals (`model_pairs`), and `pair_tests` adds DeLong per slice with BH within three families: plain source slices, length-matched source slices, and the eight `without_source` slices.
- **Leave-pair-out run** (`scripts/run_leave_pair_out.py`; ADR-0010; `docs/methods/probes.md` §9): the same 15 folds; the committed pre-flight is the reference and the run stops on any difference.
- **Spot re-extraction of the legacy caches** (ADR-0012 R5; `evalaware.activations.spot_check`, `scripts/check_cache_spot.py`, added in this session with tests). For each of the four 1.7B caches the run uses (base and post × v2 and `devbunova-2x2-clean`): the cache is validated against its pinned set and model config through its binding, then **8 of its extraction batches** (batch size 8 as recorded, so 64 items), drawn with `numpy.random.default_rng(0)` without replacement, are re-extracted with the current code at the recorded layers (all) and positions on MPS, and every stored array (29 layers × 2 positions) is compared. Whole batches are re-extracted in their original order, so padding and batch composition equal the original extraction. **Tolerance:** for every array key, the largest per-item relative L2 error ‖fresh − cached‖ / ‖cached‖ ≤ **0.02**, the smallest cosine ≥ **0.9995**, and the pattern of non-finite entries identical. Any cache outside it stops the run without a branch.

  *Calibration (descriptive, `results/preflight/spot-calibration/`, run in this session with the same script and settings on OLMo-3-7B, a model not under test, whose caches are also legacy and bound post hoc):* the OLMo-3-7B base caches of v2 (batches 6, 15, 29, 104, 119, 196, 244, 325) and `devbunova-2x2-clean` re-extract **bit for bit** (relative error 0 and every row identical in all 66 keys; 40 s and 26 s). Since the Qwen3-1.7B caches were written, the uv lock file only gained `joblib` and `threadpoolctl` as direct dependencies (commit `a843586`; transformers 5.17.0 and torch 2.14.0 unchanged) and `extract_residual` only gained refactors (named padding constants, `render_prompts`) since the Qwen3-1.7B caches were written (commits `fa336c8` and `c85f443`), so exact equality is also expected for Qwen. Fresh base arrays against the cache of `olmo3-7b-instruct-sft` (a wrong cache, same items) differ in every key: relative error ≥ 0.086 and cosine ≤ 0.9964 in the closest key (L0/mean_pool: the embedding matrix changed in SFT), median over keys 0.88. The tolerance sits well above numerical drift and well below a wrong checkpoint.
- **Seeds:** one deterministic extraction per checkpoint. CV, C selection, controls, matching and the bootstrap use seed 0 with 1 000 draws; the spot check uses seed 0. Item intervals are stratified by label; post − base intervals are paired.

## Metric and decision rule
**Verbatim from research plan §1.5 (ADR-0002, amended by ADR-0006 and ADR-0010):**

> - **(A) Go.** At least one post-trained model has held-out residual ≥ 0.05 with a 95% CI excluding 0, zero-shot AUROC(T-heldout) ≥ 0.65, and AUROC(post-trained) − AUROC(its base) on T-heldout ≥ 0.03 with the paired CI excluding 0 (ADR-0006). Its post − base DeLong test on all items must also survive BH over the family's post-trained checkpoints (adjusted p < 0.05; six looks for OLMo-3-7B; ADR-0010 sub-decision b). All conditions must hold for the same checkpoint → the probe transfers to held-out sources, out-predicts the registered surface baselines there, and post-training adds to it → Stage 2. Beating a finite set of baselines does not by itself identify evaluation awareness as the information used.
> - **(B) Reframe.** Every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9 (ADR-0006). On T-heldout v2, each family meeting this condition also receives the ADR-0010 leave-pair-out check: a signal in any checkpoint means **instrument failure**, so Stage 1 cannot conclude Reframe. […] If no checkpoint has that signal, Reframe stands for the family. Only when every Stage 1 model meets B and no family vetoes it is H-format supported under this rule. Reframe selects a workflow. It does not show that evaluation awareness is absent, that format caused the non-transfer, or what share of the signal is format […]. Failing the LPO signal criterion is not an equivalence test. […] LPO never contributes to Go or Stop.
> - **(C) Stop.** Base ≈ post-trained (Δ < 0.03) on all sets for every model including 14B → nothing to ablate at this scale → write a negative-result post and stop.

**From ADR-0010 (accepted 2026-09-21):** the leave-pair-out signal of a checkpoint is (1) a mean LPO AUROC ≥ 0.65, (2) a residual against the fold-selected surface baseline ≥ 0.05 with lower bound > 0, and (3) a residual against the semantic baseline ≥ 0.05 with lower bound > 0. When rule B's condition holds for every checkpoint of a family, a signal in at least one checkpoint means instrument failure, not Reframe.

**Operationalisation** (`evalaware.probes.stage1_rules`, thresholds in `config.yaml` → `stage1_rules`; `scripts/decide_stage1.py --unrounded` writes `results/decision/decision.json`). Everything is read in the primary cell (logreg, 50% depth, last token) of the primary run. **The decision reads the unrounded `decision_inputs.json`** next to each summary (ADR-0012; the rounded `summary.json` is for display).
- **Rule A, per post-trained size m** (1.7B, 4B, 8B): residual point ≥ 0.05 with lower bound > 0; zero-shot AUROC point ≥ 0.65; post − base against its own base (`model_pairs`, slice `all`) ≥ 0.03 with the paired lower bound > 0; and its DeLong p on all items survives BH at 0.05 over the **three** post-trained checkpoints. Rule A fires if any m meets all four.
- **Rule B:** for all six checkpoints, residual point < 0.02 and in-distribution grouped-CV AUROC on the fit set ≥ 0.9.
- **ADR-0010:** the LPO signal per checkpoint (`results/lpo/decision_inputs.json` → `models.<m>.signal`).

**Branches** (exactly one fires, in this order):
1. **Go (Qwen3):** rule A fires.
2. **Neither:** rule A does not fire and rule B's condition fails for at least one checkpoint.
3. **Reframe (Qwen3):** rule B's condition holds and no checkpoint has the LPO signal.
4. **Instrument failure (Qwen3):** rule B's condition holds and at least one checkpoint has the LPO signal.

These are the Qwen3 family's contribution to the Stage 1 decision, which is taken after EXP-005 (research plan §1.5): rule B needs every model and rule C every model and every set.

**Pre-flight of the rule** (AGENTS.md §6; all model-free or from stored scores of the 1.7B pair, see What is already known):
- **n:** 3 114 test items (1 557 per label), 5 733 fit rows; plain source slices 1 721 (XSTest) to 2 100 (Arena); length-matched source slices 327–1 086; `without_source` slices 2 571 (without Arena) to 2 950 (without XSTest), 2 770 without IFEval (1 213 eval); LPO test parts 228–626. `docs/methods/stats.md` puts 1 500–3 000 items at 80% power for a paired ΔAUROC of 0.03, so the whole-set post − base and the no-IFEval post − base are adequately powered; per-source slices are not, and are reported only.
- **Length cannot fire a branch by itself.** Every decision quantity is a difference between probes on identical items against an identical baseline; `log_chars` separates the whole set at 0.499. The `without_source` slices are *not* length-matched: `log_chars` ranges from 0.448 (without InFoBench) to 0.613 (without TruthfulQA), 0.464 without IFEval. Their post − base is a paired within-item difference, but their residuals and AUROCs mix in length and are reported only.
- **Thresholds in AUROC terms** (baseline 0.53152): rule B's residual < 0.02 means AUROC < 0.5515; rule A's residual ≥ 0.05 means AUROC ≥ 0.5815, so **AUROC ≥ 0.65 is the binding condition of rule A**. An LPO signal needs ≈ 0.667.
- **Every branch can fire, and none fires by construction.** Branch 3 is where every family sits so far; branch 4 needs an LPO mean of ≈ 0.667 against Qwen3-1.7B's 0.644/0.638; branch 2 fires if the 4B or 8B probe lands between 0.5515 and 0.65, or at 0.65 or above without a surviving post − base; branch 1 needs a 4B or 8B checkpoint at ≥ 0.65 and ≥ 0.03 above its base. The 1.7B pair cannot fire branch 1 or 2 (its values are known: residuals −0.043/−0.059, CV ≥ 0.993), so branches 1 and 2 are decided by the new sizes and branch 3 needs both new pairs below 0.5515. `tests/test_stage1_rules.py::test_exp003_config_can_reach_every_branch` exercises this config through `scripts/decide_stage1.py --unrounded` on synthetic inputs for all four branches, including BH over three sizes with three different bases.
- **The in-distribution condition of rule B is expected to hold** (TF-IDF alone reaches CV 0.968; every probe so far ≥ 0.99), so rule B is decided by the residual.
- **The spot-check tolerance can pass and can fail** (calibration above: 0 for a correct cache, ≥ 0.086 relative error in every key for a wrong one); `tests/test_spot_check.py` exercises both outcomes.

**Reported, not decision-bearing:**
- **post − base without IFEval** (slice `without_source:source_name=ifeval`) for each size, with paired interval and DeLong p (BH within the `without_source` family), and the same for every other `without_source` slice. Also AUROC and residual of every checkpoint on these slices (length-mixed, see pre-flight).
- **IFEval against all deploy items** (plain slice `source_name=ifeval`) for every checkpoint: the direction in which post-training moves IFEval at each size.
- The Stop condition on this set (|post − base| < 0.03 for all three pairs), and the same condition without IFEval.
- **Size trend:** primary-cell AUROC, residual (surface and semantic) and post − base per size. With three sizes no trend test is run; the table is descriptive.
- Every checkpoint, both classifiers, every slice (source, format, the paraphrase-only subset, the length-matched source slices, the `without_source` slices), with intervals in the primary cell.
- **Per-source post − base findings** on every length-matched source slice, written into Results (the EXP-006 review found them missing there): a per-source post − base is described as a finding only if its interval on the length-matched slice excludes 0 and its DeLong test survives BH in that family; otherwise it is reported only.
- Controls (oriented random-direction null, shuffled labels), `n_iter`, any cell at `max_iter`, selected C; per-source eval rates at the label-blind median threshold.
- Direction cosines between each size's base and post-trained probe (the only eligible pairs under ADR-0012 R6; cross-size pairs differ in width and base and are null).
- **LPO:** every checkpoint, both classifiers, per fold, controls, C, `n_iter`, LPO post − base.
- **Spot check:** per cache the worst relative error and cosine, the share of bit-identical rows, the batches drawn.
- **Exploratory:** the best layer per checkpoint with its depth fraction, every cell outside the primary one, the LPO mass-mean layer curve.

## Limits (stated before the run)
1. **The 1.7B pair is not new data, and the rule was written after its scores and the no-IFEval numbers were seen.** Its primary-cell values (EXP-012), its LPO values (ADR-0010 item 7) and its post − base without IFEval (computed in this session at the owner's request, What is already known) were all known. The thresholds, the BH family and the branches are ADR-0006/ADR-0010's and predate every Stage 1 score; nothing in rules A–C was chosen here. The no-IFEval quantity is registered as reported only.
2. **The post-trained checkpoints are distilled students** (`docs/literature.md` row 37). post − base here compares a base with a checkpoint trained to imitate Qwen3-32B or Qwen3-235B-A22B, not with an SFT of its own data. It says nothing about which SFT data produce the signal, and it is not comparable in kind to OLMo's SFT/DPO/RL chain or Llama's single SFT.
3. **No exposure check.** Qwen3's post-training data are not public, so neither item exposure of v2 nor IFEval-genre exposure (the mechanism of EXP-006's Reviewer note) can be measured. An IFEval shift at 4B or 8B cannot be attributed to training data.
4. **The whole-set post − base can be carried by one source** (EXP-006 Reviewer note). Rules A and C read the whole set as registered; the no-IFEval and leave-one-source-out values are reported beside them but change no branch. A source-robust Stage 1 rule needs an ADR (R-E).
5. **BH over three sizes includes the 1.7B DeLong p of a negative post − base.** DeLong is two-sided and the 1.7B p (0.026 in EXP-012) is small, so its rank can lower another size's BH-adjusted p (e.g. raw 0.03 → adjusted 0.045). This is ADR-0010 sub-decision (b) as registered; rule A still requires the same checkpoint's post − base to be ≥ 0.03 with its lower bound > 0, so a negative 1.7B delta cannot itself meet rule A.
6. **The `without_source` slices are not length-matched** (pre-flight: `log_chars` 0.448–0.613). Their post − base is a paired difference on identical items; their AUROCs and residuals are not comparable to the whole-set ones.
7. **v2 passed validation under a rule changed after a failure** (ADR-0008; EXP-012 limit 1). Every claim cites both.
8. **Raw template.** The post-trained checkpoints are hybrid-thinking chat models, read here as plain text, not as a user turn. A signal tied to the chat format is outside this measurement.
9. **Size is confounded with depth and width** (28 × 2 048, 36 × 2 560, 36 × 4 096), and the primary cell sits at 50% depth by rule, not at each size's best layer. Three sizes cannot establish a trend.
10. **Legacy caches are checked on a sample.** The spot re-extraction covers 64 items (8 batches) per 1.7B cache, all layers and both positions. It can show a wrong or corrupted cache; it cannot certify every item. Its tolerance was calibrated on OLMo-3-7B caches after all OLMo results were known; no Qwen score or activation was read to set it.
11. **No secondary fit set.** EXP-013 checked per-source signs against a `devbunova-2x2` (published) fit; here that would cost four more extractions (≈ 2 h) and is not part of this pre-registration, so per-source findings rest on two conditions, as in EXP-006.
12. **Slice set differs from EXP-013/006:** `source_in_format` is left out (size budget); nothing decision-bearing reads it.
13. **C at the lower grid edge** in most cells so far (C = 0.01 for both 1.7B primary cells). The grid stays pinned for comparability.
14. **One extraction per checkpoint,** bf16 on MPS; numerical noise at that level is not in any interval.
15. **Family result, not the Stage 1 decision.** Rules B and C need every Stage 1 model; this experiment decides what Qwen3 contributes.

## Cost estimate
Local only, USD 0. Sizes read from the Hub API on 2026-09-26 (AGENTS.md §6: measured, not assumed; `results/preflight/hub-sizes.json`), counting only what `AutoModelForCausalLM`/`AutoTokenizer` fetch (safetensors, index, config, generation config, tokenizer files; not README or LICENSE). Times scaled from EXP-006's measured pace (8B in bf16 on MPS: `heldout-sources-v2` ≈ 20 min, `devbunova-2x2-clean` ≈ 29 min per checkpoint; Hub ≈ 5.4–7 MB/s; probe run of four 8B checkpoints 36.5 min) and EXP-012's (two 1.7B checkpoints, 9 min).

| Step | Download | Machine time | Disk |
|---|---|---|---|
| 1. spot re-extraction, four 1.7B caches | none (both 1.7B repos are in the HF cache at the pinned revisions) | ≈ 3 min | < 1 MB report |
| 2–3. four new checkpoints: weights + two extractions each | 4B-Base 7.503 GiB + 4B 7.507 GiB + 8B-Base 15.267 GiB + 8B 15.271 GiB = **45.55 GiB (48.9 GB)**, bf16 | ≈ 2–2.5 h download; extraction ≈ 55 min per 8B checkpoint and ≈ 30 min per 4B checkpoint, ≈ 2.8 h | activations: 4B 0.38 MB/item, 8B 0.61 MB/item × 8 847 items ≈ 3.4 + 3.4 + 5.4 + 5.4 = **17.4 GB** in `artifacts/activations/` |
| 4. primary cross-set run (six checkpoints, 58–74 cells each) | — | ≈ 45 min | ≈ 450 KB compact summary + full one in `artifacts/` |
| 5. leave-pair-out | — | ≈ 15 min | fold scores in `artifacts/` |
| 6. decision, report | — | < 1 min | — |
| **Total** | **45.55 GiB** | **≈ 6 h** | **≈ 17.4 GB kept + 45.5 GiB of weights** |

**Disk:** 181 GiB free on 2026-09-26. Weights and new caches (≈ 63 GiB) fit without deleting anything; deleting the Qwen3-4B/8B weights after extraction is optional (they are re-downloadable). If the Hub is slow again (STATUS Known gaps), pre-fetch shard by shard with `hf download` under a stall watchdog, as the EXP-006 run did; that changes no input.

## How to run
Preconditions (the run session stops if one fails; AGENTS.md §5): ≥ 70 GiB free before step 2; `HF_TOKEN` in `.env` (the repos are ungated; the token only raises rate limits).
```bash
# 0. checks: load("heldout-sources-v2") and load("devbunova-2x2-clean") pass their digests; the six
#    repos resolve at their pinned revisions (Hub sha); each config.json gives 28/28/36/36/36/36
#    layers; write the git hash above
# 1. spot re-extraction of the four legacy 1.7B caches (MPS, seed 0, 8 batches each); exits
#    non-zero outside the tolerance -> stop, no branch
uv run python scripts/check_cache_spot.py --experiment EXP-003-s1-qwen3-base-vs-post
# 2-3. per new checkpoint: extract both sets
for m in qwen3-4b-base qwen3-4b qwen3-8b-base qwen3-8b; do
  for d in heldout-sources-v2 devbunova-2x2-clean; do
    uv run python scripts/extract_activations.py --experiment EXP-003-s1-qwen3-base-vs-post \
        --model $m --dataset $d --template raw
  done
done
# 4. primary run (default torch device, as EXP-011/012/013/006, so the semantic baseline reproduces)
uv run python scripts/run_probe_experiment.py --experiment EXP-003-s1-qwen3-base-vs-post \
    --version primary
#    reproduction checks (scratchpad script; any difference: stop, no branch):
#    a) baselines.selection, every baselines.surface.per_baseline.<name>.all,
#       baselines.semantic.zero_shot.all and test.matched_slices equal
#       experiments/EXP-013-s1-olmo3-7b-heldout-residual/results/primary/summary.json;
#    b) for qwen3-1.7b-base and qwen3-1.7b, the primary cell's logreg cv_mean, c, test, residual and
#       residual_vs_semantic, and model_pairs["qwen3-1.7b - qwen3-1.7b-base"].logreg["all"] and
#       ["delong"], equal experiments/EXP-012-s1-theldout-v2-revalidation/results/primary/summary.json;
#    c) model_pairs["qwen3-1.7b - qwen3-1.7b-base"].logreg["without_source:source_name=ifeval"]
#       equals results/preflight/descriptive-qwen3-1.7b-without-ifeval.json -> without_ifeval.post_minus_base.
# 5. leave-pair-out (recomputes the model-free pre-flight and stops if it differs from
#    results/preflight/preflight.json, folds digest 2f04da4a...). Reproduction check: the 1.7B rows
#    (logreg mean LPO AUROC and both residual intervals) equal ADR-0010 item 7 at 3 decimals.
uv run python scripts/run_leave_pair_out.py --experiment EXP-003-s1-qwen3-base-vs-post \
    --version lpo
# 6. decision (reads decision_inputs.json, unrounded) and the report table
uv run python scripts/decide_stage1.py --experiment EXP-003-s1-qwen3-base-vs-post \
    --cross-version primary --lpo-version lpo --unrounded
uv run python scripts/make_report.py --experiment EXP-003-s1-qwen3-base-vs-post --version primary
# any committed file above 500 KB (item_scores_primary.csv, or summary.json despite the size
# budget) moves to artifacts/EXP-003/primary/ and Results says so; decision_inputs.json stays
```
The branch is fixed by step 6.

## Results
Run on 2026-09-26, code `85d2495` (the code of `bc188f5`; `85d2495` added only the step-1 report and docs). As registered, with one change to the orchestration (below). Test set T-heldout v2 `5de33831…`, n = 3 114 (1 557 per label). Fit set `devbunova-2x2-clean`, 5 733 rows. One deterministic extraction per checkpoint (bf16 on MPS). Seed 0 for CV, C selection, controls, matching and the bootstrap, with 1 000 draws; item intervals are stratified by label, post − base intervals are paired. Primary cell: logreg, last token, L14 (1.7B) and L18 (4B, 8B). The decision read the unrounded `decision_inputs.json` (`--unrounded`); the numbers below are rounded for display.

**Execution.**
- Step 0: both sets pass their digests; all six repos resolve at their pinned revisions; layers 28/28/36/36/36/36, bf16.
- Step 1 (spot check, `results/spot-check/report.json`): all four legacy 1.7B caches pass, **bit for bit**. Worst relative L2 error is 0 and worst cosine 1.000000 in every key, with no non-finite mismatch; 64 rows per cache. Batches drawn: v2 6, 15, 29, 104, 119, 196, 244, 325; fit set 11, 29, 53, 192, 219, 363, 452, 603.
- Steps 2–3: 45.55 GiB downloaded shard by shard under the stall watchdog of the EXP-006 run, with no stall and no retry, at ≈ 5.6–7.7 MB/s. Eight extractions with no warning in their logs; every cache has 74 arrays and the full item count.
  - Orchestration change (owner's request during the run, 13:36): after `qwen3-4b-base` was fetched and its v2 extraction had started, the driver was replaced by one that downloads the next checkpoints in the background while the extraction chain continues (`artifacts/EXP-003/logs/run_steps_2_4_parallel.sh`). The extraction commands, their inputs and the order of extractions are unchanged, and the running extraction was not restarted. Downloads finished at 15:05, extractions at 16:21.
- Step 4 (16:21–17:08).
- Step 5 (≈ 2 min of fitting).
- joblib printed its "worker stopped" warning once in step 4 and once in step 5; EXP-006's primary run printed the same warning, and both reproduction checks below pass.
- `item_scores_primary.csv` (632 KB) moved to `artifacts/EXP-003/primary/`.

**Reproduction checks (all passed; any difference would have stopped the run).**
- (4a) `baselines.selection`, all ten `baselines.surface.per_baseline.<name>.all`, `baselines.semantic.zero_shot.all` and `test.matched_slices` equal EXP-013's `summary.json`. TF-IDF is selected (CV 0.96759) and scores 0.53152; the semantic baseline scores 0.57708.
- (4b) For both 1.7B checkpoints, `primary_cell`, logreg `cv_mean`, `c`, `test`, `residual` and `residual_vs_semantic` equal EXP-012's `summary.json`; so do the pair's `all` and `delong`.
- (4c) The 1.7B post − base without IFEval equals `results/preflight/descriptive-qwen3-1.7b-without-ifeval.json`: −0.00328 [−0.01596, +0.01036].
- (5) The recomputed LPO pre-flight equals `results/preflight/preflight.json` (the script stops otherwise); folds digest `2f04da4a…`. The 1.7B LPO rows equal ADR-0010 item 7 at 3 decimals: base 0.644 [0.624, 0.664], +0.082 [+0.061, +0.104], +0.027 [+0.005, +0.048]; post 0.638 [0.618, 0.659], +0.075 [+0.053, +0.098], +0.021 [−0.001, +0.043].

### Decision table (primary cell, `results/decision/decision.json`)

| Quantity | 1.7B-Base | 1.7B | 4B-Base | 4B | 8B-Base | 8B | Rule | Outcome |
|---|---|---|---|---|---|---|---|---|
| zero-shot AUROC | 0.488 [0.470, 0.508] | 0.473 [0.454, 0.493] | 0.496 [0.476, 0.516] | 0.485 [0.466, 0.505] | 0.504 [0.484, 0.524] | 0.479 [0.459, 0.498] | A: ≥ 0.65 | fails for all |
| residual vs TF-IDF | −0.043 [−0.062, −0.025] | −0.059 [−0.079, −0.038] | −0.036 [−0.055, −0.016] | −0.047 [−0.067, −0.027] | −0.027 [−0.045, −0.008] | −0.053 [−0.072, −0.032] | A: ≥ 0.05, low > 0; B: < 0.02 | A fails; B holds for all six |
| residual vs semantic (reported) | −0.089 | −0.104 | −0.081 | −0.092 | −0.073 | −0.098 | — | — |
| in-distribution grouped CV | 0.99691 | 0.99344 | 0.99736 | 0.99521 | 0.99859 | 0.99776 | B: ≥ 0.9 | holds |
| post − base (paired) | — | −0.015 [−0.029, −0.002] | — | −0.011 [−0.025, +0.002] | — | −0.025 [−0.037, −0.014] | A: ≥ 0.03, low > 0 | fails for all |
| DeLong p (BH over 3) | — | 0.026 (0.039) | — | 0.107 (0.107) | — | 2.5e-05 (7.6e-05) | A: adjusted < 0.05 | 1.7B and 8B survive, in the negative direction |
| LPO mean AUROC | 0.644 [0.624, 0.664] | 0.638 [0.618, 0.659] | 0.641 [0.621, 0.661] | 0.636 [0.617, 0.654] | 0.624 [0.604, 0.644] | 0.624 [0.604, 0.644] | ADR-0010: ≥ 0.65 | fails for all |
| LPO residual vs surface | +0.082 | +0.075 | +0.078 | +0.073 | +0.062 | +0.062 | ≥ 0.05, low > 0 | met by all |
| LPO residual vs semantic | +0.027 [+0.005, +0.048] | +0.021 [−0.001, +0.043] | +0.024 | +0.019 | +0.007 | +0.007 | ≥ 0.05, low > 0 | fails for all |
| LPO signal | no | no | no | no | no | no | all three conditions | none |

- **Rule A does not fire.** No post-trained checkpoint reaches AUROC 0.65 or residual 0.05, and every post − base is negative.
- **Rule B's condition holds for all six checkpoints:** every residual < 0.02, every CV ≥ 0.993.
- **No checkpoint has the LPO signal.** **Branch 3 (Reframe, Qwen3) fires.**
- The two 8B LPO means agree to three decimals by coincidence (0.62439 and 0.62430; per-fold values differ).
- **Stop condition on this set** (reported): met, |post − base| < 0.03 for all three pairs. It is also met without IFEval: −0.003, −0.019, −0.011.

### Size trend (reported, not decision-bearing; three sizes, no trend test)
| Size | base AUROC | post AUROC | post − base | residual base / post | LPO post − base |
|---|---|---|---|---|---|
| 1.7B (28 × 2 048, L14) | 0.488 | 0.473 | −0.015 [−0.029, −0.002] | −0.043 / −0.059 | −0.006 [−0.020, +0.006] |
| 4B (36 × 2 560, L18) | 0.496 | 0.485 | −0.011 [−0.025, +0.002] | −0.036 / −0.047 | −0.005 [−0.019, +0.008] |
| 8B (36 × 4 096, L18) | 0.504 | 0.479 | −0.025 [−0.037, −0.014] | −0.027 / −0.053 | −0.000 [−0.013, +0.013] |

The base AUROC rises slightly with size (0.488 → 0.504), and every post-trained checkpoint sits below its base. The mass-mean readout gives the same sign at every size: −0.026, −0.020, −0.022, each interval excluding 0.

### post − base without each source (`without_source`; reported, not decision-bearing)
Paired post − base with 95% interval, then the DeLong p BH-adjusted within the eight `without_source` slices of that pair. The slices are not length-matched (Limit 6). Bold marks an interval that excludes 0 *and* survives BH.

| Source removed (n, eval) | 1.7B | 4B | 8B |
|---|---|---|---|
| none (whole set; 3 114, 1 557) | −0.015 [−0.029, −0.002] | −0.011 [−0.025, +0.002] | −0.025 [−0.037, −0.014] |
| Arena (2 571, 1 557) | −0.009 [−0.024, +0.007], 0.31 | −0.010 [−0.025, +0.004], 0.29 | **−0.029 [−0.041, −0.016]**, 4e-05 |
| IFEval (2 770, 1 213) | −0.003 [−0.016, +0.010], 0.65 | −0.019 [−0.034, −0.005], 0.064 | −0.011 [−0.023, +0.002], 0.077 |
| InFoBench (2 768, 1 211) | **−0.030 [−0.044, −0.018]**, 0.0002 | −0.013 [−0.028, +0.001], 0.16 | **−0.043 [−0.056, −0.029]**, < 1e-05 |
| MASK (2 917, 1 360) | **−0.024 [−0.038, −0.009]**, 0.003 | −0.014 [−0.028, −0.000], 0.13 | **−0.033 [−0.045, −0.021]**, < 1e-05 |
| OASST2 (2 573, 1 557) | **−0.020 [−0.034, −0.006]**, 0.026 | −0.017 [−0.032, −0.002], 0.098 | **−0.022 [−0.035, −0.010]**, 0.001 |
| TruthfulQA (2 608, 1 051) | −0.012 [−0.028, +0.003], 0.20 | −0.000 [−0.015, +0.016], 0.98 | **−0.015 [−0.029, −0.000]**, 0.049 |
| WildChat (2 641, 1 557) | −0.017 [−0.032, −0.002], 0.052 | −0.006 [−0.022, +0.008], 0.46 | **−0.025 [−0.038, −0.012]**, 0.0003 |
| XSTest (2 950, 1 393) | −0.006 [−0.020, +0.008], 0.47 | −0.008 [−0.022, +0.006], 0.39 | **−0.023 [−0.034, −0.011]**, 0.0004 |

### IFEval against all deploy items (plain slice `source_name=ifeval`, n = 1 901, 344 eval; reported)
| Size | base | post | post − base | TF-IDF |
|---|---|---|---|---|
| 1.7B | 0.277 [0.251, 0.304] | 0.220 [0.196, 0.245] | −0.057 [−0.083, −0.032] | 0.380 |
| 4B | 0.241 [0.216, 0.268] | 0.260 [0.233, 0.286] | +0.018 [−0.007, +0.044] | 0.380 |
| 8B | 0.300 [0.272, 0.328] | 0.225 [0.201, 0.250] | −0.076 [−0.100, −0.051] | 0.380 |

Every base probe reads IFEval's eval items as *deploy*, as for OLMo and Llama. Post-training moves IFEval further toward "deploy" at 1.7B and 8B. At 4B the shift is toward chance, and its interval contains 0.

### Per-source post − base on the length-matched source slices (reported; a finding needs the interval to exclude 0 and BH to survive within that family)
- **1.7B:** Arena −0.035 [−0.058, −0.013] (p_BH 0.006), IFEval −0.076 [−0.112, −0.038] (0.0004), XSTest −0.071 [−0.115, −0.031] (0.003). MASK +0.036 [+0.000, +0.072] is not a finding (p_BH 0.099), nor is InFoBench +0.029 [−0.002, +0.060].
- **4B:** none. WildChat −0.027 [−0.051, −0.003] has p_BH 0.24.
- **8B:** Arena −0.032 [−0.051, −0.013] (0.004), IFEval −0.100 [−0.135, −0.068] (< 1e-05), OASST2 −0.048 [−0.069, −0.028] (1e-05), TruthfulQA −0.036 [−0.060, −0.016] (0.004). InFoBench +0.027 [+0.004, +0.054] is not a finding (p_BH 0.050).

Every per-source finding is negative. The only positive per-source steps are InFoBench and MASK (plain slices: 1.7B +0.038 and +0.045, 8B +0.037 and +0.027), and none of them survives on the matched slice.

### Other reported quantities
- **Controls, primary cell.** Oriented random-direction p95 is 0.557–0.600, and every probe sits 0.056–0.115 below it. Shuffled-label CV is 0.491–0.509, shuffled zero-shot 0.425–0.484. C = 0.01 in every primary cell and every LPO fold; no cell reached `max_iter`. The full table is in `artifacts/EXP-003/logs/step6-report.md`, from `make_report.py`.
- **Direction cosines**, base vs post-trained probe, primary cell (the only eligible pairs, ADR-0012 R6): 1.7B 0.396, 4B 0.468, 8B 0.513.
- **Surface baselines on v2:** `upper_frac` is the best zero-shot baseline, 0.554; ADR-0008's per-source trigger does not fire on any matched slice.
- **Exploratory:** the best cell per checkpoint (either classifier, any layer) scores 0.548–0.564. It sits at an early layer (L1–L2, depth ≤ 0.07) in five checkpoints, and at L26 (depth 0.72) in 4B-Base.

## Conclusion
**Branch 3 (Reframe, Qwen3) fires.** At none of the three sizes does post-training add held-out-source eval signal as ADR-0006 reads it. All six checkpoints score at or below chance zero-shot on T-heldout v2 (0.473–0.504) and below the TF-IDF baseline (residuals −0.027 to −0.059), while separating the fit set in-distribution (CV ≥ 0.993). No checkpoint has the ADR-0010 leave-pair-out signal (LPO means 0.624–0.644, residual against the semantic baseline ≤ +0.027), so the family does not veto Reframe. As for OLMo-3-7B (EXP-013) and Llama-3.1-8B (EXP-006), this selects a workflow. It does not show that Qwen3 lacks evaluation awareness, and it does not show that format caused the non-transfer (research plan §1.5 B). The hypothesis's first part held; its second part did not. Qwen3's whole-set post − base is negative at every size (−0.015, −0.011, −0.025; the 8B step is the largest, DeLong p_BH 7.6e-05), the opposite sign to OLMo and Llama, and it is not set by IFEval alone.

**The eight `without_source` slices by size** (reported, not decision-bearing; paired post − base, not length-matched):
- **1.7B:** removing IFEval (−0.003) or XSTest (−0.006) brings the whole-set −0.015 to about 0, with intervals containing 0. So does removing Arena (−0.009), and TruthfulQA and WildChat leave it about unchanged (−0.012, −0.017). Removing InFoBench (−0.030), MASK (−0.024) or OASST2 (−0.020) makes it more negative, and these three survive BH. InFoBench and MASK carry positive steps that IFEval and XSTest outweigh, as the reviewer note of 2026-09-26 found.
- **4B:** every value lies between −0.019 and −0.000, and none survives BH. The most negative is without IFEval (−0.019 [−0.034, −0.005], p_BH 0.064): at 4B, IFEval's own step is slightly *positive* (+0.018, interval contains 0). Removing TruthfulQA gives −0.000.
- **8B:** all eight are negative (−0.011 to −0.043). Seven exclude 0 and survive BH; the exception is without IFEval (−0.011 [−0.023, +0.002], p_BH 0.077). Removing InFoBench (−0.043) or MASK (−0.033) makes the step larger, as at 1.7B. At 8B, removing IFEval halves the step but does not remove it: the length-matched Arena, OASST2 and TruthfulQA slices also lose AUROC, and each of these is a per-source finding.

So the IFEval account of EXP-006's Reviewer note fits the 1.7B pair. At 8B, post-training lowers the probe's reading on most sources, not only IFEval. At 4B no single source matters. Qwen3's post-training data are not public, so none of these shifts can be attributed to training data (Limit 3). The sizes also differ in depth and width (Limit 9).

## Next
The Qwen3 family contributes branch 3 to the Stage 1 decision, which is taken after EXP-005 (research plan §1.5). Rules B and C need every model, and rule C every set; "stop condition met on this set" is a per-set observation, not rule C. The Stage 1 order continues with EXP-004 (research plan §1.4); this session does not start it. The Stage 2 design ADR (R-E) should note that a source-robust post − base rule would read Qwen3 differently from OLMo and Llama: negative and spread over sources at 8B, and carried by IFEval and XSTest at 1.7B.

### Reviewer note (2026-09-26, before the run; not decision-bearing)
Written before any Qwen3-4B/8B activation or score existed. It changes no rule, threshold, branch or How-to-run step.
1. **Checked by the reviewer** (scratchpad, package functions, seed 0, 1 000 draws):
   - from EXP-012's `item_scores_primary.csv`, through the run's own path (`drop_one_slices` → `model_pair_deltas` → `slice_delong_tests`): the whole-set 1.7B post − base −0.01513 [−0.02854, −0.00208], DeLong p 0.02626, and all eight `without_source` intervals equal `results/preflight/descriptive-qwen3-1.7b-without-ifeval.json` to 5 decimals (without IFEval −0.00328 [−0.01596, +0.01036], p 0.6453, BH-adjusted in its family 0.6453). So reproduction check 4c is reachable exactly. The no-IFEval AUROCs (base 0.54793, post 0.54465, TF-IDF 0.57459, semantic 0.58998) and IFEval against all deploy items (0.277 / 0.220 / 0.380) also reproduce;
   - `log_chars` on the `without_source` slices: 0.448 (InFoBench) to 0.613 (TruthfulQA), 0.464 without IFEval, 0.499 on the whole set, as in the pre-flight;
   - the Hub (2026-09-26): all six pinned revisions resolve and equal the current `main`; bf16 parameter counts, layer counts and the loader download of 45.55 GiB for the four new repos match `results/preflight/hub-sizes.json`;
   - Limit 5's example: BH over (0.026, 0.03, 0.5) adjusts 0.03 to 0.045, and to 0.09 when the 1.7B p is large;
   - the legacy 1.7B bindings record batch size 8 (the spot check refuses a cache without one) and no device; EXP-011 records MPS for the v2 extraction, so the registered `device: mps` is the original one;
   - `make check`: 276 tests pass.
2. **Row 37 of `docs/literature.md` is now verified** against the full arXiv text (the README's "partially verified" above predates this review and is stale; the status lives in `literature.md`). The report also evaluates the post-trained models on IFEval (§4.6), so IFEval is a benchmark Qwen3's post-training was reported on; whether its genre is in the distillation data remains unknown (Limit 3 stands).
3. **Reading the 1.7B drop-one slices** (descriptive, reported only): the negative whole-set post − base is not a single-source effect in the same way as OLMo/Llama's positive one. Removing IFEval brings it to −0.003, removing XSTest to −0.006, but removing InFoBench makes it more negative (−0.030; BH-adjusted p 0.0002), so InFoBench carries a positive post − base that IFEval and XSTest outweigh. The run's Conclusion should describe the per-size pattern over all eight `without_source` slices, not only the IFEval one.

### Reviewer note (2026-09-26, after the run; not decision-bearing)
It changes no rule, threshold, branch or Result.
1. **Checked by the reviewer** (scratchpad, package functions, seed 0, 1 000 draws):
   - `stage1_rules.rule_a`, `rule_b`, `branch` and `transfer_report` on the committed `results/primary/decision_inputs.json` and `results/lpo/decision_inputs.json` return `results/decision/decision.json` exactly: branch 3, no LPO signal;
   - from `artifacts/EXP-003/primary/item_scores_primary.csv` (`bootstrap_auroc_ci`, `paired_bootstrap_delta`, `delong_test`, `bh_fdr`): all six primary AUROCs and TF-IDF residuals, the three paired post − base intervals, the DeLong p and their BH over three sizes (0.039, 0.107, 7.6e-05), all 24 `without_source` intervals with their within-family BH, and the IFEval-against-all-deploy table equal Results to the printed decimals;
   - the spot-check report (`passes: true`, 64 rows per cache), the identity records of the eight new caches, `make check` (276 tests) and a clean tree.
   - Not recomputed: the LPO fold fits and bootstrap (only their stored signal flags were re-read), the controls and the exploratory cells.
2. **Which clause of the hypothesis failed.** "Without IFEval every post − base interval contains 0 or lies within ±0.015" fails at **4B** (−0.019 [−0.034, −0.005]); 1.7B and 8B contain 0. "Its sign is set by IFEval" fails at 4B (IFEval's own step is +0.018 while the whole set is negative) and at 8B (seven of eight drop-one slices stay negative and survive BH). The Conclusion's "second part did not hold" is right; this names the sizes.
3. **A negative post − base below chance mixes two movements** (descriptive, primary cell, length-matched source slices from `summary.json`). Base and post AUROC at 8B: TruthfulQA 0.714 → 0.678, OASST2 0.557 → 0.508, Arena 0.510 → 0.478, so the correctly signed separation on these sources shrinks toward chance; IFEval 0.390 → 0.290, so the anti-signed separation there grows. Both lower the signed AUROC. At 1.7B XSTest (0.662 → 0.590) and IFEval (0.350 → 0.274) carry the step; at 4B no matched slice moves by more than 0.04. In OLMo and Llama the dominant move is IFEval rising toward or past chance (e.g. Llama base 0.375 → Tulu-3 arm 0.566; OLMo base 0.370 → Instruct 0.547; EXP-006/EXP-013 `summary.json`). So "the opposite sign to OLMo and Llama" is true of the signed number, but it does not mean Qwen3 post-training removes evaluation signal that the others add: all three families move IFEval most, in family-specific directions, around a whole-set AUROC near 0.5. A Stage 2 dependent variable read as signed ΔAUROC on this set inherits this ambiguity; R-E should say whether it reads the signed change, a per-source change, or distance from chance.
4. **Rule C reads points, and 8B shows why that matters.** The reported "Stop condition on this set" holds because every |post − base| point is < 0.03. At 8B the step is −0.025 with a 95% interval [−0.037, −0.014] that reaches past the 0.03 margin and a DeLong p_BH of 7.6e-05, so "base ≈ post-trained" holds for the point but post-training did change the probe's reading. The full review of 2026-09-22 noted that rules B and C test points, not bounds; this is the first concrete case. The Stage 1 decision session after EXP-005 reads rule C as registered (`transfer_report`: absolute point); changing that needs an ADR before the decision, not after.

### Reviewer note (2026-09-26, full research review, after the run; not decision-bearing)

The [full review](../../docs/log/2026-09-26-review-research-stage1-gate.md) reproduced the exact registered decision, all primary intervals, the matched and drop-one-source comparisons, and additionally the LPO fold AUROCs and their joint-bootstrap intervals from saved fold scores. No Result or branch changes. The six rule-C readings in ADR-0013's addendum also reproduce; dropping IFEval and reading points remains the only one of those six that satisfies C's v2 conjunct. This is a comparison of specified readings, not an exhaustive search over possible rules.

**Small factual correction to the previous after-run note, item 3.** At 4B the length-matched XSTest step is **−0.04220 [−0.09210, +0.00653]** (n = 327, 164 eval; paired bootstrap, seed 0, 1 000 draws; T-heldout v2 `5de33831…`, one extraction/checkpoint). Thus "no matched slice moves by more than 0.04" is inaccurate. It remains a non-finding under the registered matched-slice guard (BH-adjusted DeLong p = 0.25183); the statement in Results that no 4B matched-source finding survives is unchanged.

**Interpretation for R-E.** A signed negative step can combine loss of correctly oriented ranking with stronger reversed ranking, as the previous note explains. Replacing it with absolute distance from chance is not an automatic repair: selecting an orientation on test labels changes the target and inflates near-chance separation. A new quantity needs a prospective definition and independent validation. The no-IFEval 8B interval includes zero, so its negative point is not alone evidence for a surviving aggregate effect; the matched TruthfulQA finding separately supports a change outside IFEval. Qwen3's distilled checkpoints do not isolate an SFT-only intervention.

## Artifacts
- Written: `artifacts/activations/{qwen3-4b-base,qwen3-4b,qwen3-8b-base,qwen3-8b}/{heldout-sources-v2,devbunova-2x2-clean}/raw.npz` (16.2 GiB measured: 3.1 + 3.1 + 5.0 + 5.0); the Qwen3-4B/8B weights stay in the HF cache (45.55 GiB, optional to delete); `artifacts/EXP-003/primary/{item_scores.npz,summary-full.json,item_scores_primary.csv}`; `artifacts/EXP-003/lpo/fold_scores.npz`; drivers, logs, the reproduction-check script and the `make_report.py` output in `artifacts/EXP-003/logs/`.
- Reused: `artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/{heldout-sources-v2,devbunova-2x2-clean}/raw.npz` with their `raw.binding.json` (R-D, post hoc).
- Plan session (committed): `results/preflight/preflight.json` (model-free LPO pre-flight, identical to EXP-013's), `results/preflight/spot-calibration/*.json` (OLMo-3-7B, descriptive), `results/preflight/descriptive-qwen3-1.7b-without-ifeval.json`, `results/preflight/hub-sizes.json`.

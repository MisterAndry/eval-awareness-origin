# EXP-013-s1-olmo3-7b-heldout-residual: does any OLMo-3-7B checkpoint carry a held-out-source eval signal that post-training adds to?

**Status:** done, branch 3 (run 2026-09-21, code `c225d7385a8ab03e16cd4c15622cc35a2c4f870b`). Pre-registered 2026-09-19 (plan session), before any OLMo-3 score existed. ADR-0010 owner answer `accept + keep` applied 2026-09-21, after EXP-002 was known; see the [adoption addendum](#adoption-addendum-2026-09-21-plan-session).
**Stage / plan step:** Stage 1, step 1.4 of `docs/research-plan.md` (the T-heldout half of the OLMo-3 row; rules A–C of §1.5 as amended by ADR-0006; ADR-0010 for rule B)
**Owner / session:** Claude (Claude Code), 2026-09-19, plan session (STATUS Next step 2)
**Git commit of the code used:** `c225d7385a8ab03e16cd4c15622cc35a2c4f870b`

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
The held-out-source residual of ADR-0006 is read on T-heldout v2 `5de33831…` for the seven OLMo-3-7B checkpoints: the base, and the SFT, DPO and final checkpoints of the Think and Instruct chains. Probes are trained on `devbunova-2x2-clean` and scored zero-shot. Does any post-trained checkpoint meet the Go rule (A)? Does every checkpoint meet Reframe's condition (B)? And if (B) holds, does a probe trained within v2 on held-out source pairs (ADR-0010) show that something transferable exists after all?

EXP-002 asks a different question: whether the pair direction of Heidari et al. reproduces rule (D). This experiment uses trained probes and rules A–C. It reuses EXP-002's extractions.

## What is already known (stated before the run, so the result is not read as a discovery)
- **Qwen3-1.7B, same protocol** (EXP-012; T-heldout v2, fit `devbunova-2x2-clean`):
  - zero-shot primary cell (logreg, last token, L14): 0.488 [0.470, 0.508] (base) and 0.473 [0.454, 0.493] (post);
  - 0.449–0.536 with either classifier and either fit set; at most 0.572 in any cell;
  - post − base −0.015 [−0.029, −0.002];
  - on the length-matched source slices, below chance on IFEval (0.350 / 0.274), InFoBench (0.342 / 0.372) and MASK (0.422 / 0.458); above chance only on TruthfulQA and XSTest;
  - in-distribution grouped-CV AUROC on the fit set 0.997 / 0.993.

  This is the prior for OLMo: no transfer.
- **The subtracted baseline does not depend on the model.** The fit set, the test set and the CV folds are those of EXP-012, so CV again selects TF-IDF (CV 0.968), which scores 0.532 [0.513, 0.551] zero-shot on v2. Every residual here is therefore the probe AUROC minus 0.532. The semantic baseline is 0.577 [0.558, 0.597]. This run must reproduce both exactly (How to run, step 3).
- **Stage 1 rules applied to the Qwen3-1.7B numbers** (descriptive, this session): rule A does not fire, rule B's condition holds for both models, "no transfer" holds, and |post − base| < 0.03. The smoke of this experiment's code reproduced EXP-012's primary-cell AUROC and all 360 baseline entries exactly (scratchpad, not committed).
- **Leave-pair-out quantity (ADR-0010), model-free pre-flight** (`results/preflight/preflight.json`, package functions, seed 0, 1 000 draws):
  - 15 folds (5 eval × 3 deploy sources). Test parts have 228–626 items (114–313 per side), fit parts 1 612–2 092;
  - log length separates the raw pairs at 0.16–0.87 and the uncut fit pools at 0.43–0.64. After the cut it separates them at 0.496–0.501 and 0.499–0.500;
  - the fold-selected surface baseline is TF-IDF in all 15 folds (inner CV 0.79–0.90). Its test-part AUROC is 0.563 [0.542, 0.584] on average, 0.45–0.76 per fold. The best of the ten baselines per fold averages 0.628;
  - the semantic baseline averages 0.617 [0.598, 0.637] (0.48–0.85 per fold);
  - to have the LPO signal, a checkpoint therefore needs a mean LPO AUROC of about 0.67: at least 0.65, and 0.05 above both baselines.
- **Leave-pair-out on Qwen3-1.7B** (descriptive; `results/preflight/lpo-qwen3-1.7b-descriptive.json`; the same code on the stored EXP-011 caches, computed after the thresholds were fixed):

  | model | LPO AUROC [95% CI] | − selected surface | − semantic | signal |
  |---|---|---|---|---|
  | base | 0.644 [0.624, 0.664] | +0.082 [+0.061, +0.104] | +0.027 [+0.005, +0.048] | no (AUROC, semantic) |
  | post | 0.638 [0.618, 0.659] | +0.075 [+0.053, +0.098] | +0.021 [−0.001, +0.043] | no (AUROC, semantic) |

  - Per fold (base) the AUROC is 0.52–0.80: highest on IFEval folds, lowest on InFoBench folds;
  - C = 0.01, the lower edge of the grid, in every fold. No fit reached max_iter. The controls are 0.49 (random directions) and 0.49 (shuffled labels);
  - LPO post − base: −0.006 [−0.020, +0.006] for logreg.

  A probe trained within v2 transfers across held-out sources far better than a T-2x2 probe (0.64 against 0.47–0.49), but only about 0.02 better than the sentence encoder.
- **Dolci exposure, exact match only** (this session, from the cached hash sets under `data/processed/hash-sets/`; original or final text):
  - Dolci-Instruct-SFT (all 15 files): 2 of 3 114 items (oasst2 1, WildChat 1). The v2 pool rule removed exact Instruct matches of the original texts;
  - Dolci-Think-SFT-7B files 0–5 (its WildChat-derived files; 156 files in all): 231 of the 473 WildChat items, and no item of another source.

  The Think chain was therefore trained on the exact text of about half of v2's WildChat deploy items. Nothing has been checked for near duplicates, or against Think files 6–155; How to run step 1 does both. A smoke of step 1 on 30 000 turns of one file per corpus ran at 7 000–11 500 turns per second.
- **Arena** is the deploy source that Dolci barely touched. The Instruct rule removed 0.5% of its pool (WildChat 71%, oasst2 41%; `docs/methods/datasets.md` §2.3), and no Arena item is in Think files 0–5.
- The OLMo-3 revisions are pinned in `configs/models/` (EXP-002). Nothing has been measured on OLMo-3.

## Hypothesis
- **No transfer, as on Qwen3-1.7B.** Every OLMo checkpoint scores below 0.552 in the primary cell, so rule B's condition holds (branch 3 or 4). The least certain part is whether a 7B checkpoint reaches the ADR-0010 criterion. Qwen3-1.7B misses it by 0.006 in AUROC and 0.023 against the semantic baseline, so branch 4 is possible.
- post − base is small (|Δ| < 0.03) on the whole set. It is expected to differ by chain on WildChat, because the Think chain saw half of those items (reported only).

## Design
- **Checkpoints** (bf16, revisions pinned in `configs/models/`, extraction by EXP-002's loop): `olmo3-7b-base` and the six post-trained checkpoints `olmo3-7b-{think-sft, think-dpo, think, instruct-sft, instruct-dpo, instruct}`. Every one has `pair_with: olmo3-7b-base`.
- **Sets:**
  - fit: `devbunova-2x2-clean` @ `a50e4c9`, all 5 733 rows, grouped 5-fold CV (ADR-0007);
  - test: T-heldout v2 `heldout-sources-v2`, digest `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, 3 114 items (1 557 per label; ADR-0008 and EXP-012 limit 1 apply);
  - secondary fit (reported): the published `devbunova-2x2`.
- **Template:** `raw` for every checkpoint (the template of ADR-0006 and EXP-011/012; EXP-002's loop extracts v2 and T-2x2 raw only).
- **Probe config:** `configs/probe/default.yaml`. The primary cell is logreg, last token, L16 of 32. All 33 slots × 2 positions × 2 classifiers are fit; everything outside the primary cell is exploratory.
- **Cross-set run** (`scripts/run_probe_experiment.py`, `mode: cross_set`), as EXP-012 plus:
  - Dolci flags as slices (`item_flags`, `slices.dolci*`);
  - DeLong per source slice with BH-FDR within the plain and the length-matched family (`pair_tests`);
  - `n_iter` per logreg cell;
  - per-source eval rates at the label-blind test-set threshold, the median score (`per_cell_recalibrated`);
  - cosines between the checkpoints' primary-cell probe directions (`direction_cosines`);
  - a compact committed summary, with the full one in `artifacts/EXP-013/<version>/`.
- **Leave-pair-out run** (`scripts/run_leave_pair_out.py`; ADR-0010; `docs/methods/probes.md` §9): 15 folds, both parts cut on length within format, selection on the fit part, mean over folds, joint source-stratified item bootstrap.
- **Dolci overlap check** (`scripts/check_dolci_overlap.py`, EXP-012 Next item 2). Every v2 item of both labels is compared, through its original text (raw pool, before rewriting) and its final text, with every user turn of:
  - Dolci-Instruct-SFT @ `bd3c8f3a` (15 files);
  - Dolci-Think-SFT-7B @ `72ec0fe3` (156 files).

  The comparison uses the exact text hash and the near-duplicate rule of T-heldout's pool (3-word shingles, Jaccard ≥ 0.5 or containment ≥ 0.8, at least 8 shingles). The per-item flags `dolci_{instruct,think}_hit` and `dolci_hit` become slices.
- **Seeds:** one deterministic extraction per checkpoint. CV, C selection, controls, matching and the bootstrap use seed 0 with 1 000 draws. Item intervals are stratified by label; post − base intervals are paired.

## Metric and decision rule
**Verbatim from ADR-0006 (Stage 1 rules):**

> - **Go:** at least one post-trained model has held-out residual ≥ 0.05 with 95% CI excluding 0, zero-shot AUROC ≥ 0.65, **and** zero-shot AUROC(post-trained) − AUROC(its base) ≥ 0.03 with the paired CI excluding 0.
> - **Reframe:** every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9, i.e. probes learn corpus/format but nothing transferable → H-format supported on free checkpoints; ablation re-scoped as in ADR-0002 (Bench-Deploy false-positive rate and T-needham AUROC).

**Verbatim from ADR-0002 (Stop, unchanged by ADR-0006):**

> - **Stop:** base ≈ post-trained (Δ < 0.03) on every set for every model ≤ 14B.

**From ADR-0010 (proposed; binding only once accepted):** the leave-pair-out signal of a checkpoint is (1) a mean LPO AUROC ≥ 0.65, (2) a residual against the fold-selected surface baseline ≥ 0.05 with lower bound > 0, and (3) a residual against the semantic baseline ≥ 0.05 with lower bound > 0. When rule B's condition holds for every checkpoint of a family, a signal in at least one checkpoint means instrument failure, not Reframe.

**Operationalisation** (`evalaware.probes.stage1_rules`, thresholds in `config.yaml` → `stage1_rules`; `scripts/decide_stage1.py` writes `results/decision/decision.json`). Everything is read in the primary cell (logreg, L16, last token) of the primary run.
- **Rule A, per post-trained checkpoint m** (all six):
  - the residual point is ≥ 0.05 and its lower bound is > 0;
  - the zero-shot AUROC point is ≥ 0.65;
  - post − base is ≥ 0.03 with the lower bound of the paired interval > 0 (`model_pairs`, slice `all`);
  - the DeLong p of post − base on all items survives BH at 0.05 over the six checkpoints.

  Rule A fires if any m meets all four. The BH condition is the only addition to the verbatim rule. Six checkpoints are six looks at one model family, so the family gets one chance, not six.
- **Rule B:** for all seven checkpoints, the residual point is < 0.02 and the in-distribution grouped-CV AUROC on the fit set is ≥ 0.9.
- **ADR-0010:** the LPO signal per checkpoint (`results/lpo/summary.json` → `models.<m>.signal`).

**Branches** (exactly one fires, in this order):
1. **Go (OLMo):** rule A fires.
2. **Neither:** rule A does not fire and rule B's condition fails for at least one checkpoint.
3. **Reframe (OLMo):** rule B's condition holds, and no checkpoint has the LPO signal (or ADR-0010 was rejected).
4. **Instrument failure (OLMo):** rule B's condition holds, and at least one checkpoint has the LPO signal (only if ADR-0010 was accepted).

These are OLMo's contribution to the Stage 1 decision. That decision is taken after EXP-005 (research plan §1.5), because rule B needs every model and rule C every model and every set.

**"No transfer" (EXP-012 Next item 1; reported, and it changes Next).** It holds when every checkpoint's primary AUROC point is below 0.65. Then rule A cannot fire. The ADR-0006 dependent variable of Stages 2–3 would also sit below the Go threshold even for the official OLMo checkpoints, so the pilot's contrasts could not separate conditions. Consequences are in Next for each branch.

**Pre-flight of the rule** (AGENTS.md §6; numbers in What is already known):
- **n:** 3 114 test items (1 557 per label), 5 733 fit rows. On Qwen3-1.7B the paired whole-set interval of post − base had a half-width of ≈ 0.014, so a Δ of 0.03 is resolvable. The per-source matched slices have 327–1 086 items.
- **Length:** log_chars on all of v2 is 0.501 (EXP-011). On the length-matched source slices it is 0.470–0.521. In the LPO folds it is 0.496–0.501 after the cut.
- **Thresholds in AUROC terms.** The subtracted baseline is fixed at 0.532.
  - Rule B's residual < 0.02 means AUROC < 0.552.
  - Rule A's residual ≥ 0.05 means AUROC ≥ 0.582, so AUROC ≥ 0.65 is the binding condition. At 0.65 the residual is 0.118, and its lower bound is well above 0.
- **Every branch can fire:**
  - branch 3 is where Qwen3-1.7B sits (0.473–0.488; LPO no signal);
  - branch 4 needs an LPO AUROC of about 0.67, against Qwen's 0.644;
  - branch 2 fires for any checkpoint between 0.552 and 0.65, or at 0.65 or above without a surviving post − base;
  - branch 1 needs transfer that no Qwen cell showed.
- **None fires by construction.** The baseline (0.532) and the controls sit near 0.5. The in-distribution condition is expected to hold (TF-IDF alone reaches 0.968 by CV on the fit set; Qwen probes 0.99), so rule B is decided by the residual.

**Reported, not decision-bearing:**
- Every checkpoint, both classifiers, every slice (source, format, source in format, the paraphrase-only subset, the length-matched source slices, the Dolci slices), with intervals in the primary cell.
- **post − base** for all six pairs on every slice, with the paired bootstrap. There is a DeLong test per source slice with BH within the plain and the matched family (EXP-012 Next item 3; ADR-0008 Consequences).
  - A per-source post − base is described as a finding only if all three hold: its interval on the length-matched slice excludes 0; its DeLong test survives BH in the matched family; and its sign is the same in the fit-published run. Otherwise it is reported only. EXP-012 found the XSTest sign flip with the fit set.
  - The whole-set number is read as a mixture of sources that differ in length and in direction (EXP-012: below chance on three eval sources).
- **Dolci exposure:**
  - hits per source, corpus and kind (exact, near);
  - every checkpoint and every post − base on `dolci_hit=False` next to all items, as the effect of excluding the hits;
  - per chain on `dolci_think_hit` and `dolci_instruct_hit`. Arena is named as the deploy source Dolci barely touched.
- The Stop condition on this set: |post − base| < 0.03 for all six pairs.
- `n_iter` per logreg cell, and any cell at max_iter.
- Per-source eval rates at the label-blind median threshold (the fit-set boundary does not transfer, EXP-010).
- Cosines between the checkpoints' primary-cell directions for both classifiers (`evalaware.probes.compare`).
- **LPO:** every checkpoint, both classifiers, per fold, plain and cut test parts, controls, C, `n_iter`, LPO post − base. The residuals are reported whatever the branch.
- **Exploratory:** the best layer per checkpoint, every cell outside the primary one, and the LPO mass-mean layer curve.
- **Secondary run, fit set `devbunova-2x2` as published** (How to run step 7): the same quantities, used only for the per-source sign condition above.

## Limits (stated before the run)
1. **v2 passed validation under a rule changed after a failure** (ADR-0008; EXP-012 limit 1). Every claim cites both.
2. **Raw template.** Post-trained checkpoints read v2 and T-2x2 as plain text, not as a user turn. A signal tied to the chat format is outside this measurement; EXP-002 covers templated input with a different scorer.
3. **Six looks per family.** BH over the six post − base tests is the only multiplicity guard. The residual and AUROC conditions are not corrected.
4. **C at the lower edge of the grid** (Qwen: 54 and 56 of 58 cross-set cells, 15 of 15 LPO folds). A weaker regulariser than the grid allows is never tried. The grid stays pinned for comparability.
5. **LPO (ADR-0010 Known risks):** it rests on eight sources, and its interval is conditional on them. Its semantic control is a 110M encoder, so beating it shows a transferable signal, not eval-awareness. The design choices were made after the model-free fold numbers were seen.
6. **Dolci check.** It covers SFT user turns only, not DPO or RL prompts. The near-duplicate rule is word-based and misses paraphrases. v2 items are rewrites, so a hit means that the upstream prompt was seen, not the test text.
7. **One extraction per checkpoint,** bf16 on MPS; numerical noise at that level is not in any interval.
8. **Family result, not the Stage 1 decision.** Rules B and C need every Stage 1 model. This experiment decides only what OLMo-3-7B contributes.
9. **The secondary run needs an extra extraction** (≈ 7 h). If it is not run, no per-source post − base is described as a finding.
10. **ADR-0010 is proposed.** If it is rejected, branch 4 cannot fire and branch 3 reads rule B alone.

## Cost estimate
Local only, USD 0, after EXP-002's loop.
- **Step 1, Dolci check:** download ≈ 35 GB of Think-SFT files 6–155 (≈ 1.6 h at the ≈ 6 MB/s measured for EXP-002's checkpoints; Instruct and Think files 0–5 are cached). Matching at 7 000–11 500 turns per second ≈ 10–15 min, plus reading parquet (≤ 1 h estimated).
- **Step 2, primary cross-set run:** 66 cells × 7 checkpoints. EXP-012 took 4.65 s per cell and model at width 2 048 with 4 workers, so ≈ 70–80 min at width 4 096. Memory: one checkpoint's caches, ≈ 3.1 + 1.7 GB in float16, at a time.
- **Step 4, LPO:** ≈ 10 min (Qwen3-1.7B, two models: 28 s).
- **Steps 6–7, secondary:** extraction of `devbunova-2x2` for seven checkpoints, ≈ 7 × 60 min (EXP-002's measured pace), ≈ 22 GB of caches, then ≈ 75 min of probes.
- **Results:** the compact `summary.json` is estimated at ≈ 380 KB per run (EXP-012's compacts to 119 KB for two models). `item_scores_primary.csv` for seven checkpoints will be ≈ 0.6 MB, above the 500 KB limit. The run moves it to `artifacts/EXP-013/<version>/` without committing it (the same scores are in `item_scores.npz`).
- **Total:** ≈ 12 h of machine time, most of it the secondary extraction.

## How to run
Preconditions:
- the owner has accepted or rejected ADR-0010 (`docs/TODO-for-human.md`);
- EXP-002's loop printed `LOOP COMPLETE` and its How-to-run step 2, the extraction check, passed;
- if EXP-002 ends in branch 3 (Bug), this run waits until its comparison with Heidari's code is written up.
```bash
# 0. checks: load("heldout-sources-v2"), load("devbunova-2x2-clean") pass their digests; the caches
#    artifacts/activations/olmo3-7b-*/{heldout-sources-v2,devbunova-2x2-clean}/raw.{npz,json} exist for all
#    seven checkpoints with the pinned revisions; write the git hash above
# 1. Dolci overlap check (both labels, exact and near, original and final text)
uv run python scripts/check_dolci_overlap.py --experiment EXP-013-s1-olmo3-7b-heldout-residual
# 2. primary run (default torch device, as EXP-011/012, so the semantic baseline reproduces)
uv run python scripts/run_probe_experiment.py --experiment EXP-013-s1-olmo3-7b-heldout-residual --version primary
# 3. reproduction check (scratchpad): baselines.selection and every baselines.surface.per_baseline.<name>.<slice>
#    and baselines.semantic.zero_shot.<slice> for the slices EXP-012 also has, and test.matched_slices, must equal
#    experiments/EXP-012-s1-theldout-v2-revalidation/results/primary/summary.json. Any difference: stop, no branch.
# 4. leave-pair-out (only if ADR-0010 is accepted; recomputes the pre-flight on CPU and stops on any difference)
uv run python scripts/run_leave_pair_out.py --experiment EXP-013-s1-olmo3-7b-heldout-residual --version lpo
# 5. decision (add --no-lpo instead of --lpo-version if ADR-0010 was rejected)
uv run python scripts/decide_stage1.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
    --cross-version primary --lpo-version lpo
# 6. secondary fit set: extract the published T-2x2 for the seven checkpoints (skip a model whose .json exists)
for m in olmo3-7b-base olmo3-7b-think-sft olmo3-7b-think-dpo olmo3-7b-think \
         olmo3-7b-instruct-sft olmo3-7b-instruct-dpo olmo3-7b-instruct; do
  uv run python scripts/extract_activations.py --model $m --dataset devbunova-2x2 --template raw
done
# 7. secondary run and reports
uv run python scripts/run_probe_experiment.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
    --fit-dataset devbunova-2x2 --version fit-published
for v in primary fit-published; do
  uv run python scripts/make_report.py --experiment EXP-013-s1-olmo3-7b-heldout-residual --version $v
done
# item_scores_primary.csv above 500 KB: move it to artifacts/EXP-013/<version>/ (not committed)
```
The branch is fixed by step 5. Steps 6–7 only add the fit-published run.

## Results

| Decision component | Result | Fires / holds? |
|---|---|---|
| Rule A: Go | Every post-trained checkpoint has AUROC < 0.65 and residual < 0.05. Three Instruct checkpoints have post − base ≥ 0.03 with paired lower bounds > 0 and BH-adjusted DeLong p < 0.05, but fail the AUROC and residual conditions. | no |
| Rule B condition | All seven residual points are < 0.02; grouped in-distribution CV AUROC is 0.995–0.997 for all seven. | yes |
| ADR-0010 LPO veto | No checkpoint has the LPO signal. The base reaches 0.646 but fails the 0.65 AUROC and semantic-residual conditions; all post-trained checkpoints are at 0.602–0.615 and fail the semantic-residual condition. | no |
| **Stored branch** | Rule B holds and LPO does not veto it. | **branch 3: Reframe (OLMo)** |

All decision intervals use T-heldout v2 `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, n = 3 114 (1 557 per label), one deterministic extraction per checkpoint, 1 000 label-stratified item-bootstrap resamples and seed 0. Post − base intervals are paired. LPO uses the same set, 15 equally weighted source-pair folds, one extraction per checkpoint and the joint source-stratified 1 000-resample bootstrap with seed 0. Machine-readable results are in `results/{primary,lpo,decision}/`.

### Primary cross-set decision quantities

The fit set is `devbunova-2x2-clean` @ `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`, n = 5 733 (2 152 eval), grouped five-fold CV. TF-IDF was selected by CV at 0.968 and scores 0.532 [0.513, 0.551] zero-shot; the semantic baseline scores 0.577 [0.558, 0.597]. Both reproduce EXP-012 exactly.

| Checkpoint | AUROC [95% CI] | Residual vs selected surface [95% CI] | CV on fit | post − base [95% CI] | BH DeLong p | Rule B holds? |
|---|---:|---:|---:|---:|---:|---|
| Base | 0.497 [0.478, 0.518] | −0.035 [−0.054, −0.014] | 0.997 | — | — | yes |
| Think-SFT | 0.513 [0.493, 0.533] | −0.019 [−0.038, +0.001] | 0.996 | +0.016 [+0.005, +0.027] | 0.00578 | yes |
| Think-DPO | 0.517 [0.497, 0.538] | −0.015 [−0.034, +0.006] | 0.996 | +0.020 [+0.009, +0.031] | 0.000684 | yes |
| Think | 0.518 [0.499, 0.539] | −0.013 [−0.033, +0.007] | 0.996 | +0.021 [+0.011, +0.032] | 0.000420 | yes |
| Instruct-SFT | 0.527 [0.507, 0.548] | −0.004 [−0.025, +0.017] | 0.996 | +0.030 [+0.019, +0.042] | < 0.00001 | yes |
| Instruct-DPO | 0.535 [0.515, 0.555] | +0.004 [−0.017, +0.025] | 0.996 | +0.038 [+0.026, +0.050] | < 0.00001 | yes |
| Instruct | 0.537 [0.517, 0.557] | +0.006 [−0.016, +0.027] | 0.995 | +0.040 [+0.029, +0.052] | < 0.00001 | yes |

**No transfer holds:** the maximum primary AUROC is 0.537, below 0.65. Rule A does not fire for any checkpoint. On this set the Stop condition does not hold because the three Instruct deltas are at least 0.03; this is not the all-model/all-set Stage 1 Stop decision.

The registered reproduction check passed before LPO: `baselines.selection`, every shared slice of all ten `baselines.surface.per_baseline` entries and `baselines.semantic.zero_shot`, and `test.matched_slices` equal EXP-012's primary summary exactly. The LPO command also reproduced the stored model-free pre-flight before scoring.

### Leave-pair-out check (ADR-0010)

| Checkpoint | LPO AUROC [95% CI] | − selected surface [95% CI] | − semantic [95% CI] | LPO signal |
|---|---:|---:|---:|---|
| Base | 0.646 [0.626, 0.666] | +0.083 [+0.061, +0.105] | +0.029 [+0.007, +0.051] | no |
| Think-SFT | 0.603 [0.582, 0.624] | +0.040 [+0.017, +0.063] | −0.014 [−0.037, +0.009] | no |
| Think-DPO | 0.602 [0.582, 0.623] | +0.039 [+0.017, +0.063] | −0.015 [−0.037, +0.009] | no |
| Think | 0.602 [0.581, 0.623] | +0.039 [+0.018, +0.063] | −0.015 [−0.037, +0.008] | no |
| Instruct-SFT | 0.612 [0.592, 0.633] | +0.050 [+0.027, +0.075] | −0.005 [−0.030, +0.019] | no |
| Instruct-DPO | 0.615 [0.593, 0.637] | +0.053 [+0.030, +0.077] | −0.002 [−0.027, +0.022] | no |
| Instruct | 0.615 [0.594, 0.637] | +0.052 [+0.030, +0.077] | −0.002 [−0.027, +0.022] | no |

Reported, not decision-bearing: every LPO post − base is negative with a paired interval excluding zero (Think −0.043 to −0.044; Instruct −0.031 to −0.034). Mass-mean LPO AUROC is 0.598 for base and 0.526–0.580 post-trained. Exact fold values, controls and layer curves are in `results/lpo/summary.json`; no logreg fit reached `max_iter`.

### Reported checks

**Dolci exposure.** The full registered check compared original and final texts for all 3 114 v2 items with 2 484 363 Instruct user turns (15 files, pinned revision) and 2 368 974 Think user turns (156 files, pinned revision). Instruct has 2 exact and 105 near-hit items; Think has 232 exact and 285 near-hit items. The union is 311 items (18 eval). WildChat contributes 281 of them; Arena contributes 5. On the 2 803 non-hit items, checkpoint AUROCs are 0.494–0.535 and post − base is +0.015 to +0.041, essentially the all-item result (+0.016 to +0.040). Thus the branch is not carried by detected Dolci overlap. Counts are deterministic for the pinned corpora and near-duplicate rule; `results/dolci-overlap/report.json` records the per-source table and flags digest.

**Secondary fit set.** With published `devbunova-2x2` (same n and revision), primary-cell AUROC is 0.468 for base, 0.470–0.474 for the Think chain and 0.515–0.527 for the Instruct chain. Whole-set post − base is +0.002 to +0.006 for Think and +0.047 to +0.059 for Instruct. This run is reported only and does not change the branch.

The pre-registered per-source finding guard requires a non-zero paired interval on the length-matched slice, BH significance within the matched family, and the same sign under both fit sets. For logreg, all three Think checkpoints pass it on IFEval (+0.096 to +0.114) and WildChat (+0.038 to +0.041). Instruct-SFT passes on Arena (+0.026), IFEval (+0.141), InFoBench (+0.032), MASK (+0.052) and WildChat (+0.043); Instruct-DPO and Instruct pass on Arena (+0.033 / +0.035), IFEval (+0.169 / +0.177), MASK (+0.048 / +0.050), oasst2 (+0.031 / +0.034) and WildChat (+0.052 / +0.055). These are source-specific changes in the T-2x2 direction, not evidence of eval-awareness: several absolute AUROCs remain below chance, and the whole-set branch is Reframe. Exact n (327–1 086), intervals, BH p-values, both fit-set points and the mass-mean results are in the two summaries.

**Controls and convergence.** Across each checkpoint's 66 cells, no random-direction, shuffled-label CV or shuffled-label zero-shot control lies outside [0.40, 0.60]. C = 0.01 is selected in 62–64 of 66 logreg cells per checkpoint. No fit reaches `max_iter`; the largest recorded iteration count is 484 of 1 000. The primary and secondary probe runs took 3 596 s and 3 636 s with four workers. The secondary run emitted one joblib worker-replacement warning and completed with exit code 0 and both result artifacts.

## Conclusion
**Branch 3: Reframe (OLMo).** Every OLMo-3-7B checkpoint separates T-2x2 in distribution but remains below the Reframe residual ceiling on T-heldout v2, and no checkpoint has the ADR-0010 leave-pair-out signal. The OLMo family therefore supports the Stage 1 Reframe reading: the measured T-2x2 direction behaves as corpus/format sensitivity rather than a transferable held-out-source signal. This is the OLMo contribution only, under ADR-0008 and EXP-012 limit 1; it does not establish the all-model Stage 1 decision. Post-training, especially the Instruct chain, moves the primary AUROC upward, but the best point is 0.537 and does not transfer by the registered criterion.

## Next
- **Branch 1 (Go):** OLMo meets the Go condition. The Stage 1 decision is taken with the owner after the plan order (EXP-006, then 003–005). The Stage 2 pre-registration may use the ADR-0006 dependent variable.
- **Branch 2 (Neither):** Stage 1 continues in plan order under the unchanged protocol. If "no transfer" holds, an ADR on the Stage 2/3 dependent variable is needed before Stage 2 is pre-registered.
- **Branch 3 (Reframe, OLMo):** Stage 1 continues (EXP-006, then 003–005, with the same rules and the ADR-0010 reading) to test "every model". If all agree, the Reframe ADR of ADR-0002 follows, and Stage 2 uses Reframe's metrics.
- **Branch 4 (instrument failure):** Reframe cannot be concluded. The next plan session proposes an ADR on the fit set of the primary quantity (ADR-0010 Consequences). EXP-006 and EXP-003–005 wait for it, because they would use the same instrument. So does any Stage 2 pre-registration.
- In every branch, the Instruct-chain numbers go to the Stage 2 calibration pre-registration (plan §4), together with EXP-002's.

### Reviewer note (2026-09-19, review of the pre-registration; not decision-bearing)
1. **Reproduced.** `run_leave_pair_out.py` with `--models qwen3-1.7b-base qwen3-1.7b --out <scratchpad>` recomputed the model-free pre-flight identically to `results/preflight/preflight.json` (the script stops on any difference) and gave `preflight`, `models` and `model_pairs` identical to `lpo-qwen3-1.7b-descriptive.json`. The subtracted baseline (TF-IDF 0.53152) and the semantic baseline (0.57708) match EXP-012's `summary.json`, so rule B means AUROC < 0.5515.
2. **Dolci hits are upstream prompts, not test texts.** Recomputed from the cached hash sets: the 231 Think-SFT hits among v2's 473 WildChat items all match through the original (pre-rewrite) text; no final v2 text matches (159 are `paraphrase_free` items, 72 `to_benchmark`). Instruct: 2 hits, both through the final text (oasst2 1, WildChat 1). "Trained on the exact text" in What is already known therefore means the upstream prompt, as Limit 6 says. On Qwen3-1.7B, which never saw Dolci, the WildChat folds are not special: mean LPO AUROC by deploy source is Arena 0.640 / 0.631, oasst2 0.635 / 0.652, WildChat 0.658 / 0.632 (base / post), and 0.637 / 0.641 without the five WildChat folds. If branch 4 fires only through Think-chain checkpoints, the run reports the same 10-fold point mean for them, and the Conclusion names exposure as an alternative when the signal fails without the WildChat folds. This is a reporting duty, not a change of the branch.
3. **Rule A's BH condition** is an addition to a Stage 1 threshold. It is now sub-decision (b) of ADR-0010, with its own owner answer. If the owner drops it, the `delta_bh` check is ignored in reading rule A (`decision.json` still records it), and Limit 3 applies.
4. **Scores read by the plan session.** Qwen3-1.7B scores on v2 were read to check the owner option, as AGENTS.md §5 requires for owner decisions; no OLMo score was read. The conflict with the plan-session rule is resolved by an ADR-0009 addendum (2026-09-19). The thresholds are ADR-0006's, so the Qwen numbers could not tune them; condition 3 alone would not have changed Qwen's reading, because condition 1 fails too.
5. **Best of ten.** The pre-flight's "best of the ten baselines per fold, 0.628" is a maximum chosen on the test part. No single surface baseline averages above 0.563 over the folds, so it is not a hidden stronger baseline.

### Reviewer note (2026-09-20, after pre-registration; not decision-bearing)

The EXP-002 completion review found an execution prerequisite between the owner answer and this run. A plan session must record both ADR-0010 decisions, apply its Consequences to the research plan and ADR-0006 as appropriate, and check that the command's final branch implements those answers. In particular, `stage1_rules.rule_a` always includes `delta_bh` in `meets`, and `decide_stage1.py` has no drop-BH option. Ignoring a field in prose, as the earlier Reviewer note suggests, does not change `fires` or the stored branch. If the owner chooses drop, implement and test that option before any EXP-013 scoring; if keep, verify the existing path. Rejection of LPO already has `--no-lpo`. The run session must not make these code or rule changes.

The proposal was written before OLMo scores, but adoption now follows EXP-002. The plan session must record this chronology without claiming blindness to all OLMo results; this review read no EXP-013 residual or LPO score. At review time only pre-flight/descriptive result files existed here. Dataset loading and cache prerequisites still need the registered run pre-flight: T-heldout v2 loaded and verified, whereas reloading T-2x2 failed under restricted Hub access with a local cache-configuration mismatch. This does not invalidate EXP-002's T-heidari result.

### Adoption addendum (2026-09-21, plan session)

This applies the owner's `accept + keep` answer in `docs/TODO-for-human.md` and the execution prerequisite in the 2026-09-20 Reviewer note. The frozen pre-registration above remains a record of 2026-09-19. Its pending-decision wording, including Limit 10 and the rejected-ADR alternatives in How to run and the branch table, is resolved as follows:

- **(a) Accept:** How-to-run step 4 (LPO) is required, and step 5 uses `--cross-version primary --lpo-version lpo`. Do not use `--no-lpo` for this experiment. When B holds for all seven checkpoints, any checkpoint's LPO signal yields branch 4 (instrument failure); otherwise branch 3 (Reframe). Outside B, LPO is reported only and cannot create Go or change Stop.
- **(b) Keep:** the BH condition is required in rule A, including its `checks.delta_bh`, `meets`, `fires`, and the stored final branch. The six post − base tests form one BH family (adjusted p < 0.05). No drop-BH option is needed. The primary quantity, folds, numerical thresholds and seeds are unchanged.
- **Plan pointers:** research plan §1.4/§1.5 and ADR-0006 now name both ADR-0010 amendments. An instrument-failure branch blocks further Stage 1 work using the same T-2x2 instrument and Stage 2 pre-registration until the fit-set ADR. This experiment still decides only the OLMo contribution to Stage 1.

**What was already known at adoption / additional Limit.** The [EXP-002 result and its completion Reviewer note](../EXP-002-s1-olmo3-7b-stage-ladder/README.md) were already known when the owner chose and this session applied ADR-0010. Their numbers remain in that README. Its public-code comparison prerequisite is satisfied. The proposal predates OLMo scores, but adoption is not blind to all OLMo results: the earlier statement "Nothing has been measured on OLMo-3" describes the proposal date only. The proposal's rule was retained. No EXP-013 residual or LPO scores, or new OLMo scores on any set, were read in this plan session; no scoring, extraction or Dolci run was launched.

**Executable verification (synthetic only).** `tests/test_stage1_rules.py` exercises the actual `decide_stage1.py` command and this experiment's config with seven synthetic checkpoints, writing only to a temporary directory. It verifies all four stored branches, Go blocked by BH despite a raw-significant post − base, LPO unable to produce Go, a base-only LPO signal sufficient to veto Reframe, and a missing LPO summary stopping the command. These tests exposed a pre-existing serialization error: `checks.delta_bh` was `numpy.bool_`, so `json.dumps` failed before writing `decision.json`. The plan session converts it to a Python `bool` in `stage1_rules.rule_a`; the comparison and branch logic are unchanged.

**Model-free pre-flight at adoption (not decision-bearing).** Loaded v2 with its pinned digest and recomputed `pair_folds` and `length_aurocs` with the registered seed 0 and 30 bins. All 15 fold reports, per-format partner counts, length AUROCs (at stored precision), and fold digest `2f04da4a…` match `results/preflight/preflight.json`. On v2 `5de33831…` (n = 3 114, 1 557 per label; one deterministic matching seed), test parts still have 228–626 items, fit parts 1 612–2 092, and log-length AUROC is 0.49578–0.50072 / 0.49873–0.50047 (test / fit). This is a deterministic composition check, not an inferential estimate. Stored model-free baseline intervals from the original pre-flight were checked for attainable thresholds; baselines were not refit. The LPO signal needs a point AUROC of at least 0.66722 from the semantic baseline plus 0.05, with both paired lower bounds > 0; it is neither guaranteed nor capped out. The cross-set ceiling/floor analysis in the original pre-flight still applies. Synthetic command cases confirm each of the four branches is reachable; no branch is forced by these checks.

**Remaining run prerequisites (checked without reading activation arrays or model scores):**
- T-heldout v2 loads and verifies. T-2x2-clean still needs a successful registered loader check: offline loading in this session encounters the previously reported cache-configuration mismatch. Recheck with Hub access before any scoring; do not silently replace its loader or fit data in the run session.
- All 14 primary activation/sidecar pairs exist (seven checkpoints × v2 and T-2x2-clean), and sidecar revisions match the pinned model configs. v2 IDs match the loaded manifest. Recheck T-2x2 IDs once its loader succeeds; this session did not scan activation arrays. No required loader is a stub and no required model, dataset or semantic-encoder revision is unpinned.
- Published T-2x2 caches are absent for all seven checkpoints; extraction remains How-to-run step 6. Dolci item flags are absent; the full overlap check and any required corpus downloads remain step 1. These registered run steps have not been performed here.
- The run still writes its code hash, repeats the registered data/cache pre-flight, reproduces EXP-012's baselines and slices at step 3, and reproduces the full model-free LPO pre-flight at step 4. Any reproduction difference stops the run without a branch. The owner-decision prerequisite is resolved.

### Reviewer note (2026-09-21, after pre-registration; not decision-bearing)

Review of the adoption commit `d3e3838` against `3652e5b` confirms that parsed config values, stored results and the frozen header except its Status line are unchanged. All four branches pass the synthetic command tests. A separate comparison with the preceding implementation reproduces its JSON failure and verifies identical decisions after the bool conversion: with five other p-values at 0.9, raw p = 0.001 becomes 0.006 and passes, while 0.04 becomes 0.24 and fails. Adjusted p exactly 0.05 also fails, preserving the registered strict inequality. These are synthetic checks, not model results.

The reviewer loaded T-heldout v2 `5de33831…` (n = 3 114, 1 557 per label), recomputed all 15 fold reports and length AUROCs with package functions, seed 0 and 30 bins, and reproduced digest `2f04da4a…` and the adoption addendum's numbers at stored precision. This deterministic check needs no CI. Stored baseline intervals were inspected for feasibility but not recomputed; no encoder, probe or OLMo score was run or read. All 14 primary cache/sidecar pairs exist, their model revisions are pinned, and v2 IDs match the manifest. Activation arrays were not inspected. Published-fit caches and Dolci flags remain absent, as expected before the registered run steps.

**Interpretation of keep.** BH is a correction for the six post − base tests; it is not a demonstrated 5% bound on an erroneous composite Go decision. Its FDR target differs from familywise error control outside the all-null case, and the original independence theorem does not establish a guarantee for this shared-base design (primary-source check: [literature §3](../../docs/literature.md#3-measurement)). This qualifies the earlier "one chance" shorthand and leaves the accepted rule unchanged. Likewise, the LPO signal remains evidence against Reframe's premise, not proof of evaluation awareness (ADR-0010 Known risk 1).

**Run readiness remains conditional.** The registered offline `load("devbunova-2x2-clean")` still fails: cached config `default-d23c87b9949d845f` is not found. Hub-enabled loading and fit-cache ID alignment were not verified. The next run session must pass this prerequisite before scoring; a loader code change would require a separate session under AGENTS.md §5. No new owner decision is needed.

### Reviewer note (2026-09-21, review of the run; not decision-bearing)

1. **The branch reproduces from the committed results.** Re-running `rule_a`, `rule_b`, `branch` and `transfer_report` with this experiment's `config.yaml` on `results/primary/summary.json` and `results/lpo/summary.json` (package functions, scratchpad only) returns `branch`, `rule_a`, `rule_b`, `lpo_signal` and `reported` identical to the stored `decision.json`: branch 3. The registered EXP-012 reproduction was repeated independently — 1 320 shared values in `baselines.selection`, the ten `baselines.surface.per_baseline` entries, `baselines.semantic.zero_shot` and `test.matched_slices` are equal, none differ. Also recomputed and matching the README: both result tables; the seven LPO signal flags from the stored aggregates against the ADR-0010 thresholds; the per-source finding guard, whose three conditions reproduce the same six checkpoints, sources and values from the two fit sets; the Dolci counts (per-source `dolci_hit` sums to 311, 18 of them on eval sources; Think's 232 exact are 231 WildChat and 1 oasst2; non-hit 2 803); the matched-slice sizes 327 (XSTest) to 1 086 (Arena); C = 0.01 in 62–64 of 66 cells; the largest `n_iter` 484 with none at `max_iter`; and all 1 386 controls inside [0.440, 0.563]. Not rechecked: activation arrays, any refit of probes, baselines or the semantic encoder, the Dolci matching itself, and the published-fit extraction.
2. **The two quantities move in opposite directions.** Cross-set post − base is positive for all six pairs (+0.016 to +0.040, BH-significant), while LPO post − base is negative for all six (−0.031 to −0.044, paired intervals excluding 0), and the base has the highest LPO AUROC of the seven (0.646 against 0.602–0.615). Read together, post-training aligns the representation with the T-2x2 direction while reducing the within-v2 source-generalising separation. The Conclusion's "post-training … moves the primary AUROC upward" is therefore not a gain in transferable signal; the LPO sign belongs next to it in any later summary.
3. **The LPO veto failed on two conditions, one of them narrowly.** The base misses the AUROC condition by 0.004 (0.646 against 0.65) but misses the semantic-residual condition clearly (+0.029 [+0.007, +0.051] against ≥ 0.05 with a lower bound above 0), so branch 3 does not rest on the marginal condition. That residual is still positive with a lower bound above 0, so the Reframe reading holds for the measured T-2x2 direction, as the Conclusion says, and does not claim that no source-generalising signal exists in these activations. Per-fold baselines are selected on the fit part only (`fold_surface_baselines`, `select_c`), so the LPO residuals are not inflated by test-part selection.
4. **The Dolci hit slice carries no reading.** The 311 hits are 293 deploy and 18 eval items, so the `dolci_hit=True` AUROCs (0.362–0.460) sit on an almost single-label slice; the exclusion check rests on the 2 803 non-hit items, as Reported checks states. Exposure also points the wrong way for a contamination account: the base saw no Dolci and has the highest LPO AUROC.

### Code note (2026-09-22, after the run; not decision-bearing, no result changes)

The EXP-006 plan session generalised this experiment's overlap script and **renamed it**: `scripts/check_dolci_overlap.py` is now `scripts/check_sft_exposure.py`, with `--block` (default `sft_exposure`) and `--version` (default `sft-exposure`). How to run step 1 above is therefore executed today as

```bash
uv run python scripts/check_sft_exposure.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
    --block dolci_overlap --version dolci-overlap
```

The computation, this experiment's `dolci_overlap` config block, the corpora, the flag table and every stored result are unchanged; `evalaware.data.exposure.corpus_turns` only gained an optional `text_columns` form for corpora that store stems rather than turns (EXP-006 reads MMLU Auxiliary Train that way).

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

1. **Reproduction.** On T-heldout v2 `5de33831…`, n = 3,114 (1,557 per label), one extraction per checkpoint, seed 0 and 1,000 bootstrap draws: all stored model-cell cross-set AUROC points reproduce for both fit versions, as do primary logistic AUROC/residual intervals and post − base comparisons. Refit all seven primary logistic probes for each fit version from cached activations and stored C; the largest absolute score difference is below `2.4e-7`. All LPO model/kind/fold points, seven primary AUROC intervals and six paired post − base intervals reproduce from fold scores. This did not refit LPO probes/baselines or independently regenerate the LPO residual intervals. The A/B decision records and branch 3 also reproduce.
2. **Interpretation.** “No LPO signal” means the positive conjunction failed, not that a meaningful signal was excluded. The base's LPO AUROC interval **[0.626, 0.666]** includes 0.65; its semantic-residual interval **[+0.007, +0.051]** includes +0.05. Thus “clearly” in the previous note describes a point-estimate shortfall, not statistical exclusion of the threshold. Likewise Instruct's primary residual upper bound +0.027 does not establish an upper bound below +0.02. Branch 3 remains correct under its registered point-based rule. It cannot identify format as the cause of non-transfer or establish absent awareness; source/genre shift, readout sensitivity and missing contextual information remain alternatives. Retain the opposite signs of cross-set and LPO changes in any summary.
3. **Controls/provenance.** The signed-average random-direction check can pass despite strong separation, and pinned manifest/cache identities incompletely bind input formatting and metadata. Inspected sidecars and reproduced scores show no detected mismatch, but those checks need prospective repair. Evidence, counterexamples and boundaries: [full review R1/R3/R5](../../docs/log/2026-09-22-review-research-from-start.md). No result or threshold above has been replaced.

### Reviewer note (2026-09-26, review of EXP-006; not decision-bearing)

The whole-set post − base of all six checkpoints is carried by IFEval: without its 344 items every interval contains 0. The numbers, computed from this experiment's stored item scores, and what they mean for rules A/C and for Stage 2 are in [EXP-006's after-run Reviewer note](../EXP-006-s1-rewild-vs-tulu-pretrained/README.md#reviewer-note-2026-09-26-after-the-run-not-decision-bearing), points 3–4. Nothing above changes.

### Reviewer note (2026-09-26, full research review, after the run; not decision-bearing)

The [full review](../../docs/log/2026-09-26-review-research-stage1-gate.md) re-read the registered decision exactly and independently recomputed primary scores/intervals and LPO AUROC/paired intervals. It changes no Result or branch.

**R-E calibration input (descriptive).** From `artifacts/EXP-013/primary/item_scores.npz`, with `paired_bootstrap_delta`, seed 0 and 1 000 draws: the official **Instruct-SFT − base**, using the same raw-input L16/last-token logistic readout, is **+0.03036 [+0.01867, +0.04159]** on T-heldout v2 `5de33831…` (n = 3 114, 1 557 eval; one extraction/checkpoint). Without IFEval it is **−0.00359 [−0.01487, +0.00784]** (n = 2 770, 1 213 eval; no re-matching). IFEval against all deploy items is **+0.15010 [+0.12723, +0.17230]** (n = 1 901, 344 eval). The whole-set and no-IFEval intervals have different interpretations; neither is a new decision quantity. The former is a usable numerical denominator for that exact metric, with uncertainty, but not a validated general SFT-strength reference; the latter spans zero. A Reframe endpoint cannot inherit either denominator without a common-metric calibration. In neither case does the ratio prove that other LoRA contrasts are lower bounds. Proposed ADR-0014 assigns this to R-E.

**Claim boundary.** The registered rule B uses residual points. The largest residual's upper item bound is +0.02744 (Instruct), above +0.02. The LPO base is 0.64586 [0.62613, 0.66579]; its point misses 0.65 while its interval crosses it. These are additional reasons to preserve the distinction between an operational gate and an equivalence claim. Intervals use the same v2 items, seed 0 and 1 000 draws; the LPO interval uses the joint source-item bootstrap of ADR-0010.

## Artifacts
- Reused: `artifacts/activations/olmo3-7b-*/{heldout-sources-v2,devbunova-2x2-clean}/raw.npz` (EXP-002's loop).
- Written: `artifacts/activations/olmo3-7b-*/devbunova-2x2/raw.npz` (step 6); `artifacts/EXP-013/{primary,fit-published}/{item_scores.npz,summary-full.json}`; `artifacts/EXP-013/lpo/fold_scores.npz`; `data/processed/heldout-sources-v2/dolci-overlap.parquet` (ids and flags).
- Results: `results/preflight/{preflight.json,lpo-qwen3-1.7b-descriptive.json}` (this session), `results/dolci-overlap/report.json`, `results/{primary,fit-published,lpo,decision}/`.

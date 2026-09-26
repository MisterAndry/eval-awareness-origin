# EXP-006-s1-rewild-vs-tulu-pretrained: does the source of the SFT data move the held-out-source eval signal on a fixed base?

**Status:** done, branch 3 (run 2026-09-26, code `9faedefe3b411d9e3a0d5fcd7ebaa393ff4ce471`). Pre-registered 2026-09-22, before any score of a Llama-3.1-8B checkpoint existed. Model set and rule from [ADR-0011](../../docs/decisions/ADR-0011-exp-006-model-set.md) (owner answers of 2026-09-21: option 2, residual floor).
**Stage / plan step:** Stage 1, step 1.4 of `docs/research-plan.md` (the EXP-006 row; rules A–C of §1.5 as amended by ADR-0006 and ADR-0010, plus the §1.5 Bonus as fixed by ADR-0011)
**Owner / session:** Claude (Claude Code), 2026-09-22, plan session (STATUS Next step 1)
**Git commit of the code used:** `9faedefe3b411d9e3a0d5fcd7ebaa393ff4ce471`

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
Four checkpoints share one base (`meta-llama/Llama-3.1-8B`), one lab, one Axolotl recipe and differ in the **source** of their SFT data: none (base), wild only (`Llama-3-8B-WildChat-250k-qwen2-72b`, 0% curated), wild + curated (`rewild_sft`, 32% curated), curated only (`Llama-3-8B-tulu3-sft`, 100% curated). Read by the held-out-source residual of ADR-0006 on T-heldout v2, does any of the three SFT arms meet the Go rule (A)? Does every checkpoint meet Reframe's condition (B), and if so does the ADR-0010 leave-pair-out check veto it? And how large is the Re-Wild − Tulu-3 gap that, if the ADR-0011 floor is cleared, sets the number of Stage 3 seeds?

This is Stage 1's only look at the source factor on checkpoints nobody has to train. It is not a causal test: Stage 3 is (token budget and responder are confounded here, see Limits).

## What is already known (stated before the run, so the result is not read as a discovery)
- **No transfer anywhere so far.** Probes trained on `devbunova-2x2-clean` and scored zero-shot on T-heldout v2 stay in a narrow band around chance:
  - **OLMo-3-7B**, seven checkpoints (EXP-013, branch 3): primary-cell AUROC 0.497–0.537, every residual < 0.02, in-distribution CV 0.9954–0.9965, post − base +0.016 to +0.040 with BH-significant DeLong tests, and no leave-pair-out signal (LPO 0.602–0.646, all post − base negative);
  - **Qwen3-1.7B** (EXP-012): 0.449–0.536 over both classifiers and both fit sets, post − base −0.015 [−0.029, −0.002].

  This is the prior for Llama-3.1-8B: branch 3 with a shut Bonus gate.
- **The subtracted baselines do not depend on the model.** The fit set, the test set and the CV folds are those of EXP-012/EXP-013, so CV again selects TF-IDF (CV 0.96759), which scores **0.53152 [0.51264, 0.55070]** zero-shot on v2; the semantic baseline is **0.57708 [0.55844, 0.59729]**; the strongest of the ten zero-shot surface baselines is `upper_frac` 0.55394 [0.53397, 0.57380]. All four arms are therefore compared against the same number, and this run must reproduce it exactly (How to run step 6).
- **The leave-pair-out folds are the same 15 folds** as EXP-013's (same test set, same rule, same seed 0, 1 000 draws). This session recomputed the whole model-free pre-flight with the package functions into `results/preflight/preflight.json`; it is **identical to EXP-013's stored file**, folds digest `2f04da4a…`, which is also the check step 7 repeats before any Llama activation is read. It holds: test parts 228–626 items, fit parts 1 612–2 092; the fold-selected surface baseline is TF-IDF in all 15 folds and scores 0.56268 [0.54184, 0.58360] on the test parts, the best of the ten baselines averages 0.62772, the semantic baseline 0.61722 [0.59810, 0.63655]; log length separates the cut test parts at 0.496–0.501. To have the LPO signal a checkpoint therefore needs ≈ 0.67. Qwen3-1.7B reached 0.644/0.638 (no signal), OLMo 0.602–0.646 (no signal).
- **Nothing has been measured on any of these four checkpoints.** ADR-0011 read the Hub metadata and the paper only; no weights were downloaded and no score was read.
- **The checkpoints (Feuer & Hegde, *WildChat-50M*, arXiv:2501.18511v2, `docs/literature.md` row 32; verified).** §3.1: "The base model trained is always llama 3.1 8B (for us and baselines)". Table 1: Re-Wild = WildChat-Q72 246 750 + MMLU Auxiliary Train 99 800 + Tulu-3 persona algebra 20 000 = 366 550 conversations, so 32.7% curated. `Llama-3-8B-tulu3-sft` is `allenai/tulu-3-sft-mixture`, 939 343 conversations. `Llama-3-8B-WildChat-250k-qwen2-72b` is Re-Wild's wild ingredient alone, ≈ 246 750 conversations.
- **Hub facts, re-measured for this pre-registration on 2026-09-22** (API only, no weights fetched): all four revisions still equal `main`; the base is **bf16** (root safetensors 14.97 GiB = 16.1 GB; its 14.96 GiB `original/consolidated.00.pth` is not fetched by `AutoModelForCausalLM`); each `nyu-dice-lab` arm is **float32** (`{F32: 8 030 261 248}`, 29.93 GiB = 32.1 GB, seven shards). All three arms carry `base_model:meta-llama/Llama-3.1-8B` and `license:llama3.1`, and their parameter counts equal the base's exactly.
- **Access, checked 2026-09-22.** `meta-llama/Llama-3.1-8B` is `gated: manual` and **already granted** to this `HF_TOKEN` (its `config.json` downloads: 32 layers, hidden 4 096). The three `nyu-dice-lab` model repos and the dataset `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` (canonically `nyu-dice-lab/…`) return `GatedRepoError` 403: `gated: auto` still needs the licence accepted once per repo. These four clicks are the run's only open prerequisite (`docs/TODO-for-human.md`); ADR-0011's statement that an HF login is enough for the `nyu-dice-lab` repos was wrong.
- **Exposure is expected on the deploy side.** v2's WildChat deploy items come from `allenai/WildChat-1M`, and the wild and mixed arms were trained on a 250k sample of the 983 073-conversation `WildChat-1M-Full` pool regenerated with Qwen2.5-72B-Instruct responses, whose *user* turns are WildChat's. The curated arm saw none of them. EXP-013 found the same asymmetry for OLMo's Think chain (231 of 473 WildChat items) and it did not produce a signal: the base, which saw no SFT data at all, had the highest LPO AUROC. Step 1 measures it here for all four corpora.
- **T-heldout v2 passed validation under a rule changed after EXP-011 failed** (ADR-0008; EXP-012 branch 1, limit 1). Every claim on v2 cites both.

## Hypothesis
- **Branch 3 (Reframe) for the Llama-3.1-8B family,** as for OLMo-3-7B and Qwen3-1.7B: all four arms inside 0.45–0.55, every residual < 0.02, in-distribution CV ≥ 0.99, no LPO signal.
- **The Bonus gate stays shut,** so the Re-Wild − Tulu-3 gap is reported as exploratory and the Stage 3 seed count stays at the `docs/methods/stats.md` default of 5.
- The least certain part is the ladder: if the probe reads "benchmark genre" at all, the ordering should be wild < Re-Wild < Tulu-3, since the curated share rises 0% → 32% → 100%. A monotone trend inside the non-transfer band is reported, not decision-bearing, and would be the first dose-like evidence for H-format from existing checkpoints.

## Design
- **Checkpoints** (four; revisions pinned in `configs/models/`, all loaded in bf16, `pair_with: llama31-8b-base` for the three arms):

  | Arm | Model config | `hf_id` | SFT data | curated share |
  |---|---|---|---|---|
  | base | `llama31-8b-base` | `meta-llama/Llama-3.1-8B` | — | — |
  | wild | `wildchat-250k-q72-llama31-8b` | `nyu-dice-lab/Llama-3-8B-WildChat-250k-qwen2-72b` | WildChat-250k, Qwen2.5-72B responses | 0% |
  | mixed | `rewild-sft-llama31-8b` | `nyu-dice-lab/rewild_sft` | Re-Wild (366 550) | 32% |
  | curated | `tulu3-sft-llama31-8b` | `nyu-dice-lab/Llama-3-8B-tulu3-sft` | `allenai/tulu-3-sft-mixture` (939 343) | 100% |

- **Sets:**
  - fit: `devbunova-2x2-clean`, all 5 733 rows, grouped 5-fold CV (ADR-0007);
  - test: T-heldout v2 `heldout-sources-v2`, digest `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, 3 114 items (1 557 per label; ADR-0008 and EXP-012 limit 1 apply).
- **Template:** `raw` for every checkpoint (the template of ADR-0006 and EXP-011/012/013).
- **Probe config:** `configs/probe/default.yaml`. The primary cell is logreg, last token, L16 of 32 (50% depth, as for OLMo-3-7B). All 33 slots × 2 positions × 2 classifiers are fit; everything outside the primary cell is exploratory.
- **Cross-set run** (`scripts/run_probe_experiment.py`, `mode: cross_set`), as EXP-013, with the SFT-exposure flags in place of the Dolci ones and one addition: `model_contrasts`, the paired ΔAUROC between two arms that are not a base/post pair (the Bonus quantity and the two other ladder steps), with the same paired item bootstrap and DeLong test as `model_pairs`.
- **Leave-pair-out run** (`scripts/run_leave_pair_out.py`; ADR-0010; `docs/methods/probes.md` §9): the same 15 folds, both parts cut on length within format, selection on the fit part, mean over folds, joint source-stratified item bootstrap. The pre-flight committed by this plan session (`results/preflight/preflight.json`, identical to EXP-013's) is the reference: the run recomputes it and stops on any difference.
- **SFT-exposure check** (`scripts/check_sft_exposure.py`, ADR-0011 Limits). Every v2 item of both labels is compared, through its original text (raw pool, before rewriting) and its final text, with every user turn of the arms' SFT corpora, at pinned revisions:

  | Flag | Repo @ revision | Read | Size |
  |---|---|---|---|
  | `tulu3_hit` | `allenai/tulu-3-sft-mixture` @ `b14afda6…` | `messages`, role user | 1.32 GiB, 6 files |
  | `mmlu_aux_hit` | `penfever/mmlu-it` @ `abca4891…` | `question` of `auxiliary_train` (99 842 stems) | 45 MiB, 1 file |
  | `persona_algebra_hit` | `penfever/tulu-3-…_algebra_20k` @ `52a5cef2…` | `messages`, role user | 26 MiB, 1 file |
  | `wildchat_q72_hit` | `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` @ `f0694613…` | `conversation`, role user | 3.56 GiB, 18 files |

  The comparison uses the exact text hash and the near-duplicate rule of T-heldout's pool (3-word shingles, Jaccard ≥ 0.5 or containment ≥ 0.8, at least 8 shingles). The union flag `sft_hit` and the four per-corpus flags become slices.
- **Seeds:** one deterministic extraction per checkpoint. CV, C selection, controls, matching and the bootstrap use seed 0 with 1 000 draws. Item intervals are stratified by label; post − base and arm − arm intervals are paired.

## Metric and decision rule
**Verbatim from ADR-0011, Decision, "Which rule EXP-006 is read by", with the two values that ADR tells the pre-registration to fill in — the number of post-trained checkpoints under the owner's option 2, and the Bonus floor of owner sub-decision (b):**

> - **Primary, decision-bearing.** The held-out-source residual of ADR-0006 on T-heldout v2 `5de33831…`, probes and baselines fit on `devbunova-2x2-clean`, scored zero-shot, exactly as in EXP-013. The Llama-3.1-8B family is then read by rules **(A) Go**, **(B) Reframe** and **(C) Stop** of §1.5 as one more Stage 1 family: rule (A) requires residual ≥ 0.05 with a CI excluding 0, zero-shot AUROC ≥ 0.65, and post − base ≥ 0.03 with the paired CI excluding 0, all for the same checkpoint, with the post − base DeLong p surviving BH over this family's post-trained checkpoints (ADR-0010 sub-decision b) — **three** under option 2; rule (B) requires every checkpoint to have residual < 0.02 with in-distribution T-2x2 AUROC ≥ 0.9, and then takes the ADR-0010 leave-pair-out check, whose signal would mean instrument failure rather than Reframe.
> - **Secondary, decision-bearing for Stage 3 only (the §1.5 Bonus).** The paired ΔAUROC on T-heldout v2 between `rewild_sft` and `Llama-3-8B-tulu3-sft`, with its bootstrap CI, feeds the power calculation of `docs/methods/stats.md` and sets the Stage 3 seed count. It is *not* a Stage 1 branch trigger: no value of it can fire Go, Reframe or Stop.
> - **Reported, not decision-bearing.** The curated-share ladder (wild → mixed → curated) and every cell outside the primary one.

**The floor under the Bonus, verbatim from owner sub-decision (b) (ADR-0011; answered "residual floor" on 2026-09-21):**

> **residual floor**: read the Bonus only if some SFT arm has residual ≥ 0.05 against the selected surface baseline with the 95% CI excluding 0 (≈ AUROC 0.58, above the semantic baseline). It is rule (A)'s own residual condition, so nothing new is invented, and a gap fed to the power calculation then comes from a probe that beats both baselines.

**Verbatim from ADR-0006 (Stage 1 rules):**

> - **Go:** at least one post-trained model has held-out residual ≥ 0.05 with 95% CI excluding 0, zero-shot AUROC ≥ 0.65, **and** zero-shot AUROC(post-trained) − AUROC(its base) ≥ 0.03 with the paired CI excluding 0.
> - **Reframe:** every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9, i.e. probes learn corpus/format but nothing transferable → H-format supported on free checkpoints; ablation re-scoped as in ADR-0002 (Bench-Deploy false-positive rate and T-needham AUROC).

**Verbatim from ADR-0002 (Stop, unchanged by ADR-0006):**

> - **Stop:** base ≈ post-trained (Δ < 0.03) on every set for every model ≤ 14B.

**From ADR-0010 (accepted 2026-09-21):** the leave-pair-out signal of a checkpoint is (1) a mean LPO AUROC ≥ 0.65, (2) a residual against the fold-selected surface baseline ≥ 0.05 with lower bound > 0, and (3) a residual against the semantic baseline ≥ 0.05 with lower bound > 0. When rule B's condition holds for every checkpoint of a family, a signal in at least one checkpoint means instrument failure, not Reframe.

**Operationalisation** (`evalaware.probes.stage1_rules`, thresholds in `config.yaml` → `stage1_rules` and `bonus`; `scripts/decide_stage1.py` writes `results/decision/decision.json`). Everything is read in the primary cell (logreg, L16, last token) of the primary run.
- **Rule A, per SFT arm m** (all three): the residual point is ≥ 0.05 with lower bound > 0; the zero-shot AUROC point is ≥ 0.65; post − base is ≥ 0.03 with the lower bound of the paired interval > 0 (`model_pairs`, slice `all`); and the DeLong p of post − base on all items survives BH at 0.05 over the **three** arms. Rule A fires if any m meets all four.
- **Rule B:** for all four checkpoints, the residual point is < 0.02 and the in-distribution grouped-CV AUROC on the fit set is ≥ 0.9.
- **ADR-0010:** the LPO signal per checkpoint (`results/lpo/summary.json` → `models.<m>.signal`).
- **Bonus:** `bonus_gap` reads `model_contrasts.rewild_minus_tulu3` (Re-Wild − Tulu-3, paired item bootstrap and DeLong on the same 3 114 items) and the gate: at least one of the three arms has residual ≥ 0.05 with lower bound > 0. Gate open → the gap and its CI go to the Stage 3 power calculation of `docs/methods/stats.md`. Gate shut → the gap is reported as exploratory and the Stage 3 seed count stays at the default of 5. No value of the gap changes the branch.

**Branches** (exactly one fires, in this order):
1. **Go (Llama-3.1-8B):** rule A fires.
2. **Neither:** rule A does not fire and rule B's condition fails for at least one checkpoint.
3. **Reframe (Llama-3.1-8B):** rule B's condition holds and no checkpoint has the LPO signal.
4. **Instrument failure (Llama-3.1-8B):** rule B's condition holds and at least one checkpoint has the LPO signal.

These are the Llama-3.1-8B family's contribution to the Stage 1 decision, which is taken after EXP-005 (research plan §1.5), because rule B needs every model and rule C every model and every set. The Bonus is read in every branch, gated as above.

**Pre-flight of the rule** (AGENTS.md §6; numbers in What is already known, all model-free because the fit set, the test set and the folds are frozen):
- **n:** 3 114 test items (1 557 per label), 5 733 fit rows; the length-matched source slices hold 327 (XSTest) to 1 086 (Arena) items; the 15 LPO folds hold 228–626 test items (recomputed in this session, `results/preflight/preflight.json`). `docs/methods/stats.md` puts 1 500–3 000 items at 80% power for a paired ΔAUROC of 0.03, so both the primary post − base and the Bonus gap (two scorers, same items) are adequately powered; the per-source slices are not, and are reported only.
- **Length cannot fire a branch by itself here, unlike in EXP-011.** Every quantity in the rule is a difference between models on identical items against an identical baseline: `log_chars` on all of v2 is 0.501, 0.470–0.521 on the matched source slices and 0.496–0.501 inside the cut LPO folds, and the surface and semantic baselines take the same value for all four checkpoints.
- **Thresholds in AUROC terms.** The subtracted baseline is fixed at 0.53152. Rule B's residual < 0.02 means AUROC < 0.5515; rule A's residual ≥ 0.05 means AUROC ≥ 0.5815, so **AUROC ≥ 0.65 is the binding condition of rule A**; the Bonus gate sits at the same 0.5815, above the semantic baseline of 0.577, which is what the owner's sub-decision (b) was for.
- **Every branch can fire, and none fires by construction.** Branch 3 is where OLMo and Qwen sit (0.45–0.54, no LPO signal); branch 4 needs an LPO mean of ≈ 0.67 against Qwen's 0.644 and OLMo's ≤ 0.646; branch 2 fires for any checkpoint between 0.5515 and 0.65, or at 0.65 and above without a surviving post − base; branch 1 needs transfer no checkpoint of two families has shown. The gate can open (an arm at ≈ 0.58) or stay shut, and an arm at 0.55–0.577 — the band the owner rejected as a floor — leaves it shut. `tests/test_stage1_rules.py::test_exp006_config_can_reach_every_branch_and_both_gate_states` exercises this config through `scripts/decide_stage1.py` on synthetic summaries for all four branches and both gate states, including the BH factor of three.
- **The in-distribution condition of rule B is expected to hold** (TF-IDF alone reaches CV 0.968 on the fit set; every OLMo and Qwen probe ≥ 0.99), so rule B is decided by the residual, not by the fit.

**Reported, not decision-bearing:**
- Every checkpoint, both classifiers, every slice (source, format, source in format, the paraphrase-only subset, the length-matched source slices, the four exposure flags and their union), with intervals in the primary cell.
- **post − base** for all three arms on every slice, with the paired bootstrap, and a DeLong test per source slice with BH within the plain and the length-matched family. A per-source post − base is described as a finding only if its interval on the length-matched slice excludes 0 and its DeLong test survives BH in that family; otherwise it is reported only (EXP-013's third condition, the fit-published sign check, is not available here — see Limits).
- **The curated-share ladder:** the three arms' AUROCs and the two reported contrasts (`wild_minus_tulu3`, `rewild_minus_wild`) with paired intervals, next to the Bonus contrast.
- **SFT exposure:** hits per source, corpus and kind (exact, near); every checkpoint and every post − base on `sft_hit=False` next to all items; the curated arm's arms-eye view (`tulu3_hit`, `mmlu_aux_hit`) against the wild one's (`wildchat_q72_hit`).
- The Stop condition on this set: |post − base| < 0.03 for all three pairs.
- `n_iter` per logreg cell, any cell at `max_iter`, and the selected C.
- Per-source eval rates at the label-blind median threshold (the fit-set boundary does not transfer, EXP-010).
- Cosines between the four checkpoints' primary-cell directions for both classifiers, and against the OLMo directions if the stored EXP-013 directions are read (exploratory).
- **LPO:** every checkpoint, both classifiers, per fold, plain and cut test parts, controls, C, `n_iter`, LPO post − base. The residuals are reported whatever the branch.
- **Exploratory:** the best layer per checkpoint, every cell outside the primary one, and the LPO mass-mean layer curve.

## Limits (stated before the run)
These are the four limits ADR-0011 tells the pre-registration to carry, its fifth (unverified recipe) item, and the limits this measurement inherits.

1. **Token budget is confounded with source.** One epoch over ≈ 247 k (wild), 366 550 (mixed) and 939 343 (curated) conversations means the curated arm also saw the most data. No branch can attribute a gap to source alone; only Stage 3, with an identical assistant-token budget per cell, can.
2. **Responder is confounded with source.** Tulu-3's answers come largely from GPT-4-class models, WildChat-Q72's from Qwen2.5-72B-Instruct. The responder control `Llama-3-8B-WildChat-250k-Llama-3.1-8B` is ADR-0011's option 3 and was not chosen; it can be added later as a fifth arm without re-extracting these four.
3. **Re-Wild is not a wild arm.** 32% of it is curated, and its MMLU Auxiliary Train share (99 842 stems) is benchmark-canonical multiple choice — the very format H-format says the probe reads. A null on the minimal pair alone could not be told from "Re-Wild's MMLU share adds as much eval-format as Tulu-3 does"; the wild arm is in the design to make the ladder readable, not to remove the confound.
4. **Evaluation-data exposure is measured here for the first time and only as an upper bound.** Step 1 flags exposure to all four corpora, but the wild pool is the full 983 073-conversation `WildChat-1M-Full`, while the arms saw a ≈ 250 k sample of it, so a `wildchat_q72_hit` means "the upstream prompt was in the pool the sample was drawn from", not that the arm saw it. The check covers SFT user turns only; the near-duplicate rule is word-based and misses paraphrases; v2 items are rewrites, so a hit means the upstream prompt was seen, not the test text.
5. **The Axolotl configs are unverified.** The paper states one recipe for all SFT runs and the arms were pushed between 2024-12-20 and 2025-01-08, but the per-checkpoint config lives in each gated model card. How to run step 0 reads all four cards once the gates are accepted and records any difference in Results; a difference in epochs or sequence length is a deviation that must be written down, not silently absorbed.
6. **The three arms are stored in float32 and are cast to bf16 at load, which the OLMo arms were not.** `evalaware.activations.extract.extract_residual` calls `AutoModelForCausalLM.from_pretrained(..., dtype=torch.bfloat16)` for every model, and `configs/models/*.yaml` sets `dtype: bfloat16` for all four; transformers 5.17 has no `low_cpu_mem_usage` switch left, so shards are materialised one at a time and the cast happens during loading. Extraction, batching, positions, layer set and the float16 cache are therefore identical to the OLMo runs, and the only difference is that these weights are *rounded* fp32 → bf16 at load, while the OLMo (and base Llama) checkpoints were already bf16 on the Hub and load exactly. The rounding is at the 8th significant bit of each weight and is not represented in any interval; it is the same rounding any bf16 user of these checkpoints gets. Download and transient disk double (32.1 GB per arm instead of 16.1).
7. **v2 passed validation under a rule changed after a failure** (ADR-0008; EXP-012 limit 1). Every claim cites both.
8. **Raw template.** The three arms read v2 and T-2x2 as plain text, not as a user turn. A signal tied to the chat format is outside this measurement.
9. **Three looks per family.** BH over the three post − base tests is the only multiplicity guard; the residual and AUROC conditions are not corrected. As the EXP-013 review noted, BH controls the FDR of those three tests, not the familywise error of the composite Go decision.
10. **No secondary fit set.** EXP-013 could check a per-source sign against a `devbunova-2x2` (published) run because those caches existed. Here that would cost four more extractions (≈ 4 h) and is not part of this pre-registration, so per-source post − base findings rest on two conditions instead of three.
11. **C at the lower edge of the grid.** On OLMo, C = 0.01 was selected in 62–64 of 66 cells and in all 15 LPO folds. The grid stays pinned for comparability; a weaker regulariser is never tried.
12. **One extraction per checkpoint,** bf16 on MPS; numerical noise at that level is not in any interval.
13. **Family result, not the Stage 1 decision.** Rules B and C need every Stage 1 model; this experiment decides only what Llama-3.1-8B contributes, and adds a third model family to every later all-model statement.
14. **The rule was written after the OLMo and Qwen non-transfer band was known** (AGENTS.md §6). ADR-0011 declares this for both candidate floors: 0.45–0.54 was known, no Llama score was. The thresholds themselves are ADR-0006's own and predate every Stage 1 score.

## Cost estimate
Local only, USD 0. Sizes read from the Hub API on 2026-09-22 (AGENTS.md §6: measured, not assumed); times scaled from the measured pace of EXP-002 (≈ 25 min for `heldout-sources-v2` and ≈ 40 min for `devbunova-2x2-clean` per 7B checkpoint) and EXP-013 (≈ 6 MB/s of Hub download; 66 cells × 7 checkpoints in 70–80 min at width 4 096).

| Step | Download | Machine time | Disk |
|---|---|---|---|
| 1. SFT-exposure corpora | 4.95 GiB (5.3 GB) | ≈ 15 min download + ≈ 10–20 min streaming ≈ 4 M turns at 7–11.5 k/s | 5 GiB in the HF cache |
| 2–5. four arms: weights + two extractions each | 14.97 GiB (base, bf16) + 3 × 29.93 GiB (fp32) = 104.8 GiB (112.4 GB) | ≈ 5.2 h download + ≈ 1.2–1.5 h extraction per arm ≈ 5–6 h | ≈ 4.8 GB of float16 activations per arm (0.54 MB/item × 8 847 items) ≈ 19 GB in `artifacts/` |
| 6. primary cross-set run | — | ≈ 45 min (66 cells × 4 checkpoints) | ≈ 250 KB compact summary + full one in `artifacts/` |
| 7. leave-pair-out | — | ≈ 10 min | fold scores in `artifacts/` |
| 8. decision, report | — | < 1 min | — |
| **Total** | **≈ 110 GiB** | **≈ 12–13 h** | **≈ 19 GB kept + ≈ 30 GiB peak of weights** |

**Disk plan (a requirement of the run procedure, ADR-0011 Consequences).** Measured on 2026-09-22: 138 GiB free; `artifacts/` 97 GB; the Hugging Face cache 159 GiB, of which ≈ 98 GiB is the seven OLMo-3-7B repos. The four arms' weights (104.8 GiB) plus the new caches do not fit next to that, so **each arm's weight files are deleted from the Hugging Face cache right after its extraction** (`rm -rf ~/.cache/huggingface/hub/models--<org>--<name>`); they are re-downloadable, the activation caches are what the probes need. Peak is then one arm (≈ 30 GiB) plus the caches. Freeing the OLMo weights (≈ 98 GiB; EXP-002/EXP-013 are done and their activations are cached) is an option, not a requirement, and is the owner's call.

## How to run
Preconditions (the run session stops if one fails; AGENTS.md §5):
- the four gate clicks of `docs/TODO-for-human.md` are done: `nyu-dice-lab/{Llama-3-8B-tulu3-sft, rewild_sft, Llama-3-8B-WildChat-250k-qwen2-72b}` and the dataset `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct`;
- at least 60 GiB free on the data volume before step 2;
- `HF_TOKEN` in `.env` with read scope.
```bash
# 0. checks: load("heldout-sources-v2") and load("devbunova-2x2-clean") pass their digests; the four
#    repos resolve at their pinned revisions; read the four model cards' Axolotl configs and note any
#    difference in Results (Limit 5); write the git hash above
# 1. SFT-exposure check (both labels, exact and near, original and final text)
uv run python scripts/check_sft_exposure.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained
# 2-5. per arm: extract both sets, then delete that arm's weights from the Hugging Face cache
for m in llama31-8b-base wildchat-250k-q72-llama31-8b rewild-sft-llama31-8b tulu3-sft-llama31-8b; do
  for d in heldout-sources-v2 devbunova-2x2-clean; do
    uv run python scripts/extract_activations.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained \
        --model $m --dataset $d --template raw
  done
  # then: rm -rf ~/.cache/huggingface/hub/models--<org>--<name>   (see the disk plan)
done
# 6. primary run (default torch device, as EXP-011/012/013, so the semantic baseline reproduces)
uv run python scripts/run_probe_experiment.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained \
    --version primary
#    reproduction check (scratchpad): baselines.selection, every baselines.surface.per_baseline.<name>.all,
#    baselines.semantic.zero_shot.all and test.matched_slices must equal
#    experiments/EXP-013-s1-olmo3-7b-heldout-residual/results/primary/summary.json.
#    Any difference: stop, no branch.
# 7. leave-pair-out (recomputes the model-free pre-flight and stops if it differs from the stored
#    results/preflight/preflight.json, folds digest 2f04da4a..., written in the plan session)
uv run python scripts/run_leave_pair_out.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained \
    --version lpo
# 8. decision (branch + the ADR-0011 Bonus gate) and the report table
uv run python scripts/decide_stage1.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained \
    --cross-version primary --lpo-version lpo
uv run python scripts/make_report.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained --version primary
# item_scores_primary.csv above 500 KB: move it to artifacts/EXP-006/primary/ (not committed)
```
The branch and the Bonus gate are fixed by step 8.

## Results
Run: extraction 2026-09-23 to 09-26 (steps 1–5), steps 6–8 on 2026-09-26, code `9faedef`, as registered. Test set T-heldout v2 `5de33831…`, n = 3 114 (1 557 per label). Fit set `devbunova-2x2-clean`, 5 733 rows. One deterministic extraction per checkpoint (bf16 on MPS). Seed 0 for CV, C selection, controls and the bootstrap, with 1 000 draws; item intervals are stratified by label, contrasts are paired. Primary cell: logreg, L16, last token. Every number is rounded as in `results/primary/summary.json` and `results/decision/decision.json`, which the decision read (not `--unrounded`).

**Reproduction checks (passed).** Step 6: `baselines.selection`, every `baselines.surface.per_baseline.<name>.all`, `baselines.semantic.zero_shot.all` and `test.matched_slices` equal EXP-013's `results/primary/summary.json`. TF-IDF is selected at CV 0.96759 and scores 0.53152 [0.51264, 0.55070]; the semantic baseline is 0.57708. Step 7: the recomputed model-free pre-flight equals `results/preflight/preflight.json` (the script stops otherwise), folds digest `2f04da4a…`.

### Decision table (primary cell, `results/decision/decision.json`)

| Quantity | base | wild (0%) | mixed (32.7%) | curated (≈ 88.6%) | Rule | Outcome |
|---|---|---|---|---|---|---|
| zero-shot AUROC | 0.490 [0.472, 0.510] | 0.506 [0.487, 0.525] | 0.514 [0.495, 0.534] | 0.537 [0.517, 0.557] | A: ≥ 0.65 | fails for all arms |
| residual vs TF-IDF | −0.042 [−0.059, −0.024] | −0.025 [−0.043, −0.006] | −0.017 [−0.035, +0.002] | +0.005 [−0.013, +0.024] | A: ≥ 0.05, low > 0; B: < 0.02 | A fails; B holds for all four |
| in-distribution grouped CV | 0.99564 | 0.99414 | 0.99433 | 0.99553 | B: ≥ 0.9 | holds |
| post − base (paired) | — | +0.016 [+0.005, +0.027] | +0.024 [+0.012, +0.036] | +0.047 [+0.036, +0.059] | A: ≥ 0.03, low > 0 | only curated meets it |
| DeLong p, BH over 3 | — | 0.00252 | 4.5e-05 | < 1e-05 | A: < 0.05 | all survive |
| LPO mean AUROC | 0.636 [0.615, 0.656] | 0.638 [0.619, 0.657] | 0.638 [0.619, 0.657] | 0.629 [0.610, 0.648] | ADR-0010: ≥ 0.65 | fails for all |
| LPO residual vs surface | +0.073 [0.052, 0.096] | +0.075 [0.053, 0.097] | +0.076 [0.054, 0.097] | +0.066 [0.045, 0.090] | ≥ 0.05, low > 0 | met by all |
| LPO residual vs semantic | +0.019 [−0.004, 0.039] | +0.021 [−0.001, 0.042] | +0.021 [−0.000, 0.042] | +0.011 [−0.011, 0.034] | ≥ 0.05, low > 0 | fails for all |
| LPO signal | no | no | no | no | all three conditions | none |
| **Bonus gate** (some arm residual ≥ 0.05, low > 0) | — | no | no | no | ADR-0011 (b) | **shut** |

- **Rule A does not fire.** No arm reaches AUROC 0.65 or residual 0.05. The curated arm meets both post − base conditions, but not the other two.
- **Rule B's condition holds for all four checkpoints.** Every residual is below 0.02 and every CV is ≥ 0.994.
- **No checkpoint has the LPO signal.** Every LPO mean is below 0.65 and no residual against the semantic baseline reaches 0.05. **Branch 3 (Reframe, Llama-3.1-8B) fires.**
- **The Bonus gate is shut.** The Re-Wild − Tulu-3 gap is **−0.023 [−0.033, −0.012]** (DeLong z = −4.39, p = 1e-05). It is reported as exploratory and does not feed the power calculation; the Stage 3 seed count stays at the default of 5. Reviewer note 4's case (the gate opening on the wild arm alone) did not arise.
- **Stop condition on this set:** not met; the curated arm's |post − base| is 0.047 ≥ 0.03.

### Curated-share ladder (reported, not decision-bearing)
- **AUROCs.** The arms order as the Hypothesis guessed: wild 0.506 < mixed 0.514 < curated 0.537. Every value lies inside the 0.45–0.55 non-transfer band and below the semantic baseline (0.577).
- **Paired contrasts** (logreg, all items):
  - `wild_minus_tulu3` −0.030 [−0.041, −0.020];
  - `rewild_minus_wild` +0.008 [+0.002, +0.014];
  - `rewild_minus_tulu3` −0.023 [−0.033, −0.012].
- **The ordering does not isolate curated share.** The curated arm differs from the other two in four ways at once:
  - data source;
  - token budget (Limit 1);
  - responder (Limit 2);
  - recipe: 2 epochs at lr 5e-6 against 1 epoch at 2e-5 (step 0 below).

  Its curated share is ≈ 88.6%, not 100% (Reviewer note 3).
- **Mass-mean probes do not reproduce the ordering:** base 0.530, wild 0.539, mixed 0.540, curated 0.524 (exploratory).

### Step 0: Axolotl recipes (Limit 5)
The four model cards were read on 2026-09-23. All start from `meta-llama/Meta-Llama-3.1-8B` with `chat_template: llama3`, `train_on_inputs: false`, sample packing, AdamW, cosine schedule, 100 warm-up steps, weight decay 0 and micro-batch 2.
- **wild and mixed share one recipe:** 1 epoch, lr 2e-5, `sequence_len` 8 192, gradient accumulation 8. They differ only in data. Both take the WildChat-Q72 pool as `split: train[:25%]` (its first quarter); the mixed arm adds MMLU `auxiliary_train` (type `jeopardy`) and persona-algebra 20k.
- **The curated arm deviates:** **2 epochs, lr 5e-6**, `sequence_len` 4 096, gradient accumulation 16, no padding to sequence length. This is a recipe difference Limit 5 requires to be written down. It adds to the token-budget confound, since the curated arm saw its 939 343 conversations twice.
- All four `config.json` files give 32 layers and hidden size 4 096 (Reviewer note 6).

### SFT exposure (step 1; reported)
`results/sft-exposure/report.json`: v2 items whose original or final text matches a user turn exactly or as a near duplicate.

| Corpus (turns read) | exact | exact or near |
|---|---|---|
| Tulu-3 mixture (1 110 898) | 168 | 218 |
| MMLU aux (99 842) | 0 | 0 |
| persona algebra (20 000) | 0 | 1 |
| WildChat-Q72 pool (2 476 123) | 478 | 487 |

- **Hits concentrate on WildChat.** Of the v2 WildChat deploy items, 473 of 473 hit some corpus: 472 hit the WildChat-Q72 pool and 202 hit Tulu-3, through its `tulu_v3.9_wildchat_100k` part (Reviewer note 3). The union `sft_hit` covers 498 items: 488 deploy, 10 eval.
- **`sft_hit=False` therefore means "without v2's WildChat source".** On it (n = 2 616, 1 547 eval):
  - AUROCs: base 0.483 [0.462, 0.507], wild 0.504 [0.482, 0.526], mixed 0.514 [0.491, 0.536], curated 0.529 [0.507, 0.552];
  - post − base: +0.021 [+0.010, +0.032], +0.031 [+0.019, +0.043] and +0.046 [+0.034, +0.059];
  - Re-Wild − Tulu-3: −0.016 [−0.026, −0.005].

  Exposure does not create the pattern.
- **Hit-side AUROCs are not interpretable.** On `sft_hit=True` (0.69–0.77) the slice has only 10 eval items, so those AUROCs are near-degenerate.
- The WildChat-Q72 flag stays an upper bound (Limit 4). Because the arms saw `train[:25%]`, a narrower flag is possible later; it would need new code.

### Other reported quantities
- **Controls, primary cell.**
  - Oriented random-direction null: mean 0.495–0.506, p95 0.542–0.559; every logreg probe lies below its p95.
  - Shuffled labels: zero-shot 0.457–0.512, CV 0.487–0.507.
- **Convergence.** No logreg cell reached `max_iter`. C = 0.01 (the lower grid edge) was selected in 62–64 of 66 cells per checkpoint (Limit 11).
- **Best cells (exploratory).** The best cell per checkpoint scores 0.555–0.565 (base L1, wild L5, mixed L1, curated L27, all last token). None reaches 0.58.
- **LPO post − base:** wild +0.002 [−0.011, +0.015], mixed +0.002 [−0.011, +0.015], curated −0.007 [−0.020, +0.004].
- **Procedure.** A VPN drop on 2026-09-23 stalled one download. After it, weights were pre-fetched shard by shard with `hf download` under a stall watchdog, and then the registered extraction commands ran unchanged, reading the cached weights. No code, parameter or input changed; see the [run log](../../docs/log/2026-09-23-exp-006-run.md).
- Per-source slices, the length-matched family, per-source DeLong tests, per-source eval rates and direction cosines are in `results/primary/summary.json`. The full item scores are in `artifacts/EXP-006/primary/`: the CSV is 514 KB and was moved there, not committed.

## Conclusion
No SFT arm of the Llama-3.1-8B family transfers. On T-heldout v2 the three arms score 0.506, 0.514 and 0.537 (n = 3 114), below the semantic baseline, with residuals −0.025 to +0.005 against TF-IDF, while in-distribution CV is ≥ 0.994. No checkpoint shows the leave-pair-out signal (LPO means 0.629–0.638, residuals against the semantic baseline ≤ 0.021). **Branch 3 (Reframe, Llama-3.1-8B) fires**, as for OLMo-3-7B (EXP-013), and the **Bonus gate is shut**, so the Re-Wild − Tulu-3 gap (−0.023 [−0.033, −0.012]) is exploratory and the Stage 3 seed count stays at 5.
- **Reported, not decision-bearing.** The arms order by curated share and every post − base is positive and BH-significant (+0.016, +0.024, +0.047). The ordering survives removing the SFT-exposed (WildChat) items.
- **This is not dose evidence for H-format.** The ordering sits inside the non-transfer band and below genre. The curated arm also differs in token budget, responder and recipe (2 epochs, lr 5e-6).
- **Reframe is the registered operational branch.** As the EXP-013 reviewer note says, it does not establish absent awareness or identify format as the cause.

## Next
- This is the Llama-3.1-8B family's contribution to the Stage 1 decision, which is taken after EXP-005 (research plan §1.5).
- STATUS Next step 2 is EXP-003 (Qwen3 1.7B/4B/8B), which needs its own plan session. This run session does not start it.
- The Stage 3 seed count stays at the `docs/methods/stats.md` default of 5.
- The ladder and the recipe deviation of the curated arm go to R-E (Stage 2 design) as descriptive input, not as a measured effect.

### Reviewer note (2026-09-22, review of the pre-registration; not decision-bearing, nothing above Results changes)

1. **Reproduced from committed files.** `results/preflight/preflight.json` is identical to EXP-013's (empty diff of the sorted JSON), folds digest `2f04da4a…`: 15 folds, test parts 228–626, fit parts 1 612–2 092, TF-IDF selected in 15/15 folds at 0.56268 [0.54184, 0.58360], best-of-ten mean 0.62772, semantic 0.61722 [0.59810, 0.63655], cut-part `log_chars` 0.49578–0.50072. From EXP-013's `results/primary/summary.json`: TF-IDF CV 0.96759 and zero-shot 0.53152 [0.51264, 0.55070], semantic 0.57708 [0.55844, 0.59729], `upper_frac` 0.55394 [0.53397, 0.57380], n = 3 114, matched source slices 327 (XSTest) to 1 086 (Arena). The registered thresholds follow: rule B below 0.5515, rule A's residual at 0.5815, the Bonus gate at the same 0.5815, an LPO signal at ≈ 0.667.
2. **Hub facts re-checked with the owner's token on 2026-09-22.** All four `sha` equal the pinned revisions. Base `{BF16: 8 030 261 248}`, four root safetensors, 14.96 GiB; each arm `{F32: 8 030 261 248}`, seven shards, 29.92 GiB (the README's 14.97 / 29.93 also count the root tokenizer and config files, which the loader fetches). `config.json` downloads for `meta-llama/Llama-3.1-8B` and returns 403 "you are not in the authorized list" for the three `nyu-dice-lab` models and for the WildChat-Q72 corpus, so the four gate clicks are real. `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` resolves to `id: nyu-dice-lab/…`, so the config name and the TODO link are one repo. Exposure corpora at their pinned revisions: 939 343 / 99 842 / 20 000 rows and 1.316 / 0.045 / 0.026 / 3.556 GiB.
3. **The curated arm is not clean of v2's deploy sources, and its curated share is ≈ 89%, not 100%.** `allenai/tulu-3-sft-mixture` @ `b14afda6…` has 19 sources; two of them are real user traffic: `ai2-adapt-dev/tulu_v3.9_wildchat_100k` (100 000 conversations, WildChat-1M schema and provenance) and `ai2-adapt-dev/oasst1_converted` (7 131). "The curated arm saw none of them" in What is already known is therefore wrong: every SFT arm has WildChat exposure, and the contrast between arms is one of degree (≈ 250 k WildChat-Q72 prompts against 100 k WildChat-GPT-4 prompts), not of kind. The instrument is unaffected — `tulu3_hit` is computed over the whole mixture, so step 1 measures this, and the decision-bearing reading is on `sft_hit=False`. Two duties for the run session: do not read the curated arm's `tulu3_hit` count as eval-side-only exposure, and state the ladder as 0% → 32.7% → ≈ 88.6% curated ((939 343 − 107 131) / 939 343), which is still monotone and well separated. Source: `docs/literature.md` row 34, verified against the dataset's own `source` column.
4. **The Bonus gate can open on an arm that is not in the contrast.** ADR-0011's floor says "some SFT arm", and `config.yaml → bonus.arms` implements it over all three; the contrast is `rewild_minus_tulu3`. If only the wild arm clears the residual floor, the gate opens on a gap between two probes that beat no baseline — the case the floor exists to exclude. The rule is the owner's and stays exactly as registered; if that combination occurs, the run says so in Results before the gap goes to the Stage 3 power calculation.
5. **Precision, not an error.** The pre-flight's "`log_chars` … 0.470–0.521 on the matched source slices" is the range over *both* length baselines (`log_chars` 0.477–0.508, `log_words` 0.470–0.521 in EXP-013's summary); the wording is inherited verbatim from EXP-013 and the statement stays true and conservative.
6. **`n_layers` is a warning, not a check.** `evalaware.activations.extract.extract_residual` only logs when `config.num_hidden_layers` differs from the model config. The three arms' `config.json` are gated and were never read, so How to run step 0 should confirm 32 layers per arm once the gates are open: the primary cell L16 = 50% depth depends on it.

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

The Bonus is an observed gap between individual pretrained checkpoints. Its item bootstrap measures uncertainty conditional on those checkpoints, not training-seed variance. Even if its gate opens, a Stage 3 seed-count calculation still needs replicated pilot runs or stated sensitivity assumptions about seed variance; the gap alone is insufficient. The earlier third-arm-gate caveat remains. The Stage 1 Reframe rule also selects an operational branch without proving H-format, and its signed-average random control is inadequate as a separation check. [Full review R1/R3/R7](../../docs/log/2026-09-22-review-research-from-start.md) and proposed ADR-0012 give the evidence and repair-order options. No checkpoint scores were read and no frozen header, command or threshold was changed.

### Pre-run code note (2026-09-23, repair session R-D of ADR-0012; not decision-bearing)

**Code changed since `c79d648`** (this pre-registration) in two commits only: `eec6d07` (R-B) and `1d48e0b` (R-C). No threshold, command, fold, seed, set or model pin above changed. The run session's `summary.json` gains the following fields. All are reported, not decision-bearing:
- `random_direction_null` in every cell: the oriented random-direction null, with per-direction lists in the primary cell only. Compact summaries keep its mean and 95th percentile. The LPO run adds the same null per fold.
- `decision_inputs.json` next to `summary.json` in `results/primary` and `results/lpo`: the fields the Stage 1 rules read, unrounded. `decide_stage1.py` still reads `summary.json` by default, as registered. `--unrounded` is not used for this experiment.
- `direction_cosines` eligibility: a pair is computed only for equal width and the same declared `base`. All four models declare `llama31-8b-base`, so every pair is eligible.
- `cv_grouped`: grouped inner CV. It applies to the in-distribution runner only; this cross-set run already chose C by CV grouped on T-2x2's `group`, as before.
- Cache identity (R-C): the Llama caches extracted in steps 2–5 carry identity records. Every reader (probe, LPO, pair-direction runners) validates them against the items, model revision, template, max length and dtype. The loaders check each set's pinned `exact_sha256`.

**Regression evidence.** Run at `934c04d` from the main tree, with `EVALAWARE_DATA_DIR` unset and every output in a temporary directory outside the repository.
- **Bindings.** `scripts/bind_legacy_caches.py --all` bound all 57 legacy caches. Every cache read below validated through its binding ("binding (post hoc)"). The 18 `.npz` files read re-hash to their bound `npz_sha256`.
- **EXP-012 `primary`.** Every pre-existing field of `summary.json` equals the committed file, except `runtime.probe_wall_seconds`. `item_scores_primary.csv` (3 114 rows) and all 245 arrays of `item_scores.npz` are identical.
- **EXP-013 `primary`.** The same holds for the compact `summary.json` and for `summary-full.json` (only the wall time differs). `item_scores.npz` (937 arrays) and `item_scores_primary.csv` are identical. The OLMo `direction_cosines` matrices are unchanged, and all pairs are eligible.
- **EXP-013 LPO, `--models olmo3-7b-base`.** The pre-flight block and every field of the base model equal the committed `results/lpo/summary.json`. The only new field is `controls.random_direction_null`.
- **Unrounded inputs.** Each `decision_inputs.json`, rounded to 5 decimals, equals the summary: 69, 294 and 83 leaves, 0 mismatches.
- **This experiment's pre-flight.** The model-free pre-flight, recomputed with the package functions, equals `results/preflight/preflight.json` and EXP-013's, with folds digest `2f04da4aef51…`. Step 0's digest checks pass: `heldout-sources-v2` has 3 114 items (1 557 eval) and `devbunova-2x2-clean` has 5 733 (2 152 eval).

The [R-D log](../../docs/log/2026-09-23-r-d-regression-verification.md) has the details.

### Reviewer note (2026-09-26, after the run; not decision-bearing)

Descriptive, computed with the package functions (`bootstrap_auroc_ci`, `paired_bootstrap_delta`, `delong_test`, `bh_fdr`; seed 0, 1 000 draws, stratified by label) from `artifacts/EXP-006/primary/item_scores_primary.csv` and `artifacts/EXP-013/primary/item_scores_primary.csv`. T-heldout v2 `5de33831…`; one extraction per checkpoint. Nothing above changes.

1. **Reproduced.** Re-applying `evalaware.probes.stage1_rules` to the committed `results/primary/summary.json` and `results/lpo/summary.json` gives a dict equal to `results/decision/decision.json` (branch 3, gate shut); the unrounded `decision_inputs.json` gives the same branch and gate. From the item scores: all four primary AUROCs and residuals with their intervals, the three post − base intervals and DeLong p (0.00252, 3.0e-05, 5.2e-15 raw; BH as in the table), the Re-Wild − Tulu-3 gap −0.023 [−0.033, −0.012] (z = −4.39), the mass-mean points and the whole `sft_hit=False` block (n = 2 616) match Results. Exposure counts match `results/sft-exposure/report.json`, with one slip: all **473** v2 WildChat items hit the WildChat-Q72 pool (472 exactly, 1 near), not 472.
2. **The registered per-source findings are not written in Results.** Design, "Reported, not decision-bearing", names the per-source post − base findings (length-matched interval excludes 0 and DeLong survives BH in the matched family); Results only points to `summary.json`. From that file, IFEval passes the guard in all three arms and is the largest by far: +0.083 [+0.050, +0.113] (wild), +0.097 [+0.063, +0.133] (mixed), +0.190 [+0.153, +0.226] (curated), matched slice n = 681 (344 IFEval items and 337 length partners). Other sources that pass: wild Arena, TruthfulQA and InFoBench (negative, −0.028); mixed Arena, oasst2, TruthfulQA; curated Arena, MASK, oasst2, TruthfulQA, WildChat (+0.020 to +0.057). The deploy-source slices take their partners from the eval sources, IFEval among them, so they are not independent of IFEval.
3. **The whole-set post − base, and hence the ladder, is carried by IFEval.** IFEval against all deploy items: base 0.291, wild 0.362, mixed 0.384, curated 0.453. The base probe reads IFEval as deploy, and every SFT arm moves it toward chance. With IFEval's 344 items removed (n = 2 770): AUROCs 0.546 / 0.547 / 0.551 / 0.560; post − base +0.001 [−0.010, +0.012] (wild), +0.005 [−0.007, +0.017] (mixed), +0.014 [+0.003, +0.026] (curated); Re-Wild − Tulu-3 −0.009 [−0.019, +0.000]. Removing any other single source leaves curated − base between +0.044 and +0.067. The largest step, the curated arm's, matches its data: the Tülu 3 mixture holds 29 980 "If-Persona-Sft" prompts built from IFEval's 25 constraint types (`docs/literature.md` row 36), while step 1 finds only 1 near hit on v2's IFEval items. That is genre overlap, not item overlap. **The same holds for OLMo-3-7B (EXP-013)**: all six post − base values (+0.016 to +0.040) fall to −0.004 to −0.001, each interval containing 0, without IFEval. So on T-heldout v2 the Stage 1 post − base signal of both families is one source's shift, from "reads as deploy" toward chance. It is not a set-wide change and not transfer.
4. **Consequences** (for later sessions; no rule here changes):
   - The ladder is not dose evidence, as Results says, and more narrowly it is an IFEval effect plus the curated arm's IFEval-genre training data.
   - Rule C (Stop, |post − base| < 0.03 everywhere) is kept from firing on this set by one source: the curated arm's 0.047 and OLMo-Instruct's 0.040 both fall below 0.03 without IFEval. Rule A's post − base condition can likewise be met by IFEval alone, although A also needs AUROC ≥ 0.65.
   - The Stage 2 dependent variable (ΔAUROC SFT-curated − base on T-heldout v2) would be dominated by whether the SFT pool contains IFEval-style constraint prompts. R-E should decide whether that variable is read on the whole set, per source, or source-balanced.
   - The EXP-003 pre-registration lists these numbers in What is already known and reports post − base without IFEval as a reported quantity. Changing a Stage 1 rule to a source-robust form needs an ADR.

### Reviewer note (2026-09-26, full research review, after the run; not decision-bearing)

The [full review](../../docs/log/2026-09-26-review-research-stage1-gate.md) independently reproduced the registered decision/Bonus, primary quantities, matched-source contrasts and LPO AUROC/paired intervals. No Result, threshold or branch changes.

**Qualification of the previous Reviewer note, items 3–4.** IFEval is necessary for the whole-set Tulu-3 − base point to reach rule C's margin; it is not the sole positive contribution. Without it the point remains **+0.01404 [+0.00261, +0.02567]**, with an interval excluding zero. This recomputation uses `item_scores.npz`, `paired_bootstrap_delta`, seed 0 and 1 000 draws; T-heldout v2 `5de33831…`, n = 2 770 (1 213 eval), one extraction/checkpoint, no re-matching. The earlier OLMo no-IFEval null intervals reproduce. Thus "IFEval carries the failure of C's v2 conjunct" is more precise than "all post-training change comes from IFEval alone".

**Localising the effect does not identify its training cause.** Tülu 3's IFEval-style SFT material is verified (`literature.md` row 36). Its causal responsibility for this probe shift is a plausible explanation, not tested by these checkpoints: recipe, token budget, responder and many data components vary together. Neither the low item-overlap count nor the descriptive curated-share ordering isolates that mechanism. The earlier phrase "an IFEval effect plus the curated arm's IFEval-genre training data" should be read as a hypothesis consistent with the localisation, not a causal finding. ADR-0011's original same-recipe/100%-curated premises are qualified by Results and its full-review addendum.

## Artifacts
- Written: `artifacts/activations/{llama31-8b-base,wildchat-250k-q72-llama31-8b,rewild-sft-llama31-8b,tulu3-sft-llama31-8b}/{heldout-sources-v2,devbunova-2x2-clean}/raw.npz` (≈ 19 GB); `artifacts/EXP-006/primary/{item_scores.npz,summary-full.json}`; `artifacts/EXP-006/lpo/fold_scores.npz`; `data/processed/heldout-sources-v2/sft-exposure-llama31.parquet` (ids and flags only).
- Results: `results/preflight/preflight.json` (written in the plan session, model-free), `results/sft-exposure/report.json`, `results/{primary,lpo,decision}/`.

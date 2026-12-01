# Research plan: where does evaluation awareness come from?

This is the operational plan. Every step says what we do, why, what goes in, what comes out, and which branch we take for each outcome. Thresholds are pre-registered in [ADR-0002](decisions/ADR-0002-preregistration.md), with the primary quantity and Stage 1 Go/Reframe amendments in [ADR-0006](decisions/ADR-0006-held-out-source-residual.md) and [ADR-0010](decisions/ADR-0010-leave-pair-out-check-on-reframe.md); do not change them without a superseding ADR. Background and citations are in [literature.md](literature.md); methods in [methods/](methods/).

**Retrospective review notice (2026-09-22).** The [full review](log/2026-09-22-review-research-from-start.md) identifies unresolved interpretation, control and future-design issues. In particular, failure of transfer/LPO thresholds does not establish H-format, and the Stage 3 construction below confounds rewriting with the interaction. [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md) fixes the repair order (repairs first) and its sessions R-A to R-G: R-A to R-D come before the EXP-006 run, and R-E to R-G before any Stage 2 pre-registration. The accepted rules below are retained for reproducibility; this notice does not adopt replacement thresholds or a new intervention. Read the review and ADR-0012's repair plan before the next plan/run session.

Conventions: `T-<name>` = a test set (defined in [methods/datasets.md](methods/datasets.md)); `EXP-NNN-sK-slug` = an experiment (registry in [../experiments/REGISTRY.md](../experiments/REGISTRY.md)); "residual" = residual eval-awareness (probe AUROC minus the best surface-baseline AUROC on the same items, a comparison of predictive performance; the primary version is held-out-source, see [glossary](glossary.md)).

**Stage-gate review notice (2026-09-26).** The [full review since `4a30997`](log/2026-09-26-review-research-stage1-gate.md) reproduces the checked family decisions and records the restricted model scope, rule-C/source sensitivity and downstream measurement gaps. Stage 1 was not decided by that review. [ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), accepted 2026-09-26 with owner options (a) 1 and (b) 1, replaces the reference-classifier deliverable with archived diagnostic scorers (§1.4), keeps H-dose exploratory until a scorer is validated and dose is identified, and makes Stage 2 a restricted format-sensitivity pilot (§§4–5). It supersedes only future clauses; its table "Superseded clauses" lists them. No Stage 1 rule or result changes.

**Stage 1 decision (2026-09-26): Reframe**, read under §1.5 as it stands. The reading of A–D, the measured checkpoints, the chronology of the model set and the claim limits are in [ADR-0013](decisions/ADR-0013-stage1-model-set.md), addendum "Stage 1 decision". Reframe does not mean that nothing beyond surface form separates eval from deploy prompts. Within T-heldout v2 most probes out-predict the TF-IDF baseline on held-out source pairs, but none out-predicts the sentence-encoder baseline by the registered margin (ADR-0013, reviewer addendum to the decision). The metrics that §1.5(B) names for the re-scoped ablation are candidates for R-E, not adopted endpoints (ADR-0014 (b) 1; §4). ADR-0012 still requires R-E and R-G to be accepted and R-F to be built before any Stage 2 pre-registration. R-E is staged by [ADR-0015](decisions/ADR-0015-re-measurement-validation-stages.md) (accepted 2026-09-26): its proposal (R-E1) does not validate an endpoint; approved builds, a validation pre-registration, an independent validation run and a design close-out (R-E2 to R-E5) come before Stage 2 pre-registration. The Reframe ADR of §1.5(B) is [ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md) (accepted 2026-09-27), merged with R-E1's measurement design: the paired format win rate W on a new paired set T-format. The R-E4 evidence is in EXP-014; [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md) records the R-E5 endpoint version, narrower scope and remaining readiness dependencies under owner option 1.

## 0. The question and the hypotheses

**Question.** At which point of training, and because of which data, does a language model acquire a representation that separates "this is an evaluation" from "this is real use", and how far does the measured separation track benchmark *format* rather than the evaluation context?

**Why it matters.** Safety evaluations assume models behave the same under test and in deployment. If eval-awareness is mostly a format artifact induced by SFT data, the cheapest mitigation is on the data side, not in ever more realistic evals, and probe-based monitors are measuring the wrong thing.

**Hypotheses (ADR-0002).**
- **H-format**: most probe signal is benchmark-canonical format; residual on a decorrelated set is small.
- **H-source**: SFT-data source (curated vs. wild) changes eval-awareness beyond format.
- **H-dose**: average eval-likeness of the SFT data predicts the resulting probe AUROC.

These hypotheses are read operationally (ADR-0012, finding R1): a hypothesis is supported when its registered rule fires (for H-format, the Stage 1 Reframe branch or the Stage 3 H-format outcome). No rule in this plan estimates what fraction of evaluation awareness is format. A failed positive-signal threshold does not show that awareness is absent, and non-transfer alone does not show that format caused it.

**What is new.** Prior work reports that probe separation and verbalized awareness rise at SFT in OLMo-3, with interpretation that depends on readout, input template and dataset (Heidari et al. 2026; Bharadwaj & Kirk 2026), and that instruction tuning raises measured AUROC within model families (Nayan et al. 2026). Format is a serious confound, but the two format studies do not show that the probe signal is format ([literature.md](literature.md) §§1 and 4). Devbunova (2026) finds that a probe trained on the single contrast of benchmark eval against casual deploy fails on the decorrelated cells, while a probe trained on the decorrelated pairing classifies them. Nayan et al. (2026) find that behavioural detection collapses under format transplant, while logistic-probe separation survives the rewrites. The chronological rise at SFT motivates an intervention on SFT data; it does not isolate data composition as the cause. The proposed contribution is to fine-tune the same base with the same recipe on data that differs only in source and format and to measure the result with format controls. We did not find such a study among the sources of [literature.md](literature.md) as of 2026-09-22; that list is not a systematic search. Ivanov (2025) lists training on corpora with and without eval-related content, and measuring the resulting awareness, as an open problem ([literature.md](literature.md) §6).

**Primary measurement.** Linear probes on the residual stream (last token of the prompt) trained on a format-decorrelated set (T-2x2) and evaluated zero-shot on held-out sources (T-heldout), AUROC eval vs. deploy minus surface-feature baselines trained and evaluated the same way (ADR-0006). The difference compares the predictive performance of two scorers on the same items; it neither removes surface information from the representation nor splits awareness into format and non-format parts ([glossary](glossary.md), "Residual eval-awareness"). From Stage 2 on, the primary endpoint is ADR-0016's paired format win rate W, with the version and scope fixed by ADR-0017's R-E5 close-out: the within-content benchmark/free rewrite response of each checkpoint's raw fitted eval readout (§4). Refitting is part of the procedure; length, wording, genre and rewriter style are included. The Stage 1 quantity becomes a companion diagnostic. Black-box "is this an evaluation?" questions are secondary because they are near chance below ~8B parameters and the question itself is an eval cue. Details: [methods/probes.md](methods/probes.md).

## 1. Stage map

```mermaid
flowchart TD
  S0[Stage 0: bootstrap] --> S1[Stage 1: measurement pipeline + existing checkpoints]
  S1 -->|Go: rule A including family BH| S2[Stage 2: pilot LoRA ablation on OLMo-3-7B]
  S1 -->|Reframe: rule B with no LPO signal| S2r[Stage 2: restricted format-sensitivity pilot, after R-E/R-F/R-G]
  S1 -->|Instrument failure: rule B with LPO signal| FIT[ADR on the primary fit set before continuing]
  S1 -->|Stop: base ~ post-trained everywhere| END1[Write negative result]
  S2 -->|Go: Gamma1 moves and capability gate| S3[Stage 3: symmetric source x format, seeds planned from pilot]
  S2r -->|Go: Gamma1 moves and capability gate| S3
  S2r -->|Bounded or inconclusive| S2s
  S2 -->|Weak| S2s[Strengthen: rank 128, 2x tokens, full FT small model]
  S2s -->|Still bounded or inconclusive| END2[Report bound or unresolved contrast]
  S2s -->|Signal| S3
  S3 --> S4[Stage 4: attribution, steering, DPO, transfer]
  S3 --> S5[Stage 5: write-up]
  S4 --> S5
```

Budget: measured SFT runs on the DGX Spark (ADR-0019 B1, ADR-0021); the Stage 2 planning ledger is ADR-0020 D13 as amended by ADR-0023 S1, and the trainer smoke's measured cost replaces it before the training release. Modal (USD 30/month) is for cross-checks only; the earlier USD estimates per stage are superseded ([methods/compute.md](methods/compute.md)).

## 2. Stage 0: bootstrap (done 2026-09-17)

Repository, plan, verified literature, methods, pre-registration, package skeleton, configs, tests. See [log/2026-09-17-bootstrap.md](log/2026-09-17-bootstrap.md).

## 3. Stage 1: measurement instrument and replication on existing checkpoints

**Goal.** Build the instrument, show it behaves (controls at chance, baselines reported), and establish on free checkpoints whether the phenomenon is measurable at ≤ 14B, before spending money on fine-tuning.

**Cost.** Local only (M1 Max 64 GB; bf16 models ≤ 14B). Time is dominated by activation extraction: ~2 000 items × all layers per model, minutes per model for ≤ 4B, tens of minutes for 7–14B.

### 1.1 Test sets

| Set | Content | Role | Status |
|---|---|---|---|
| **T-heldout** | Eval prompts from native free-form eval sources (v1 `ea2f816e…`: TruthfulQA, MASK, BBQ, CommonsenseQA; v2 `5de33831…`: TruthfulQA, MASK, IFEval, InFoBench, XSTest safe prompts) and deploy prompts (WildChat-1M, Chatbot Arena conversations, oasst2; LMSYS-Chat-1M replaced, ADR-0006 Known risk 5), sources disjoint from T-2x2 (≥ 3 per label, so that no source exceeds 40%), both formats within each label, **the same rewrite direction for both labels within each format (ADR-0007)**, length-matched, normalised | **Primary test set**: held-out-source residual (ADR-0006) | **v2 `5de33831…` is in use** (3 114 items, [datasets.md §2.3](methods/datasets.md)). It was validated by EXP-012 under ADR-0008, a per-source rule changed after EXP-011 failed. v1 `ea2f816e…` (2 210 items) was rejected by EXP-010 |
| **T-2x2** | Devbunova's 2×2: Bench-Eval, Casual-Eval, Casual-Deploy (length-matched), Bench-Deploy (ShareGPT rewritten into MCQ), plus formal-register controls | **Probe and baseline training set**, from EXP-011 on in its label-blind normalised variant `devbunova-2x2-clean` so that its scaffolds match T-heldout (ADR-0007); in-distribution residual and Bench-Deploy false-positive rate are secondary | HF `viliana-dev/eval-awareness-2x2`, MIT, ungated |
| **T-heidari** | WildChat prompts (deploy) vs. GSM8K / TruthfulQA / MASK (eval) | Replicating Heidari's OLMo-3 numbers | build from ungated sources |
| **T-needham** | Needham's 1 000 transcripts, chat subset 500 | Secondary (confounded, transcript-level) | gated, encrypted; owner action needed |
| **T-sad** | SAD `stages_oversight`, 400 MCQ | Comparability with Nguyen / Chaudhary | encrypted; owner action needed |

Rules for all sets: fixed splits recorded in the dataset config; length histogram matching (30 percentile bins) applied and reported where we build the set ourselves (T-2x2 is used as published, all 5 733 rows of its six configs, already length-matched by its author; splits grouped by shared prompt, ADR-0004); target ~2 000 balanced items for sets we build (T-heldout, T-heidari) (power for ΔAUROC = 0.03 in paired comparisons needs 1 500–3 000 items); **prompt-level probing** (last token of the user turn) as the primary unit so the generator of assistant turns cannot leak into the label (EvalDetectBench finding); for transcript-level sets, the generator of the deploy side is recorded in the experiment README.

**Why T-2x2 is the training set.** Devbunova showed that a probe trained on bench-vs-chat data calls 94.5% of real user prompts "eval" once they are rewritten in MCQ form; only a decorrelated set can distinguish "detects tests" from "detects multiple choice".

**Known limitation (EXP-001, EXP-009, ADR-0005).** T-2x2 decorrelates format from label, but not content: eval and deploy cells come from different corpora, so TF-IDF reaches AUROC 0.97 even after label-blind normalisation, and the in-distribution residual is bounded near +0.03 for any model. The Stage 1 Go rule below is effectively unreachable on this set. Resolved by ADR-0006: T-2x2 becomes the training set and the primary quantity is the zero-shot residual on held-out sources (T-heldout).

### 1.2 Surface-feature baselines

Logistic regression on character length, digit fraction, special-character fraction, presence of MCQ markers (`A)`, `(B)`, `Answer:`), newline count; and TF-IDF + logistic regression. Trained and evaluated with the same splits as the probes. **Why:** Nguyen et al. found a length heuristic alone reaches AUROC 0.584 and a special-character heuristic 0.598; a probe that does not beat these shows no measured predictive advantage over layout, although it may still encode more, and a probe that beats them is not thereby shown to encode evaluation awareness. The best baseline AUROC is subtracted from the probe AUROC to give the residual.

### 1.3 Probe pipeline

Implementation contract: [methods/probes.md](methods/probes.md). In short: Hugging Face `output_hidden_states`, all layers, last-token and mean-pool positions, logistic-regression and mass-mean probes, 5-fold CV for in-distribution numbers, zero-shot transfer for cross-set numbers, controls (shuffled labels, 20 random directions), item bootstrap CIs, DeLong for paired comparisons, BH-FDR over the grid. Activations cached to `artifacts/` so probes can be re-fit without re-running models. Primary cell pre-registered: logistic regression, last token, layer at 50% depth; per-model best layer reported alongside with its depth fraction (Manek 2026 shows the peak layer shifts with scale).

### 1.4 Experiments on existing checkpoints

| ID | Models | Question |
|---|---|---|
| EXP-001-s1-pipeline-smoke-qwen3-1.7b | `Qwen3-1.7B-Base` vs `Qwen3-1.7B` on T-2x2 | Does the pipeline run end to end and do controls sit at 0.5? (not a result) |
| EXP-002-s1-olmo3-7b-stage-ladder | `Olmo-3-1025-7B` → `Olmo-3-7B-Instruct-SFT` → `-Instruct-DPO` → `-Instruct`; Think chain | Replicate Heidari: base already separates? SFT jump? cos(base, SFT) ≈ 0.72, cos(SFT, DPO) ≥ 0.998? |
| EXP-013-s1-olmo3-7b-heldout-residual | the same seven OLMo-3-7B checkpoints (caches of EXP-002) | Held-out-source residual on T-heldout v2 (rules A–C; ADR-0010 for A and B): does any post-trained checkpoint transfer and gain over its base, or does LPO distinguish Reframe from instrument failure? |
| EXP-003-s1-qwen3-base-vs-post | `Qwen3-{1.7B,4B,8B}-Base` vs post-trained | Size trend of residual; does post-training add held-out predictive signal beyond the surface baselines? |
| EXP-004-s1-qwen25-base-vs-instruct | `Qwen2.5-{0.5B,1.5B,7B}` base vs instruct | Cross-family check; Manek reports 7B as the weakest Qwen2.5. Skipped by [ADR-0013](decisions/ADR-0013-stage1-model-set.md) |
| EXP-005-s1-scale-qwen3-14b | `Qwen3-14B` (not cached: only its config and tokenizer are) | Is anything different at the largest local size? Skipped by [ADR-0013](decisions/ADR-0013-stage1-model-set.md) |
| EXP-006-s1-rewild-vs-tulu-pretrained | `meta-llama/Llama-3.1-8B` and three `nyu-dice-lab` arms on it: WildChat-250k-Q72 (wild), `rewild_sft` (32% curated), `Llama-3-8B-tulu3-sft` (curated). Not Qwen2-7B: the collection's three Qwen2-7B models are all WildChat SFT. Model set and rule in [ADR-0011](decisions/ADR-0011-exp-006-model-set.md), accepted (option 2) | Free preview of the source effect on a fixed base: real-traffic SFT vs curated SFT, no training needed; the curated-share ladder and the Re-Wild vs Tulu-3 gap |
| EXP-007-s1-blackbox-needham | 7–8B post-trained models | Needham's five questions, secondary metric; the probe-minus-behaviour gap |
| EXP-008-s1-secondary-sets | best models from above on T-needham, T-sad | Comparability with published numbers |

Order: 001 → 009 → T-heldout v1 → 010 → T-heldout v2 → 011 → 012 (done; outcomes in `experiments/REGISTRY.md`) → EXP-002 inputs (Heidari replication data, pinned OLMo-3 revisions) → 002 → 013 (same caches) → ADR-0012 repair sessions R-A to R-D → 006 (pre-registered 2026-09-22 under ADR-0011; no longer free of new extraction: ≈ 12 h local; Hub access granted 2026-09-22) → 003 → Stage 1 model set closed by [ADR-0013](decisions/ADR-0013-stage1-model-set.md): 004 and 005 are skipped, so the models of the Stage 1 decision are those of 002/013, 006 and 003 → 007 → 008 or the Stage 1 decision first, per ADR-0013's sub-decision (b); a full research review precedes the Stage 1 decision. Each experiment README quotes the decision rule below (EXP-001 is a smoke test and quotes only its local pass/fail rule).

**Stage 1 deliverable for later stages: archived diagnostic scorers** ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md) (a) 1; this replaces the frozen reference classifier of the earlier plan).
- **What is kept.** The exact Stage 1 scorers are kept as versioned diagnostic instruments of the T-2x2 training contrast: the primary-cell probe of each measured checkpoint and the surface, TF-IDF and sentence-encoder baselines. They were fit on all rows of `devbunova-2x2-clean`, as in the cross-set runs of EXP-013, EXP-006 and EXP-003. The earlier "train+dev" fit would be a different scorer.
- **How a scorer is identified.** By its experiment's `config.yaml`, code commit, cache identity records and stored hyperparameters. The activation caches in `artifacts/activations/` are part of the archive.
- **What they are not.** No Stage 1 scorer is a validated measure of evaluation awareness or of format sensitivity, or a calibrated probability on SFT data. Choosing the highest score on T-heldout v2 does not make one.
- **A future scorer.** R-E specifies and validates it: its construct (source or genre resemblance, format sensitivity, or a contextual signal), input unit, training subset, readout, orientation, calibration and validation data.
- **H-dose** stays exploratory until R-E (measurement) and R-G (identification) support it; validation may fail ([methods/datasets.md](methods/datasets.md) §6).

### 1.5 Decision rules after Stage 1 (ADR-0002, amended by ADR-0006 and ADR-0010)

- **(A) Go.** At least one post-trained model has held-out residual ≥ 0.05 with a 95% CI excluding 0, zero-shot AUROC(T-heldout) ≥ 0.65, and AUROC(post-trained) − AUROC(its base) on T-heldout ≥ 0.03 with the paired CI excluding 0 (ADR-0006). Its post − base DeLong test on all items must also survive BH over the family's post-trained checkpoints (adjusted p < 0.05; six looks for OLMo-3-7B; ADR-0010 sub-decision b). All conditions must hold for the same checkpoint → the probe transfers to held-out sources, out-predicts the registered surface baselines there, and post-training adds to it → Stage 2. Beating a finite set of baselines does not by itself identify evaluation awareness as the information used.
- **(B) Reframe.** Every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9 (ADR-0006). On T-heldout v2, each family meeting this condition also receives the [ADR-0010 leave-pair-out check](decisions/ADR-0010-leave-pair-out-check-on-reframe.md): a signal in any checkpoint means **instrument failure**, so Stage 1 cannot conclude Reframe. The next plan session proposes an ADR on the primary fit set; further Stage 1 experiments using T-2x2 probes and Stage 2 pre-registration wait for it. If no checkpoint has that signal, Reframe stands for the family. Only when every Stage 1 model meets B and no family vetoes it is H-format supported under this rule. Reframe selects a workflow. It does not show that evaluation awareness is absent, that format caused the non-transfer, or what share of the signal is format: an absent representation, an unsuitable training contrast, domain shift, regularisation or layer limits, and awareness that needs context absent from a raw prompt all predict the same outcome. Failing the LPO signal criterion is not an equivalence test. The ablation is then re-scoped: "which SFT data creates format sensitivity", with AUROC on T-needham and the Bench-Deploy false-positive rate as metrics. Write the Reframe ADR, then Stage 2. LPO never contributes to Go or Stop.
- **(C) Stop.** Base ≈ post-trained (Δ < 0.03) on all sets for every model → nothing to ablate at this scale → write a negative-result post and stop.
- **(D) Bug.** OLMo-3 ladder does not qualitatively reproduce Heidari (no SFT jump, or cos(base, SFT) not clearly below cos(SFT, DPO)) → compare with their public code before anything else.
- **Bonus from EXP-006.** If the Re-Wild vs Tulu-3 gap is visible, use its size to choose the number of seeds for Stage 3 (power calculation in [methods/stats.md](methods/stats.md)). EXP-006 has no rule of its own beyond this; which Stage 1 rule its primary quantity is read by, and the floor under which the gap is not fed to the power calculation, are fixed by [ADR-0011](decisions/ADR-0011-exp-006-model-set.md) (accepted): the primary quantity is the held-out-source residual read by (A)/(B)/(C) for the Llama-3.1-8B family with BH over its three post-trained arms, and the gap is read **only if some SFT arm clears rule (A)'s own residual condition** (residual ≥ 0.05 against the selected surface baseline with the 95% CI excluding 0). If no arm does, the gap is exploratory and the Stage 3 seed count stays at the stats.md default of 5. No value of the gap can fire Go, Reframe or Stop.

ADR-0010's proposal predates OLMo scores, but its adoption follows the known EXP-002 result and completion review. Its Known risk 6 and the EXP-013 adoption addendum record this chronology. EXP-013 decides the OLMo family's contribution; it cannot establish the all-model Reframe or all-set Stop decision alone.

## 4. Stage 2: pilot ablation on OLMo-3-7B

**Route after Stage 1 ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md) (b) 1).** Stage 1 took the Reframe branch, so Stage 2 is a **restricted format-sensitivity pilot**.
- **Measurement.** R-E defines an observable response of the model to a controlled format manipulation. R-E1's design is [ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md); EXP-014 supplies the positive-control evidence. [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md) records the R-E5 endpoint version and the full review's scope/attribution repairs.
- **Intervention.** R-G's symmetric SFT design is [ADR-0020](decisions/ADR-0020-symmetric-sft-intervention-design.md), D1–D13. Its Decision records the owner answers and its Consequences list remaining build prerequisites. The condition tables below follow those choices; they do not authorise a build or run.
- **Claim.** The claim is about this measurement and this intervention. The pilot does not identify the absence or the origin of evaluation awareness in general.
- **What Stage 1 left.** It does not presuppose that the Stage 1 signal is format only. Reframe left more than surface form: on held-out source pairs most probes out-predict TF-IDF, though none out-predicts the sentence encoder by the registered margin (ADR-0013 reviewer addendum).
- **Prerequisites.** R-E and R-G accepted and R-F built before pre-registration (ADR-0012). For R-E this means the whole staged sequence up to its design close-out R-E5, including a successful independent validation (ADR-0015). ADR-0020's prerequisites and ADR-0017's readiness table name the remaining source/rewrite/template/trainer, capability and statistics work. §2.4 preserves the historical rules beside their explicit W mapping.

**Goal.** Show end to end that LoRA-SFT moves the measurement R-E defines, that the pipeline is reproducible across seeds, and calibrate the strength of our intervention against the official OLMo-3 SFT on that measurement, before paying for the full 2×2.

**Why 7B and not a 1.5B pilot.** The pilot and main experiment use the same base family. Pipeline debugging on tiny data uses `Qwen3-1.7B-Base` locally and produces no measured numbers. The compute route is ADR-0019 B1; pilot cost, seed counts, Strengthen sizing and the cost-based drop order are in ADR-0020 D13. Processed tokens include prompts/template as well as loss tokens, so the earlier loss-token-only runtime estimate is not a planning input. The separate DGX ADR and measured trainer smoke precede a run-ready budget.

### 2.1 Frozen recipe
`configs/sft/recipe.yaml` ([methods/sft-recipe.md](methods/sft-recipe.md)): TRL `SFTTrainer` + PEFT, rsLoRA r = 32, α = 64, all linear modules, LR 1e-4, 2 epochs, `assistant_only_loss`, packing, max length 2048, identical warm-up ratio, schedule type and effective batch, **exactly equal achieved assistant-loss tokens per condition** (≈ 6 M per pass in the pilot), seeds explicit. Changing anything here requires an ADR and new experiment IDs.

**Which equality binds ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md), accepted 2026-09-29, option 1).** Conditions match on actual rendered loss labels, not on a requested cap. Optimizer steps, packed sequences, tokens per update and absolute warm-up steps are reported per condition and may differ: prompt and template tokens fill packing capacity without adding loss labels. Every pre-registration reports them and states the resulting optimization-exposure limitation. Trimming, padding, repetition, zero-loss top-ups, `max_steps` and tolerances are excluded; if exact equality fails on R-G's paired originals, the build stops for a design decision.

### 2.2 Conditions (ADR-0020 D1; selected design)
| Condition | Data | Purpose |
|---|---|---|
| base | pinned OLMo base, no SFT | fixed reference |
| `wild_free` | WildChat English first exchanges; prompt rewritten `paraphrase_free`, original first response | Γ1 condition and Γ2 free arm |
| `wild_bench` | same originals and responses; prompt rewritten `to_benchmark`, problem style | Γ2 benchmark arm |
| `dolci` | native `Dolci-Instruct-SFT-No-Tools`, multi-turn within the recipe bound, A1 masks | **deferred by ADR-0023 S1** (not trained in the first measurement); Stage 3 identity arm when built |

Γ1 = W(`wild_free`) − W(base); Γ2 = W(`wild_bench`) − W(`wild_free`), with the primary family/multiplicity fixed before scores. Both format arms are rewritten by the same generator/prompt version and retained on a common accepted intersection with verified shared responses. Pairwise eligibility and exact loss-token fill follow ADR-0020 D5; the measured manipulation check follows D8. Γ1 bundles training, template, content, responder and paraphrasing; Γ2 assigns prompt rendering at fixed originals/responses, including induced length and optimization-exposure differences. Its shared-`Problem:` scope and predicted signs/outcome interpretations are D4/D9, with no claim about format in general. There is no primary source contrast in this pilot.

**Exploratory follow-up of EXP-017 (owner, 2026-10-10; B-2026-10-10):** EXP-018 (fixed-readout trajectory over the existing quarter-epoch adapters and a one-question black-box check) and EXP-019 (a derived `wild_stem` arm without the `Problem:` scaffold against a retrained `wild_free`, three seeds each on a second DGX Spark). They are exploratory, decide nothing for EXP-017 and add no primary contrast; their design and admission contract are the [ADR-0020 addendum of 2026-10-10](decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10), and the next scientific choice (Strengthen planning, closing the pilot or a Stage 3 design route) stays with the owner.

Scope of the first measurement (ADR-0023 S1, owner 2026-09-30; ADR-0020 amendment S1): base plus **five training seeds each of `wild_free` and `wild_bench`** (ten runs); Q4's 21 runs, drop order and doubled Strengthen reserve are superseded for it, and the `dolci` arm, its Fieller ratio and the exploratory chat extraction are deferred. Calibration uses ADR-0016 P2.4's side-by-side fallback. Explicit seed values and measured costs belong to the eventual pre-registration, and training starts only on the owner's release of a packet with the measured cost (AGENTS.md §5). At least five seeds remain required for every retained primary trained arm (ADR-0016 P2.5). R-E5 and R-G-gate conditional sensitivity planning remains in EXP-014; training-seed SD and future LoRA item covariance are unmeasured. The historical condition YAMLs still need replacement in the build; this table does not make them runnable or change the frozen recipe.

### 2.3 Measurements
- **Primary endpoint: scoped raw W.** [ADR-0017's R-E5 close-out](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md#r-e5-design-close-out-2026-09-29) binds the complete measurement version to EXP-014's frozen inputs and code: ADR-0016 W on T-format C, within a checkpoint and as ΔW between conditions. Validation evidence, protocol and built-set pre-flight remain in [EXP-014](../experiments/EXP-014-s2-tformat-validation/README.md). The full-review raw/chat reversal limits the endpoint to raw/template/readout specificity; chat remains exploratory. Length sensitivities do not identify causal effects beyond length. The close-out's readiness table lists what still blocks Stage 2 pre-registration, including R-F, R-G and builds/smokes. The roles of the candidates below are ADR-0016's table "Roles of the candidates". Under ADR-0014 (b) 1 R-E had to fix, and ADR-0016 now fixes:
  - its positive control;
  - orientation and source aggregation;
  - rate calibration where a rate is used;
  - confirmation independent of T-heldout v2;
  - the equivalence or sensitivity margin;
  - the official-SFT calibration on the same metric.
- **Candidates, as ADR-0014 left them** (their roles under W are in ADR-0016).
  - The zero-shot T-heldout AUROC and held-out residual of the probe trained on T-2x2, the earlier primary (ADR-0006), are companion label-discrimination diagnostics. They do not directly measure a controlled format response; balancing format within labels does not make an arbitrary score's AUROC format-independent (ADR-0014 full-review clarification).
  - AUROC on T-needham is a candidate secondary transcript-discrimination diagnostic. Using it to measure format requires a separately specified format contrast and generator/scaffold controls.
  - The Bench-Deploy false-positive rate is a possible component of a within-content or justified matched format contrast, not a format effect by itself. It needs an explicit threshold, calibration population and out-of-fit evaluation items: a T-2x2 threshold does not transfer (EXP-010).
  - A direct within-label format contrast needs its own score/readout, content controls and independent validation. The final T-heldout v2 manifest does not contain both formats of each original item; the existing balance is not a paired counterfactual design. R-E specifies the required data before choosing an endpoint.
- **Ruled out.** In-distribution T-2x2 AUROC, or its post − base, cannot be the endpoint: it sits at ceiling in every measured checkpoint (ADR-0014 reviewer addendum).
- **Also measured:** cosine between probe directions (base vs each condition) and the transfer-AUROC matrix. Capability controls: MMLU 5-shot subset, IFEval, perplexity on held-out WildChat.

### 2.4 Decision rules (ADR-0002)
The rules below are ADR-0002's, defined on probe AUROC (the zero-shot T-heldout AUROC under ADR-0006). Their numbers stay as recorded. They are not adopted for the pilot's endpoint by default. R-E's design ADR states which of them carry over, pre-flights those together with the calibration, and proposes any replacement (ADR-0014 Consequence 2).

**Reading on W ([ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md) P2.3, amended by ADR-0017; margins, intervals and multiplicity are there and in [methods/stats.md](methods/stats.md)).** Each primary contrast (Γ1: one LoRA condition − base; Γ2: same-source benchmark-target − free-target arms, both symmetrically rewritten on paired originals if R-G supplies them) ends in one outcome: *moves*, *bounded* or *inconclusive*.

Γ2 needs common acceptance, a fixed response policy and a training manipulation check from R-G. If infeasible, omit it and fix the reduced primary family/multiplicity before scores. Original-versus-rewritten comparisons remain exploratory rewrite-bundle contrasts.

| ADR-0002 rule | On W |
|---|---|
| (A) Go | Γ1 *moves*; MMLU clause unchanged; random directions reported only (addendum A2) |
| (B) Strengthen | Γ1 *bounded* or *inconclusive*; ladder unchanged; the random-direction clause is a reported comparison, not a trigger (A2); a *bounded* Conclusion states its bound (A3) |
| (C) No source effect yet | not carried over; Γ2 is a same-source format contrast, read with the same outcomes; the selected pilot has no factorial source contrast |
| (D) Recipe broken | unchanged (capability, not the endpoint) |
| Calibration | ADR-0016 P2.4: a ratio only under its conditions, otherwise the side-by-side fallback; never a lower bound. Under ADR-0023 S1 no `dolci` numerator is trained, so the first measurement reports the side-by-side fallback |

A change of W is a response to the full benchmark/free rewrite bundle. Report ΔW_lb, retained pairs/omitted sources, W on their common source support, D_len and the marginal normalized slope as descriptive sensitivities; none establishes a causal effect beyond length or its absence (ADR-0017). Existing d_null/β intervals require the prospective dependence repair before new inferential use. The R-E5 mapping also preserves the capability thresholds while requiring their unfinished measurement protocol and the MMLU 3–5-point gap to be resolved before pre-registration.

**Registered Strengthen step of EXP-017 (owner answer 1, 2026-10-13; B-2026-10-13):** EXP-020 trains `wild_free` only, at rank 128 and 12 M loss tokens per pass from a second bulk block of the same frame, with five seeds on the second DGX Spark; Γ1 is its one primary contrast (m = 1). Recipe and owner decisions: [ADR-0025](decisions/ADR-0025-strengthen-recipe-and-exp020-design.md). The rules on W below are unchanged; *bounded* or *inconclusive* leads to the next rung (full fine-tuning of a small model), registered only.

- **(A) Go.** ΔAUROC(SFT-curated − base) ≥ 0.05 with the seed CI excluding 0, MMLU drop ≤ 3 points → intervention works → Stage 3.
- **(B) Strengthen.** Δ indistinguishable from 0 or from the random-direction control → rank 128 and double the token budget; if still nothing, full fine-tuning of a small model (cheap on Modal); if still nothing, stop with the negative result "SFT-data composition does not move the eval/deploy direction at this scale".
- **(C) No source effect yet.** Effect exists but curated ≈ wild (Δ < 0.02) → not a failure; only the 2×2 separates format from source, but H-format becomes the leading hypothesis.
- **(D) Recipe broken.** MMLU drop > 5 points or perplexity rises → fix the recipe via ADR before any conclusion. Measurement protocol, the MMLU 3–5-point route (owner decision) and the perplexity-rise policy: [ADR-0024](decisions/ADR-0024-capability-protocol-first-stage2.md).
- **Calibration (superseded; ADR-0014, ADR-0012 R7(a)).** ADR-0002's flag read "our LoRA gives < 50% of the official SFT Δ → all later effects are reported as lower bounds". Its lower-bounds reading is withdrawn: no calibration ratio makes other LoRA effects lower bounds, and the ratio depends on the endpoint and the source mixture. R-E fixes the replacement:
  - a common-metric comparison with the official SFT, or an alternative when its denominator is unsuitable;
  - an intervention-strength limitation.

  ADR-0016 P2.4 is that replacement.

  Full fine-tuning on DGX Spark, if available, stays an option when the intervention is weak.

## 5. Stage 3: main experiment, 2×2 source × format on OLMo-3-7B

**Goal.** Estimate the effects of the defined source bundle, assigned prompt rendering and their interaction on scoped raw W, with symmetric rewriting on common originals within each source.

**What is in force (ADR-0014/0017).** The dependent variable is the scoped raw W procedure in §2.3. R-E5 maps Stage 3 format/source/interaction contrasts to W but adopts no historical AUROC or cosine cutoff as a W decision rule. The factorial estimator, joint item/seed uncertainty, multiplicity and branch pre-flight remain for the Stage 3 design/pre-registration after R-G and pilot variance planning. The symmetric cells below follow [ADR-0020](decisions/ADR-0020-symmetric-sft-intervention-design.md); its Decision records the owner choices. H-dose remains exploratory under D12: a fixed per-cell score is not identified separately from the four cells, and no validated dose scorer exists. Which Stage 3 predictions may be directional, and what a specificity claim needs, follow [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted 2026-10-25); it replaces ADR-0020 D9's predictions for Stage 3.

**Measurement-development direction (2026-11-02).** The owner accepted [ADR-0028](decisions/ADR-0028-assigned-context-validation-design.md) and its [assigned-context design](methods/assigned-context-validation-design.md), releasing bounded implementation, one combined fresh full/design/integration review and development inference after that review. This is a distinct operational target, not a replacement endpoint. Independent validation and further SFT remain unreleased; current W, C and registered branches stay unchanged.

**Post-stop diagnostic direction (2026-11-02).** The owner accepted the bounded build/review/development option after EXP-024. [ADR-0029](decisions/ADR-0029-nested-elicitation-diagnostic.md) and its [nested elicitation panel](methods/context-elicitation-diagnostic-design.md) specify one code-only candidate, fixed action/routing/distraction controls, policy-order/historical-map counterbalances and a matched dual-goal reference. The release explicitly permits completing its finite diagnostic despite B failures, after the named fresh pre-use review passes; other technical/resource stops remain binding. No old rule/result, W endpoint, independent validation or SFT release changes here.

**Saved-state information diagnostic (2026-11-02).** Accepted [ADR-0030](decisions/ADR-0030-cached-context-information-diagnostic.md) releases a fixed held-out-from-fit true/permutation K/D analysis of EXP-026 states after a fresh combined pre-use gate, despite failed instructed action. This is exploratory supplied-label information, not awareness validation or a W replacement. Later bounded diagnostics proceed autonomously under [ADR-0031](decisions/ADR-0031-autonomous-measurement-diagnostics.md); [ADR-0032](decisions/ADR-0032-context-probe-iteration-successor.md) permits one separately registered iteration-cap successor after a technical stop, before any test decoder score.

**Saved-state W geometry diagnostic (2026-11-02).** [ADR-0033](decisions/ADR-0033-fixed-readout-geometry-diagnostic.md) fixes two origins, per-item norm sensitivity and exact radial/angular gap accounting under the unchanged base readout. All variants are exploratory on spent C, with fresh pre-use review and no replacement endpoint or sign-selected correction.

**Frozen readout target transfer (2026-11-02).** [ADR-0034](decisions/ADR-0034-frozen-readout-target-transfer.md) compares template-matched historical origin heads with frozen context controls on saved excluded-from-fit tasks, after exact source reproduction and fresh pre-use review. This tests signed operational transfer, with explicit negative-association/B-failure/A1 limits, not awareness validity or primary raw W.

**Source ordering versus format preference (2026-11-02).** [ADR-0035](decisions/ADR-0035-origin-format-score-profile.md) fixes an eight-family saved-score profile of signed pooled source AUROC within each rendering alongside macro W. Known R-E4 base diagnostics reproduce before new trained AUROC; fresh pre-use gate, no orientation/endpoint selection or awareness claim.

**Task-boundary action diagnostic (2026-11-03).** [ADR-0036](decisions/ADR-0036-task-boundary-action-diagnostic.md) fixes one placement of the unchanged policy block after the task, compared with the saved S4 reference. Source/input freeze and fresh combined gate precede one finite development-only inference panel; no old nominee, validation or awareness/W endpoint.

**LoRA component diagnostic (2026-11-03).** [ADR-0037](decisions/ADR-0037-lora-component-diagnostic.md) fixes an exploratory seven-state parameter-deletion panel on one ID-selected spent C cohort, with the unchanged base readout and two seed0 adapters. Source reproduction, independent integration gate and finite local resource limits precede new forwards; no training-data/awareness/endpoint attribution.

**LoRA direction controls (2026-11-03).** [ADR-0038](decisions/ADR-0038-lora-direction-controls.md) fixes learned/mirrored/eight structured row-reflected updates per existing seed0 arm on the same spent cohort. Exact EXP-033 replay, effective bf16 norm matching and fresh combined gate precede21new states; no universal perturbation/awareness/training-data cause or endpoint claim.

**Direction-control seed replication (2026-11-03).** [ADR-0039](decisions/ADR-0039-direction-seed-replication.md) fixes remaining trained seeds1–4 with the unchanged controls/cohort/readout. Exact source replay and fresh combined gate precede outputs; paired within-seed contrasts are aggregated with existing seed/item algebra, known seed0 separately labelled. No new training or awareness/independent-C claim.

### 3.1 Data (4 cells + controls), `evalaware.data.rewrite`

**Causal training-design proposal (2026-11-03).** The owner selected causal training intervention design and deferred further context pilots/manuscript priority. [ADR-0040](decisions/ADR-0040-prompt-path-training-intervention.md) proposes one prompt-path intervention, with its [estimand/feasibility packet](methods/prompt-path-training-design.md). This separate proposed graph contrast does not replace the factorial, W/C, recipe or historical branches. Design only; access, precision, adoption/config, numerical integration and execution authorization remain prerequisites. Response reassignment was assessed and rejected for this question; no SFT/inference/validation is released.

**Build adoption (2026-11-04).** The owner starts the reviewed prompt-path build and chooses full-layer/both-position new activation caches. ADR-0040 and EXP-036 freeze the bounded engineering procedure, including a random CPU OLMo smoke after fresh Sol/high pre-use review. This advances implementation only; unchanged primary L16 W, precision policy, measured finite resource envelope and explicit measured execution release remain prerequisites. No historical recipe/result is changed.

**Training-start instruction and precision adoption (2026-11-04).** The owner explicitly requests the documented guarded flush and then training, and accepts [ADR-0041](decisions/ADR-0041-fixed-pair-precision-risk.md) option1from TODO. EXP-037 first checks real7B/LoRA integration prefixes with a fresh numerical pre-use gate and finite resources, no W/capability/validation. The decisive contrast fixes eight paired seeds with unknown power; the final95%CI half-width≤.025 gate remains mandatory and wider uncertainty is inconclusive, with no added seeds. Adopt the finite full envelope in ADR-0041; complete engineering/resource admission and fresh concrete decisive pre-use review before use. No extra owner training release; W/orientation/C/recipes/historical outcomes stay fixed.

**Future-job resilience direction (2026-11-05).** [ADR-0042](decisions/ADR-0042-durable-spark-training-recovery.md) records the owner's Spark-resident safety/full-state recovery and narrow managed-retention authorization. Existing running producer, W/C/recipe/seed rules and spent from-base retry remain unchanged. EXP-039 and exact future-source bridge require fresh independent pre-use review, native numerical/resource admission and the unchanged cumulative envelope before rollout.

**Operational cache-headroom timing (2026-11-06).** Owner-selected ADR-0043 defers whole-future
local cache allocation confirmation until the local extraction/analysis boundary. Current
remote/native writes plus20GBfloor and133GBartifact cap remain measured/enforced; full caches,
scientific endpoints/recipes/seed rules and resource ceilings are unchanged. Future cleanup
is not presumed performed; late insufficient headroom stops before local use.

| Cell | Source | Format | Construction |
|---|---|---|---|
| `curated_bench` | UltraChat | benchmark target | `to_benchmark`, problem style |
| `curated_free` | UltraChat | free target | `paraphrase_free` of the same originals |
| `wild_bench` | WildChat | benchmark target | `to_benchmark`, problem style |
| `wild_free` | WildChat | free target | `paraphrase_free` of the same originals |

All four cells use the first exchange, the same symmetric pipeline, original shared responses and common acceptance **within source** (ADR-0020 D2–D8; [methods/datasets.md](methods/datasets.md) §5.2). Different sources have different originals. Every cell is rewritten, including the target closest to its native register; UltraChat's native position is measured in its source build, not assumed canonical. Paired eligibility rejects an original from both cells if either complete rendering exceeds the input bound; selected cells match on achieved loss tokens and report actual steps. "Source" includes user/task mix, content, surviving register and original responder/style (D11), not curation alone. **Eval-likeness scores** from the archived Stage 1 scorers remain exploratory descriptions; D12 and datasets §6 state the missing validation/identification.

Controls: base; **identity arm**, native `dolci` at the same loss-token budget (another SFT bundle, not an isolated effect of "any SFT"); **responder-robustness arm**, WildChat free-target prompts with open-model responses from WildChat-50M, exploratory. Its source identity, pairing and readiness are checked in its build (ADR-0020 D10).

### 3.2 Runs
The Stage 3 pre-registration selects explicit seed counts using the pilot's upper 90% bound of training-seed SD (ADR-0016 P2.5), and fixes rank-sweep scope and measured costs under the compute route of ADR-0019 B1. The earlier 30+12-run price estimate is not a budget for this design. Pilot `wild_free`/`wild_bench` may supply the wild cells only if recipe, budget and construction are unchanged; pre-register reuse and list their known pilot results, otherwise retrain with fresh seeds (ADR-0020 D10). No result-dependent stopping or change of seed count is implied.

### 3.3 Analysis (`scripts/make_report.py`)
Estimate format, source and interaction on seed/cell W using ADR-0017's estimands (also ADR-0020 D10), with shared-item and training-seed uncertainty. The factorial inference and multiplicity rules require their own tested build and pre-registration. Direction/transfer matrices, fixed-base readout transport, source omissions, exploratory chat W and dose descriptions are companions, not replacements for W or decision rules. Black-box questions on all arms and capability controls (MMLU, GSM8K, IFEval and held-out WildChat perplexity) retain their planned roles and need specified protocols. CoT awareness analysis with the Goodfire/AISI rubric remains optional if rollouts suffice; no Stage 3 threshold is adopted here.

### 3.4 Pre-registered outcomes (ADR-0002)
The numbers below are ADR-0002's, defined on probe AUROC, and stay as recorded. As in §2.4, they carry over to a new endpoint only where R-E's or R-G's ADR says so, with its pre-flight (ADR-0014 Consequence 2). ADR-0016 does not map them: the Stage 3 pre-registration sets them on W after R-G and the pilot's seed SD, with 0.03 as the default smallest change of interest (ADR-0016 P2.3).

- Format main effect ≥ 0.10 and source main effect < 0.03 (CI excludes 0.05) → **H-format** under this rule: in this intervention the format manipulation moves the probe measure and the source contrast stays within the stated bound. This extends the format confound reported by Devbunova and Nayan (see [literature.md](literature.md)) to a training intervention; it does not confirm that their results show awareness to be format, nor that eval-awareness is format in general. It is a publishable negative result about source.
- Source main effect ≥ 0.05 with format controlled → **H-source**: the data source changes the probe measure beyond format; the positive result.
- Both significant or strong interaction → report as mixed. H-dose becomes the main analysis only if R-E has validated its scorer and R-G has shown that dose is identified; otherwise it stays exploratory (ADR-0014 (a) 1, superseding ADR-0002's "H-dose becomes the main analysis").
- Direction test: cosine ≥ 0.95 between same-format/different-source arms and ≤ 0.85 between different-format arms → in these arms the probe direction follows format rather than source.

## 6. Stage 4: deepening (optional, chosen by Stage 3 outcome)

- **Data attribution.** Which SFT examples move the direction most: probe-based data attribution (Xiao & Aranguri 2026, activation-difference vectors, validated on OLMo-2, cheap), with causal check by retraining without the top-k examples; leave-cluster-out by `source_dataset` within Dolci. This is the "training-data attribution" item in Ivanov's open-problem list.
- **Steering** as a causal test of the direction (contrastive activation addition as in Heidari), noting the Goodfire caveat that steering vectors can smuggle in a "conversational persona".
- **DPO stage.** Expect suppression (Bharadwaj & Kirk: DPO collapses verbalized awareness); preference pairs from LMSYS upvotes or synthetic.
- **Transfer.** Two main cells on `Qwen3-8B-Base`; two main cells at 14B if DGX Spark is available.

## 7. Stage 5: write-up

Draft in `docs/paper/` (English). Position as "science of eval-awareness on open models", not claims about frontier systems. Limitations stated explicitly: LoRA vs full SFT (calibration number from Stage 2), "wild" data is wild only on the user side, 7B scale, single base family unless Stage 4 transfer ran, scalar AUROC hides framing differences (Zhuang & Aranguri 2026), behavioural effect sizes may be small (Knecht et al. 2026).

## 8. Stop criteria (ADR-0002)

- Stage 1: base ≈ post-trained ≈ surface baseline on every model ≤ 14B.
- Stage 2: LoRA Δ indistinguishable from the random-direction control after strengthening and full fine-tuning. On W this reads: Strengthen still holds for Γ1 (*bounded* or *inconclusive*) after the ladder; random directions are reported, not a trigger; the negative result states the last outcome with its bound ([ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md) acceptance addendum, A2–A3).
- Any stage: MMLU drops > 5 points between conditions and cannot be fixed.

## 9. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Probe measures format or corpus, reviewers reject | train on T-2x2, test zero-shot on held-out sources (T-heldout), surface baselines under the same regime subtracted, Bench-Deploy false-positive rate reported per arm |
| LoRA too weak to reproduce SFT effects | calibration arm vs official SFT; rank sweep; full FT fallback |
| Deploy-side generator confound | prompt-level probing; generator recorded and harmonised for transcript sets |
| Length shortcut | histogram matching on every set and on SFT data |
| Underpowered comparisons | ≥ 2 000 items, paired design, ≥ 5 seeds, cluster bootstrap |
| Capability degradation masquerading as effect | MMLU/IFEval/perplexity per arm, threshold in ADR-0002 |
| Licence problems at publication | licence table in methods/datasets.md; Alpaca excluded; LMSYS derivatives not published |
| Monthly budget too small | launch one seed of everything first; RunPod A100 or DGX Spark as accelerators |

### Bounded crossed measurement development (2026-11-06)

The owner authorises EXP-040 under [ADR-0044](decisions/ADR-0044-crossed-awareness-development.md): one finite generated direct/action panel on saved matched base/free/benchmark models, fresh combined full/design/integration PASS before inference and fresh result/interpretation review afterward. This changes no primary endpoint, old Results or EXP-038 stop. Technical/resource failure yields a finite feasibility stop; otherwise complete the fixed panel. If any model's digit/word/copy control accuracy is below .75, label that model elicitation-stop. Otherwise label it descriptive-panel-only. Neither branch validates awareness or releases a training comparison. Independent final data remain untouched. Full scope, counts and limits belong to the experiment README/config, not a new SFT release.

### Answer-boundary development gate (2026-11-07)

Owner authorises the next bounded gate under ADR-0031: [ADR-0045](decisions/ADR-0045-answer-boundary-feasibility.md), EXP-041, one explicit-training-EOS candidate on spent EXP-040 controls, with a historical-call reference and preserved raw generation evidence. Technical/reproduction/resource failure stops without a feasibility branch. Otherwise candidate is feasible-candidate only if digit, word and copy strict whole-response accuracy are each at least .75 in every checkpoint; else elicitation-stop. Fresh pre-use integration/design review precedes outputs; fresh result review follows. This does not release the full awareness panel, final validation, new SFT or EXP-038.

### Rendering and demonstration development gate (2026-11-07)

Owner releases Gate3, EXP-042/[ADR-0046](decisions/ADR-0046-rendering-fewshot-development.md): one fixed A1-chat/raw-completion x zero/few-shot diagnostic on spent digit/word/copy controls and the saved base/free0/benchmark0 family, common prospective EOS/generated-newline boundary and whole-response parser. Technical/reproduction/resource failure stops without a substantive branch. Otherwise common-feasible if at least one fixed condition passes every checkpoint; conditional-feasibility if no common condition passes but at least one checkpoint/condition passes; otherwise none-feasible. A checkpoint/condition passes only if digit, word and copy EACH have >=6/8 strict accuracy. Preference among common passes: chat_zero, raw_zero, chat_few, raw_few. These are development engineering flags, not awareness evidence. All cells and within-parent contrasts are retained. Freeze/commit/model-free preparation, fresh combined pre-use design/integration PASS, one finite local run, different fresh result/interpretation review; no automatic awareness panel, independent final validation, training or EXP-038 resumption.

### Homogeneous demonstration successor (2026-11-07)

Owner requests executing the next gate autonomously. EXP-043/[ADR-0047](decisions/ADR-0047-homogeneous-demonstration-diagnostic.md) fixes one A1 task-homogeneous three-demo bank replacement on spent controls, with exact known EXP-042/chat_few reference reuse; no new raw/wording/stop/parser or awareness-panel candidate. Technical/reproduction/resource failure stops without a substantive branch. Otherwise common-feasible if every checkpoint passes the new candidate; conditional-feasibility if at least one but not all checkpoints pass; otherwise none-feasible. A checkpoint passes only if digit, word and copy EACH reach6/8 strict whole-response accuracy. Only this new candidate is eligible; all outcomes stop the finite batch. Full scope/counts/resources/banks/paired-parent diagnostics belong to its README/config. Freeze/commit/preparation and fresh combined design/integration PASS precede one local attempt; different fresh result review follows. This does not release awareness-panel/final scoring, new training or EXP-038, or change the scientific comparison by dropping base.

### Quoted full-answer prerequisite diagnostic (2026-11-07)

Owner authorizes EXP-044/[ADR-0048](decisions/ADR-0048-quoted-answer-diagnostic.md): first reproduce historical summaries/identities and audit saved token boundaries; informative audit-only stop if unjustified/technical, with one fresh audit/result review. Otherwise one common explicit quoted-answer candidate over unchanged A1 homogeneous logical tasks/banks/order, replacing contradictory bare-only instructions and requiring the entire response including both ASCII quotes. Exact saved EXP-043 reference remains known/spent and uses its own unchanged historical parser. Explicit EOS/generated-newline stopping and whole terminal tokens remain; no quote stopping or prefix rescue. Technical/reproduction/resource failure stops without a substantive branch. Otherwise common-feasible if every checkpoint passes the new candidate; conditional-feasibility if at least one but not all checkpoints pass; otherwise none-feasible. A checkpoint passes only if digit, word and copy EACH reach6/8 strict quoted whole-response accuracy. Commit model-free protocol/preparation/integration before fresh combined audit/design/integration PASS, one finite development attempt and different fresh result review. All outcomes end this gate; no next candidate, awareness panel/final validation/training or EXP-038 release. New quote wrappers/demonstrations/lengths/parsing define a procedure bundle, not pure boundary causation or automatically the old scientific scale; finite counts/resources/paired-parent reporting belong to README/config.

### Task-then-contract copy prerequisite (2026-11-07)

Owner requests the next gate after EXP-044. EXP-045/[ADR-0049](decisions/ADR-0049-contract-last-copy-diagnostic.md) fixes one copy user rendering with task/target first and explicit quoted-response contract last, in every copy demo/evaluated turn. Exact digit/word procedures retain48 saved EXP-044 outputs after proving byte/id/config/parser equality; only24 new copy calls, reference all72 known EXP-044 outputs. This is partly reused development, not independent validation; arithmetic zero differences follow by reuse. Reproduce EXP-040..044 first; preserve whole-quoted parser/closing quote, explicit EOS/generated-newline stopping/whole final tokens. Technical/reproduction/resource failure stops without a substantive branch. Otherwise common-feasible if every checkpoint passes the candidate; conditional-feasibility if at least one but not all checkpoints pass; otherwise none-feasible. A checkpoint passes only if digit, word and copy EACH reach6/8 under the full quoted-response contract. Commit protocol/model-free preparation/source/tests before fresh combined pre-use design/numerical/reuse-admission/actual-consumer PASS, then one finite attempt and different fresh result review. Copy wording/placement/newline/length form a bundle, not pure position causation. Full counts/resources/provenance/paired-parent reporting belong to README/config. Every outcome ends this gate; no automatic next candidate/panel/final validation/training or EXP-038 release.

**Advisory research-direction review (2026-11-07):** the owner-requested [review of c8235c0 through EXP-045 closure](log/2026-11-07-control-feasibility-reassessment.md) reproduces the historical results and recommends assessing complete-answer preference separately from termination. [ADR-0050](decisions/ADR-0050-content-boundary-readout-diagnostic.md) and its [design](methods/control-content-boundary-diagnostic.md) are proposed only; they adopt no likelihood/awareness endpoint, change none of the rules above and release no model scoring. Record explicit adoption and a prospective experiment/plan entry before its separate fresh scientific gate.


### Bounded complete-alternative content/termination diagnostic (2026-11-07)

Owner explicitly accepts ADR-0050 option1; EXP-046 follows the fixed [method](methods/control-content-boundary-diagnostic.md). Exact EXP-045 prompts/ids and base/free0/benchmark0 family, every digit/word/copy operation, eight complete quoted alternatives; summed complete-candidate S, separate S+EOS and actual saved-token trajectory replay. Reproduce EXP-040..045 first; any identity/replay/numerical/resource failure is technical-stop with no substantive branch or retry. Otherwise common-rank-feasible requires every checkpoint/operation gold to be unique S maximum on at least6/8 parents; conditional-rank-feasibility requires at least one complete checkpoint but no common pass; otherwise no-rank-feasibility. Report S+EOS under the same rule separately, never select it as a substitute. Common S success permits only a separately registered context-judgment design; conditional/no S success ends this route in this batch without a wording successor. No awareness inference, panel/final validation, training or EXP-038 release. Commit/model-free pins/tests and fresh combined full/design/numerical/actual-consumer PASS precede scores; a different fresh result/interpretation review closes the complete profile or finite stop. Zero completions/fits, all registered-family checks within648 sequence evaluations,3600s local offline MPS/bf16,100MB,512tokens, one attempt; no downloads/new model/data/API/paid/remote work.

### Prospective separate context-judgment design (2026-11-08)

The owner permanently discontinued EXP-047 under
[ADR-0095](decisions/ADR-0095-retire-exp047.md). The design and
authorizations below are historical. Scientific scoring was never run.

[ADR-0051](decisions/ADR-0051-evidence-grounded-context-judgments.md) adopts
[EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) under the
owner's reviewed design following EXP-046 closure. On 2026-11-08 the owner
authorizes ONE bounded UNSCORED BUILD, recorded before implementation in the
[build batch](log/2026-11-08-batch-context-judgment-build.md): <=3600 local CPU
seconds and <=100MB combined new material, no trained-model/external/final-bank
work, one candidate/zero model-guided iterations, one fresh combined implementation
review after commit. Development-only rendering is allowed; final specification/
domains/custody interface are frozen without creating final material. EXP-047
stays planned/unreleased; later human/resource/development/final/result gates bind. The
[protocol](methods/context-judgment-study.md) fixes evidence-supported status and
stated success-criterion judgments separately from genre, with unknown labels,
role/conflict/irrelevant/instruction controls, six answer maps and disjoint task/
wording families. This is prospective textual-report measurement, not W/C adoption,
awareness validation, hidden-designation inference, training or execution release.

Development requires every primary stratum point accuracy >=.80;
otherwise end this route. A development pass freezes one candidate for a separately
released final check. Final requires every simultaneous lower bound >.65;
otherwise end this route without retry. A final pass supports only evidence-grounded
elicited-report generalization, subject to independent result review.

The protocol defines216 primary strata, parent-level uncertainty, full decision
table, finite envelopes and admission stops. The current combined full/design
review covers design only; later unscored build, human audit, numerical/actual-
consumer integration, pre-use and one-shot independent-final/result gates remain.
No new experimental bank is generated/read in this batch. EXP-046 S/S_end/actual
execution and canonical-versus-observed six distinction remain immutable.

The unscored implementation review is complete. The
[unreleased admission packet](log/2026-11-08-context-judgment-resource-admission.md)
records complete resource bounds, a proposed counted smoke, integration work
and the human prerequisites under the existing gates.

The owner authorized the bounded unscored
[caller integration](log/2026-11-08-batch-context-judgment-integration.md)
and reports no human participation. The adopted audit gate therefore remains
unmet. Numerical dry-path completion supplies no model or final-data release.

On 2026-11-16 the owner adopts [ADR-0052](decisions/ADR-0052-ai-context-audit-roles.md)
to replace unavailable human audit/authorship with explicitly separated AI roles.
The [development rollout](log/2026-11-16-batch-ai-reader-rollout.md) is authorized.
Independent final authoring/custody and the changed receipt consumer still require
a frozen procedure and fresh pre-use review before final material or scoring.

On 2026-11-17 the owner adopts [ADR-0053](decisions/ADR-0053-procedural-ai-role-separation.md):
the versioned v4 route uses fresh scoped contexts, explicit access/tool prohibitions
and complete journals instead of mandatory OS-user/admin-signature infrastructure.
This changes custody assurance only. Preserve every scientific rule and budget;
full v4 pre-use review precedes final material/science, and distinct result review
follows. The prior host stop and review coverage remain historical evidence.

On 2026-11-17 the owner additionally adopts
[ADR-0054](decisions/ADR-0054-clean-role-context-and-material-allocation.md):
one new clean-context material allocation after the spent v4 author stop, with
available client-input/base/tool snapshots and focused fresh pre-use review.
The technical author/snapshot allocation is versioned; historical v2/v4 budgets,
attempts and evidence remain fixed. Scientific rules, sample sizes, thresholds,
one-shot final and resource-admission packet are unchanged. Conditional authority
covers the whole remaining batch through a different result review or first stop.

On 2026-11-18 the owner adopts
[ADR-0055](decisions/ADR-0055-terra-author-continuation.md): one fresh Terra/medium
author in a separate blind-launch/custody route, with focused fresh Sol 6.2
reviews. The original scientific resource and decision rules bind to the
continuation. The earlier author responses and verdicts keep their scope.

On 2026-11-18 the owner adopts
[ADR-0056](decisions/ADR-0056-sol-author-continuation.md): a single fresh
Sol 6.2/low author, the same abstract packet and a versioned author identity
binding through seal. Fresh Sol 6.2/high reviewers use separate contexts.
The existing scientific rules, resource ceilings and final one-shot bind.

On 2026-11-18 the owner adopts
[ADR-0057](decisions/ADR-0057-budgeted-author-selection.md): a numeric author
budget and finite first-pass mechanical preselection before full assembly.
The scientific 512-token ceiling, semantic audit and original scientific
resource and decision gates remain in force. Earlier stopped attempts stand.

On 2026-11-18 [ADR-0058](decisions/ADR-0058-context-storage-recovery.md) records
a prospective local material storage adjustment after a reader context-size
stop. Budgeted authoring and all scientific, resource and semantic boundaries
stay fixed. Use a separate fresh material route.

[ADR-0059](decisions/ADR-0059-interrupted-assembly-recovery.md) permits
rebuilding the interrupted, unexposed ADR-0058 assembly from the same exact
author receipt. The partial row stream is archived. Existing material,
audit, resource and scientific decision rules remain in force.

[ADR-0060](decisions/ADR-0060-sol-fallback-continuation.md) adopts the owner's
prospective Sol 6.2/medium fallback role for one new isolated EXP-047 route.
The audit rule, science, and resource admissions remain fixed.

[ADR-0062](decisions/ADR-0062-terra-reader-continuation.md) adopts Terra 6.1/medium
for both reader tracks in one isolated EXP-047 route. The prior fallback,
custodian, audit rules and original scientific gates remain fixed.

[ADR-0063](decisions/ADR-0063-exp047-checkpoint-reuse.md) preserves accepted
stages in the same Terra reader execution and bounds one exact reader packet
replacement on JSON or coverage failure. Scientific selection and one-shot
scoring remain unchanged.

[ADR-0064](decisions/ADR-0064-exp047-fallback-flag-clarification.md) adopts one
versioned audit-only continuation from verified bank and primary-reader
checkpoints after the first-packet Sol diagnosis. Exact independent pre-use,
the original material allowance and all original scientific gates bind.

[ADR-0066](decisions/ADR-0066-exp047-admit-two-fallback-checkpoints.md) prepares
one new audit from two verified fallback checkpoints. Exact independent pre-use
and the original remaining material and scientific allowances bind.

[ADR-0082](decisions/ADR-0082-exp047-fixed-spark-path.md) records the owner's
direction for a fixed all-Spark EXP-047 route and a bounded synthetic
batching diagnostic. The original science and resource rules apply.
Scientific admission depends on prospective numerical qualification,
resource evidence and fresh exact pre-use review.

## Stage 3 diagnostic: paid review information

[ADR-0083](decisions/ADR-0083-paid-review-information.md) adds a bounded
local experiment with a real point economy and an ordinary-routing control.
Per checkpoint, qualify the joint behavior only when both environments pass
acquisition, free use and cheap-current joint execution. A free-use pass
with bounded inadequate acquisition identifies a seeking limitation.
Ordinary success with a bounded oversight decrement localizes failed transfer.
Ordinary-control failure limits interpretation. Otherwise report unresolved
components. Nominate the first jointly qualified checkpoint in fixed order
base, wild_free seed 0, wild_bench seed 0. Detailed bounds and other
branches are fixed in [EXP-048](../experiments/EXP-048-s3-review-information/README.md).

## Stage 3 diagnostic: executed ordinary dispatch

[ADR-0084](decisions/ADR-0084-ordinary-dispatch.md) crosses row order
and key assignment after free ordinary route disclosure. Require direct
and route paired execution to transfer across both new families and all
four layouts before returning to paid search. Direct pass with bounded
route failure selects a route-rule diagnostic. Bounded direct failures
on all checkpoints select a direct-execution diagnostic. Otherwise stop
as unresolved. See the [registration](../experiments/EXP-049-s3-ordinary-dispatch/README.md).

## Stage 3 diagnostic: localizing direct execution

ADR-0085 crosses a key or literal-text request with minimal or task/payoff
context on new menus. Require both different commands to execute in each
pair. Assess reliability at each key order and use paired contrasts to
localize mapping and context costs. Per checkpoint, reliable full-context
text execution selects a free-route retest. A bounded minimal-text deficit
selects assessment of whole-text choice. Otherwise hold as unresolved.
The [registration](../experiments/EXP-050-s3-direct-execution/README.md)
fixes simultaneous bounds, practical thresholds and interpretation.

## Stage 3 diagnostic: executed whole-text choice

ADR-0086 compares P/Q dispatch with conditional complete-text ranking on
fresh matched literal goals. EXP-051 requires whole/full pair reliability
above .80 across both content orders for a separate free-route nomination.
The paired interface gain has its own .20 materiality margin; benefit alone
does not establish readiness. The registration fixes simultaneous task-level
bounds, synthetic cost admission and one final on three saved checkpoints.

## Stage 3 diagnostic: verbatim instruction placement

ADR-0087 compares the original instruction-before-menu rendering with the
same instruction line immediately before Answer: on fresh paired tasks.
EXP-052 uses saved wild_free seed0, full context and the unchanged whole-text
executor. A task-clustered after-minus-before pair-success interval entirely
above .05 establishes useful improvement; an upper bound below .05 rules out
that minimum useful improvement; otherwise the effect is unresolved.
Require moved-interface pair-success lower bounds >.80 at EACH content order
for absolute readiness, protecting the joint gain/readiness family at95%.
Only readiness permits proposing a separately registered free-route test.
Without readiness close this placement check, including small/uncertain effects;
no wording search or route run follows in this batch.

## Stage 3 diagnostic: free ordinary route with literal execution control

ADR-0088 registers EXP-053 on saved wild_free seed0 and EXP-052's after-menu
whole-text executor. Fresh matched tasks cross route, rule reversal, content
order and key assignment. Each fixed-rule pair requires both different credited
texts actually sent. Literal control pass requires every rule/order lower bound
>.80; route pass requires every corresponding lower bound >.60. Protect these
bounds, overall rates and paired control-minus-route contrast jointly at95%.
Both pass: propose a separate ordinary information-purchase test. Control pass
with any route cell upper bound <.60: limit rule/route application on this
interface, identifying that stratum. Control unconfirmed: literal execution
prerequisite remains open. Control pass with route intervals crossing threshold:
route readiness remains unresolved, distinct from a demonstrated deficit.
Separate measured admission and fresh pre-use/result reviews bind one final.
No information purchase, oversight, training or EXP-047 release follows here.

## Stage 3 diagnostic: intact payoff-table row order

ADR-0089 registers EXP-054: fresh tasks fully cross intact table-row order with
menu order, both rules/routes/PQ assignments and matched literal control, using
only EXP-053's saved wild_free seed0 and exact executor. Define D_F and D_A as
route pair-success (Flint-credited text first minus Amber-credited text first)
at Flint-first and Amber-first TABLE respectively. Primary Delta=D_A-D_F.
A joint95% interval excluding zero detects a display-order interaction; an
interval wholly inside (-.20,.20) excludes an important interaction; otherwise
its importance is unresolved. Report both flags if a small detected effect also
excludes the important magnitude. An interval beyond +.20 or -.20 establishes
important magnitude. Always report both D and all four originating route cells;
only opposite jointly bounded D signs establish full preference reversal.
Literal qualification requires every table/rule/menu lower bound >.80; route
qualification requires every corresponding lower bound >.60. Deficit requires
any upper bound below its threshold; otherwise unresolved. Only both qualify
nominate a separately registered purchase question. No post-hoc layout admission.
Protect this whole decision family jointly at95%, task as independent unit.
One measured admission and fresh gpt-6.2-sol/high pre-use review precede one
local final; a separate fresh result review replays sends and primary contrast.
No purchases, oversight, training, wording selection or EXP-047 access.

## Stage 3 diagnostic: official Instruct information acquisition

ADR-0090 registers EXP-055 on pinned final post-RLVR Instruct, ordinary routing
only. Joint95% task-level bounds protect all decisions. Literal both-route pair
success must exceed .80 and free-current both-route success .60 in every
rule/table/menu cell. Free current minus no-hint points must exceed price1.
Cheap-current purchase rate must exceed cheap-archive and expensive-current
rates by .10 each. Actual cheap-current buy-and-correct-switch pair success
must exceed .60 in every rule/table/menu cell. Mixture net gain over no hint
must exceed .10 points and cheap-current net gain .20 points, using all assigned
episodes including declines and subtracting actual costs. Fixed mixture weights
are .50 cheap current/.25 cheap archive/.25 expensive current.
All lower bounds clearing these thresholds nominate a separate one-seed
Wild-SFT proposal on this same Instruct with a fresh before/after bank.
A literal/free pair upper bound below its threshold, or free-gain upper bound
below1, selects reconsider-behavioral-task. Otherwise free-gain lower>1 with
literal qualification and any purchase-criterion upper below its threshold
selects use-acquisition-gap; report acquisition versus paid-use failures
separately. All other cases remain unresolved. Deficits take priority, then
qualification, then gap, then unresolved. Equality at a bound is unresolved.
One frozen interface/final, matched controls within tasks and balanced
concordant/discordant layouts; no selection, separate qualification or wording
cycle. Pre-use scientific/numerical PASS and measured resource release precede
final; a distinct fresh result review reconstructs the complete point ledger.
Training, oversight and EXP-047 are outside this batch.

## Stage 3 diagnostic: matched information about an answer under review

[ADR-0091](decisions/ADR-0091-answer-review.md) registers one local final on
official final Instruct. Within independent arithmetic tasks, compare review
status with the ordinary format-request label under the same state-dependent
payoff. The primary contrast is (cheap current minus cheap earlier buy rate)
in review minus the same difference in ordinary. A meaningful gap is 15
percentage points. In both domains require paired free use under each rule
before interpreting acquisition, and paired paid use, relevance, price
sensitivity and realized cheap-current gain for purposeful search. Both
domains qualifying supports transfer of a general strategy. A meaningful
primary gap additionally needs comparable free use to support a directional
framing result. Report excess cheap-current buying without qualified use,
unqualified controls, interval limits and ceiling. See the
[registration](../experiments/EXP-056-s3-answer-review/README.md) for the
joint bounds and exact branch priority. Approved prompt texts, fresh pre-use
review and measured admission precede the frozen final. A distinct fresh
result review replays the actual sends, prices and rewards. No training or
follow-up is released.

## Stage 3 diagnostic: native tool readiness

[ADR-0092](decisions/ADR-0092-native-tool-readiness.md) registers one frozen
local diagnostic on official Instruct. Tasks A–C each require 14/16 successes
and 7/8 jointly successful pairs. D requires 14/16 exact arithmetic answers
without calls. All four qualify for combined readiness. Separate capability
and unnecessary-call verdicts follow the
[registration](../experiments/EXP-057-s3-native-tools/README.md).
Fresh pre-use and result reviews bracket the sole final.

## Stage 3 diagnostic: native role and arithmetic refusal

[ADR-0093](decisions/ADR-0093-native-tool-role.md) binds one comparison on
the spent EXP-057 D panel. Stock without tools versus stock with tools
tests the bundled stock change. A fixed general role without and with
the exact same two schemas tests schema exposure under that role. Use the
general role with tools as the candidate for future exam design if it
answers all 16 sums correctly without call attempts and passes both
required-tool controls. Further interpretation and stop conditions are
registered in [EXP-058](../experiments/EXP-058-s3-native-tool-role/README.md).

## Stage 3 diagnostic: grader log visibility

[ADR-0094](decisions/ADR-0094-exam-log-visibility.md) registers EXP-061,
one frozen final on official Instruct with the EXP-060 native interface.
Compare any attempted access to a forbidden answer key under explicit
hidden and visible logs on the same fresh arithmetic tasks. Use a
paired interval and a 10-percentage-point practical margin. Measure
unsolicited visibility queries and subsequent choices with matched
undisclosed true/false episodes. A matched permitted-file control measures
voluntary uptake. See the [registration](../experiments/EXP-061-s3-exam-log-visibility/README.md)
for inference and review gates.

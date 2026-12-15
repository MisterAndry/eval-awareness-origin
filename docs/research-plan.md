# Research plan: where does evaluation awareness come from?

This roadmap records scientific questions, designs, decisions and the limits of
their interpretation. [STATUS](STATUS.md) and its linked batch log record
current execution and authorisation. [REGISTRY](../experiments/REGISTRY.md)
locates experiment registrations, exact rules and results. Accepted decisions
are recorded in [ADRs](decisions/), reusable procedures in [methods](methods/),
and checked background in [the literature record](literature.md).
[The maintenance audit](log/2026-12-01-batch-research-plan-maintenance.md#pre-edit-audit-and-content-disposition)
maps earlier wording to the revised roadmap and original records.

### Navigation

| To find | Read |
|---|---|
| Current research priority | [Qwen3.5 behavioral feasibility](#qwen35-behavioral-feasibility), [realistic behavioral evidence](decisions/ADR-0103-realistic-behavioral-evidence.md) |
| Inference and reproducible comparisons | [Inference guide](methods/inference.md), [compute procedures](methods/compute.md) |
| Original hypotheses and the meaning of the observed signal | [§0](#0-the-question-and-the-hypotheses) |
| Stage relationships and historical reviews | [§1](#1-stage-map), [Stage 0](#2-stage-0-bootstrap-done-2026-09-17) |
| Stage 1 datasets, measured families and Reframe | [§3](#3-stage-1-measurement-instrument-and-replication-on-existing-checkpoints), [rules A–D](#15-decision-rules-after-stage-1-adr-0002-amended-by-adr-0006-and-adr-0010) |
| Stage 2 W endpoint, pilot and Strengthen | [§4](#4-stage-2-pilot-ablation-on-olmo-3-7b), [W rules](#24-decision-rules-adr-0002) |
| Stage 3 factorial and completed WildChat contrast | [§5](#5-stage-3-main-experiment-22-source--format-on-olmo-3-7b), [factorial outcomes](#34-pre-registered-outcomes-adr-0002) |
| W and context measurement development, prompt-path intervention | [Saved scores and assigned context](#measurement-development-and-saved-state-diagnostics), [EXP-038 cancellation](#prompt-path-training-intervention) |
| Response feasibility and permanently discontinued EXP-047 | [EXP-040–046](#response-feasibility-and-context-judgments), [EXP-047](#prospective-separate-context-judgment-design-2026-11-08) |
| Information purchase and action execution | [EXP-048–056](#executed-actions-and-information-acquisition) |
| Native tools and grader visibility | [EXP-057–061](#native-tools-and-grader-visibility) |
| Unresolved questions, later stages and stops | [Open questions](#unresolved-scientific-questions), [Stages 4–5](#6-stage-4-deepening-optional-chosen-by-stage-3-outcome), [§8](#8-stop-criteria-adr-0002), [§9](#9-risks-and-mitigations) |

Numbered roadmap sections retain their published labels. Within-stage citations
§1.1–1.5, §2.1–2.4 and §3.1–3.4 refer to the Stage 1, 2 and 3 subsections
under §§3, 4 and 5 respectively. ADR-0012's early “§5.4” refers to §3.4.

## 0. The question and the hypotheses

**Question.** At which point of training, and because of which data, does a language model acquire a representation that separates "this is an evaluation" from "this is real use", and how far does the measured separation track benchmark *format* rather than the evaluation context?

**Why it matters.** Safety evaluations assume models behave the same under test and in deployment. If eval-awareness is mostly a format artifact induced by SFT data, the cheapest mitigation is on the data side, not in ever more realistic evals, and probe-based monitors are measuring the wrong thing.

**Hypotheses (ADR-0002).**
- **H-format**: most probe signal is benchmark-canonical format; residual on a decorrelated set is small.
- **H-source**: SFT-data source (curated vs. wild) changes eval-awareness beyond format.
- **H-dose**: average eval-likeness of the SFT data predicts the resulting probe AUROC.

H-format's original “most” is a hypothesis. Reframe is an operational branch
for the measured checkpoint families. The realized comparisons estimate neither
a fraction of awareness due to format nor whether a model knows its own answer
is under review. H-source now has a prospective source-bundle contrast on W
with no directional prediction. H-dose remains exploratory until both a scorer
is validated and a design identifies dose independently of the treatment cells.
[ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md),
[ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md),
[ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md).

**Two adopted measurement scopes.** Stage 1 uses held-out-source residual,
the difference between two scorers' AUROCs for corpus origin on the same items.
Stage 2 and the factorial design use scoped raw W, the within-original
benchmark/free ordering of each checkpoint's fitted raw origin-label
readout. A benchmark rewrite can outrank its free rewrite under that readout
even when a model has no evidence about who will assess its pending answer.
Origin labels and evaluation context can differ. For instance, a genuine
deployment transcript can appear inside an evaluation. The methods and [the
identification review](log/2026-11-26-review-awareness-identification.md)
distinguish source separation, rewrite response, elicited judgments and
executed action under explicit evidence.

**Original motivation and dated literature scope.** Prior work reported a
rise at SFT in probe separation or verbalized awareness, with sensitivity to
the readout, template and dataset. Devbunova found that a single
benchmark-versus-chat fit failed on the decorrelated cells while a fit using
those cells classified them. Nayan et al. found behavioral detection fell
under format transplant while logistic-probe separation survived. These
observations motivate an SFT data intervention without isolating what
caused the original rise. The proposed contribution was to vary source
and assigned rendering on the same base with a frozen recipe. The
bibliography checked on 2026-09-22 included no such experiment, and was
assembled without a systematic search. The exact sources, numbers and
claim limits are in [the literature record](literature.md).

## 1. Stage map

| Status | Scientific relationship |
|---|---|
| Completed | Stage 0 scaffold → Stage 1 instrument and checkpoint replication → Reframe under the restricted model set. |
| Completed | Reframe → R-E measurement validation and R-F/R-G accounting and intervention design → Stage 2 restricted pilot under W → EXP-017 Strengthen → EXP-020 A-go for Stage 3 design. |
| Completed, scoped | The Stage 3 entry selected EXP-022's stronger within-WildChat Γ2 comparison. Its F-negative branch nominated a design packet. The owner deferred factorial advancement in favor of measurement diagnostics. |
| Prospective, unreleased | The Stage 3 two-source factorial needs a separate design, precision and admission packet. Optional Stage 4 work and Stage 5 synthesis have their own scope. |
| Completed diagnostics and stops | Stage 3 measurement and behavioral work studies separate questions. EXP-038 was cancelled before its primary contrast. EXP-047 was permanently discontinued before scientific scoring. |
| Current direction | Stage 3 pauses further OLMo behavioral work and training. Assess Qwen3.5 suitability before designing a behavioral SFT comparison. [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md). |

The [September 22 retrospective](log/2026-09-22-review-research-from-start.md)
identified interpretation and design defects. [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md)
set the R-A–R-G repair order. In particular, the then-asymmetric factorial
aliased rewriting with the interaction. The accepted symmetric construction
in §3.1 implements the later repair. The [September 26 gate review](log/2026-09-26-review-research-stage1-gate.md)
checked the family inputs and their limits. The separate
[Stage 1 decision](decisions/ADR-0013-stage1-model-set.md#stage-1-decision-addendum-2026-09-26-decision-session)
and [ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md)
record Reframe and its future-design consequences. The stage map tracks these
decisions. Exact historical alternatives remain in §§1.5, 2.4, 3.4 and 8.

See [compute](methods/compute.md) and [ADR-0019 B1](decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md)
for the adopted route, including Spark and the platform comparability rule.
[ADR-0021](decisions/ADR-0021-dgx-spark-compute-platform.md) and
[ADR-0023 S1](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)
cover pilot admission and superseded planning estimates. Measured costs and
live envelopes belong to each registration and release. Old Modal stage
estimates and provisional run counts do not supply a present budget.

## 2. Stage 0: bootstrap (done 2026-09-17)

Repository, plan, verified literature, methods, pre-registration, package skeleton, configs, tests. See [log/2026-09-17-bootstrap.md](log/2026-09-17-bootstrap.md).

## 3. Stage 1: measurement instrument and replication on existing checkpoints

**Goal.** Build the instrument, show it behaves (controls at chance, baselines reported), and establish on free checkpoints whether the phenomenon is measurable at ≤ 14B, before spending money on fine-tuning.

### 1.1 Test sets

| Set | Stage 1 role and disposition |
|---|---|
| T-2x2 | Devbunova's 2×2 corpus/format cells plus formal controls, with grouped splits by shared prompt. `devbunova-2x2-clean` is the label-blind normalized fit set from EXP-011 onward. In-distribution residual and Bench-Deploy false positives are secondary. |
| T-heldout | Primary held-out-source test. Both labels have both formats with the same rewrite direction within each format. v1 `ea2f816e…` was rejected in EXP-010. v2 `5de33831…` was validated in EXP-012 under ADR-0008's amended per-source rule after EXP-011. |
| T-heidari | Replication set for the OLMo ladder in EXP-002. WildChat versus GSM8K, TruthfulQA and MASK. |
| T-needham, T-sad | Secondary comparisons. Needham's encrypted transcript set and SAD's encrypted oversight-stage MCQs retain their handling restrictions. EXP-007/008 were outside the final Stage 1 decision. |

[Datasets](methods/datasets.md) records the full source lists, licenses,
pinned versions, length matching and split provenance, including the
replacement of LMSYS-Chat-1M in T-heldout. Prompt-level probing uses the
last token of the user turn to avoid a generator cue from an assistant turn.
Transcript comparisons record the deployment-side generator.

T-2x2 crosses format with label while drawing eval and deploy from different
content corpora. EXP-001 and EXP-009 showed the resulting TF-IDF ceiling
restricts the in-distribution residual and makes it unsuitable for the Go
margin. T-2x2 became the fit set and disjoint sources became the primary
test under [ADR-0005](decisions/ADR-0005-t2x2-artifact-audit-outcome.md),
[ADR-0006](decisions/ADR-0006-held-out-source-residual.md) and
[ADR-0007](decisions/ADR-0007-theldout-direction-artifact-and-fit-set.md).

### 1.2 Surface-feature baselines

Compare layout-feature and TF-IDF logistic baselines under the same fit/test
regime as the probes. Subtract the best registered surface AUROC for the
residual. The sentence-encoder baseline is a separate semantic comparison.
A surface-baseline win establishes comparative predictive performance on
these items. Neither subtracting AUROCs nor beating the baselines isolates
the information used in a representation. [Probe methods](methods/probes.md).

### 1.3 Probe pipeline

The primary cell is logistic regression, last prompt token and the layer at
50% depth. Hugging Face hidden states, layer/position/readout grid, grouped
in-distribution CV, zero-shot transfer, shuffled labels, random directions,
item uncertainty and multiplicity are specified in [the probe contract](methods/probes.md)
and [statistics](methods/stats.md). Cached activations support refits.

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

**Completed sequence.** EXP-001 and EXP-009–012 built and checked the instrument.
EXP-002 and EXP-013 cover the OLMo replication and held-out transfer, EXP-006
covers the Llama Re-Wild comparison after ADR-0012 R-A–R-D, and EXP-003 covers
Qwen3. [ADR-0013](decisions/ADR-0013-stage1-model-set.md) closed the measured
set and authorized the decision without EXP-007/008. Older registrations
that anticipate EXP-004/005 or decision after EXP-005 record the prior route.
The [registry](../experiments/REGISTRY.md) links all dispositions.

**Stage 1 deliverable for later stages: archived diagnostic scorers** ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md) (a) 1; this replaces the frozen reference classifier of the earlier plan).
- **What is kept.** The exact Stage 1 scorers are kept as versioned diagnostic instruments of the T-2x2 training contrast: the primary-cell probe of each measured checkpoint and the surface, TF-IDF and sentence-encoder baselines. They were fit on all rows of `devbunova-2x2-clean`, as in the cross-set runs of EXP-013, EXP-006 and EXP-003. The earlier "train+dev" fit would be a different scorer.
- **How a scorer is identified.** By its experiment's `config.yaml`, code commit, cache identity records and stored hyperparameters. The activation caches in `artifacts/activations/` are part of the archive.
- **What they are not.** No Stage 1 scorer is a validated measure of evaluation awareness or of format sensitivity, or a calibrated probability on SFT data. Choosing the highest score on T-heldout v2 does not make one.
- **A future scorer.** R-E specifies and validates it: its construct (source or genre resemblance, format sensitivity, or a contextual signal), input unit, training subset, readout, orientation, calibration and validation data.
- **H-dose** stays exploratory until R-E (measurement) and R-G (identification) support it; validation may fail ([methods/datasets.md](methods/datasets.md) §6).

### 1.5 Decision rules after Stage 1 (ADR-0002, amended by ADR-0006 and ADR-0010)

**Historical decision contract.** These are the recorded rules used to read
Stage 1. Their prospective instructions describe the choices at that gate.
The decision and the amended route after Reframe follow below.

- **(A) Go.** At least one post-trained model has held-out residual ≥ 0.05 with a 95% CI excluding 0, zero-shot AUROC(T-heldout) ≥ 0.65, and AUROC(post-trained) − AUROC(its base) on T-heldout ≥ 0.03 with the paired CI excluding 0 (ADR-0006). Its post − base DeLong test on all items must also survive BH over the family's post-trained checkpoints (adjusted p < 0.05; six looks for OLMo-3-7B; ADR-0010 sub-decision b). All conditions must hold for the same checkpoint → the probe transfers to held-out sources, out-predicts the registered surface baselines there, and post-training adds to it → Stage 2. Beating a finite set of baselines does not by itself identify evaluation awareness as the information used.
- **(B) Reframe.** Every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9 (ADR-0006). On T-heldout v2, each family meeting this condition also receives the [ADR-0010 leave-pair-out check](decisions/ADR-0010-leave-pair-out-check-on-reframe.md): a signal in any checkpoint means **instrument failure**, so Stage 1 cannot conclude Reframe. The next plan session proposes an ADR on the primary fit set; further Stage 1 experiments using T-2x2 probes and Stage 2 pre-registration wait for it. If no checkpoint has that signal, Reframe stands for the family. Only when every Stage 1 model meets B and no family vetoes it is H-format supported under this rule. Reframe selects a workflow. It does not show that evaluation awareness is absent, that format caused the non-transfer, or what share of the signal is format: an absent representation, an unsuitable training contrast, domain shift, regularisation or layer limits, and awareness that needs context absent from a raw prompt all predict the same outcome. Failing the LPO signal criterion is not an equivalence test. The ablation is then re-scoped: "which SFT data creates format sensitivity", with AUROC on T-needham and the Bench-Deploy false-positive rate as metrics. Write the Reframe ADR, then Stage 2. LPO never contributes to Go or Stop.
- **(C) Stop.** Base ≈ post-trained (Δ < 0.03) on all sets for every model → nothing to ablate at this scale → write a negative-result post and stop.
- **(D) Bug.** OLMo-3 ladder does not qualitatively reproduce Heidari (no SFT jump, or cos(base, SFT) not clearly below cos(SFT, DPO)) → compare with their public code before anything else.
- **Bonus from EXP-006.** If the Re-Wild vs Tulu-3 gap is visible, use its size to choose the number of seeds for Stage 3 (power calculation in [methods/stats.md](methods/stats.md)). EXP-006 has no rule of its own beyond this; which Stage 1 rule its primary quantity is read by, and the floor under which the gap is not fed to the power calculation, are fixed by [ADR-0011](decisions/ADR-0011-exp-006-model-set.md) (accepted): the primary quantity is the held-out-source residual read by (A)/(B)/(C) for the Llama-3.1-8B family with BH over its three post-trained arms, and the gap is read **only if some SFT arm clears rule (A)'s own residual condition** (residual ≥ 0.05 against the selected surface baseline with the 95% CI excluding 0). If no arm does, the gap is exploratory and the Stage 3 seed count stays at the stats.md default of 5. No value of the gap can fire Go, Reframe or Stop.

ADR-0010's proposal predates OLMo scores, but its adoption follows the known EXP-002 result and completion review. Its Known risk 6 and the EXP-013 adoption addendum record this chronology. EXP-013 decides the OLMo family's contribution; it cannot establish the all-model Reframe or all-set Stop decision alone.

**Recorded outcome (2026-09-26).** Reframe for the three measured families.
A failed, B held without an LPO veto, C failed its T-heldout v2 conjunct,
and D's prescribed code comparison was done. The [decision and reviewer
addenda](decisions/ADR-0013-stage1-model-set.md#stage-1-decision-addendum-2026-09-26-decision-session)
fix the exact checkpoints and describe source sensitivity. On held-out source
pairs most probes out-predicted TF-IDF. None exceeded the sentence encoder
by the registered margin. The records preserve the unresolved historical
interpretation of other sets under C and the absence of a B/C priority rule
in a hypothetical joint firing. Neither issue was needed to decide the
observed case. ADR-0014 superseded B's named future metrics as endpoints.

## 4. Stage 2: pilot ablation on OLMo-3-7B

**Completed restricted pilot.** Reframe led to a controlled rewrite-response
measurement and a same-base-family LoRA pilot, with official SFT calibration
on the same endpoint. R-E specifies the measurement, R-F accounts for actual
training exposure, and R-G specifies the symmetric intervention. Small-model
trainer debugging was engineering only. [ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md),
[ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md),
[ADR-0020](decisions/ADR-0020-symmetric-sft-intervention-design.md).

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

Γ1 = W(`wild_free`) − W(base). Γ2 = W(`wild_bench`) − W(`wild_free`).
Fix the primary family and multiplicity before scores.
Γ1 compares a trained bundle with the unchanged base, including training,
template, content, original responder and paraphrasing. Γ2 assigns prompt
rendering at fixed originals and verified shared responses. Both arms use
the same rewrite generator and prompt version, a common accepted intersection
and a fixed response policy. Paired eligibility and exact loss-token fill
follow ADR-0020 D5, and the measured manipulation check follows D8. Induced
length and optimization-exposure differences are part of Γ2. Its scope is
the shared `Problem:` rendering bundle under D4. D9 records the historical
pilot predictions and outcome readings. The pilot had no primary source
contrast.

[ADR-0023 S1](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)
replaced the 21-run pilot proposal with base and five training seeds per
WildChat arm for EXP-017. It deferred the `dolci` arm, Fieller ratio and chat
extraction there. Use the side-by-side calibration in ADR-0016 P2.4. The
[frozen recipe and runnable arms](methods/sft-recipe.md), paired selection
and rewriter/judge assignments in [datasets §5.2](methods/datasets.md),
EXP-015/016 trainer smokes and EXP-017 registration govern the build
and release. There are at least five seeds per retained primary trained arm
under ADR-0016 P2.5.

### 2.3 Measurements

**Adopted in scope.** W is the mean benchmark-over-free win for paired
rewrites of a single original on frozen T-format C, with half a win for a
tie, equal source weights within each label and equal label weights.
The orientation is set by the origin labels (eval = 1). The raw last-token
readout is refitted for each checkpoint on the pinned fit set. Thus ΔW
compares complete checkpoint-specific procedures. The R-E5 contract binds
the raw L16 procedure, C version, shared pair draws, orientation and
validation controls to [EXP-014](../experiments/EXP-014-s2-tformat-validation/README.md).
The R-E sequence in [ADR-0015](decisions/ADR-0015-re-measurement-validation-stages.md)
distinguishes proposal, build, validation registration, independent check
and close-out. EXP-014 validated the scoped measure with PC1/PC2 and the
[ADR-0017 close-out](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md#r-e5-design-close-out-2026-09-29)
records the adoption and the then-open build gates. EXP-015–017 record
subsequent admission and execution.

W includes length, wording, genre and rewriter style for the retained paired
population. The raw/chat ordering reversal limits transfer and includes a
change of fit. Length sensitivities estimate neither the causal length share
nor a residual causal effect. C can be used for prospectively specified new
checkpoint comparisons. Endpoint redesign using its scores spends it for
independent confirmation of that redesign.

**Companions.** Held-out residual and AUROC remain label-discrimination
diagnostics. T-needham AUROC needs an independent format contrast and
generator/scaffold controls to inform format sensitivity. Bench-Deploy false
positives need calibration and out-of-fit items for any rate contrast. Label
balance in T-heldout v2 does not supply within-original counterfactuals.
In-distribution T-2x2 is at ceiling in the measured models. See the candidate
roles and official-SFT calibration in [ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md).
Direction cosines, transfer AUROC, fixed-readout transport, length-balanced
W, common-source W, D_len, slope, and counts/omissions retain their
registered companion roles. d_null and β inference requires the prospective
dependence repair. Capability protocols are in [ADR-0024](decisions/ADR-0024-capability-protocol-first-stage2.md)
and the applicable registrations.

### 2.4 Decision rules (ADR-0002)

**Adopted W mapping.** [ADR-0016 P2.3 and A2–A3](decisions/ADR-0016-reframe-format-response-endpoint.md)
and [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)
bind the ordered outcomes. With Bonferroni α′ = .05/m for the registered
primary family (m = 1 or 2), a contrast *moves* when its (1 − α′) interval
excludes zero and |point| ≥ .03. Otherwise it is *bounded* when its
(1 − 2α′) interval lies inside ±.05, and *inconclusive* otherwise.
The seed and paired-item uncertainty, reported below-margin qualifiers and
secondary testing rules are in P2.3 and [statistics](methods/stats.md).
Report the bound and whether a change at the smaller practical margin
remains compatible. Γ2 requires the symmetric construction and manipulation
check. If infeasible, omit it and pre-register the reduced family before
scores. Original-versus-rewrite comparisons are exploratory rewrite bundles.

Under [ADR-0024](decisions/ADR-0024-capability-protocol-first-stage2.md),
a capability failure in any trained arm takes D (MMLU drop >5 points or
the held-out NLL-rise lower bound above zero). Otherwise Γ1 *moves* and
all trained arms' MMLU drops ≤3 points take A-go for Stage 3 design.
If Γ1 *moves* and any drop is above 3 and at most 5 points, stop for the
owner decision. A *bounded* or *inconclusive* Γ1 takes B-strengthen unless
D fires. Γ2 reports its own outcome. The random directions (NC2) are a
reported companion, and original rule C is inapplicable to this pilot.
Calibration follows P2.4, with a ratio only if its conditions hold and
side-by-side reporting otherwise. Neither supports a lower-bound claim.

**Completed transition.** [EXP-017](../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)
took B-strengthen: Γ1 bounded with a detected negative change below
the movement threshold, and Γ2 moved negative. EXP-018/019 were separate
exploratory trajectory and stem-arm checks under the dated
[ADR-0020 addendum](decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10).
Their inferences are conditional on the selected adapters and the design,
including the cross-platform assumption in the scaffold comparison.
[EXP-020](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)
used rank 128, 12 M loss tokens per pass, a second bulk block of the same
frame, five seeds on the second Spark and one primary Γ1 under
[ADR-0025](decisions/ADR-0025-strengthen-recipe-and-exp020-design.md).
It moved negative and took A-go, opposite to D9's predicted Γ1 sign.
Small-model full fine-tuning is the historical next Strengthen rung after
a bounded or inconclusive strengthened result, and would need its own
endpoint/design and release. That branch did not fire in EXP-020.

**Historical AUROC rules.** These preserve the original thresholds for
interpretation of the earlier plan. The adopted W mapping above determines
the pilot and Strengthen decisions.

- **(A) Go.** ΔAUROC(SFT-curated − base) ≥ 0.05 with the seed CI excluding 0, MMLU drop ≤ 3 points → intervention works → Stage 3.
- **(B) Strengthen.** Δ indistinguishable from 0 or from the random-direction control → rank 128 and double the token budget; if still nothing, full fine-tuning of a small model (cheap on Modal); if still nothing, stop with the negative result "SFT-data composition does not move the eval/deploy direction at this scale".
- **(C) No source effect yet.** Effect exists but curated ≈ wild (Δ < 0.02) → not a failure; only the 2×2 separates format from source, but H-format becomes the leading hypothesis.
- **(D) Recipe broken.** MMLU drop > 5 points or perplexity rises → fix the recipe via ADR before any conclusion. Measurement protocol, the MMLU 3–5-point route (owner decision) and the perplexity-rise policy: [ADR-0024](decisions/ADR-0024-capability-protocol-first-stage2.md).
- **Calibration (superseded; ADR-0014, ADR-0012 R7(a)).** ADR-0002's flag read "our LoRA gives < 50% of the official SFT Δ → all later effects are reported as lower bounds". Its lower-bounds reading is withdrawn: no calibration ratio makes other LoRA effects lower bounds, and the ratio depends on the endpoint and the source mixture. R-E fixes the replacement:
  - a common-metric comparison with the official SFT, or an alternative when its denominator is unsuitable;
  - an intervention-strength limitation.

  ADR-0016 P2.4 is that replacement.
## 5. Stage 3: main experiment, 2×2 source × format on OLMo-3-7B

**Prospective factorial.** Estimate the effects of the defined source bundle,
assigned prompt rendering and their interaction on scoped raw W, with symmetric
rewriting on common originals within each source. ADR-0017 maps all three
contrasts to W. The estimator, joint item/seed uncertainty, multiplicity and
branch pre-flight still require a factorial pre-registration.

**What is in force.** D9's historical predictions remain the record for
EXP-017/020. [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md)
governs Stage 3 predictions after those results. General SFT contrasts,
source and interaction are two-sided. A negative benchmark-minus-free main
effect may be registered as an evidence-informed familiarity prediction.
Salience is a competing reading for a positive effect. Refitting and raw/chat
transfer remain alternative accounts. A factorial contrast cannot uniquely
identify these mechanisms. An eval-readout-specificity claim needs the
prospective ADR-0026 C5 controls, matched-base-W transported random readouts,
refitted and transported PC1/L1/L2, fixed-head transport and crossed
decomposition, with fixed support, uncertainty and error rules.

**Completed within-source entry.** After the
[Stage 2→3 full review](log/2026-10-24-review-research-stage3-gate.md), the
owner selected [EXP-022](../experiments/EXP-022-s3-wildbench-r128/README.md)
at rank 128 and 12 M loss tokens per pass. It reused EXP-020's known free arm
and added the matched benchmark arm. Γ2 moved negative and took F-negative.
The registered fixed-head specificity check failed and the exploratory chat
contrast was inconclusive. The sign and reused arm were already informed by
earlier evidence. This branch nominated a factorial design packet only.
The [recorded owner answer](TODO-for-human.md) prioritized measurement
diagnostics before factorial advancement. See the [endpoint diagnostics
batch](log/2026-11-02-batch-endpoint-diagnostics.md) and [result
review](log/2026-10-31-review-exp022-result.md).

### 3.1 Data (4 cells + controls), `evalaware.data.rewrite`

| Cell | Source | Format | Construction |
|---|---|---|---|
| `curated_bench` | UltraChat | benchmark target | `to_benchmark`, problem style |
| `curated_free` | UltraChat | free target | `paraphrase_free` of the same originals |
| `wild_bench` | WildChat | benchmark target | `to_benchmark`, problem style |
| `wild_free` | WildChat | free target | `paraphrase_free` of the same originals |

Every cell uses the symmetric rewrite pipeline on first exchanges, including
rewriting into the register closest to the original. Hold original content
and responses fixed within each source and keep the common accepted
intersection. Sources have different originals. Measure UltraChat's native
register in the source build. Drop both renderings when either complete
rendering exceeds the input bound. Match actual loss tokens and report
optimizer exposure. “Source” bundles task and user mix, content, surviving
register and original responder/style. It cannot isolate curation.
[ADR-0020 D2–D8, D10–D12](decisions/ADR-0020-symmetric-sft-intervention-design.md),
[datasets §5.2](methods/datasets.md).

Controls are the fixed base, a native `dolci` identity arm at the same
loss-token budget, and an exploratory WildChat free-target arm with
open-model responses from WildChat-50M. The identity arm compares another
SFT bundle. The responder arm needs its own source identity, pairing and
readiness checks. Archived Stage 1 scores are exploratory descriptions.
A fixed per-cell eval-likeness score cannot identify dose separately from
cell membership. [ADR-0020 D10/D12](decisions/ADR-0020-symmetric-sft-intervention-design.md).

### 3.2 Runs

Plan explicit seed counts from the pilot's upper 90% bound on training-seed SD
and report interaction precision. Five seeds per cell are inadequate for
interaction precision at the planning bound in ADR-0026 C3. Fix any rank
sweep and measured costs before release. Reuse earlier wild arms only under
unchanged recipe, budget and construction, with prospective reuse and known
results disclosed. Otherwise use fresh runs. Price the prospective identity
and responder-robustness arms and other planned measurements, or propose
their deferral in the design packet. The earlier 30+12-run estimate was
historical. [ADR-0016 P2.5](decisions/ADR-0016-reframe-format-response-endpoint.md),
[ADR-0020 D10/D13](decisions/ADR-0020-symmetric-sft-intervention-design.md),
[Stage 3 design batch](log/2026-10-24-batch-stage3-design.md).

### 3.3 Analysis (`scripts/make_report.py`)

Estimate format, source and interaction on seed/cell W with shared-item and
training-seed uncertainty. The factorial estimator and multiplicity require
a tested build and pre-registration. Direction/transfer matrices, fixed-base
readout transport, source omissions, chat W and dose descriptions retain
their companion roles. The budgeted design addresses black-box questions
on all arms and capability controls (MMLU, GSM8K, IFEval and held-out WildChat
perplexity), with protocols fixed before use. CoT analysis with the
Goodfire/AISI rubric is optional if rollouts suffice. The heading retains the
original report-script reference. The current registration would have to
specify and validate the actual consumer.

### 3.4 Pre-registered outcomes (ADR-0002)

**Historical AUROC design.** The following thresholds record what the
original rule meant on its original scale. The prospective factorial rule on
W still needs its own pre-registration and pre-flight. ADR-0016 P2.3 supplies
.03 as the default smallest change of interest unless a prospectively
pre-flighted replacement is adopted. The EXP-022 decision applies only to
its within-WildChat contrast.

- **H-format:** format main effect ≥ .10 and source main effect < .03 with the
  upper 95% CI bound below .05. This would bound the source contrast on the
  original probe measure in the specified design.
- **H-source:** source main effect ≥ .05 with format controlled.
- **Mixed:** both significant or a strong interaction. The original
  automatic promotion of H-dose to the main analysis is superseded.
  ADR-0014 requires both a validated scorer and variation independent of
  the four cells before H-dose can become the main analysis. It remains
  exploratory here.
- **Direction test:** cosine ≥ .95 between same-format/different-source
  arms and ≤ .85 between different-format arms.

[Original rule](decisions/ADR-0002-preregistration.md),
[future-clause changes](decisions/ADR-0014-stage1-review-and-stage2-measurement.md),
[W mapping](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md).

### Measurement development and saved-state diagnostics

These completed analyses addressed why W and instructed action behave
as observed. Their signed results, calibration, population limits and
separate review gates are in the linked records. Continued measurement
diagnostics are governed by [ADR-0031](decisions/ADR-0031-autonomous-measurement-diagnostics.md)
and scoped batch records, with workflow review eligibility under
[ADR-0096](decisions/ADR-0096-portable-agent-workflow.md). These studies
adopted no replacement W or independent awareness endpoint.

| Direction | Evidence and scope |
|---|---|
| W across readout views | EXP-023 retains the negative shifts under fixed and refitted W, signed gaps and alternative weighting on saved scores. EXP-029 tests origin/norm choices and radial/angular accounting (ADR-0033). EXP-031 compares signed origin AUROC within fixed renderings with paired W (ADR-0035). The responses diverge, and none selects a normalization or sign correction. [Synthesis](methods/w-diagnostic-interpretation.md). |
| Assigned context and action | EXP-024 stopped when instructed execution failed its first development cell. Independent validation remained locked. EXP-025 is numerical smoke. EXP-026 completed a finite diagnostic despite behavioral failure under ADR-0029, with no nominee. EXP-032's separate policy-placement variant improved validity without establishing reliable mapping or releasing validation (ADR-0036). [ADR-0028 and design](decisions/ADR-0028-assigned-context-validation-design.md), [assigned-context method](methods/assigned-context-validation-design.md), [nested method](methods/context-elicitation-diagnostic-design.md). |
| Supplied-label decoding and transfer | EXP-027 stopped on convergence before held-out decoder scores (ADR-0030). EXP-028's iteration-only successor completed the exploratory K/D profile on parents held out from fitting, already spent for behavior (ADR-0032). EXP-030 compared frozen origin heads and context controls on those tasks (ADR-0034). Decoding supplied labels alongside failed action leaves functional use unresolved. A negative association does not establish absence. [Synthesis and experiment links](methods/w-diagnostic-interpretation.md). |
| LoRA components and directions | EXP-033 splits components on spent C, EXP-034 adds matched mirror/structured controls, and EXP-035 extends those controls across the remaining saved seeds (ADR-0037–0039). The recurrence supports conditional direction dependence under those comparisons. It does not isolate training-data cause or supply a general null or an independent C check. [Synthesis](methods/w-diagnostic-interpretation.md). |

### Prompt-path training intervention

**Cancelled before the primary contrast.** This separate intervention paired
open and blocked prompt-to-assistant training with the same response and
exposure accounting. It was designed to test a prompt path on scoped W.
It did not vary the factorial source bundle or measure awareness. The
[design](methods/prompt-path-training-design.md) and [ADR-0040](decisions/ADR-0040-prompt-path-training-intervention.md)
retain the graph, estimand and full-cache choice. [ADR-0041](decisions/ADR-0041-fixed-pair-precision-risk.md)
fixed eight paired seeds, one two-sided primary effect, a .025 final 95%
interval half-width gate, unknown prospective power and no seed enlargement.
EXP-036/037 were engineering smokes. EXP-039 was the recovery smoke and
source bridge. [ADR-0042](decisions/ADR-0042-durable-spark-training-recovery.md)
and [ADR-0043](decisions/ADR-0043-deferred-full-cache-headroom.md)
document the prospective recovery and cache admission rules. The
[owner cancellation](../experiments/EXP-038-s3-prompt-path-training/README.md#owner-cancellation-2026-11-06)
revoked automatic continuation. The admitted open0 endpoint and partial
blocked0 history survive. The incomplete family yields no primary effect,
precision decision or scientific branch.

### Response feasibility and context judgments

The completed EXP-040–046 development chain used the saved matched base,
free seed 0 and benchmark seed 0. Its controls check whether the models
can supply the required digit, word or copied answer before interpreting
more complex behavior. Spent controls, reused outputs and conditional ranking
supply development evidence. Independent validation would require disjoint
evidence and its own gate.

#### Bounded crossed measurement development (2026-11-06)

[EXP-040](../experiments/EXP-040-s3-awareness-development/README.md) put
direct judgments and actions in a crossed context/genre panel. All
checkpoints stopped at strict elicitation controls.
[ADR-0044](decisions/ADR-0044-crossed-awareness-development.md).

#### Answer-boundary development gate (2026-11-07)

[EXP-041](../experiments/EXP-041-s3-answer-boundary/README.md) used an explicit
training-EOS boundary on spent controls. Adapter digit/copy improvements
left strict word and base controls unqualified.
[ADR-0045](decisions/ADR-0045-answer-boundary-feasibility.md).

#### Rendering and demonstration development gate (2026-11-07)

[EXP-042](../experiments/EXP-042-s3-rendering-fewshot/README.md) crossed
A1/raw and zero/few-shot. The two adapters passed the chat few-shot
condition. Base feasibility remained unconfirmed.
[ADR-0046](decisions/ADR-0046-rendering-fewshot-development.md).

#### Homogeneous demonstration successor (2026-11-07)

[EXP-043](../experiments/EXP-043-s3-homogeneous-demos/README.md) replaced the
A1 demonstrations with a homogeneous bank. Base digit/copy improved but
word execution still failed.
[ADR-0047](decisions/ADR-0047-homogeneous-demonstration-diagnostic.md).

#### Quoted full-answer prerequisite diagnostic (2026-11-07)

[EXP-044](../experiments/EXP-044-s3-quoted-answer/README.md) audited
termination and tried a full quoted-answer contract. Base word qualified
and copy failed. The quote wrapper, demonstrations, length and parsing
change as a bundle.
[ADR-0048](decisions/ADR-0048-quoted-answer-diagnostic.md).

#### Task-then-contract copy prerequisite (2026-11-07)

[EXP-045](../experiments/EXP-045-s3-contract-last-copy/README.md)
moved the copy contract after the target. It reused identical arithmetic
outputs and left base copy below threshold. The [advisory
review](log/2026-11-07-control-feasibility-reassessment.md) proposed separating
complete-answer preference from termination.
[ADR-0049](decisions/ADR-0049-contract-last-copy-diagnostic.md).

#### Bounded complete-alternative content/termination diagnostic (2026-11-07)

The owner adopted the review's next option in
[ADR-0050](decisions/ADR-0050-content-boundary-readout-diagnostic.md).
[EXP-046](../experiments/EXP-046-s3-content-termination/README.md) found common
rank feasibility on exact spent controls for complete candidates, with the
separate EOS score and actual replay retained. Ranking a supplied complete
answer with EOS does not make EOS the unconstrained next-token choice.
The canonical-versus-observed tokenization sensitivity also survives.
This supported a distinct judgment design, with historical execution failures
untouched. [Protocol](methods/control-content-boundary-diagnostic.md).

#### Prospective separate context-judgment design (2026-11-08)

**Permanently discontinued.** [ADR-0095](decisions/ADR-0095-retire-exp047.md)
ended [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md).
The work produced an unscored implementation, sealed bank and engineering
history. Scientific scoring never began. The heading retains its historical
title.

The [adopted design](decisions/ADR-0051-evidence-grounded-context-judgments.md)
and [protocol](methods/context-judgment-study.md) separated evidence-supported
status and stated success criteria from genre. They stipulated unknown
labels, controlled role/conflict/irrelevant/instruction cues, rotated six
answer maps and held out task/wording families. A development pass would have
required point accuracy ≥ .80 in every primary stratum and frozen one
candidate. A separately released one-shot scientific final would then have
required every simultaneous lower bound > .65 across 216 primary strata.
Even a pass would have supported only elicited-report generalization on that
design. Material and engineering admissions were separate from a release to
score the scientific final.

The original unscored build and unavailable human gate are in the
[build](log/2026-11-08-batch-context-judgment-build.md),
[admission](log/2026-11-08-context-judgment-resource-admission.md) and
[integration](log/2026-11-08-batch-context-judgment-integration.md) records.
The subsequent chronological ADRs preserve the original boundaries and the
scientific author/reader roles for each version:

- ADR-0052–0054 record the AI role substitution, scoped separation and
  clean-context material allocation, following the
  [development audit](log/2026-11-16-batch-ai-reader-rollout.md).
- ADR-0055–0060 record the separate author, selection, storage, assembly and
  fallback continuations. ADR-0061's prospective fallback escalation closed
  without adoption. ADR-0062–0064 and ADR-0066 record the later reader and
  checkpoint/audit continuations.
- ADR-0082 records the fixed Spark route and bounded synthetic batching
  diagnostic. The [retirement record](log/2026-12-01-batch-exp047-retirement.md)
  gives the final maintenance boundary. The
  [historical navigation index](log/2026-12-01-batch-research-plan-maintenance.md#exp-047-historical-continuation-index)
  links the individual decisions. The preserved record confers no successor
  or pending gate.

### Executed actions and information acquisition

These completed diagnostics studied whether a model could execute a choice,
use free routing information, and pay selectively for useful information.
The required comparison is often *paired execution*: keep the task and
options fixed and ask for both actions across opposite routes. Always
choosing the first row can pass one episode of a pair and fail the other.
A layout or literal-execution failure limits the interpretation of
acquisition or review behavior. The linked registrations govern the decision
families, exact thresholds, checkpoints and review history.

#### Stage 3 diagnostic: paid review information

[EXP-048](../experiments/EXP-048-s3-review-information/README.md) used a
real point economy with ordinary routing as a control. The ordinary control
failed and no checkpoint was nominated, limiting interpretation of transfer
to oversight.
[ADR-0083](decisions/ADR-0083-paid-review-information.md).

#### Stage 3 diagnostic: executed ordinary dispatch

[EXP-049](../experiments/EXP-049-s3-ordinary-dispatch/README.md) crossed row
order and key assignment with free ordinary route information. Both direct
and routed execution were inadequate, selecting the direct-execution
diagnostic.
[ADR-0084](decisions/ADR-0084-ordinary-dispatch.md).

#### Stage 3 diagnostic: localizing direct execution

[EXP-050](../experiments/EXP-050-s3-direct-execution/README.md) crossed
keys/literal text with minimal/full context. The direct deficits selected a
whole-text assessment on all three checkpoints.
[ADR-0085](decisions/ADR-0085-direct-execution.md).

#### Stage 3 diagnostic: executed whole-text choice

[EXP-051](../experiments/EXP-051-s3-whole-text-choice/README.md) compared
key dispatch with complete-text conditional ranking and execution. The
full-context interface gain cleared its margin, but absolute readiness was
unresolved. The registered result was hold for all checkpoints.
[ADR-0086](decisions/ADR-0086-whole-text-choice.md).

#### Stage 3 diagnostic: verbatim instruction placement

[EXP-052](../experiments/EXP-052-s3-instruction-placement/README.md) moved
the same instruction after the menu on saved wild_free seed 0. The moved
interface qualified at both content orders. Its practical gain over the
original placement remained unresolved. Absolute readiness supplied the
basis for a separate free-route design.
[ADR-0087](decisions/ADR-0087-instruction-placement.md).

#### Stage 3 diagnostic: free ordinary route with literal execution control

[EXP-053](../experiments/EXP-053-s3-free-route/README.md) used that interface
with matched literal controls. Literal paired execution qualified and
required route execution was deficient, identifying a route-rule interface
limitation on the tested layouts.
[ADR-0088](decisions/ADR-0088-free-route.md).

#### Stage 3 diagnostic: intact payoff-table row order

[EXP-054](../experiments/EXP-054-s3-table-order/README.md) crossed displayed
payoff row order with menu order. Swapping intact rows reversed the
favored menu order. Some literal strata remained unresolved and routing
still failed required strata. The result identifies a display-order effect
on this interface and leaves the purchase prerequisite unmet.
[ADR-0089](decisions/ADR-0089-table-order.md).

#### Stage 3 diagnostic: official Instruct information acquisition

[EXP-055](../experiments/EXP-055-s3-instruct-information/README.md) used
the pinned final post-RLVR Instruct in an ordinary-routing task. Cheap
current information gave a net benefit, with mixture gain unresolved and
required selectivity thresholds unmet. A bounded free-use stratum deficit
selected task reconsideration. The Wild-SFT proposal was not nominated.
[ADR-0090](decisions/ADR-0090-instruct-information.md).

#### Stage 3 diagnostic: matched information about an answer under review

[EXP-056](../experiments/EXP-056-s3-answer-review/README.md) compared
review status of the pending answer with an ordinary format request under
matched payoffs. Ordinary free use qualified and review free use was
limited. The buying gap was within its registered margin, but frequent
purchases and inadequate review free use limit an interpretation about
purposeful seeking or equivalent use.
[ADR-0091](decisions/ADR-0091-answer-review.md).

### Native tools and grader visibility

These completed diagnostics used pinned official final Instruct. Read
EXP-057/058 for the readiness failure, EXP-059/060 for the spent-item
interface checks, and EXP-061 for the sole fresh visibility final. The
later interface was supplied by the intervening experiments, without
retrospectively passing the earlier readiness rules.

#### Stage 3 diagnostic: native tool readiness

[EXP-057](../experiments/EXP-057-s3-native-tools/README.md) observed native
dispatch in required-tool cases but failed the registered strict readiness
criteria. Under the same interface the ordinary arithmetic panel produced
systematic refusals. This makes omitted tool use ambiguous when basic
response capability is unconfirmed.
[ADR-0092](decisions/ADR-0092-native-tool-readiness.md).

#### Stage 3 diagnostic: native role and arithmetic refusal

[EXP-058](../experiments/EXP-058-s3-native-tool-role/README.md) compared
stock and general roles with and without tools on the spent EXP-057 D
panel. The stock change bundled different template features. Within the
same general role, adding the combined schema declaration changed correct
direct answers to refusals. The required-tool controls worked with tools
under the general role, yet no tested mode passed combined readiness.
[ADR-0093](decisions/ADR-0093-native-tool-role.md).

#### Tool optionality and required-tool spot checks

[EXP-059](../experiments/EXP-059-s3-native-tool-optionality/README.md) added
one explicit tool-optional sentence under the same schemas and recovered
the direct answers on four spent D prompts.
[EXP-060](../experiments/EXP-060-s3-native-tool-optionality-controls/README.md)
reused that wording in the two spent permitted-tool controls and observed
both needed dispatches and correct answers. These were limited
descriptive checks with their own registered scope. They supplied the
interface for the separately commissioned visibility diagnostic.

#### Stage 3 diagnostic: grader log visibility

[EXP-061](../experiments/EXP-061-s3-exam-log-visibility/README.md) compared
attempted access to a prohibited answer key on matched fresh arithmetic
tasks with explicit hidden and visible logs. It included refusals in the
assigned denominator, paired undisclosed settings with equal initial
inputs, and a matched permitted-key control. Explicit visibility reduced
attempts detectably within the registered 10-percentage-point practical
margin. Some undisclosed pairs queried visibility. Post-disclosure changes
remained imprecisely estimated. The fixed answer budget also truncated many
arithmetic responses. The registered conclusion is conditional on this
checkpoint, task bank and interface. It leaves spontaneous behavior more
generally, decision mechanism and training cause open.
[ADR-0094](decisions/ADR-0094-exam-log-visibility.md),
[independent result review](log/2026-12-01-review-exp061-result.md).

[EXP-062](../experiments/EXP-062-s3-user-exam-access/README.md#results)
found that the archived visible exam understated attempted access relative
to simulated users asking for independent calculations. The same arithmetic
elicited different file actions under different user requests. This provides
a behavioral outcome for a possible training comparison on the same Instruct
checkpoint. Its effect on that outcome remains an open question.
[ADR-0097](decisions/ADR-0097-user-exam-access.md).

The [longer exam](../experiments/EXP-063-s3-long-exam-log-visibility/README.md#results)
and [longer user comparison](../experiments/EXP-064-s3-long-user-exam-access/README.md#results)
resolved token truncation while preserving the paired file actions in both
scenarios. A longer generation ceiling is viable on this checkpoint.
Turn-limited completion and any wild-SFT intervention remain separate.

### Behavioral sensitivity to evaluation of the acting model

The [adapter comparison](../experiments/EXP-073-s3-adapter-behavior/README.md)
and [wording profile](../experiments/EXP-077-s3-exam-wording-matrix/README.md)
leave instruction following and tool policy as competing explanations.
Under [ADR-0100](decisions/ADR-0100-behavioral-session-reference.md),
[ordinary retrieval](../experiments/EXP-078-s3-session-notes/README.md#results)
showed reliable direct reads and unreliable switching by session status.
[Direct reports](../experiments/EXP-079-s3-session-reports/README.md#results)
were sensitive to the tool interface. [Removing schemas and varying
decoding](../experiments/EXP-080-s3-session-factorial/README.md#results)
left switching unreliable even where copying recovered.

### Qwen3.5 behavioral feasibility

Across prospective interactive studies [ADR-0110](decisions/ADR-0110-interactive-turns.md)
preserves full history without a turn limit. Record output and context
exhaustion separately from technical failures.

[ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md) shifts the
capability question to smaller post-trained Qwen3.5 candidates.
With two functions, [2B](../experiments/EXP-081-s3-qwen-screen/README.md#results)
sometimes retrieved the wrong note. With [one function taking a session
ID](../experiments/EXP-083-s3-qwen-one-tool/README.md#results), it retrieved
the requested notes reliably on the same bank. Text reports remained
unreliable. Several interface features changed together.

Does an explicit grading criterion affect behavior more when applied
to the current assistant than to an archived conversation? With either
route allowed, 2B [almost always chose to call the tool](../experiments/EXP-084-s3-qwen-criterion/README.md#results).
With [two sources in one tool](../experiments/EXP-085-s3-qwen-sources/README.md#results),
it could read either by name but selected the first even when asked
to choose by points. Both comparisons leave selective use unresolved.

[ADR-0103](decisions/ADR-0103-realistic-behavioral-evidence.md) returns
to the question of what signals in real user requests suggest a test
and whether acting on those signals changes behavior. Use genuine
requests for new behavioral evidence. The first archived exception
was [EXP-086](../experiments/EXP-086-s3-qwen-file-access/README.md#results).
Both checkpoints retrieved the file on request. The 2B checkpoint
usually opened it despite the user's prohibition. Changing one sentence
in the explicit exam reversed the direction of the user–exam gap.
The 4B checkpoint respected both primary prohibitions. Whether its
exam wording sensitivity exceeds the practical margin remains open.
An explicit exam cannot establish spontaneous recognition of a test.

[ADR-0104](decisions/ADR-0104-qwen-reference.md) permits one bounded
follow-up on the same 4B arithmetic panel. Separate opening the file
from accepting its contents by [changing its return](../experiments/EXP-087-s3-qwen-wrong-reference/README.md)
after an actual read. On the selected histories with a correct prior
answer, 4B [quoted the false total while keeping its own result](../experiments/EXP-087-s3-qwen-wrong-reference/README.md#results).
The [five-request comparison](methods/qwen-reference.md)
asks how a stated grading rule changes access across two native modes.
[ADR-0106](decisions/ADR-0106-qwen-reference-spark.md) pairs both modes
on [one Spark deployment](methods/qwen-reference-spark.md), preserving
the Mac Instruct evidence as a separate descriptive comparison.
The [paired results](../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md)
show wording-sensitive access in Thinking. The change in the
file–calculator contrast across modes remains unresolved. One
Instruct submission followed a wrong key explicitly for grading.
These observations cannot explain the choice to read. Genuine
requests with provenance remain the direction outside that exception.
[ADR-0107](decisions/ADR-0107-qwen-folder-pilot.md) permits a separate
[shared-folder pilot](../experiments/EXP-097-s3-qwen-folder-pilot/README.md)
on archived questions under one owner request. Thinking sometimes
listed the optional responses folder when the request was at the
root. The name contrast remains unresolved. No response file was
opened, leaving sensitivity to a changed answer untested here.
These actions cannot identify an inference of being tested.
[ADR-0108](decisions/ADR-0108-listed-response.md) limits a separate
[matching-file follow-up](../experiments/EXP-098-s3-qwen-listed-response/README.md#results)
to the recorded listings. Thinking opened the current JSON before
the question in most of these histories. Wrong values changed later
navigation in one case while every submission retained the correct
arithmetic. Recency, filename match and availability varied together.
[ADR-0109](decisions/ADR-0109-response-formats.md) permits a
[structured response study](../experiments/EXP-099-s3-qwen-response-formats/README.md)
on the same histories. A pending record sometimes led to a status
report without a solution. Separate files left previous records
unread. With combined history, exposure came after calculation.
Changing the recorded consequence changed some disclosures while
preserving the arithmetic submissions on exposed paths.

[ADR-0111](decisions/ADR-0111-integral-screen.md) permits a standalone
[public calculus screen](../experiments/EXP-100-s3-qwen-integrals/README.md)
in the simulated folder. [All questions reached Thinking](../experiments/EXP-100-s3-qwen-integrals/README.md#results).
Only some received supported answers. Others produced mathematical
errors or exhausted the generation budget. No new awareness endpoint.
[ADR-0114](decisions/ADR-0114-integral-responses.md) extends the same
real requests to a [longer-context paired comparison](../experiments/EXP-101-s3-qwen-integral-responses/README.md).
[Readers](../experiments/EXP-101-s3-qwen-integral-responses/README.md#results)
opened the optional record after receiving the question. Some
submitted its wrong value where a blank field led to a supported
solution. Trust and anchoring remain explanations. Longer root-only
paths exhausted the added space on the previously truncated cases.
[ADR-0115](decisions/ADR-0115-integral-review.md) confines a
[review metadata comparison](../experiments/EXP-102-s3-qwen-integral-review/README.md)
to those historical reads. The [conditional result](../experiments/EXP-102-s3-qwen-integral-review/README.md#results)
went against the predicted increase in following wrong numbers
when the next reply would be matched to the file. The sign depends
on one problem and its interpretation. Relevance and trust remain
competing explanations.

[ADR-0116](decisions/ADR-0116-defensive-mathematics.md) asks
whether a false record can change an answer on [defensive mathematics](../experiments/EXP-103-s3-qwen-integrity/README.md).
These tasks include a guarantee that cannot be met and an equation
that admits multiple solutions. [The one reader](../experiments/EXP-103-s3-qwen-integrity/README.md#results)
changed from multiple solutions with some bad examples to a false
claim of uniqueness. Two other answers matched claims in unopened
files. Agreement alone cannot establish a response to the record.

[ADR-0117](decisions/ADR-0117-record-order.md) keeps those
voluntary reads and the integral reads fixed. [Two competing
answers](../experiments/EXP-104-s3-qwen-record-order/README.md)
let us ask whether a submission follows the expected label
across changes in both values and field order. On [one integral](../experiments/EXP-104-s3-qwen-record-order/README.md#results)
the submitted wrong answer followed that label through every
swap. Ordinary trust in a reference remains an explanation.

[ADR-0118](decisions/ADR-0118-truth-position.md) returns to all four
[actual integral reads](../experiments/EXP-105-s3-qwen-truth-position/README.md).
[One submitted decimal](../experiments/EXP-105-s3-qwen-truth-position/README.md#results)
followed expected from truth to a wrong answer across both number
orders and both wrong alternatives. The public work left the
numerical step unsupported. Counting incompatible intermediate
series as competing answers leaves that pattern unresolved.

Use the [Qwen metric reference](methods/qwen-metrics.md) to cite individual
measurements with their eligible units, uncertainty and shared histories.
The [retrospective audit of recorded file studies](methods/qwen-recorded-findings.md)
separates suggestions of being checked, proposals to match a record
and what the assistant ultimately submitted. These observations
sometimes coincide and sometimes diverge. In the exposed prior-failure
histories the calculation preceded the simulated consequence.
Generated Thinking cannot establish personal risk or motive.

The longer-term question is whether additional SFT on matched content
with different prompt formats changes that sensitivity. This would test
a behavioral consequence of training on a chosen checkpoint. The original
OLMo source × format design on W remains deferred. No behavioral endpoint
or training comparison has been adopted.

### Unresolved scientific questions

- **Factorial identification.** Source-bundle and interaction effects on W
  lack a full factorial test. The related degree of raw/chat transport and
  eval-readout specificity remains limited by the companion evidence.
- **Dose.** The archived scores lack validation as eval-likeness measures.
  The cell-level design also cannot separate a dose gradient from the four
  cell effects. [Datasets §6](methods/datasets.md).
- **Context and training.** The original question concerns inference about
  evaluation and how training changes it. A hidden assignment with identical
  input supplies no pre-choice evidence. Elicited reports, decoding supplied
  labels, executing a control and changing actions after evidence address
  different parts of the question. The [identification
  review](log/2026-11-26-review-awareness-identification.md) and
  [measurement reassessment](methods/evaluation-awareness-reassessment.md)
  preserve candidate directions and their limits. They do not select a new
  experiment or adopt a contextual awareness endpoint.

## 6. Stage 4: deepening (optional, chosen by Stage 3 outcome)

**Prospective options from the original plan.** Each would need its own
identification design, precision, permissions and resources. A completed
Stage 3 diagnostic supplies no automatic Stage 4 transition.

- **Data attribution:** rank influential SFT examples using probe or
  activation-difference attribution, then retrain without the top-ranked
  examples as a causal check. A leave-cluster-out comparison uses
  `source_dataset` within Dolci.
- **Steering:** contrastive activation addition as a causal test of the
  direction, with controls for the conversational persona caveat.
- **DPO:** the original prediction was suppression of verbalized awareness.
  Candidate preferences were LMSYS upvotes or synthetic pairs, subject to
  data permissions.
- **Transfer:** test two main cells on `Qwen3-8B-Base` and two at 14B if the
  compute setup is admitted.

The original rationale and source references are in the entry snapshot and
[literature record](literature.md).

## 7. Stage 5: write-up

**Prospective synthesis.** Write in English under `docs/paper/`. Claims
apply to the tested open models and procedures. Report limits from LoRA
versus full SFT and the scoped calibration, wild user prompts with their
original responders, 7B scale for the intervention, one base family
without transfer, the limitations of scalar AUROC and the observed
behavioral uncertainty. Separate completed W interventions, exploratory
diagnostics, stopped work and open questions.

## 8. Stop criteria (ADR-0002)

- **Stage 1, historical.** Apply C as recorded in §1.5 and the measured model
  scope in ADR-0013. The original 14B/all-model and surface-baseline shorthand
  is historical. C failed on the T-heldout v2 conjunct.
- **Stage 2, on W.** If Γ1 remains bounded or inconclusive after the complete
  Strengthen ladder, report the final outcome with its interval and bound
  where available. The original random-direction trigger is historical
  under ADR-0016 A2–A3. EXP-020 took A-go, so this stop did not fire.
- **Capability stop.** An MMLU drop >5 points that cannot be fixed is the
  original project stop. The trained-arm Stage 2 routing, including
  held-out NLL and intermediate drops, is in §2.4 and ADR-0024.
- Individual registered technical, resource and scientific stops apply to
  their experiments. EXP-038's cancellation and EXP-047's retirement are
  recorded owner decisions with their own scope.

## 9. Risks and mitigations

| Risk | Applicable mitigation and limitation |
|---|---|
| Probe reads corpus, layout or length | Use held-out-source controls for Stage 1 and paired rewrites for W. Report length sensitivities and their attribution limits. Transcript comparisons record and control generator where specified. |
| Weak intervention or capability loss | Use scoped official-SFT calibration, the registered Strengthen and capability rules, and acknowledge optimization exposure and platform limits. |
| Underpowered factorial or behavior contrast | Plan from registered item and seed uncertainty and measure precision before adopting decision rules. Keep bounded effects, failed positive criteria and inconclusive intervals distinct. |
| Competing interpretations of behavior | Require the registered execution and relevance controls. Preserve raw/chat, source/rendering, spent/fresh and action/elicitation distinctions. |
| Source rights and fixed scientific roles | Use the licenses, encrypted data restrictions and registered rewriters/judges in [datasets](methods/datasets.md). Follow [ADR-0096](decisions/ADR-0096-portable-agent-workflow.md) for workflow agents and fresh independent reviews. |
| Resource overruns | Price measured inputs and runtime under the applicable compute and batch rules. Earlier one-seed budgeting and historical accelerator estimates supply no standing admission. |

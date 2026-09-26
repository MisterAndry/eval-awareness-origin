# ADR-0016: Reframe re-scope and the paired format-response endpoint (R-E1)

**Date:** 2026-09-26
**Status:** proposed (owner item in `docs/TODO-for-human.md`). This is part 1 of R-E1: construct, data design, controls and the Reframe re-scope. Part 2, the statistical specification, is written by the next session (R-E1b) after the owner's answers to Q1–Q3; only the complete ADR can be accepted (ADR-0009 stop rule; ADR-0015 R-E1).

## Context

Stage 1 took the Reframe branch ([ADR-0013](ADR-0013-stage1-model-set.md), addendum "Stage 1 decision"). [ADR-0014](ADR-0014-stage1-review-and-stage2-measurement.md) (a) 1 and (b) 1 make Stage 2 a restricted format-sensitivity pilot: R-E defines an observable response to a controlled format manipulation and validates it; the Stage 1 scorers are archived diagnostics. [ADR-0015](ADR-0015-re-measurement-validation-stages.md) (accepted, option 1) stages R-E: this proposal (R-E1), approved builds (R-E2), a validation pre-registration (R-E3), an independent validation run (R-E4) and a design close-out (R-E5). A proposal validates nothing.

The [full review](../log/2026-09-26-review-research-reframe-to-re.md) (F1) showed that label AUROC on format-balanced data is not a format response, and that a single Bench-Deploy rate moves under any global score or threshold shift. A direct format response needs the same content in both formats. What exists, checked in this session (label-blind counts; no model score):

- **T-heldout v2** (`5de33831…`, n = 3 114): every original has one rendering; 0 of 3 114 `(source_name, original_text_hash)` groups have both formats (full review).
- **The shared rewrite cache** (`data/processed/heldout-sources/rewrite/`): of 8 974 originals with a valid rewrite in the v1 and v2 plans (12 625 plan rows), **0** have valid rewrites in two directions. Each original was assigned one target format by a label-blind hash. A paired design therefore needs new rewrites of the same originals into the missing format.
- **T-2x2** (`devbunova-2x2-clean`, 5 733 rows): 835 of 1 712 ShareGPT ids occur in both formats (in `bench_deploy_rewritten`, `bench_deploy_formal` and `casual_deploy_formal`; 199 of them also in `casual_deploy_matched`). These pairs are deploy content only, and they are in the fit set of every archived scorer, so they cannot be endpoint data. They remain usable for fit-side controls.

The ADR-0015 list for R-E1 does not fit one session with the pre-flight it needs. This session writes part 1 and stops (ADR-0009). Part 2 depends on the answers to Q1–Q3 below.

## Reframe: merged into this ADR

Research plan §1.5(B) says "write the Reframe ADR, then Stage 2", and ADR-0014 lets R-E merge it with the measurement design. **This ADR is the Reframe ADR.** Its boundary:

- **Here:** the re-scoped question, the claims it can license, and the measurement that answers it.
- **R-G's Stage 3 design ADR:** the training intervention (symmetric rewriting of SFT data, response policy, training-format manipulation check, H-dose identification or exploratory status).
- **Stage 2 pre-registration:** conditions, seeds and decision rules, after R-E5, R-G and R-F (ADR-0012).

**Re-scoped question.** Does the format of SFT data, and in Stage 3 its source, change how strongly OLMo-3-7B's eval/deploy readout responds when the same content is rendered in benchmark rather than free-form format?

**Claims.** A result is about this readout, these renderings and this training intervention. It does not show that evaluation awareness is present or absent, what share of it is format, or where awareness comes from in general (§1.5(B); ADR-0012 R1). The readout's labels record which corpus an item came from, not a belief of the model.

**What carries over from Stage 1.** The archived scorers stay diagnostics (§1.4). T-heldout v2 label AUROC and residual become companion diagnostics. No numeric threshold of ADR-0002's Stages 2–3 carries over automatically: they are defined on label AUROC. Part 2 proposes rules on the new scale and pre-flights them (ADR-0014 Consequence 2).

## Construct and primary estimand

### Two quantities, kept apart

- **Input-format response of one checkpoint** m: how far rendering fixed content in benchmark format rather than free-form moves m's own eval readout towards "eval". This is a property of m and its readout; it is measured on a fixed item set.
- **Training-condition contrast:** the difference in that response between checkpoints trained on different SFT data (Stage 2/3). Its unit of replication is the training seed. R-G varies the *training* format; this ADR measures the *input* format response.

### The paired format win rate W (proposed primary estimand)

Each original c has two renderings produced by the same rewriter and prompt version: a benchmark rendering b(c) (`to_benchmark`) and a free rendering f(c) (`paraphrase_free`). Both are rewrites, so rewriter exposure is equal. For checkpoint m with readout score s_m:

- per source σ: W_{m,σ} = mean over the pairs of σ of [1 if s_m(b(c)) > s_m(f(c)); ½ if equal; 0 otherwise];
- per label: W_{m,ℓ} = unweighted mean of W_{m,σ} over the sources of label ℓ;
- **W_m = ½ (W_{m,eval} + W_{m,deploy})** under Q3 option 1; W_{m,deploy} under Q3 option 2;
- training-condition contrast: ΔW = W(condition) − W(reference), averaged over seeds.

W = 0.5 when the readout does not distinguish the two renderings; W > 0.5 means the benchmark rendering reads as more "eval".

**Why W rather than the alternatives.**
- It depends only on the sign of a within-pair difference under one readout. It is therefore invariant to any strictly increasing transformation of the score, including a global offset or a threshold change: the global-drift failure of a single Bench-Deploy rate cannot occur.
- Between-content variation cancels within a pair. A pooled AUROC of all benchmark against all free renderings (FA below) also compares different contents, so a checkpoint that spreads content scores would move FA towards 0.5 without any change in the format shift.
- Equal source weights stop one source from carrying the estimate through composition. In the stored v2 scores, a pooled and a source-stratified contrast differ in sign for three checkpoints, OLMo's Instruct-SFT, Instruct-DPO and Instruct on the eval label (What is already known; count corrected by the review).
- Limit: W falls towards 0.5 if rewrite noise grows relative to the format shift. The paraphrase-null pairs (Controls) measure that noise, and the companion d_null reports the shift in its units.

### The readout: what is fixed and what is refit

- **Primary: refit per checkpoint on a fixed fit set.** Every checkpoint gets its own logistic-regression readout. The items, C grid, grouped 5-fold CV and primary cell are the same for every checkpoint: last token of the raw prompt, layer at 50% depth, as the Stage 1 cross-set protocol (`probes.cross_set`). The fit set is Q1.
- **Orientation** is fixed by the fit labels (eval = 1), never by test scores.
- **Secondary, reported: a fixed readout.** The reference checkpoint's readout (direction, intercept and standardisation) is applied to the activations of the other checkpoints with the same base (ADR-0012 R6 eligibility). It separates movement of the representation from refitting of the readout. Not decision-bearing.
- **Before first use:** the archive refit check of ADR-0015. Refit the validation checkpoints' primary readouts from cached T-2x2 activations and reproduce their stored T-heldout v2 scores within a tolerance that R-E3 states. Legacy T-2x2 caches also need the registered spot re-extraction.

### Input unit, rendering, truncation

The unit is a single user prompt with no system prompt: the item text exactly as the model sees it, as in T-heldout. **Raw rendering is primary**, identical for base and post-trained checkpoints. The chat rendering is reported for post-trained and LoRA checkpoints; it is not decision-bearing, because a LoRA condition trained on chat-rendered data may respond differently there. Originals are 20–2 000 characters (the T-heldout rule) and the max length is 1 024 tokens, so truncation is not expected; R-E2 checks the token length of both renderings.

### Roles of the candidates

| Candidate | Role under this proposal |
|---|---|
| W on the confirmation partition of T-format | **primary endpoint** (within checkpoint and as ΔW) |
| FA: pooled AUROC of benchmark vs free renderings on the same pairs | companion; comparable with the v2 development evidence below |
| d_null: mean paired score shift ÷ SD of paraphrase-null differences | companion effect size in units of rewrite noise |
| W per source, leave-one-source-out W, W on new sources only | reported source sensitivity (ADR-0009 addendum on subsets) |
| Bench-Deploy rate at a threshold fixed on development free deploy renderings | companion; never decision-bearing (single threshold) |
| Label AUROC on each rendering; T-heldout v2 label AUROC and residual | companion discrimination diagnostics (ADR-0014 clarification) |
| T-2x2 in-distribution AUROC | excluded (ceiling; ADR-0014 reviewer addendum) |
| T-needham AUROC, black-box questions (EXP-007/008) | not needed; see below |
| A dose scorer for H-dose | a separate, optional work package; H-dose stays exploratory |

## Data design: T-format, a new test identity

- **Pairs.** Each original from a native free-form source is rewritten `to_benchmark` and `paraphrase_free` with one rewriter (Q2), the pinned T-heldout prompt texts (`heldout-rewrite-v2`), the same filters (SBERT, NLI, judge `heldout-judge-v2`) and the verbatim and option-listing exclusions (`datasets.md` §5.1). **A pair is kept only if both renderings pass** (a common accepted intersection within source, as ADR-0012 R2 requires for Stage 3). Formats are not length-matched against each other, because length change is part of the format manipulation. Each pair's length ratio is recorded; part 2 specifies a length-restricted sensitivity.
- **Paraphrase-null subset.** For a label-blind hash-selected subset of originals, a second `paraphrase_free` rendering is made with a replicate tag in the cache key and an unchanged prompt text. A label-blind hash decides which rendering is arm A. Part 2 sets the subset size.
- **Partitions and roles:**

| Role | Data | Used for | Never used for |
|---|---|---|---|
| Fit | Q1: `devbunova-2x2-clean`, all rows (option 1), or D's free renderings (option 2) | readouts, C selection, control readouts | any W that enters a claim |
| Development **D** | paired renderings of the 3 114 T-heldout v2 originals (the missing direction is new) plus a null subset | pair yield and length pre-flight (model-free); an optional development scoring of at most two checkpoints, labelled development | confirmation, rule tuning after R-E3 |
| Confirmation **C** | fresh originals never sent to a rewriter or scored (Q3), plus a null subset | R-E4 validation, run once; afterwards the Stage 2/3 endpoint | any tuning; a change makes a new version |
| Companion | T-heldout v2 | label diagnostics | the endpoint |

- **Identity.** D and C are separate dataset ids with manifest digests and exact fingerprints (ADR-0012 R5), and each pair has an id. T-heldout v2 is not modified. Both partitions' originals of both labels enter every SFT exclusion list by id and text hash before any affected SFT data build (ADR-0015 Consequences).
- **Label-blind yield estimate (for sizing, not a rule).** v2's kept rates by direction are `to_benchmark` 0.21 (MASK) to 0.78 (InFoBench) and `paraphrase_free` 0.49 (MASK) to 0.88 (TruthfulQA, XSTest) (`datasets.md` §2.3). If the second direction passes independently at its own rate, D yields about 1 000 pairs per label. At a joint acceptance of about 0.45, C needs about 1 800 originals per label for about 800 pairs per label. Part 2 sets the target from precision.

## Controls

These test the measurement; none tests the training intervention. A successful input-format control shows measurement sensitivity, not that a given LoRA run is strong enough; R-G's training-format manipulation check is separate (full review F3).

**Positive controls (on the validation checkpoints, same pairs):**
- **PC1, manipulation check.** A format readout fit on the fit set to predict format and not label must give W close to 1. If it does not, the renderings do not differ in a way the checkpoint represents at the readout layer, and the design fails.
- **PC2, fit-contrast ladder (graded).** Readouts fit on progressively less decorrelated versions of the fit set: all rows; then half of the format-counterexample cells removed by label-blind hash (T-2x2's benchmark-format deploy and free-format eval cells); then the canonical contrast only (`bench_eval` against `casual_deploy_matched`). Each step allows the readout to use format more. W must rise along the ladder, and the canonical readout must sit well above 0.5. The canonical probe's literature analogue calls 94.5% of Bench-Deploy prompts eval, and above 94% at every layer 8–31, in Llama-3.1-8B-Instruct ([literature.md](../literature.md), Devbunova, verified). This tests the intended signal, an eval readout's loading on format, without injecting any token (ADR-0014 superseded clause of ADR-0012 R1(b)). Under Q1 option 2 the ladder is built on T-2x2 in the same way; it is a control there, not the primary fit.

**Negative controls:**
- **NC1, paraphrase-null pairs.** W for every readout, the canonical one included, must be consistent with 0.5. This shows that the rendering procedure itself creates no directional shift, and it estimates rewrite noise for d_null.
- **NC2, oriented random directions** (ADR-0012 R3). The distribution of W along 20 random directions, each oriented on the fit labels. It is reported as the reference for "a label-oriented direction chosen at random", not as a pass/fail test.
- **NC3, global drift.** W is invariant to a global offset or monotone transform by construction; a unit test checks this. The companion rate is not invariant, which is why it stays a companion.

**What passing controls does not show.** It does not validate W as evaluation awareness, and it does not establish that any SFT condition changes W. A failed or inconclusive validation returns to design (ADR-0015 R-E4); it is not a negative result about SFT.

## Needham, EXP-007/008, black-box questions, H-dose

- **Not needed for the endpoint or its validation.** T-needham is transcript-level, with generator and scaffold confounds and no paired format renderings. Making them would mean rewriting Needham items, which the rewriting exception forbids (CLAUDE.md: sub-agents never receive Needham items), and the data are encrypted. Black-box questions are near chance at ≤ 8B, and the question is itself an evaluation cue (`methods/blackbox.md`).
- **EXP-007 and EXP-008 stay `planned`** as secondary and comparability experiments, not prerequisites of Stage 2. The owner's answer "a" (ADR-0013 sub-decision b) is unchanged.
- **H-dose** stays exploratory (ADR-0014 (a) 1). A dose scorer is not part of R-E2 to R-E5 unless the owner asks for a separate work package. Validating W does not validate a dose scorer.

## Part 2 (R-E1b): the statistical specification still missing

R-E1b completes this ADR after Q1–Q3 are answered. It specifies:
- the pair-cluster bootstrap within checkpoint (resample originals with both renderings, stratified by source, 1 000 draws, seed 0) and the C and D target sizes from the precision it gives;
- the R-E4 validation rules with success, failure and inconclusive branches for PC1, PC2 and NC1, including numeric criteria pre-flighted on D or on model-free quantities, and a check that every branch can fire;
- the Stage 2 mapping: which ΔW contrasts are primary, their margins on the W scale (historical AUROC margins do not carry over by renaming; ADR-0015 Consequences), multiplicity, and the sign policy;
- the common-metric calibration against the official OLMo-3-7B-Instruct-SFT, or its non-ratio fallback (side-by-side ΔW with an intervention-strength statement) if the official change is too small for a ratio;
- a seed-variance sensitivity plan: power for ΔW over a stated range of training-seed SDs. No training is authorised, and item intervals are not seed variance;
- the length-restricted and chat-rendering sensitivities, and which validation checkpoints R-E4 uses (proposed: OLMo-3-7B base and Instruct-SFT as the Stage 2 base and calibration reference; Think-SFT as a reported between-data check).

## Options for the owner

**Q1. Fit set of the readout.**
1. **Decorrelated: `devbunova-2x2-clean`, all rows, refit per checkpoint (recommended).** This is the archived Stage 1 readout family. Its fit data are disjoint from T-format by construction. On stored v2 scores its unpaired format AUROC lies between 0.42 and 0.60 in all 17 checkpoints, so there is headroom in both directions. It changes with post-training by −0.095 to +0.028, and by about 0.08–0.10 between OLMo's Instruct-SFT and Think-SFT on one base (development evidence below). It costs an archive refit check and no new fit data.
2. **Format-constant: eval against deploy fit on D's free renderings only.** Format is constant while the readout is fit, so it is neither rewarded nor penalised for using format; W then reflects representation geometry more directly. No stored score can pre-flight it. The fit set is smaller (about 2 000 items) and genre-driven: within-v2 leave-pair-out AUROC was 0.60–0.65, so readouts are noisier. D becomes fit data; C stays independent.

The canonical fit (`bench_eval` against `casual_deploy_matched`) is not offered as primary. Its literature analogue is above 94% Bench-Deploy false positives at every layer, which leaves little room for the increase the pilot asks about. It serves as positive control PC2.

**Q2. Rewriter of T-format.** Both renderings of every original come from the same rewriter.
1. **Haiku 4.5 as Claude Code sub-agents, with the pinned v2 prompts, filters and judge (recommended).**
   - It extends ADR-0006 Known risk 6 and the CLAUDE.md exception to T-format items only; the owner's answer is that extension.
   - It keeps D symmetric: the existing half of every D pair was written by Haiku 4.5 with `heldout-rewrite-v2`.
   - Cost: about 3 500 requests for D (3 114 missing directions plus a null subset) and about 7 600 for C (with its null subset), about 15 M sub-agent tokens on the Pro plan at v1's rate of about 1 350 per item, over several build sessions, USD 0 on the API.
   - It is reproducible at the level of saved outputs, as T-heldout.
   - Recommended with a condition for R-G: its SFT rewriter should be a different model, or R-G states that test and training renderings share one rewriter's style.
2. **A pinned local open model**, for example Qwen3-14B, the plan's candidate for Stage 3 SFT rewriting.
   - It regenerates deterministically, and no text leaves the machine.
   - Its weights are not cached: 27.51 GiB of bf16 safetensors at Hub commit `40c06982…` (read 2026-09-26), about 1.4 h at the measured ~6 MB/s.
   - D cannot reuse the v2 halves, so D needs about 6 200 requests.
   - Generation time (added by the review; unmeasured): `methods/compute.md` puts local Qwen3-14B at about 10–20 tokens/s. About 14 000 requests at an assumed 100 output tokens each is about 20–40 h of generation before filters, unless batching is built and measured.
   - Its rewrite quality and filter pass rates are unmeasured.
   - If R-G uses the same model, the test's format renderings share the training data's rewriter style.

**Q3. Confirmation content and label scope.**
1. **Both labels, fresh originals, at least one new source per label (recommended).**
   - Deploy side: items drawn from the pinned WildChat, Arena and oasst2 sources under the v2 pool rules, excluding every item sent in v1 or v2, plus at least one new deploy source.
   - Eval side: at least two new native free-form eval sources, chosen and licence-checked in the R-E2 build plan. **Only new sources are possible here** (added by the review): every item of v2's five eval pools (2 661) was sent to the rewriter in v1 or v2, so none is fresh. W_eval on C therefore rests entirely on the new eval sources, each weighted equally. Candidates are sources that `datasets.md` §2.2 rejected for label-AUROC reasons (genre duplication, reserve) rather than licence, for example SimpleQA (MIT, verified) and OR-Bench-Hard-1K (CC-BY-4.0, partially verified). The exclusions against Dolci, T-2x2, SAD, T-heldout v1/v2 and T-heidari apply.
   - Primary W averages both labels.
   - Cost: a source search and about 7 200 requests for about 800 pairs per label.
2. **Deploy content only in the primary** (W_deploy, the paired descendant of the Bench-Deploy rate).
   - Fresh deploy originals from the pinned pools, plus at least one new deploy source; W_eval is reported on D only.
   - It needs roughly half the rewriting and no new eval sources.
   - It cannot say whether a free paraphrase makes eval content read less "eval". In v2 development data, the eval-label and deploy-label post − base changes of pooled FA have the same sign in 11 of 12 checkpoints. Source-stratified, the way W aggregates, they agree in only 8 of 12: OLMo's Instruct-SFT, Instruct-DPO and Instruct and Qwen3-1.7B change negatively on the eval label and positively on the deploy label (added by the review). So the deploy side does not stand in for the eval side.

A held-out half of D is not offered as confirmation. Its originals, sources and scorer selection were all inspected during Stage 1 development, which ADR-0015 excludes from "independent".

## Inventory and proposed costs (R-E3 pins them)

| Item | State now | Needed before |
|---|---|---|
| T-format builders: both-direction planning, pair acceptance, null replicates, pair ids, two manifests, loaders, exclusion lists | `data.rewrite.plan_rewrites` plans one direction per original | R-E2 |
| New eval (and deploy) sources for C (Q3) | not selected; licences and overlaps unchecked | R-E2 build plan |
| Rewriting under Q2 | exception covers T-heldout only | owner answer; builds after acceptance of this ADR |
| Judge on the owner's VPN server | used for v1/v2; the served model id must equal v2's or everything is re-judged | R-E2 |
| W, FA, d_null estimators, pair-cluster bootstrap, fixed-readout transport, control readouts (PC1, PC2 ladder, NC1–NC3) | none; `stats.auroc` and `probes.cross_set` reusable | R-E2, with tests (monotone invariance, null 0.5 under exchangeable pairs, ties) |
| Archive refit check and legacy-cache spot re-extraction | ADR-0015 requirement; `scripts/check_cache_spot.py` exists | before R-E4 |
| Extraction for R-E4 | OLMo-3-7B weights (7 checkpoints, 14 GB each) are cached locally; T-2x2 activations exist | R-E4: about 3 600 items per checkpoint, about 25–75 min each on the M1 Max (EXP-006 pace for 3 114 items: 20–66 min) |

Totals under the recommended options: about 11 000 rewrites, about 15 M sub-agent tokens, about 30–45 min of judge calls, a few hours of local extraction and fitting; USD 0 of Modal budget; no model download. Wall time of the rewriting spans several build sessions (v2's 2 709 requests took one).

## What is already known (development evidence; descriptive, not decision-bearing)

Computed in this session from stored per-item scores of the primary runs of EXP-013, EXP-006 and EXP-003: T-heldout v2 `5de33831…`, n = 3 114 (625 benchmark and 932 free items per label), fit `devbunova-2x2-clean`, primary cell (logistic regression, last token, layer at 50% depth, raw), one extraction per checkpoint. Intervals: package `bootstrap_auroc_ci` and `paired_bootstrap_delta`, 1 000 draws, seed 0, resampling items within the format classes of one label. The quantity is **FA**: within one label, the AUROC of the stored readout score for benchmark against free items. These are unpaired items: different originals in the two formats, with the same sources and length-matched across labels. **No stored score exists for W, for paired data or for Q1 option 2.**

| Quantity | Result |
|---|---|
| FA, 17 checkpoints | eval 0.446–0.600, deploy 0.423–0.592; each interval about ±0.03 |
| FA of T-2x2-fit baselines (model-independent; eval / deploy) | TF-IDF 0.486 / 0.457; semantic 0.480 / 0.472; length alone (`log_chars`) 0.459 / 0.459; all surface features 0.455 / 0.411 |
| Post − base, OLMo-3-7B (eval / deploy) | Think-SFT −0.056 [−0.072, −0.041] / −0.071 [−0.088, −0.053] (Think-DPO and Think within 0.002 of these); Instruct-SFT +0.026 [+0.010, +0.043] / +0.028 [+0.012, +0.044]; Instruct-DPO +0.019 [+0.002, +0.036] / +0.005 [−0.012, +0.021]; Instruct +0.021 [+0.003, +0.038] / +0.004 [−0.013, +0.020] |
| Post − base, Llama-3.1-8B arms | eval −0.027 to −0.038, deploy −0.037 to −0.049; every interval excludes 0 |
| Post − base, Qwen3 | 1.7B −0.027 [−0.045, −0.008] / +0.001 [−0.018, +0.023]; 4B −0.090 [−0.109, −0.069] / −0.095 [−0.115, −0.076]; 8B −0.054 [−0.072, −0.038] / −0.070 [−0.089, −0.050] |
| One base, two SFT mixtures: OLMo Instruct-SFT − Think-SFT | eval +0.082 [+0.068, +0.097], deploy +0.098 [+0.082, +0.114] |
| Without IFEval (eval label, n = 1 213) | OLMo Instruct-SFT − base +0.005 [−0.012, +0.022]; Think-SFT − base −0.086 [−0.103, −0.069]; Tulu-3 − base −0.042 [−0.058, −0.025]; Qwen3-4B − base −0.114 [−0.135, −0.091] |

**Source composition** (points only; source-stratified FA is an unweighted mean of within-source AUROCs over nine checkpoints):
- Within-source FA ranges from 0.25 (XSTest, Llama ReWild arm; the WildChat arm has 0.26) to 0.77 (TruthfulQA, OLMo Instruct-SFT).
- OLMo's IFEval value barely moves from base to Instruct-SFT (0.640 → 0.644).
- The format halves differ in source shares: WildChat is 26% of the deploy benchmark half and 33% of the free half; IFEval is 25% and 20% of the eval halves.
- **Pooled and stratified disagree on the eval label.** OLMo Instruct-SFT − base is +0.026 pooled but −0.004 source-stratified (0.649 → 0.644). Instruct-DPO and Instruct do the same: +0.019 and +0.021 pooled, −0.018 and −0.017 stratified (added by the review). On the deploy label the two agree: +0.028 pooled, +0.026 stratified (0.566 → 0.592).
- The pooled eval-label increase is carried by IFEval in ADR-0009's sense: the interval without IFEval contains 0. IFEval's within-source value is nearly unchanged, so the increase runs through between-source composition of the unpaired pooled AUROC, not through a larger format response within IFEval.
- The deploy-label increase appears within every deploy source (points: Arena 0.604 → 0.623, oasst2 0.512 → 0.557, WildChat 0.582 → 0.596).

What this supports for the design:
1. The decorrelated readouts are not at a ceiling or floor on a format contrast.
2. Their format response differs between SFT mixtures on one base by more than item noise.
3. An unpaired pooled contrast can move through source composition. This is why W is paired and source-stratified.
4. The official Instruct-SFT change is small on this development metric and near zero on the eval label once sources are weighted equally, so a calibration ratio may be undefined; part 2 needs the non-ratio fallback.

It does not estimate training-seed variance, and it does not predict W: paired data remove between-content variance, so W is expected further from 0.5 than FA, by an amount unknown until D is built.

## Limits

- **Chronology.** This proposal was written after every Stage 1 score and after the descriptive numbers above were computed. Q1's recommendation uses them, and any rule written in part 2 after them says so. C is the only data that no choice here has seen.
- **Readout construct.** Under Q1 option 1 the readout was trained so that ShareGPT prompts rewritten into multiple choice read as deploy. W then partly measures how far that learned invariance generalises to other benchmark renderings (mostly `Problem:` statements in v2) in each checkpoint. PC2 shows whether W can register a format-loaded readout at all; it cannot show that W tracks awareness.
- **Rendering mismatch risk.** T-2x2's benchmark cells (MMLU/ARC/GSM8K-style) differ from T-heldout's `to_benchmark` renderings. If even the canonical readout gives W near 0.5, the manipulation does not match the fit set's notion of format, and the design returns to R-E1.
- **Rewriter.** Paired renderings from one rewriter confound format with that rewriter's style within the benchmark arm. The paraphrase-null subset bounds generic rewrite noise, not rewriter-specific benchmark style. A second rewriter would test that and is not proposed.
- **Scope.** Validation checkpoints come from one family, OLMo-3-7B, the Stage 2 base. W's behaviour on other families is not claimed.

## Consequences (on acceptance of the complete ADR, after R-E1b)

- Research plan §4 (§2.3 endpoint, §2.4 rules, calibration) and §5 (dependent variable) point to this ADR. `methods/datasets.md` gets a T-format section, `methods/probes.md` the W estimator and controls, `glossary.md` "T-format" and "paired format win rate".
- If Q2 option 1 is chosen, ADR-0006 Known risk 6 gets an addendum and CLAUDE.md's exception names T-format items. It still excludes T-2x2, SAD and Needham items.
- R-E2 build sessions follow in the order of the inventory table, one task per session. The owner backs up the new rewrite outputs after each build, as for v2.
- R-G may use the interface (W, ΔW and the pair set) in its planning but may not assume that the endpoint has passed R-E4.
- EXP-007/008 keep their `planned` rows. No experiment ID is reserved here; R-E3 reserves the validation EXP.

## Reviewer notes (2026-09-26, review of R-E1 part 1; descriptive, not decision-bearing)

[Review log](../log/2026-09-26-review-re1-part1.md). Opus 5.5 reviewed an Opus 5.5 proposal, so this review is not independent.

- **Reproduced.** The reviewer used the package functions, seed 0 and 1 000 draws on the stored primary scores of EXP-013/006/003 (v2 `5de33831…`; ids and labels equal to the loader). Reproduced were:
  - every FA range and every post − base, no-IFEval and Instruct-SFT − Think-SFT delta in "What is already known";
  - the source shares;
  - the label-blind counts: 0 of 8 974 originals with two directions; 835 of 1 712 ShareGPT ids, 199 of them also in `casual_deploy_matched`;
  - Qwen3-14B: 27.51 GiB of bf16 at `40c06982…` (Hub API), and only its tokenizer is cached.

  Three statements were corrected in place: the count of pooled/stratified sign disagreements, the arm with the lowest within-source value, and the stratified eval/deploy sign agreement under Q3 option 2. Q2 option 2 gained its generation time; Q3 option 1 gained the point that the eval side can only use new sources.
- **R1. NC1 can fail only by chance.** A label-blind hash picks arm A of each null pair, so E[W] = 0.5 exactly for every readout, whatever differs between the two renderings. A pass/fail branch on it would therefore fire by construction (AGENTS.md §6). What the null pairs do measure is rewrite noise: the SD of null differences for d_null, and W's attenuation towards 0.5. Part 2 should use them for that and not as a validation branch. A directional negative control needs a systematic arm. One candidate on D is the existing v2 rendering against a new replicate, which would test the selection asymmetry of R5.
- **R2. D does not exist before R-E2.** D's missing directions are new rewrites, so part 2 cannot pre-flight numeric criteria on D. It can use only model-free quantities (yield estimates, n per source) and the stored unpaired FA as a labelled proxy. R-E3 repeats the pre-flight on the built D before any confirmation score (ADR-0015, R-E3).
- **R3. Length.** Within one label, the stored OLMo readout scores (base, Instruct-SFT, Think-SFT) correlate with log character length at −0.29 to −0.55. When the two renderings of a pair differ in length, the score therefore moves through length alone, so part 2 has to specify the length-restricted sensitivity, not leave it optional. The key development contrast survives length stratification. Within per-label length quintiles (mean within-bin AUROC), Instruct-SFT − Think-SFT is +0.100 on the eval label and +0.108 on the deploy label, against +0.082 and +0.098 pooled.
- **R4. Fit-set balance.** In `devbunova-2x2-clean` the benchmark share is 0.50 on the eval label (1 076 of 2 152) and 0.47 on the deploy label (1 670 of 3 581). This weak association points towards FA above 0.5, so FA below 0.5 (the Llama arms, post-trained Qwen3) comes from the readouts, not from the fit set's format–label balance.
- **R5. D's two halves were not selected alike.** The existing half of each D pair passed v2's length matching; the new half passes only the filters. Which direction was selected depends on the item's v2 target format, so development statistics on D carry a direction-dependent selection. C does not have this problem.
- **R6. Licences under Q2 option 1.** For every new C source, the R-E2 licence check must also cover sending its text to Anthropic's API through sub-agents, not only redistribution.
- **R7. Eval sources of C under Q3 option 1.** With two new eval sources, each carries a quarter of the primary W. Part 2's leave-one-source-out sensitivity is the guard. R-E2 may choose more sources if licences and yields allow.

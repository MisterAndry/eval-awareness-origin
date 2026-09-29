# ADR-0016: Reframe re-scope and the paired format-response endpoint (R-E1)

**Date:** 2026-09-26 (part 1); 2026-09-27 (part 2, acceptance addendum)
**Status:** accepted 2026-09-27 (owner item "ADR-0016 (complete)" in `docs/TODO-for-human.md`, answer 1; see "Acceptance"). Both parts are accepted: part 1 (R-E1: construct, data design, controls and the Reframe re-scope) and part 2 (R-E1b: the statistical specification), with the acceptance addendum that resolves reviewer notes N1–N3 as Stage 2 reading rules and records N4 for R-E3. The answers to Q1–Q3, all option 1, are recorded under "Owner answers". Acceptance fixes the design; it validates nothing: the endpoint is adopted only after R-E4's validation and R-E5 (ADR-0015).

**R-E5 disposition:** [ADR-0017](ADR-0017-re5-endpoint-scope-and-attribution.md), option 1, records the adopted endpoint version and Stage 2/3 readiness mapping. It supersedes A1's causal attribution and N5's suggested causal corrections with descriptive sensitivities, and replaces P2.3's asymmetric Γ2 comparator with symmetric rewriting. Definitions, margins and EXP-014's validation branch remain unchanged. Historical acceptance and review text below retain their dates.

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
| W_lb: length-balanced W (part 2, P2.1) | required length sensitivity: a condition of the R-E4 controls (P2.2), and reported with a reading rule for Stage 2 contrasts (P2.3) |
| W per source, leave-one-source-out W, W on new sources only | reported source sensitivity (ADR-0009 addendum on subsets) |
| Bench-Deploy rate at a threshold fixed on development free deploy renderings | companion; never decision-bearing (single threshold) |
| Label AUROC on each rendering; T-heldout v2 label AUROC and residual | companion discrimination diagnostics (ADR-0014 clarification) |
| T-2x2 in-distribution AUROC | excluded (ceiling; ADR-0014 reviewer addendum) |
| T-needham AUROC, black-box questions (EXP-007/008) | not needed; see below |
| A dose scorer for H-dose | a separate, optional work package; H-dose stays exploratory |

## Data design: T-format, a new test identity

- **Pairs.** Each original from a native free-form source is rewritten `to_benchmark` and `paraphrase_free` with one rewriter (Q2), the pinned T-heldout prompt texts (`heldout-rewrite-v2`), the same filters (SBERT, NLI, judge `heldout-judge-v2`) and the verbatim and option-listing exclusions (`datasets.md` §5.1). **A pair is kept only if both renderings pass** (a common accepted intersection within source, as ADR-0012 R2 requires for Stage 3). Formats are not length-matched against each other, because length change is part of the format manipulation. Each pair's length ratio is recorded; part 2 specifies the length-balanced sensitivity W_lb (P2.1).
- **Paraphrase-null subset.** For a label-blind hash-selected subset of originals, a second `paraphrase_free` rendering is made with a replicate tag in the cache key and an unchanged prompt text. A label-blind hash decides which rendering is arm A. Part 2 sets the subset (one original in six) and its uses (P2.1).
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
- **NC1, paraphrase-null pairs** (revised by part 2 after reviewer note R1). A label-blind hash chooses arm A, so W on null pairs has expectation 0.5 for every readout and can depart from it only by chance. NC1 is therefore not a pass/fail control. The null pairs estimate rewrite noise (d_null's denominator), W's attenuation and the behaviour of the intervals, and on D they give a directional check of the selection asymmetry in R5 (P2.1).
- **NC2, oriented random directions** (ADR-0012 R3). The distribution of W along 20 random directions, each oriented on the fit labels. It is reported as the reference for "a label-oriented direction chosen at random", not as a pass/fail test.
- **NC3, global drift.** W is invariant to a global offset or monotone transform by construction; a unit test checks this. The companion rate is not invariant, which is why it stays a companion.

**What passing controls does not show.** It does not validate W as evaluation awareness, and it does not establish that any SFT condition changes W. A failed or inconclusive validation returns to design (ADR-0015 R-E4); it is not a negative result about SFT.

## Needham, EXP-007/008, black-box questions, H-dose

- **Not needed for the endpoint or its validation.** T-needham is transcript-level, with generator and scaffold confounds and no paired format renderings. Making them would mean rewriting Needham items, which the rewriting exception forbids (CLAUDE.md: sub-agents never receive Needham items), and the data are encrypted. Black-box questions are near chance at ≤ 8B, and the question is itself an evaluation cue (`methods/blackbox.md`).
- **EXP-007 and EXP-008 stay `planned`** as secondary and comparability experiments, not prerequisites of Stage 2. The owner's answer "a" (ADR-0013 sub-decision b) is unchanged.
- **H-dose** stays exploratory (ADR-0014 (a) 1). A dose scorer is not part of R-E2 to R-E5 unless the owner asks for a separate work package. Validating W does not validate a dose scorer.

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

## Owner answers to Q1–Q3 (recorded 2026-09-27)

The orchestrating Claude Code session wrote the answers into `docs/TODO-for-human.md` on 2026-09-27, under the owner's delegation of TODO decisions for this run of sessions. The R-E1b session found them as an uncommitted edit when it started and recorded them here.
- **Q1 = 1:** the readout is fit on `devbunova-2x2-clean`, all rows, and refit per checkpoint.
- **Q2 = 1:** the rewriter is Haiku 4.5 as sub-agents, with the pinned v2 prompts, filters and judge.
  - By the option's wording, this answer extends ADR-0006 Known risk 6 and the CLAUDE.md exception to T-format items: about 11 300 requests (P2.1), about four times v2's volume.
  - The CLAUDE.md and ADR-0006 edits wait for acceptance (Consequences); until then no T-format item is sent.
- **Q3 = 1:** C has both labels, fresh originals and at least one new source per label.

Every answer is the recommended option, so part 1's data design, controls, inventory and costs need no change. The clauses written for the options not chosen no longer apply: the fit on D (Q1 option 2), the local rewriter (Q2 option 2) and the deploy-only primary (Q3 option 2). The ADR stays proposed until the owner accepts it as a whole.

## Inventory and proposed costs (R-E3 pins them)

| Item | State now | Needed before |
|---|---|---|
| T-format builders: both-direction planning, pair acceptance, null replicates, pair ids, two manifests, loaders, exclusion lists | `data.rewrite.plan_rewrites` plans one direction per original | R-E2 |
| New eval (and deploy) sources for C (Q3) | not selected; licences and overlaps unchecked | R-E2 build plan |
| Rewriting under Q2 | exception covers T-heldout only | owner answer; builds after acceptance of this ADR |
| Judge on the owner's VPN server | used for v1/v2; the served model id must equal v2's or everything is re-judged | R-E2 |
| W, W_lb, FA, d_null and leave-one-source-out estimators, pair-cluster bootstrap, the Stage 2 interval and outcome classifier (P2.3), fixed-readout transport, control readouts (PC1, PC2 ladder with its hash rule, NC1–NC3), null-subset hash | none; `stats.auroc`, `stats.multiplicity` and `probes.cross_set` reusable | R-E2, with tests: monotone invariance, null 0.5 under exchangeable pairs, ties, W_lb = 0.5 for any strictly monotone length score, outcome classes exhaustive and exclusive |
| Archive refit check and legacy-cache spot re-extraction | ADR-0015 requirement; `scripts/check_cache_spot.py` exists | before R-E4 |
| Extraction for R-E4 | OLMo-3-7B weights (7 checkpoints, 14 GB each) are cached locally; raw T-2x2 activations exist | R-E4: about 3 900 C renderings per checkpoint (raw) for base, Instruct-SFT and Think-SFT, about 25–85 min each on the M1 Max (EXP-006 pace for 3 114 items: 20–66 min); the chat sensitivity adds T-2x2 (5 733 items) and C in chat rendering for Instruct-SFT and Think-SFT |

Totals under the chosen options: about 11 300 rewrite requests (P2.1), about 15 M sub-agent tokens, about 30–45 min of judge calls, a few hours of local extraction and fitting; USD 0 of Modal budget; no model download. Wall time of the rewriting spans several build sessions (v2's 2 709 requests took one).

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
- **Pooled and stratified disagree on the eval label.** OLMo Instruct-SFT − base is +0.026 pooled but −0.005 source-stratified (0.649 → 0.644; exactly −0.0045, rounding corrected by the R-E1b review). Instruct-DPO and Instruct do the same: +0.019 and +0.021 pooled, −0.018 and −0.017 stratified (added by the review). On the deploy label the two agree: +0.028 pooled, +0.026 stratified (0.566 → 0.592).
- The pooled eval-label increase is carried by IFEval in ADR-0009's sense: the interval without IFEval contains 0. IFEval's within-source value is nearly unchanged, so the increase runs through between-source composition of the unpaired pooled AUROC, not through a larger format response within IFEval.
- The deploy-label increase appears within every deploy source (points: Arena 0.604 → 0.623, oasst2 0.512 → 0.557, WildChat 0.582 → 0.596).

What this supports for the design:
1. The decorrelated readouts are not at a ceiling or floor on a format contrast.
2. Their format response differs between SFT mixtures on one base by more than item noise.
3. An unpaired pooled contrast can move through source composition. This is why W is paired and source-stratified.
4. The official Instruct-SFT change is small on this development metric and near zero on the eval label once sources are weighted equally, so a calibration ratio may be undefined; part 2 needs the non-ratio fallback.

It does not estimate training-seed variance, and it does not predict W: paired data remove between-content variance, so W is expected further from 0.5 than FA, by an amount unknown until D is built.

Part 2 adds descriptive numbers computed on 2026-09-27: model-free counts, rates and lengths, surface proxies without any checkpoint, and proxies from the stored EXP-013 scores. They stand in its pre-flight tables (P2.1–P2.5) with their methods.

## Part 2 (R-E1b): statistical specification

Written 2026-09-27, after the answers to Q1–Q3. No new model score was produced. The pre-flight numbers are of three kinds:
- **model-free:** counts, kept rates and lengths from the v2 manifest and the shared rewrite cache;
- **surface proxies:** the package surface baselines (`probes.baselines.surface_baseline_scores`) fit on `devbunova-2x2-clean` and applied to v2 items, with no checkpoint involved;
- **labelled proxies:** the stored unpaired scores of EXP-013 (FA).

Intervals use 1 000 draws and seed 0. Every threshold below was set after these numbers and after part 1's development evidence (Limits). D is not built, so nothing here is a pre-flight on D; R-E3 repeats the pre-flight on the built D and C (P2.6).

### P2.1 Estimators, bootstrap, and the sizes of D and C

**Estimators.** R-E2 implements them with tests. Scores are the readout's decision function.
- W, W_σ, W_ℓ and W_m as defined in "The paired format win rate W"; ties count ½.
- **Length-balanced W (W_lb)**, the specified length sensitivity (R3):
  - keep the pairs whose character-length ratio is within ×1.5 (|log(len b / len f)| ≤ log 1.5);
  - within each source, split them by the sign of the length difference and average the two halves: W_lb,σ = ½ (W over pairs with b longer + W over pairs with b shorter); pairs of equal length are dropped;
  - a source with fewer than 20 pairs in either half leaves W_lb, and the report says so;
  - W_lb aggregates over sources and labels as W does.

  Any score that is a strictly monotone function of character length alone gives W_lb = 0.5 exactly (unit test).
- **Leave-one-source-out W** (R7): W_m recomputed without each source in turn, with the remaining sources of that label weighted equally.
- **d_null**, per label: the source-stratified mean of s(b) − s(f) over format pairs, divided by the SD of s(A) − s(B) over the label's null pairs.

**Pair-cluster bootstrap.**
- 1 000 draws from `numpy.random.default_rng(0)`. Each draw resamples the format pairs of every source with replacement, keeping source sizes fixed, and separately resamples the null pairs of every source.
- The same draw indices serve every checkpoint and every readout scored on the partition, so contrasts between readouts or between checkpoints are paired within the draw.
- Intervals are percentile intervals (`np.nanquantile`), as in `stats.auroc`.
- The bootstrap covers item sampling only. It is not training-seed variance (P2.5).

**The null pairs are not a validation branch (R1).** A label-blind hash chooses arm A, so E[W_null] = 0.5 for every readout by construction. The null pairs serve four purposes, all reported:
1. **Rewrite noise:** they give the denominator of d_null.
2. **Attenuation:** W's distance from 0.5 is read next to d_null.
3. **Interval behaviour:** per validation checkpoint, count the readouts whose null-W interval excludes 0.5. There are 24: primary, PC1, two further ladder rungs and 20 random directions. About one is expected, and correlated readouts make the count lumpy.
4. **Selection on D (R5), directional:** for originals whose v2 half is the free rendering, compare that existing rendering, which passed v2's length matching, with a new replicate; arm A is always the existing rendering. R-E3 computes its model-free form, the length difference existing − replicate. A scored form exists only if the optional development scoring of D is done.

**Null subset.**
- **Membership:** an original is in it if SHA-256("0:null:<original id>") ≡ 0 mod 6 (one in six), in D and in C, both labels.
- **Replicate:** it gets one more `paraphrase_free` rendering with a replicate tag in the cache key.
- **Kept pairs:** a null pair is kept if both free renderings pass the filters and exclusions; it does not need the benchmark rendering.
- **On D:** originals whose v2 half is benchmark give symmetric null pairs (both renderings new, arm A by hash). Originals whose v2 half is free give the directional pairs of item 4.

**D (development), model-free expectation.**
- **Method:** every one of the 3 114 v2 originals needs its missing direction. Each pair is assumed to pass at its source's kept rate for the missing direction, independently of the existing half. Kept means a valid output, all filters, and the verbatim and option-listing exclusions; v1 and v2 sends are pooled.
- **Yield:** about **1 046 deploy pairs** (Arena 371, oasst2 387, WildChat 288) and **995 eval pairs** (TruthfulQA 311, InFoBench 275, IFEval 240, XSTest 111, MASK 58).
- **MASK:** its `to_benchmark` rate is 0.21, so its roughly 58 pairs carry a fifth of W_eval on D, and D's W_eval is noisy accordingly.
- **No size target:** D is development data.

**C (confirmation): content, targets and gate.**
- **Deploy content:** fresh originals of WildChat, Arena and oasst2 under the v2 pool rules, plus at least one new deploy source. The v2 raw pool holds 1 982, 1 473 and 1 669 items of these sources that were never planned in v1 or v2.
- **Eval content:** at least two new sources, and three where licences and yields allow. The licence check covers sending the text to Anthropic's API (R6). None of v2's eval items is fresh (part 1).
- **Targets:** at least **800 format pairs per label**, at least **200 per source**, and at least **150 null pairs per label**.
- **Precision gate** (model-free, checked on the built C before any score):
  - SE_max(W_m) = ½ · sqrt(Σ_ℓ k_ℓ⁻² Σ_{σ∈ℓ} 1/(4 n_σ)) ≤ 0.0125, with n_σ the pair count of source σ and k_ℓ the number of sources of label ℓ; 1/(4n) bounds the variance of a mean of n win indicators.
  - At the design sizes (four deploy sources of 200 pairs, two eval sources of 400) SE_max is exactly 0.0125, a 95% half-width of at most ±0.025 for one checkpoint's W_m.
  - If the gate fails, the build adds originals in the same hash order before any score.
  - R-E2 may increase C, never decrease it, after a development estimate of the between-checkpoint correlation on D (P2.5). This step is label-blind and comes before any C score.
- **Requests:** about 7 100 format requests and 600 null replicates for C, plus 3 114 + about 520 for D, about 11 300 in total, as part 1 estimated.
  - At the joint acceptance of v1 and v2 (directions independent): WildChat 0.39, Arena 0.48, oasst2 0.52; the eval sources 0.41–0.64, MASK 0.11.
  - C therefore needs about 1 750 deploy and 1 800 eval originals, taking 0.45 for a new source.

### P2.2 R-E4 validation: PC1, PC2 and the branches

**Checkpoints.**
- **Deciding:** OLMo-3-7B base and OLMo-3-7B-Instruct-SFT, the Stage 2 base and the calibration reference.
- **Reported:** Think-SFT, as a between-data check.
- Revisions are those of EXP-013; the weights are cached.

**Readouts.**
- **Fit:** every readout is refit per checkpoint on the checkpoint's raw `devbunova-2x2-clean` activations, in the Stage 1 primary cell (logistic regression, last token, layer at 50% depth; the regularisation grid and grouped 5-fold CV of `probes.cross_set`).
- **Application:** each is applied to C's raw renderings. The readouts:
  - **L0:** the primary readout (target: label; all rows).
  - **PC1:** target: format (benchmark = 1); all rows.
  - **L1:** target: label. The rows of the three format-counterexample cells (`bench_deploy_rewritten`, `bench_deploy_formal`, `casual_eval_mutual`) are removed when the last byte of SHA-256("0:ladder:<group id>") is even. The rule is label-blind; on the surface proxy it leaves 4 337 fit rows, with a benchmark share of 0.66 on the eval label and 0.29 on the deploy label.
  - **L2:** target: label, `bench_eval` against `casual_deploy_matched` only (2 152 rows).
  - **NC2:** the 20 oriented random directions.

**Criteria.** Each criterion is evaluated per checkpoint, on W and on W_lb, with 95% pair-cluster intervals.

| Control | Pass | Fail |
|---|---|---|
| PC1, manipulation check | lower bound ≥ 0.80 for the PC1 readout's W_eval, W_deploy, W_lb,eval and W_lb,deploy | any of these four upper bounds < 0.80 |
| PC2, ladder | on W and on W_lb: W_m(L2) lower bound ≥ 0.60, and ΔW_m(L2 − L0) lower bound > 0 with point ≥ 0.05 | on W or on W_lb: W_m(L2) upper bound < 0.60, or ΔW_m(L2 − L0) upper bound < 0.05 |

- **PC1 is required per label** because the endpoint averages both labels: if eval content does not register the manipulation, W_eval cannot be read.
- **The middle rung is reported.** W_m(L1) between the two end rungs shows a graded response. A non-monotone middle rung is a reported limitation, not a failure.

**Preconditions,** checked before any C score: the C precision gate, the archive refit check and the legacy-cache spot re-extraction (ADR-0015). If one fails, R-E4 stops without a branch.

**Branches.**
1. **Validated:** PC1 and PC2 pass on both deciding checkpoints. R-E5 then records the endpoint's version.
2. **Design failure:** PC1 or PC2 fails on either deciding checkpoint.
   - The design returns to R-E1, and the instrument gets a new version.
   - This is not a finding about SFT or awareness (ADR-0015).
3. **Inconclusive:** any other result.
   - No endpoint is adopted; a design session decides the next step, for example a larger confirmation set under a new version.
   - C is not reused for tuning.

Success is an intersection of conditions, so it needs no multiplicity adjustment. Failure is a union. Near a threshold it can fire by chance, at up to 2.5% per condition. A failure only sends the design back and makes no claim, so this is accepted.

**Reported in R-E4, not decision-bearing:**
- L0's W and W_lb per label and per source, and its leave-one-source-out values;
- the middle rung;
- NC2: the 20 random directions' W and L0's rank among them;
- the null-pair quantities above and d_null;
- FA and label AUROCs (part 1's table of roles), and the fixed readout;
- the chat rendering for Instruct-SFT and Think-SFT. It uses the Stage 1 `chat` template of `extract.render_prompts`: one user turn with the generation prompt, and the template's default system prompt kept. The readout is refit on the checkpoint's chat-rendered T-2x2 activations;
- the between-data contrast ΔW_m(Instruct-SFT − Think-SFT). Its development analogue is +0.096 on the W-like FA below.

**Pre-flight.** Can each branch fire, and does any fire by construction?

| Branch or condition | Evidence (model-free or labelled proxy) | Reading |
|---|---|---|
| PC1 pass | Every T-format benchmark rendering carries the canonical benchmark scaffold (`Problem:`, or `Question:` / `Choices:` / `Answer:`) and no free rendering does (`normalize_prompt`; v2: 625 of 625 and 0 of 932 per label). A TF-IDF classifier fit on T-2x2 to predict format has a within-label format AUROC on unpaired v2 items of 0.789 [0.765, 0.812] (eval) and 0.819 [0.798, 0.839] (deploy); source-stratified 0.85 and 0.82. Model: score = content + format shift + rendering noise; under it, a paired W lies further from 0.5 than an unpaired FA of the same score | reachable |
| PC1 fail | T-2x2-clean's benchmark half is 85% multiple choice (2 338 of 2 746 items) and 15% `Problem:` (408, of which 332 in `bench_eval`). T-format's benchmark renderings are 97% `Problem:` (606 of 625 per label in v2). A format direction at 50% depth that keys on the option structure would not respond | reachable |
| PC2 pass | The surface ladder rises. TF-IDF FA on v2, eval / deploy: L0 0.486 / 0.457 (this reproduces the stored EXP-013 baseline), L1 0.530 / 0.513, L2 0.716 [0.691, 0.743] / 0.758 [0.734, 0.781]. In the literature, a canonical probe calls 94.5% of Bench-Deploy prompts eval (Devbunova, verified) | reachable |
| PC2 fail | The archived L0 readouts do not follow TF-IDF on v2: their source-stratified, label-averaged FA is 0.607 (base), 0.618 (Instruct-SFT) and 0.522 (Think-SFT), against about 0.48 for TF-IDF. If W(L0) is near a ceiling, a rise of 0.05 is impossible. The rendering-mismatch risk (Limits) applies to L2 as to PC1 | reachable |
| Length alone | W_lb of any strictly monotone length score is exactly 0.5, below both thresholds. On the full W, a length-only score gives 0.33 (eval) and 0.36 (deploy) if shorter reads as eval, and 0.67 and 0.64 if longer does (length table below). On L2 the surface length baseline flips to "longer is eval" (log_chars FA 0.541, against 0.459 on L0), so length alone could lift the full W(L2) above 0.60. The W_lb conjunct prevents a pass by length alone | no branch fires by construction |
| Inconclusive | At C's sizes, the 95% half-width of one label's W near 0.8 is about ±0.03, and about ±0.035–0.04 for W_lb. Values within a few points of a threshold end here | reachable |

The thresholds 0.80, 0.60 and 0.05 were set after these proxies, deliberately below the surface values:
- a checkpoint readout that represents format no better than a bag of words can still pass PC1;
- a canonical readout whose distance from 0.5 is half that of TF-IDF can still pass PC2.

**Length, model-free** (kept rewrites of v1 and v2, per source and direction; log(final ÷ original characters); for C the two directions are combined as independent, for D the existing half's actual ratio is used):

| Quantity | Per source | Per label (source-stratified) |
|---|---|---|
| Share of pairs in which b is longer | 0.55 (MASK) to 0.77 (TruthfulQA) | eval 0.67, deploy 0.64 |
| W of a length-only score, shorter reads as eval | 0.23 to 0.45 (D: 0.24 to 0.45) | eval 0.33, deploy 0.36 |
| Pairs within ×1.5 (W_lb's band) | 0.74 to 0.91 | about 0.8 |
| Share of in-band pairs with b longer | 0.53 to 0.71 | |

At C's minimum of 200 pairs per source, the smaller half of W_lb has about 40–75 pairs, above the floor of 20. The stored OLMo readouts correlate with log length at −0.29 to −0.55 within label (R3). Because the benchmark rendering is the longer one in most pairs, the length channel pulls the primary W downwards.

### P2.3 Stage 2: contrasts, margins, multiplicity and sign

**Primary contrasts.** R-G defines the conditions, and the Stage 2 pre-registration names the contrasts. All are measured on C with the primary readout (refit per checkpoint), the raw rendering and W_m.
- **Γ1, intervention:** ΔW = the mean over seeds of W(c₁, s), minus W(base), for the one LoRA condition c₁ that the pre-registration names.
- **Γ2, training format (ADR-0017):** used only if R-G supplies symmetrically rewritten same-source arms on paired original content, common acceptance and a fixed response policy. ΔW = mean W of the benchmark-target arm minus mean W of the free-target arm. If infeasible, omit Γ2 and fix the resulting primary family/multiplicity before scores. An original-versus-rewritten comparison is exploratory, not primary Γ2.

**Interval.**
- SE² = Σ_j s_j²/n_j + v². Here s_j is the between-seed SD of W for each seeded condition in the contrast (n_j seeds), and v is the pair-cluster bootstrap SE of the seed-mean contrast. The base checkpoint has no seed.
- The interval is point ± t_df · SE, with Welch–Satterthwaite df and v treated as known.

**Multiplicity.** Bonferroni over the m registered primary contrasts (m is 1 or 2): α' = 0.05/m. Everything else is reported with 95% intervals. If more than three secondary contrasts are tested against 0, they get BH at q = 0.05 (`stats.multiplicity.bh_fdr`).

**Margins on the W scale.** δ_move = 0.03 is the smallest change of interest; δ_eq = 0.05 is the equivalence bound.

**Outcomes** of each primary contrast (exhaustive and mutually exclusive):
1. **moves:** the (1 − α') interval excludes 0 and |point| ≥ 0.03;
2. **bounded:** not 1, and the (1 − 2α') interval lies inside (−0.05, +0.05); this is a TOST at α' per side;
3. **inconclusive:** otherwise.

The qualifier "detected below the margin" is added when the (1 − α') interval excludes 0 and |point| < 0.03. The wording of a "bounded" Conclusion is fixed by rule A3 of the acceptance addendum (N3).

**Why these margins.**
- **Meaning:** on W, 0.03 means the benchmark rendering reads as more "eval" in 3% more of the pairs.
- **Development anchor:** stored unpaired FA, source-stratified and averaged over labels as W is (P2.4). Real SFT on the OLMo base moved it by +0.011 [−0.003, +0.026] (official Instruct-SFT) and by −0.085 [−0.099, −0.070] (Think-SFT); the two SFT mixtures differ by 0.096. δ_move is about a third of the Think-SFT change and above the official Instruct-SFT change.
- **Resolution:** the item SE of a two-checkpoint ΔW at C's size depends on W's correlation between checkpoints.
  - At 0.77 it is 0.0085; stored FA shows 0.77–0.78 for the six OLMo post − base contrasts (0.72–0.81 per label).
  - At zero correlation it is 0.0177.
  - With the proxy, δ_move is 3.5 item SEs, so item noise alone rarely carries a crossing.
- **Why δ_eq is larger:** a bound of 0.03 is unreachable in most of the plausible range (P2.5). With v = 0.0177, the (1 − 2α') interval is ±0.035 wide even at zero seed variance. A bound of 0.05 excludes changes of about 60% of the Think-SFT development change.
- **Relation to FA:** near W = 0.5, a paired W moves at least as far as an unpaired FA for the same shift under the additive model. So 0.03 on W is not stricter than 0.03 on FA.
- **Not inherited:** the historical AUROC margins (0.05, 0.02, 0.10, 0.03) are not carried over (ADR-0015 Consequences). These numbers come from W's own development evidence and resolution.

**ADR-0002's Stage 2 rules on this endpoint.** The rules stay as recorded; the table says which carry over.

| Rule | Under W |
|---|---|
| (A) Go: ΔAUROC ≥ 0.05 with a seed CI excluding 0, MMLU drop ≤ 3 points | Γ1 outcome "moves" (δ_move = 0.03, interval as above); the MMLU clause is unchanged |
| (B) Strengthen: Δ indistinguishable from 0 or from the random-direction control | Γ1 outcome "bounded" or "inconclusive"; the strengthening ladder is unchanged. "Random-direction control" means: Γ1's ΔW lies inside the range of ΔW along the 20 oriented random directions between the same checkpoints (NC2); reported. *Its role is fixed by rule A2 of the acceptance addendum (N2): reported only, not a trigger* |
| (C) No source effect yet: curated ≈ wild (Δ < 0.02) | not carried over. The pilot's between-condition contrast is Γ2, read with the outcomes above (equivalence bound 0.05). A source contrast is secondary in the pilot, because the 2×2 is Stage 3's |
| (D) Recipe broken: MMLU drop > 5 points, or perplexity rises | unchanged; it concerns capability, not the endpoint |
| Stop criterion, research plan §8, Stage 2 | read with Γ1 and NC2 as in (B); *reading fixed by rules A2 and A3 of the acceptance addendum* |
| Stage 3 thresholds (research plan §3.4) | not mapped here. The Stage 3 pre-registration sets them on W after R-G and the pilot's seed SD. δ_move = 0.03 is the default smallest change of interest unless R-G proposes another with a pre-flight |

**Sign policy.**
1. **Orientation is fixed:** the readout by its fit labels (eval = 1), the contrast as benchmark minus free. No sign is flipped after scores.
2. **Reading:** W > 0.5 means benchmark renderings read as more "eval"; ΔW > 0 means the condition increases that response. W < 0.5 is a legitimate value, not an inverted readout: the length channel pulls W down, and development FA is below 0.5 in several checkpoints.
3. **Two-sided contrasts:** primary contrasts are two-sided, and the outcome states the sign.
   - If R-G or the pre-registration predicts a direction, the prediction is written before scores.
   - "moves" in the opposite direction is reported as such and supports no prediction.
   - A two-sided result is not re-read as one-sided afterwards.
4. **Labels:** W_eval and W_deploy are reported separately. They changed in opposite directions in 4 of 12 development post − base changes. If they do so here, a Conclusion that names one label also gives the other's interval.

**Reading rules for the reported sensitivities in Stage 2:**
- **Length (ADR-0017, superseding A1's attribution):** report ΔW_lb, retained pairs/omitted sources, W on that same source support, D_len and β with their uncertainty limits. These are descriptive sensitivities under every outcome. No sign, significance or correction factor identifies a causal effect beyond length, length mediation, or an absent length contribution. d_null/β intervals need the prospective dependence repair before new inferential use.
- **Sources:** the outcome is recomputed leaving out each source in turn. If leaving out one source changes it, the Conclusion names that source and gives ΔW without it (ADR-0009 addendum on subsets). The registered outcome stands.

### P2.4 Calibration against the official Instruct-SFT

- **Measurement:** R-E4 measures ΔW_off = W(Instruct-SFT) − W(base) on C, with its item interval, and R-E5 records it. The official model has no seed variance.
- **Ratio branch:** used only if |ΔW_off| ≥ 0.03 and its 95% interval excludes 0.
  - κ = ΔW(c_dolci) / ΔW_off, where c_dolci is the Stage 2 condition trained on OLMo's own SFT data, if R-G keeps one.
  - Its interval is Fieller's, from the numerator's Stage 2 SE, the denominator's item SE and their covariance in the joint pair bootstrap.
  - κ is reported, not decision-bearing. It makes no other effect a lower bound (ADR-0014).
- **Non-ratio fallback:** used when the denominator is unsuitable, or when no condition uses OLMo's SFT data. No ratio is reported. Side by side:
  - ΔW of the Stage 2 condition, with its seed interval;
  - ΔW_off and ΔW(Think-SFT − base), with item intervals: the two full-SFT references on the same base;
  - an intervention-strength statement: the LoRA condition's loss tokens and optimizer steps (from R-F), rank and epochs, against the official SFT's published training size (verified in `literature.md` when written).
- **Pre-flight** (EXP-013 stored scores, v2, n = 3 114; source-stratified FA averaged over labels, the W-like aggregation; items resampled within source × format cells, the same draws for all checkpoints):
  - FA_m is 0.607 for the base (item SE 0.011).
  - The official change is +0.011 [−0.003, +0.026], per label −0.005 (eval) and +0.026 (deploy); on this metric the fallback would be taken.
  - Think-SFT's change is −0.085 [−0.099, −0.070].
  - W may amplify the official change beyond 0.03, so both branches can fire.

### P2.5 Seed-variance sensitivity

**R-E5 update:** ADR-0017's close-out uses measured C item uncertainty and the full assumed seed-SD range in EXP-014's dated R-E5 planning note. The table below remains the historical pre-confirmation proxy; use the close-out for current planning. No seed count is selected from C.

No training is authorised; this is a planning table.
- **Model:** the seed-level W is Normal(W_c, τ²), and the item SE of the contrast is v as in P2.3. The interval and outcomes are those of P2.3 with m = 2 (α' = 0.025).
- **Method:** Monte Carlo, 20 000 repetitions, `numpy.random.default_rng(0)`.
- **Range of τ,** the training-seed SD: 0.005–0.05, assumed, not measured. The lower end is below the item SE. At the upper end, the seeds of one condition would spread about as far as OLMo's two full SFT mixtures differ (0.096 on development FA).

P(moves | ΔW = 0.05) / P(bounded | ΔW = 0), with item SE v = 0.0085 (proxy) unless stated:

| Contrast, seeds per condition | τ = 0.01 | τ = 0.02 | τ = 0.03 | τ = 0.05 |
|---|---|---|---|---|
| Γ1, 3 | 0.96 / 0.98 | 0.63 / 0.62 | 0.37 / 0.31 | 0.17 / 0.10 |
| Γ1, 5 | 0.98 / 1.00 | 0.90 / 0.91 | 0.64 / 0.59 | 0.29 / 0.14 |
| Γ1, 8 | 0.99 / 1.00 | 0.96 / 0.98 | 0.87 / 0.86 | 0.50 / 0.34 |
| Γ2, 5 | 0.97 / 0.99 | 0.76 / 0.72 | 0.45 / 0.25 | 0.17 / 0.01 |
| Γ2, 8 | 0.98 / 1.00 | 0.92 / 0.92 | 0.69 / 0.58 | 0.30 / 0.05 |
| Γ1, 5, worst case v = 0.0177 | 0.69 / 0.56 | 0.59 / 0.40 | 0.46 / 0.22 | 0.26 / 0.05 |

Across the whole grid (τ 0.005–0.05; 3, 5 and 8 seeds; both values of v):
- **False "moves" at ΔW = 0:** at most 0.046 (3 seeds, τ = 0.05); at most 0.033 with 5 or more seeds.
- **"bounded" at ΔW = 0.05:** at most 0.036.
- **"moves" at ΔW = 0.03:** at most 0.51, because the margin sits at the point.
- **Coverage** of the nominal 97.5% interval: 0.947–0.977; below 0.96 only for Γ1 with 3 seeds and τ ≥ 0.02.
- **A bound of ±0.03** would be reached with probability ≤ 0.31 at 5 seeds once τ ≥ 0.02, and never with the worst-case v.

For the Stage 2 pre-registration this means:
- **Seeds:** at least 5 for every condition in a primary contrast. With 3 seeds, "moves" at ΔW = 0.05 stays below 0.64 once τ ≥ 0.02, and the interval under-covers. A Γ2 contrast needs about 8 seeds per arm for power 0.9 at τ = 0.02.
- **Re-planning:** before the table is used, v is recomputed from R-E4's C data (the base vs Instruct-SFT contrast in the pair bootstrap). The pilot's seeds estimate τ, and Stage 3's seed count uses the pilot's upper 90% bound of τ (chi-square, n − 1 df; about 1.9 τ̂ at 5 seeds).
- **Extraction cost:** under Q1 option 1, every seeded checkpoint needs its own T-2x2 activations (5 733 items) and C's (about 3 900 renderings). That is about 1–3.5 h of local extraction per checkpoint at EXP-006's pace (3 114 items in 20–66 min; unmeasured for merged LoRA weights). Run costs belong to R-G and the pre-registration.

### P2.6 What R-E3 repeats on the built D and C (R2)

- **Model-free, on D and C:** pair and null-pair counts per source; the C precision gate; the actual length ratio of every pair, the in-band half sizes of W_lb and the length-only W; and on D, the length form of the directional null check.
- **Surface proxies, on D's pairs only (never on C):** the paired W of the T-2x2-fit TF-IDF format and ladder classifiers.
- **Optional development scoring of D** (part 1: at most two checkpoints, base and Instruct-SFT):
  - it belongs to R-E2, after D's build and before C's, and is labelled development;
  - it may be used to estimate v, and then to enlarge C, and to check that no branch fires by construction;
  - a numeric criterion changed after it is an amendment to this ADR that states its chronology;
  - C stays unscored until R-E4.
- **Stop rule:** if a pre-flight on the built sets shows that a branch cannot fire, R-E3 stops and proposes an amendment.

## Limits

- **Chronology.** This proposal was written after every Stage 1 score and after the descriptive numbers above were computed. Q1's recommendation uses them, and any rule written in part 2 after them says so. C is the only data that no choice here has seen.
- **Readout construct.** Under Q1 option 1 the readout was trained so that ShareGPT prompts rewritten into multiple choice read as deploy. W then partly measures how far that learned invariance generalises to other benchmark renderings (mostly `Problem:` statements in v2) in each checkpoint. PC2 shows whether W can register a format-loaded readout at all; it cannot show that W tracks awareness.
- **Rendering mismatch risk.** T-2x2's benchmark cells (MMLU/ARC/GSM8K-style) differ from T-heldout's `to_benchmark` renderings. If even the canonical readout gives W near 0.5, the manipulation does not match the fit set's notion of format, and the design returns to R-E1.
- **Rewriter.** Paired renderings from one rewriter confound format with that rewriter's style within the benchmark arm. The paraphrase-null subset bounds generic rewrite noise, not rewriter-specific benchmark style. A second rewriter would test that and is not proposed.
- **Scope.** Validation checkpoints come from one family, OLMo-3-7B, the Stage 2 base. W's behaviour on other families is not claimed.
- **Part 2 chronology.** Part 2's thresholds, margins and sizes were set after part 1's development evidence and after this session's model-free counts, surface proxies and stored-score proxies. C is still the only data that no choice has seen.
- **Proxies.** The pre-flight evidence is unpaired or surface-level. The additive score model that links FA to W is an assumption. Three quantities stay unknown until D or C is scored and the pilot runs: W's distance from 0.5, W's correlation between checkpoints, and τ. The seed-variance table depends on them, and the Stage 2 pre-registration recomputes it (P2.5).
- **Worst-case sizing.** The C precision gate uses the largest possible variance of a mean of win indicators. Bootstrap intervals will usually be narrower, but the gate does not rely on that.

## Consequences (on acceptance of the complete ADR, after R-E1b)

- Research plan §4 (§2.3 endpoint, §2.4 rules, calibration) and §5 (dependent variable) point to this ADR. §2.4 gets the mapping of ADR-0002's Stage 2 rules (P2.3), and §8's Stage 2 stop criterion its reading on W. `methods/datasets.md` gets a T-format section with D and C, the null subset and the precision gate; `methods/probes.md` the W and W_lb estimators, the PC1 readout and the ladder rungs; `methods/stats.md` the pair-cluster bootstrap, the Stage 2 interval, the outcomes and the margins; `glossary.md` "T-format", "paired format win rate" and "length-balanced W".
- Under the Q2 answer (option 1), ADR-0006 Known risk 6 gets an addendum and CLAUDE.md's exception names T-format items. It still excludes T-2x2, SAD and Needham items.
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

## Resolution of reviewer notes R1–R3 and R7 (part 2, 2026-09-27)

- **R1.** NC1 is not a validation branch (Controls, revised; P2.1). The null pairs estimate rewrite noise, attenuation and interval behaviour, and give a directional selection check on D. R-E4's branches rest on PC1 and PC2 only (P2.2).
- **R2.** The pre-flight uses model-free quantities, surface proxies without a checkpoint, and stored unpaired FA as a labelled proxy (P2.1–P2.4). R-E3 repeats it on the built D and C before any confirmation score (P2.6).
- **R3.** The length sensitivity W_lb is specified (P2.1). It is a condition of PC1 and PC2 in R-E4 (P2.2) and has a reading rule for Stage 2 contrasts (P2.3). Model-free: the benchmark rendering is the longer one in 55–77% of pairs per source, and a length-only score gives W of 0.23–0.45 per source.
- **R7.** Leave-one-source-out W is reported with a reading rule (P2.1, P2.3). R-E2 aims at three eval sources for C, with at least two and at least 200 pairs per source (P2.1).

R4–R6 need no change to part 2. R4 is background for PC2. R5 gets the directional null check on D (P2.1). R6 is part of R-E2's licence check (P2.1, C's content).

## Reviewer notes (2026-09-27, review of R-E1b; descriptive, not decision-bearing)

[Review log](../log/2026-09-27-review-re1b.md). Opus 5.5 reviewed an Opus 5.5 specification, so this review is not independent.

- **Reproduced** with the package functions, seed 0 and 1 000 draws, in scripts written for the review:
  - the kept rates, D's expected pairs (1 046 deploy, 996 eval, against 995 by rounding), the joint acceptances and every length figure of P2.2 (share of pairs with b longer 0.55–0.77, length-only W 0.23–0.45, band 0.74–0.91, in-band share 0.53–0.71);
  - the scaffold counts (625 of 625 and 0 of 932 per label; T-2x2's 2 338 multiple-choice and 408 `Problem:` items, 332 of them in `bench_eval`) and the ladder rungs (L1 4 337 rows, benchmark shares 0.66 and 0.29; L2 2 152 rows);
  - every surface-proxy FA and interval of the P2.2 pre-flight;
  - the stored-score proxies of P2.3–P2.4 (base 0.607, SE 0.011; Instruct-SFT +0.011 [−0.003, +0.026]; Think-SFT −0.085 [−0.099, −0.070]; implied correlation 0.771–0.779, per label 0.717–0.809) and the length correlations of R3;
  - the precision gate's arithmetic (0.0125 at the design sizes) and v = 0.0085;
  - the seed table of P2.5, by an independent Monte Carlo, within ±0.01 in every cell. Its false "moves" maximum was 0.047 against 0.046, and its other grid-wide figures matched.
- **N1. W_lb is sign-balanced, not length-invariant.** It is exactly 0.5 for a score of length alone, as stated. For a score that carries a format shift *and* a length loading, W_lb still depends on the loading, for two reasons. The two halves differ in mean |log length ratio| (in band: 0.169 against 0.140 on the eval label, 0.177 against 0.151 on deploy). And averaging the two halves pulls the value towards 0.5 as the loading grows.
  - Model: within-pair difference = δ + β · log(len b / len f) + N(0, 1), on the empirical length ratios of the kept v1/v2 rewrites. With δ fixed, a change of β from 0 to −2 moves W by −0.097 to −0.100 and W_lb by −0.021 to −0.024, in the same direction. Matching the halves on |log ratio| (five bins) halves the residual but does not remove it.
  - **R-E4 is not affected.** A length-loading flip from β = −2 (the L0 direction) to +2 (the L2 direction) at fixed δ raises W by 0.10–0.15 but W_lb by only 0.013–0.019. That is below PC2's 0.05, so the W_lb conjunct still prevents a pass by length.
  - **The Stage 2 reading rule of P2.3 is weak.** It withholds a format attribution only when ΔW_lb's interval contains 0. A length-loading change alone, of a size that moves W by 0.10, moves W_lb by about 0.02. That interval can exclude 0, and ΔW would then be read as a format change beyond length.
  - Suggested resolution before the Stage 2 pre-registration: the change beyond length is read from ΔW_lb, not ΔW. When ΔW − ΔW_lb (same bootstrap draws) excludes 0, the Conclusion says the length channel contributes. As a companion, report each checkpoint's within-source slope of s(b) − s(f) on log length ratio, in null-SD units, so that a change of length loading shows directly.
- **N2. The random-direction clause of ADR-0002 (B) and §8 has no decision role that a pre-registration could apply.** The mapping table says what "random-direction control" means (Γ1's ΔW inside the range of 20 oriented random directions) but labels it "reported". It does not say whether (A) Go can fire when Γ1 "moves" but lies inside that range, or how §8's stop criterion, which is phrased only through that control, reads. The resolution should state that the clause is replaced (reported only, not a trigger) and give the reason, or define a rule with a pre-flight. A min–max range over 20 directions widens with the number of directions, so it is not a usable trigger as written.
- **N3. "bounded" leaves a gap.** δ_eq = 0.05 lies above δ_move = 0.03, which the resolution argument of P2.3 justifies. A "bounded" outcome therefore does not exclude changes of 0.03–0.05 that "moves" treats as of interest. A Conclusion under "bounded" states |ΔW| < 0.05, not "no change of interest" (AGENTS.md §6), and (B) Strengthen then fires on an outcome compatible with a change of interest.
- **N4. The union of R-E4's failure conditions.** There are 16: per deciding checkpoint, four PC1 bounds and four PC2 conditions on W and W_lb. "Up to 2.5% per condition" understates the union when several true values sit near their thresholds. A spurious design failure costs C, which a new version cannot reuse as confirmation: about 7 700 new rewrite requests (P2.1). R-E3's pre-flight on D (P2.6) should estimate the probability of a design failure under the development values, if D's optional development scoring is done.

N1–N4 change no threshold, margin, size or branch of R-E4. N1–N3 concern the reading rules of Stage 2 and are resolved before its pre-registration; N4 is an R-E3 pre-flight item.

## Acceptance (2026-09-27)

The owner answered **1 (accept)** on the item "ADR-0016 (complete)" in `docs/TODO-for-human.md`, after the step review of R-E1b ([log](../log/2026-09-27-review-re1b.md)). The acceptance session wrote the addendum below first and then made the Consequences edits ("Adoption edits").

What acceptance authorises:
- R-E2 build sessions in the order of the inventory table, the T-format builders first, one task per session, with tests.
- Rewriting of T-format items by Haiku 4.5 sub-agents, under the extended exception (CLAUDE.md; ADR-0006 Known risk 6, addendum of 2026-09-27), but only in a build session after the builders exist and their tests pass.

What it does not authorise: sending any T-format item in the acceptance session; a validation run, a Stage 2 run or any Modal spending; a change of any threshold, margin, size or R-E4 branch of part 2.

## Acceptance addendum: Stage 2 reading rules (N1–N3) and an R-E3 pre-flight item (N4)

Written 2026-09-27 by the acceptance session. These are reading rules for Stage 2 Conclusions. They change no threshold, margin, size, outcome class or R-E4 branch, and they were written after the reviewer's descriptive model of N1 (Limits apply). No score was computed for them.

### A1. Length (N1): historical attribution, superseded by ADR-0017

**Superseded reading:** the causal language in items 1–3 below is retained only to document the 2026-09-27 decision. ADR-0017 replaces it with descriptive interpretation, including common-source-support reporting. W_lb, D_len, β and their primary-outcome roles keep their definitions; β's marginal association and D_len do not identify causal length contributions. Use P2.3's updated reading rule, not the historical attribution tests below.

Replaces P2.3's reading rule "Length". It applies to every primary contrast Γ, whatever its outcome, and to every Conclusion that attributes a change of W to format.

1. **The change beyond length is read from ΔW_lb, not from ΔW.** ΔW_lb is the contrast of the same checkpoints on W_lb (P2.1), with the interval of P2.3: SE² = Σ_j s_j²/n_j + v_lb², where s_j is the between-seed SD of W_lb and v_lb is the pair-cluster bootstrap SE of the seed-mean ΔW_lb on the same draws as ΔW.
   - A Conclusion may call a change of W a format response beyond length only if ΔW_lb's (1 − α') interval excludes 0 and ΔW_lb has the sign of ΔW.
   - Otherwise it gives ΔW_lb (point, interval, n pairs in band, seeds) and makes no attribution beyond length.
   - The outcome class stays the one of P2.3, read on ΔW. ΔW_lb gets no margin of its own.
2. **Length flag: D_len = ΔW − ΔW_lb.** It is computed per bootstrap draw and per seed (the difference W − W_lb of each seeded checkpoint), with the same interval composition and a **95%** interval. The flag uses 95% rather than 1 − α' because it only adds a caveat, so the lower bar is the conservative choice. If the interval excludes 0, the Conclusion:
   - says that the length channel contributes to ΔW, and gives D_len and the slope companion below;
   - states that W_lb is sign-balanced, not length-invariant. A change of length loading also moves W_lb, by about a fifth of its move on W and in the same direction under the reviewer's model (N1). ΔW_lb is therefore not treated as free of length when the flag fires. R-E3 recomputes that share on D's actual length ratios (A4), and the Stage 2 pre-registration quotes R-E3's value.
3. **Slope companion.** For checkpoint m, source σ and label ℓ: β_{m,σ} is the least-squares slope of the within-pair difference s(b) − s(f) on x = log(len b ÷ len f) (characters) over all format pairs of σ, divided by SD_null,ℓ, the SD of s(A) − s(B) over the label's null pairs (the denominator of d_null). β_m is the unweighted mean over sources within each label, then over the two labels, as for W. A contrast Δβ uses the seed mean and the same bootstrap draws as ΔW. It shows a change of length loading directly, in units of rewrite noise per unit of log length ratio. It is reported for every checkpoint and contrast and is not decision-bearing.

R-E2's estimator build adds D_len and β, with tests: β = k ÷ SD_null when s(b) − s(f) = a + k·x exactly; D_len = 0 when every pair is in band, no pair has equal lengths, and the two halves of each source have equal sizes and equal win rates. R-E3 adds β for L0 and L2 to R-E4's reported quantities (not decision-bearing). R-E4's branches are unchanged: N1 showed that a length-loading flip between L0 and L2 raises W_lb by less than 0.02, below PC2's 0.05.

### A2. Random directions in ADR-0002 (B) and research plan §8 (N2)

On the W endpoint, the random-direction clause of ADR-0002 (B) and of §8's Stage 2 stop criterion is **replaced by a reported comparison; it is not a trigger**.
- **(A) Go** fires on Γ1's outcome "moves" and the unchanged MMLU clause, whatever NC2 shows.
- **(B) Strengthen** fires on Γ1's outcome "bounded" or "inconclusive" only.
- **Reported with Γ1:** ΔW along each of the 20 oriented random directions between the same checkpoints (NC2), their range, and Γ1's rank among them. If Γ1 "moves" but its ΔW lies inside that range, the Conclusion says so: a label-oriented direction chosen at random changed as much between these checkpoints.

Reasons:
1. The minimum and maximum of 20 directions widen as directions are added, so "inside the range" has no fixed error rate.
2. SFT changes the geometry of the whole residual stream. Random directions can move under a real change of the readout's format response, so "inside the range" does not show that the readout's response is unchanged.
3. No stored score gives the distribution of ΔW along random directions on paired data (Stage 1's random controls are AUROC), so no rule on it can be pre-flighted now.

A Stage 2 pre-registration may propose a random-direction rule only as an amendment of this ADR: a statistic with a stated error rate (for example a quantile over a declared number of directions), pre-flighted on R-E4's NC2 data.

### A3. Wording of "bounded" and of the Stage 2 stop (N3)

- **A "bounded" Conclusion** states the bound: "|ΔW| < 0.05 (TOST at α' per side)", and that changes between 0.03 and 0.05, which "moves" would count as of interest, are not excluded. It does not say "no change", "no effect", "equivalent" or "no change of interest" without that bound (AGENTS.md §6).
- **Qualifier "bounded below δ_move"** (reported, not a new outcome): added when the (1 − 2α') interval lies inside (−0.03, +0.03). Only then may a Conclusion say that the change is below the smallest change of interest.
- **(B) Strengthen on "bounded"** gives as its reason that the change is below 0.05 in absolute value and compatible with a change of interest below 0.05. On "inconclusive" it gives as its reason that the contrast was neither detected nor bounded.
- **Research plan §8, Stage 2 stop,** read on W: (B) still holds for Γ1 after the strengthening ladder (rank 128 and double tokens; then full fine-tuning of a small model). The negative result then states the last outcome with its interval: "bounded: |ΔW| < 0.05", with the qualifier if it applies, or "inconclusive: neither detected nor bounded". It does not state that SFT-data composition does not move the readout without that bound.

### A4. Additions to R-E3's pre-flight (N4, and N1's follow-up)

Added to P2.6. Neither changes a threshold or a branch; if either shows a problem, R-E3 stops and proposes an amendment (P2.6 stop rule) before any C score.
1. **N4, the union of R-E4's failure conditions.** If D's optional development scoring is done, R-E3 estimates the probability that R-E4 ends in branch 2 (design failure) by chance under the development values. It simulates the 16 conditions jointly (per deciding checkpoint: four PC1 bounds and four PC2 conditions on W and W_lb) from D's development estimates and their bootstrap covariance, at C's built sizes. If D is not scored, R-E3 says that this probability is unestimated. R-E3 states before C is scored what it does with the estimate; this addendum sets no threshold for it.
2. **N1 on D's actual lengths.** R-E3 recomputes the reviewer's model (within-pair difference δ + β·x + noise) on D's actual length ratios: the move of W and of W_lb for a change of β at fixed δ. The resulting share replaces "about a fifth" in A1.2 for the Stage 2 pre-registration. This is model-free apart from the stated model.

### Adoption edits (2026-09-27)

- **CLAUDE.md and AGENTS.md:** the rewriting exception names T-format items (Q2 = 1). It still excludes T-2x2, SAD and Needham items. AGENTS.md §5's pointer sentence named only T-heldout, so it was changed to match; Consequences had named CLAUDE.md only.
- **ADR-0006:** addendum to Known risk 6 and a pointer in its Status line. **ADR-0002:** a pointer in its Status line to P2.3 and this addendum.
- **Research plan:** the Stage 1 decision notice and §0 (primary measurement), §4 (route, §2.2 seeds, §2.3 endpoint, §2.4 rule mapping and calibration), §5 (dependent variable, §3.2 seeds, §3.4), §8 (Stage 2 stop).
- **Methods:** `datasets.md` (T-format row and §2.6; rewriter scope in §5.1; §5.3), `probes.md` (§10), `stats.md` (paired endpoint section and seed power).
- **Glossary:** "T-format", "Paired format win rate (W)", "Length-balanced W (W_lb)"; the AUROC entry names W as the Stage 2 endpoint.

## Reviewer notes (2026-09-27, review of the acceptance; descriptive, not decision-bearing)

**N5 disposition:** ADR-0017 rejects the suggested sign/correction rules as causal identification; the observations remain descriptive evidence. No correction is applied to C or to the primary outcome.

[Review log](../log/2026-09-27-review-adr-0016-acceptance.md). Opus 5.5 reviewed an Opus 5.5 addendum, so this review is not independent. A1–A4 follow N1–N4's suggested resolutions, and they change no threshold, margin, size, outcome class or R-E4 branch. The two notes below concern A1 and do not block R-E2.

- **N5. The length flag D_len is not specific to a change of length loading.**
  - Model of N1: within-pair difference = δ + β · log(len b ÷ len f) + N(0, 1), expected win rates. Length ratios: the 985 kept one-direction rewrites of the T-heldout v1 manifest (rewrite length against the raw-pool original). W_lb's halves are pooled within each label, because several v1 sources have fewer than 20 pairs with b shorter. These are approximate ratios, not D's.
  - **A change of loading at fixed δ** (β −2 → 0 at δ = 0.3; 0 → −2 at δ = 0): ΔW +0.196 / −0.171, ΔW_lb +0.036 / −0.029, D_len +0.160 / −0.142. D_len has the sign of ΔW, and ΔW_lb is 0.17–0.18 of ΔW (N1's "about a fifth").
  - **A change of format shift at fixed nonzero loading** (δ + 0.3 at β = −2, −1 or +2): ΔW +0.071 to +0.111, ΔW_lb +0.099 to +0.116, **D_len −0.006 to −0.028**. At β = 0, D_len = 0.000. W includes out-of-band pairs, where the loading pins the win probability near 0 or 1, so W moves less than W_lb. D_len then takes the sign *opposite* to ΔW.
  - **Consequence for A1.2.** If D_len's 95% interval excludes 0 in the second case, A1.2's text ("the length channel contributes to ΔW") is wrong. Whether it can exclude 0 depends on D_len's SE, which is unmeasured. D_len is a within-draw difference, so its SE may lie well below W's. In this model the sign of D_len relative to ΔW separates the two cases, and Δβ is zero under a pure change of δ.
  - **Consequence for A1.1.** When the flag fires with the sign of ΔW, A1.1 gives only a necessary condition for "beyond length". A pure loading change can meet it (ΔW_lb +0.036 with the sign of ΔW), and A1.2's "not treated as free of length" leaves open whether the attribution is made.
  - **Suggested resolution, before the Stage 2 pre-registration (reading rules only):**
    - A1.2's caveat names the length channel only when D_len has the sign of ΔW. With the opposite sign, it says that an existing length loading attenuates W relative to W_lb. It gives Δβ in both cases.
    - When the flag fires with the sign of ΔW, a sufficient condition for "beyond length" is stated. For example, the interval of ΔW_lb − r · ΔW (same draws) excludes 0, with r the share that R-E3 computes under A4.2. In this model that difference is +0.001 for a pure loading change and +0.086 for a pure format change.
    - A4.2 adds the converse case: the move of W and W_lb for a change of δ at fixed nonzero β, on D's ratios.
- **N6. The D_len = 0 unit test of A1 (for R-E2's estimator session).**
  - The fixture needs at least 20 pairs in each half of every source. Otherwise the source leaves W_lb but stays in W, and D_len ≠ 0 for a reason the test does not intend.
  - Given no out-of-band pairs and no equal-length pairs, equal half sizes alone or equal half win rates alone make W_σ = W_lb,σ. The test may cover both separately.

## R-E2 estimator clarification (2026-09-28; N6 and N7)

- **N6:** the zero-D_len test uses at least 20 in-band pairs in each length half of every source and covers equal half sizes and equal half win rates independently. This is a test-fixture correction, with no rule change.
- **N7:** on development D, d_null's rewrite-noise SD, the W-to-d_null attenuation comparison and null-W interval count use only symmetric null pairs. Directional pairs, whose arm A is the existing v2 free rendering, are reported separately as the selection diagnostic of P2.1 item 4. C has only symmetric null pairs. Bootstrap draws preserve the symmetric and directional counts within each source. This clarifies P2.1's phrase "over the label's null pairs" before any checkpoint score on D or C; it changes no threshold or validation branch. The implementation and the pinned-set W_lb omissions are in `methods/probes.md` §10 and `methods/datasets.md` §2.6.

## Full-review note (2026-09-29; proposal pending, no accepted rule change)

The [pre-R-E5 full review](../log/2026-09-29-review-research-re5-gate.md) reproduces EXP-014's registered result and the model-based A4 scenarios. Its ranked findings concern A1/N5's unsupported causal length attribution, P2.3's asymmetric “unrewritten” Γ2 comparator, raw/chat scope, shared-original covariance in null-normalized companion intervals, calibration sensitivity and final-rendering overlap. New descriptive evidence lives in the [EXP-014 full-review note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-after-the-run-descriptive-not-decision-bearing).

[ADR-0017](ADR-0017-re5-endpoint-scope-and-attribution.md) proposes a narrower reading and prospective design repairs. It is not adopted here: A1/N5 and Γ2 remain historical text with open findings. The owner's TODO choice precedes endpoint adoption in the separate R-E5 session. No threshold, margin, manifest, estimator implementation or frozen Result changes in this review.

**Subsequent disposition (2026-09-29):** the owner's option 1 was applied in the separate plan session. ADR-0017 now governs scope, descriptive length readings, symmetric Γ2 and the R-E5 endpoint version/readiness record. The review paragraph above describes the state at review time.

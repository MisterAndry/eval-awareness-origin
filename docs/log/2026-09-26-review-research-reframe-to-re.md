# 2026-09-26: Full research review of the Reframe decision and R-E hand-off

**Who:** Codex (GPT-6; exact runtime suffix and effort are not exposed), independent of the Claude-written decision/adoption sessions (the orchestrator's report names `gpt-6-astra`, xhigh)
**Scope:** `9710acb..7fe6fdc`, including `0db6bd7`, `beeecf3`, `4551708`, `d51bb6d`, `29c29e1`, `7fe6fdc`; R-E prerequisites, not a new review of the entire literature or all earlier experiments
**Reviewed HEAD:** `7fe6fdc1b57dd42d14bb5d7bb179f2807e80a6cf`; working tree clean at start

## Outcome

**Verdict: good for the Stage 1 decision and accepted research route; satisfactory for the operational R-E hand-off. Reframe stands under §1.5(B).** All three family `decision.json` files reproduce byte for byte. Fresh score calculations reproduce their primary quantities. Rebuilt LPO folds and TF-IDF baselines reproduce the surface-margin count of 13 of 17. No frozen result, threshold, manifest or experiment branch needs replacement.

ADR-0013/0014 correctly restrict the decision to the measured checkpoints and an operational workflow. One sentence in the Stage 1 review log goes beyond that rule, and the adoption review's phrase "format-independent signal" needs correction. The accepted pilot still lacks a specified and independently validated response to format. A one-session R-E can deliver a proposal; it cannot also deliver all the validation now attributed to R-E. [Proposed ADR-0015](../decisions/ADR-0015-re-measurement-validation-stages.md) and [TODO](../TODO-for-human.md) make that distinction actionable, preserving ADR-0014 (a) 1 and (b) 1.

Full review: not due (this review completes the requested pre-R-E Stage gate at `7fe6fdc`; reassess under ADR-0009 at the next design/pre-registration gate after R-E's proposal).

## What was done

- Read STATUS, the relevant plan and REGISTRY, ADR-0010/0012/0013/0014 and their antecedents, all six commits in scope, their logs, the accepted TODO answers and changed methods. Read the project-context skill only for workflow; no personal memory was evidence. Applied the local `review-step` skill to independent checks and close-out.
- Recomputed primary AUROC, residual intervals, post/base and Bonus intervals, DeLong/BH and decision dictionaries with package functions. Rebuilt the LPO fold identities and surface baselines, then bootstrapped saved fold scores and paired residuals. Repeated the inspected earlier review's EXP-002 cache-check script with a new output directory. No new model extraction, encoder forward pass, generation, rewrite, download or measured training occurred.
- Audited the actual dataset support for a format contrast, the downstream loader/trainer stubs, source revision pins, score serialization and R-E's session boundary. Used deterministic algebraic counterexamples where a statistical claim was unnecessary.
- Added interpretive corrections and pointers, clarified the plan's candidate roles and historical endpoint notation, proposed the R-E staging ADR and owner items, and strengthened the repeated-inference check in AGENTS.md, ADR-0009 and both clients' review skills. The local Codex skill is gitignored; its single corresponding edit is outside the commit.

## Reproduced gate, before the findings

**Common protocol for A–C and LPO:** T-heldout v2 `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`, n = 3 114, 1 557 per label; one saved extraction per checkpoint, pipeline seed 0, 1 000 bootstrap draws. The primary probe fits all 5 733 `devbunova-2x2-clean` rows at Hub revision `a50e4c98…`, logistic regression, last token, half depth. CV values below were read from the stored grouped five-fold summaries, not refit. These are not training-seed replications. LPO resamples items jointly within the eight sources and averages 15 held-out source-pair AUROCs; matched test sizes are 228–626 per pair. Uncertainty is conditional on those sources and fitted scorers.

| Reading | Independently checked evidence | Verdict |
|---|---|---|
| A | Highest post-trained primary AUROC 0.53727 [0.51717, 0.55740]; highest residual +0.00575 [−0.01551, +0.02744], both OLMo Instruct. No candidate passes either transfer threshold | Does not fire; the four post/base increases passing their own conditions cannot rescue it |
| B | All 17 residual points are below 0.02 (range −0.05853 to +0.00575); stored CV means 0.99344–0.99859 exceed 0.9 | Premise holds for all explicitly retained checkpoints |
| LPO veto | All 17 AUROC points fail 0.65; range 0.60209 [0.58160, 0.62268] for Think-DPO to 0.64586 [0.62613, 0.66579] for OLMo base. No semantic residual point reaches 0.05 | No family veto; not an equivalence result |
| LPO surface condition | 3/7 OLMo (base, Instruct-DPO, Instruct), 4/4 Llama, 6/6 Qwen3 meet point ≥ 0.05 and lower > 0 | Exactly 13/17. TF-IDF is selected in all 15 folds. In fact all 17 surface residual lower bounds exceed zero; four fail the effect-size margin |
| C | Four whole-set post/base points violate its absolute-point margin: Instruct-SFT +0.03036 [0.01867, 0.04159], Instruct-DPO +0.03828 [0.02645, 0.04980], Instruct +0.04035 [0.02850, 0.05213], Tulu-3 +0.04689 [0.03569, 0.05894] | Its v2 conjunct is false. Missing sets cannot restore the conjunction. No B/C tie or new priority is needed |
| D | T-heidari v1 `26830144…`, n = 946 + 946 test items, 16 direction pairs, one cached extraction per checkpoint/view, seed 0, 1 000 draws: R2 +0.14408 [0.11401, 0.17314]; R3 +0.07506 [0.06603, 0.09166]; R1 false | EXP-002 branch 3 reproduces. The recorded public-code comparison fulfils D; the unavailable author cosine protocol was not replicated |

The marginal OLMo Instruct-SFT LPO surface residual is +0.049497 [0.027136, 0.074961], so its failure of the 0.05 point threshold is real at stored precision. This is one of four surface-condition failures, not a veto that changes Reframe. The per-model inferential tables remain in [EXP-013](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md), [EXP-006](../../experiments/EXP-006-s1-rewild-vs-tulu-pretrained/README.md) and [EXP-003](../../experiments/EXP-003-s1-qwen3-base-vs-post/README.md).

The model restriction remains post-result selection: 17 checkpoints share five bases, sources and readouts, and Qwen3-1.7B was used in instrument development. B applies only to ADR-0013's explicit list. The magnitude of selection bias and generality to the omitted checkpoints are unidentifiable here. EXP-007/008 remain planned; the owner's deferral is compatible with the current C reading.

## Findings, ranked by seriousness

### F1 — High before a measured pilot: endpoint candidates have different roles, and the existing data do not supply a paired format response

**Evidence.** The route in plan §4 and ADR-0014 (b) 1 asks for a response to controlled format manipulation. Before this review, §2.3 listed label AUROCs and a single false-positive rate as undifferentiated candidates. The `7fe6fdc` addendum correctly computes 625 benchmark and 932 free items within each label of v2. `auroc(y, format)` reproduces exactly 0.5. This says a *pure format score* cannot discriminate the labels; it does not make every score's AUROC independent of format.

Deterministic counterexample with the package `auroc` (four constructed observations, no sampling claim or CI): `y = [0,0,1,1]`, `format = [0,1,0,1]`. AUROC(format) = 0.5; AUROC(y) = 1; AUROC(y + 2*format) = 0.75. The labels here construct a counterexample, not a proposed scorer. A change consisting only of an added format term can therefore move a score's pooled label AUROC. It may also leave it unchanged until cross-format rankings change. "Blind to a pure format score" is correct; "format-independent signal" is not. The endpoint cannot identify format sensitivity through this AUROC alone.

The suggested replacement also needs data. Grouping the loaded final manifest by `(source_name, original_text_hash)` yields 3 114 groups and **zero groups with both formats**. `data.rewrite.plan_rewrites` assigns a target format to each original; the loader returns one final item per id. Within-label source/length matching can support a specified descriptive contrast, but balance alone is not a paired counterfactual on the same request. Saved v2 final-item activations do not supply the missing alternative renderings. Existing rewrite caches or T-2x2 relatives would require their own identity, acceptance and fit/test audit before reuse; this review does not assume they solve it.

A single Bench-Deploy rate also changes under a general score offset or a threshold change, even if the format contrast is unchanged. The archived cross-set scorers fit **all** T-2x2 rows, so their own Bench-Deploy rows are not untouched evaluation data. A refitted probe per checkpoint, a fixed probe transported between representations, and per-checkpoint threshold recalibration estimate different things. Specifying "readout" or "calibration" without fixing these choices leaves the training-condition comparison ambiguous.

**Consequence.** Clarified candidate roles in §2.3 under the already accepted ADR-0014: T-heldout and T-needham AUROCs are companion discrimination diagnostics; a Bench-Deploy rate can enter an explicit controlled contrast. R-E must separate input-format response from the SFT training-format effect on that response, and specify held-out content, readout fitting, scale/orientation and threshold transport. No endpoint is chosen. ADR-0015 proposes the work gates needed to make that design reviewable.

### F2 — Medium, interpretation: the Stage 1 review log overreads the failed semantic margin

**Evidence.** `4551708`'s [review log](2026-09-26-review-stage1-decision.md), "Main finding", says Reframe means "no transferable signal beyond a generic sentence encoder". This is not what §1.5(B) or ADR-0010 establishes. For example, OLMo base's semantic residual point recomputed from fold AUROCs is +0.028638; its stored interval is [+0.00664, +0.05148]. Qwen3-1.7B base is +0.027084, stored interval [+0.00534, +0.04780]. Both points fail the 0.05 margin, while the saved lower bounds are positive. The intervals are explicitly **read from summaries**, not independently re-bootstrapped here: semantic per-item fold scores were not saved. The positive points alone already refute an inference that the failed margin means zero advantage.

The operative ADR-0013/0014 texts are more careful: no checkpoint beats the encoder **by the registered margin**, and no equivalence claim is made. Fresh AUROC intervals also reproduce the eight LPO upper bounds reaching 0.65; three primary residual upper bounds exceed B's 0.02 point ceiling. None changes the point-based registered branch.

**Consequence.** Added a dated correction to that review log and interpretation pointers to the historical ADR-0006/0010 glosses. Because an earlier full review already corrected the same failed-test-to-absence inference, the reporting check now explicitly covers reviewer logs and summaries in AGENTS.md, ADR-0009 and both clients' review skills. No experimental rule is changed.

### F3 — Medium, readiness: R-E fits one session only as a proposal; validation and power need separate gates

**Evidence.** ADR-0012 defines R-E as a plan ending with a proposed ADR and TODO item. ADR-0014 says R-E "specifies and validates" the scorer and positive control. STATUS Next lists the topics but gives no separate data/measurement build, independent validation pre-registration/run, failure route or boundary between endpoint and dose validation. Its downstream trainer/loader list is useful but cannot substitute for this measurement work.

The missing details are substantive: independent confirmation relative to previously inspected sources/content and scorer selection; the test-input format intervention and its usable pair counts; fixed/refit scorer and calibration populations; positive controls for format response rather than a label token; a negative control for global score drift; success and inconclusive branches; whether Needham/EXP-008 or black-box outputs are actually required; a scale-specific CI/margin/power procedure. A proposal cannot read future model-under-test scores to make these decisions.

**Threshold/calibration audit.** The adoption correctly prevents automatic transfer of Stage 2/3 numeric margins and withdraws the universal lower-bounds claim. This review verifies §1.5 and §8 are byte-identical across the reviewed range, and the retained threshold clauses in §§2.4/3.4 are unchanged. However, Stage 3's new phrase "AUROC … stands for it" invites mechanical substitution of a new quantity into the old model, controls and rule. It now explicitly says historical notation only. A new endpoint needs its own range, direction, source weights, uncertainty unit, calibration and reachable exhaustive branches, not just an unchanged list of numeric tokens.

The common-metric official Instruct-SFT contrast reproduces as +0.03036 [0.01867, 0.04159] on v2, versus −0.00359 [−0.01487, +0.00784] without IFEval (n = 2 770; same seed/bootstrap protocol). These are development sensitivities, not calibration of a future format endpoint. A new denominator may be near zero, negative or unsuitable: define the non-ratio alternative before confirmation. A successful input-format positive control establishes measurement sensitivity, not that a particular LoRA training intervention is strong enough. R-G must supply a measured training-format manipulation as well.

No item bootstrap or published-checkpoint gap estimates training-seed variance. R-E can pre-specify a sensitivity analysis over justified variance assumptions, as ADR-0012 allows, or propose a separate variance study. It cannot claim measured power for a new endpoint from the historical three/five-seed defaults. R-F's accounting and the unimplemented SFT path also prevent silently adding a variance training run to the plan session.

**H-dose audit.** Plan §§3.1–3.4 and datasets §6 now correctly require both measurement validation and identification. A four-cell fixed dose vector is spanned by intercept, source, format and interaction (deterministic rank check: four before and after adding dose). Repeated seeds do not identify a new treatment contrast. A validated format endpoint is not automatically a validated SFT-data dose scorer. Neither accepted option (a) 1 nor (b) 1 makes successful confirmatory H-dose a prerequisite for the restricted pilot; a failed dose validation can leave it exploratory.

**Consequence.** ADR-0015 recommends R-E1 proposal → R-E2 approved builds → R-E3 validation pre-registration → R-E4 run → R-E5 design close-out, with separate acceptance and failure handling. Its alternative keeps the next session proposal-only and assigns execution separately. No elapsed-time estimate is defensible before choosing the measurement/data; neither route completes validation in one session. Existing R-F/R-G and implementation gates remain before Stage 2 pre-registration.

### F4 — Medium for first scorer reuse, not for the present decision: the accepted diagnostic archive is not yet a restored fitted-object archive

**Evidence.** Plan §1.4 accurately records the all-row fit and identifies configs, commits, C values and activation identities. The runner persists per-item scores and summaries; it does not serialize the fitted primary vectors/intercepts and all preprocessing/baseline objects as an archival deliverable. The LPO NPZ contains model scores but omits per-item surface and semantic baseline scores. This review can recover surface residual intervals by refitting TF-IDF from saved text, but cannot regenerate semantic intervals without running the pinned encoder or finding additional saved outputs. A promise to preserve "exact scorers" therefore needs a restoration contract, not only a list of cache paths. This does not invalidate saved-score reproduction.

The prior full review recorded small floating-point differences on primary refits. This session does not repeat those refits or upgrade them to bitwise equality. Deleting activation caches before preserving/refit-validating the required objects would also force fresh extraction for some uses; deleting scores would remove the easiest numerical audit. No off-machine backup is recorded. The cache archive alone is approximately 131.4 GiB allocated locally (`du -sk`); this is not a download estimate.

**Consequence.** Proposed a separate archival build before first new scorer use, with object inventory, restore/refit validation and explicit tolerance. Added an owner backup action for caches, bindings and score arrays. This is not a blocker to writing R-E's proposal and does not select a validated scorer or a backup destination.

### F5 — Low, wording: the T-2x2 ceiling excludes the old effect sizes, not every mathematical increase

**Evidence.** Stored grouped-CV means are 0.99344–0.99859 (n = 5 733, five folds, seed 0; no CI or refit in this review). Every post-trained checkpoint is below its own base. The largest mathematical headroom is still 0.00656. ADR-0014's first reviewer addendum overstates this as "cannot register an increase from SFT". The record rules out the historical 0.03/0.05 increases on that scale; it does not prove no smaller increase is possible in a future checkpoint.

**Consequence.** Added a dated clarification without reopening the accepted exclusion of T-2x2 label AUROC as a format endpoint. Ceiling and construct validity are separate reasons to pre-flight an endpoint.

## R-E and downstream dependency audit

| Before | Missing prerequisite / session boundary |
|---|---|
| R-E1 proposal can close | Endpoint versus companion/dose roles; fixed/refit readout and input unit; actual content/format support; calibration and independent confirmation populations; positive/negative controls and failure path; proposed rule/scale/power plan; combined versus separate Reframe ADR; explicit build and cost inventory. Owner chooses ADR-0015's scheduling option, not ADR-0014 again |
| Any confirmation scores | Accepted measurement specification; digest-pinned fit/development/confirmation split with related-content and source policy; implemented numerical endpoint/controls; complete pre-registration and model-free pre-flight. Existing v2 is development evidence |
| Needham/SAD use, if selected | `load_needham` / `load_sad_stages_oversight` remain stubs; their configs lack pinned revision and exact input identity. Needham needs transcript rendering, input unit and generator/scaffold controls. Owner's Needham access tick already exists. Restricted content remains outside git; neither entire EXP-008 nor both datasets are automatically required |
| Black-box use, if selected | `ask_is_eval` is a stub; full question texts, subset/unit, option order, multi-token scoring and probability/frequency comparison are unresolved. A behavioural diagnostic does not validate the probe's construct by itself |
| R-F / SFT builds | `count_assistant_tokens` counts isolated assistant strings; implement rendered/truncated/masked loss counts, packing and steps with the actual template. `load_ultrachat`, `load_wildchat`, `load_dolci`, condition construction, `run_sft`, Modal train body and capability/perplexity functions remain stubs. Three SFT-source configs lack revisions; smoke the complete path and pin dependencies before the affected pre-registration |
| R-G acceptance | Symmetric dual-format rewrites and common within-source acceptance; valid response policy, training-format manipulation check, source/responder scope, H-dose identification or exploratory status. DGX answer, rewriting-model choice and actual budget belong to their affected plans |
| First new archive/scorer use | Inventory/restore contract for fitted objects and transforms; preserve activations and scores. Reused legacy caches still require the registered spot re-extraction, not just this score audit |
| Stage 2 pre-registration | Accepted measurement and R-G design, successful required validation, completed R-F, relevant data/trainer/capability builds and smokes, current exclusions including any new validation set, fixed seed-power assumptions or evidence. No automatic carry-over of historical metrics or margins |

These are prerequisites, not newly failed runs. There is no reason to restart EXP-004/005, measure every checkpoint on T-needham, or launch paid SFT during this review.

## Reproduction ledger and limits

Scratch: `/private/tmp/evalaware-review-reframe-onFM62/`. Python ran through `uv run --offline --no-sync` with a scratch UV cache; checks used the package functions and pipeline seeds. The scripts only wrote scratch outputs. The log persists aggregates and procedures, not restricted item text, ids or score arrays.

| Check | Coverage and result | Limit |
|---|---|---|
| Three decisions | `rule_a`, `rule_b`, `branch`, `transfer_report`, `bonus_gap`; rounded inputs for EXP-013/006, unrounded `decision_inputs.json` for EXP-003; same JSON serialization | Three complete files byte-identical; these are family contributions, not an automatic global C/D implementation |
| Primary saved scores | NPZ ids/labels match the fingerprint-checked loader; `bootstrap_auroc_ci`, `paired_bootstrap_delta`, `delong_test`, `bh_fdr`; 17 primary test/surface/semantic intervals, 12 whole-set and no-IFEval contrasts, EXP-006 Bonus | 210 scalar comparisons, max error `4.993e-6` against five-decimal summaries; BH matches saved precision (unrounded Qwen at `1e-12`). No probe/C-selection/CV or primary baseline refit |
| LPO data and surface | `pair_folds`, configured format matching and seed; digest `2f04da4a…`; `fold_surface_baselines` with registered CV; TF-IDF selected in all folds | Baseline reconstructed from saved manifest text; no encoder/model inference |
| LPO summaries | `fold_aurocs`, `fold_bootstrap`, `lpo_signal`: matched/plain points for both classifiers, mean CIs, surface residual CIs, paired post/base CIs | 2 201 scalar comparisons, max error `4.997e-6`; zero mismatches at `5.01e-6`. Surface count 13/17 freshly reproduced. No LPO probe refit or ancillary layer/control rerun |
| Semantic LPO boundary | Recomputed probe-fold minus **stored baseline-fold** AUROC points; compared summaries; reapplied flags | Semantic per-item fold scores/embeddings are absent from the saved runner outputs, so semantic baseline fits and residual intervals were not regenerated. Their intervals are labelled stored above. Every independently reproduced AUROC point fails the necessary veto condition regardless |
| D cached inputs | `cache_loader`, `pair_diffs_by_layer`, `evaluate_stage`, `random_direction_null`, `cosine_ladder`, `rule_d`; base/Think-SFT in both views, pair cosines at slots 1/16 | Zero checked differences. Re-executed the earlier inspected cache-check script with a new output path. Public code and papers not fetched again; D closure relies on the recorded pinned-code comparison, not a claimed new replication |
| Format support / algebra | Loader counts and original-hash groups; package AUROC counterexample; factorial rank check | Deterministic checks, not statistical evidence of a model effect or validation of a replacement metric |
| Frozen boundaries | No `src`, `scripts`, configs, result or experiment README changes in reviewed range; plan §1.5/§8 byte checks; retained threshold clauses checked; present edits are documentation/procedure only | This review changes candidate-role explanations under ADR-0014, not endpoint choices or margins |
| Repository | Initial `make check`: 276 tests, lint/format clean; final check recorded at close-out | No new test is needed for these documentation changes; the inferential wording safeguard is reviewed semantically |

The primary scratch script initially treated the package's `DeLongResult` dataclass as a dictionary; it stopped before reporting success. Corrected to `dataclasses.asdict` and reran the script to completion. No reproduction tolerance, pipeline function or stored artifact was changed. No score mismatch occurred. The local Codex skill edit required sandbox escalation because `.agents/` is protected; the authorised one-line procedure update succeeded.

This review does not revalidate rewritten item semantics, remote checkpoint contents, historical data handling, author backups or all bibliographic claims. It does not reproduce missing semantic-fold intervals from unrecorded arrays, estimate seed variance or validate a new endpoint. Those boundaries do not weaken the verified current Reframe branch; they prevent calling the next measurement ready.

## Why this was next

The owner requested a narrow independent full review after the Stage 1 decision and ADR-0014 adoption, including the two same-family step reviews and R-E's prerequisites. This fulfils STATUS's pre-R-E gate without starting R-E or changing the accepted research target.

## Open questions / follow-ups

1. Owner: choose ADR-0015 option 1 (recommended staged R-E) or 2 (one proposal-only R-E with separate execution tasks). Both preserve validation before use. Record the answer in TODO; this review does not accept it.
2. Owner: back up the diagnostic archive and record the copied scope/checksums in TODO. No destination or data transfer was chosen here.
3. Next design session: specify the controlled response and its scorer/data boundaries, not a new reading of the Stage 1 outcome. Keep the endpoint and optional dose validations distinct. The proposed session table is the hand-off.
4. Frozen Results, thresholds, manifests, recipe, experiment headers and rows remain unchanged. No measured run or spending is authorised by this review.

**Session close-out:** STATUS is a 45-line snapshot; TODO contains the proposed scheduling choice and backup action; REGISTRY has a review pointer with every experiment row unchanged. Local Markdown links resolve and `git diff --check` passes. The final `make check` passes (276 tests; lint and formatting clean). The only noncommitted procedure change is the intended matching edit to the gitignored local Codex review skill. The review is committed separately and the final working-tree state is checked after the commit.

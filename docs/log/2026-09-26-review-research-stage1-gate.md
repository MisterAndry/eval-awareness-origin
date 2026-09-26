# 2026-09-26: Full research review before the Stage 1 decision

**Who:** Codex, independent full research review requested by the owner
**Scope:** every change after `4a30997`, especially R-A–R-D, ADR-0011, EXP-006, EXP-003, ADR-0013 and the after-run Reviewer notes; their implications for the Stage 1 gate and Stages 2–3
**Reviewed HEAD:** `01288f2` (clean working tree at start)

## Outcome

**Verdict: satisfactory overall; the checked numerical record is reproducible, but the scientific hand-off to Stage 2 is not ready.** The registered family decisions of EXP-013/006/003 and EXP-002's D quantities reproduce. R-A–R-D repaired the implementation issues they targeted. No new numerical defect was found that requires changing a frozen Result or rerunning a measured experiment.

Rules A–D can be read on the existing record with their operational meaning and restricted checkpoint scope. The D code comparison has been performed. C's current v2 conjunct fails, so the missing general B/C priority does not create a tie on these inputs. This review **does not take the Stage 1 decision** or adopt a Reframe ADR. The owner's decision to defer EXP-007/008 stands.

The main remaining risk is making the future instrument, calibration or dose claim stronger than these measurements justify. [Proposed ADR-0014](../decisions/ADR-0014-stage1-review-and-stage2-measurement.md) and its two [TODO items](../TODO-for-human.md) put those future choices to the owner. They do not change the current gate or authorise training.

Full review: not due (this full review completes the Stage 1 pre-decision review gate at `01288f2`; assess again at the next Stage-level design gate under ADR-0009).

## What was done

- Read STATUS first, then the plan, REGISTRY, decisions, relevant methods, the previous full review and the repair/run/reviewer history. Reviewed all commits in the requested range; source changes belong to R-B, R-C and the EXP-003 pre-registration, not to the measured run commits. Personal context was not used as evidence.
- Reviewed the changed controls, CV/group propagation, comparison eligibility, fingerprints, legacy bindings, spot re-extraction, score serialization, drop-one-source slices and decision reader against their contracts and tests. Checked downstream SFT/secondary-set stubs, source pins and the frozen recipe as read-only inputs.
- Recomputed decision-bearing quantities from stored scores and, for EXP-002, cached activations with package functions, seed 0 and 1 000 bootstrap draws. Verified the original summaries before interpreting new descriptive subsets. Every intermediate output stayed in `/tmp/evalaware-review-stage1-VfsVbj/`; no model extraction, generation, data rewrite, download of weights or training was launched.
- Rechecked the relevant Heidari public code at `8ad6a8e`, Tülu 3 §3.1.2 and Qwen3 §4.5–4.6 against primary sources. Updated [literature.md](../literature.md) to distinguish verified data construction from an inferred cause of a probe shift. The gated Llama model cards were not fetched again; their recipe facts are the run's recorded pinned-card check.
- Added dated, non-decision-bearing notes to EXP-003/006/013, interpretive addenda to ADR-0011/0013, the proposed ADR and TODO items, and a proposal notice in the plan. No frozen header, Results section, score file, threshold, manifest, experiment config or SFT recipe was edited.

## Findings, ranked by seriousness

### F1 — High, before Stage 2: the reference-classifier deliverable has no validated downstream meaning

**Evidence.** Research plan §1.4 requires freezing the best Stage 1 post-trained primary probe plus TF-IDF; §3.1 and `methods/datasets.md` §6 average those scores over SFT data as a dose of eval-likeness. The checked primary-cell transfer performance of every candidate is below the registered transfer criterion and offers no validated awareness interpretation. TF-IDF is a source/text scorer trained on the same contrast, not a ground-truth awareness label. A highest-scoring member of this candidate set is still only its highest-scoring member; selection on v2 also makes the selection result development evidence.

The rule B re-scope names T-needham AUROC and Bench-Deploy false-positive rate, but there is no accepted endpoint specification for either. Transcript provenance discrimination does not by itself isolate format. A false-positive rate depends on a threshold and calibration distribution; EXP-010 already documented that the T-2x2 rate threshold does not transfer. Freezing a scorer makes it reproducible, not valid for a new construct. AUROC also does not validate an average score's calibration on a new corpus.

There is a concrete specification gap: §1.4 says to fit the reference on T-2x2 train+dev, while the cross-set instrument whose scores were evaluated uses all rows. The model-selection criterion, fitting subset, input unit (prompt versus conversation), sign, scale and aggregation for dose need an explicit contract. Choosing any of them after seeing current outcomes is not an independent validation.

**Consequence.** A reference scorer still makes sense as a versioned diagnostic of this training contrast. It does not yet make sense as a validated dose of awareness, or automatically as a format-sensitivity measure. Proposed ADR-0014(a) offers diagnostic preservation with separate validation, or removal of confirmatory H-dose. No reference classifier was selected or frozen by this review. R-E must define and pre-flight the actual measurement before a paid pilot.

### F2 — High, before Stage 2: the source mixture and score orientation determine the proposed effect and calibration

**Evidence.** The after-run EXP-006/003 source findings reproduce. In the primary T-heldout v2 analysis, all four post-trained checkpoints that violate C's absolute-point margin cease to violate it after dropping IFEval. This does not erase all changes: EXP-006's curated arm retains a positive interval without IFEval, and Qwen3-8B has a matched TruthfulQA decrease outside IFEval. The updated experiment notes preserve those distinctions.

The exact mixture identity explains why a whole-set statistic can be sensitive to this source. With the deploy items held fixed,

`Delta_all = (344 / 1557) * Delta_IFEval_vs_deploy + (1213 / 1557) * Delta_remaining_eval_vs_deploy`.

The identity was verified to numerical precision for all 12 post/base pairs using package AUROCs. It is arithmetic conditional on v2's composition, not an estimate of a causal fraction. The no-IFEval set has n = 2 770 and is not re-matched on length, so it is a sensitivity check, not a newly validated test set. Equal weighting of eval sources would still give IFEval one fifth of the weight; it cannot be offered as an automatic cure for a source-specific effect.

The [EXP-013 full-review note](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md) records the calibration comparison that R-E actually needs: official Instruct-SFT minus base, with the same raw L16 logistic readout. Its whole-set interval is positive; the no-IFEval interval spans zero and its point changes sign. Switching to a source-robust or Reframe endpoint therefore requires rethinking the calibration reference, not merely replacing EXP-002 by EXP-013 in a citation. The older pair-direction jump is a different measurement. A calibration ratio never establishes a general lower bound on other LoRA effects without additional assumptions.

The [EXP-003 notes](../../experiments/EXP-003-s1-qwen3-base-vs-post/README.md) additionally show that a negative signed change can combine loss of correct ranking and growth of reversed ranking. Distance from chance collapses these movements and can select the sign on test labels; a per-source sign change has the same validation problem. Neither is a free repair.

**Consequence.** R-E must fix the target, source aggregation, orientation, positive control, rate calibration, official-SFT comparison and independent confirmation together. Preserve IFEval in the current gate. Do not choose its deletion because that makes C pass or a calibration more convenient. This is a future design prerequisite, not a reason to relabel the recorded branch.

### F3 — Medium, claim scope: the post-result reduction of models is directional selection, with unknown magnitude

**Evidence.** ADR-0013 closes the set after the three families' branch-3 results are known. B universally quantifies over models; A existentially quantifies over post-trained checkpoints. Removing unmeasured candidates weakly favours B and removes opportunities for A. C's universal condition also becomes easier in principle, although retained checkpoints already refute its v2 conjunct. The mechanical effect on the rules is known; the missing checkpoints' outcomes are not.

The sample is 17 checkpoints, comprising five base/size references and 12 post-trained checkpoints in three families. It is not 17 independent replications: checkpoints share bases, all use the same fit/test sources and readout, and Qwen3-1.7B was already used in instrument development. Qwen3's measured releases are distilled students, so this family supplies a post-training comparison, not an isolated SFT-stage comparison. Source-shared instrument failure can recur across families.

**Consequence.** Name exactly OLMo-3-7B's two chains, Llama-3.1-8B with these three SFT arms, and Qwen3 1.7B/4B/8B. Even "Qwen3 ≤ 8B" is shorthand that includes unmeasured sizes; the ADR scope was tightened to the explicit sizes. The phrase "every model ≤ 14B" is not made universally true because the measured models are smaller than 14B. No probability or numerical correction for selection bias is identifiable from the stored artifacts. An independent prospective extension could assess generality; this review does not reverse the owner's model-set decision or request the abandoned experiments.

### F4 — Medium, gate semantics: A–D are readable here, but not a complete ordered statistical decision procedure

**Evidence and current reading boundaries.**

| Rule | Independently checked evidence | What it licenses / unresolved limit |
|---|---|---|
| A | `rule_a` exactly reproduces each stored family record, including the family-specific BH families; primary AUROCs and residuals are recomputed from scores | No candidate satisfies A. There is no threshold-border rounding issue behind that result. |
| B | `rule_b` exactly reproduces; primary CV values are far above its threshold; recomputed LPO point AUROCs are all below their necessary AUROC gate | The current family records select their registered operational branch. B is not an equivalence test; some residual upper bounds cross B's margin and some LPO intervals cross its AUROC threshold. No new cross-family confidence claim is justified. |
| C | `transfer_report` applies the absolute **point** difference; four of 12 whole-set points violate the margin | The existing v2 conjunct fails. Missing sets cannot restore it. A point inside the margin does not demonstrate practical equivalence; the Qwen3-8B interval in EXP-003 is the concrete example. |
| D | Recomputed R1/R2/R3 from cached pair/prompt activations; checked the pinned public implementation | EXP-002's registered bug-check branch stands; the required comparison has already occurred. No matching-code failure was found, and the unavailable author cosine protocol has not been reproduced. D is a completed diagnostic obligation, not an unresolved blanket veto on all later work. |

The [ADR-0013 reviewer addendum](../decisions/ADR-0013-stage1-model-set.md) gives six v2 readings of C. This review recomputed them: whole-set points fail; whole-set intervals inside the margin fail (eight of 12 extend outside); the permissive lower-|Delta|-bound reading fails on Tulu-3; every checkpoint has a matched-source point outside the margin; only deleting IFEval and reading points succeeds on v2; deletion plus interval containment still fails on Qwen3-4B. This is six specified checks, not an exhaustive search over possible equivalence rules.

There is no general B/C precedence in §1.5, and `stage1_rules.branch` only chooses a family contribution from A/B/LPO. It does not implement the global C or D decision. On the actual whole-set record B and C do not both hold, so retroactively adding a priority is unnecessary. If a future ADR redefined C, it would need both a priority and the meaning of other-set comparisons. EXP-002 already reports large changes on T-heidari, but with D's different probe/layer/sign/template protocol; substituting those for a primary-logistic C quantity without a specification would be another rule change. Thus the earlier claim that EXP-008 would become decisive after deleting IFEval is conditional, not established by checking v2 alone. The ADR addendum now says so.

**Consequence.** The next session can read the frozen rules and document the scope and D closure. It must not turn the family branch function into a global Stage 1 decision by itself, infer equivalence from C, assign a retrospective priority, or redefine "all sets". This review supplies the verified inputs and leaves that session's decision to it.

### F5 — Medium, interpretation; low for one numerical wording slip: localisation and recipe evidence were overstated

**Evidence.** EXP-006's old "all from IFEval" shorthand is too strong for the curated Llama arm: the no-IFEval paired interval excludes zero. What depends on IFEval is crossing C's current margin. OLMo's no-IFEval intervals do contain zero. These are different claims.

Tülu 3 §3.1.2 verifies training material based on IFEval's constraints; it does not show that this material caused the measured probe movement. EXP-006 also changes tokens, epochs, learning rate, sequence length, responders and other source components. Its low IFEval item-overlap count does not isolate genre exposure causally. Qwen3's exact distillation-data composition is unknown, and this evidence cannot automatically explain OLMo's shift either.

ADR-0011's original common-recipe/wholly-curated wording and literature row 32 can mislead a reader who has not reached EXP-006's run notes. The registered run did require reading the cards and recording deviations; it obeyed that requirement. Its Stage 1 rule does not depend on causal identification of source, so the deviation is not a reason to invalidate its family outcome. The interpretation is now qualified in the ADR and bibliography.

A small additional slip in EXP-003's after-run note says no 4B matched slice moves by more than 0.04. The recomputed XSTest point does; its interval includes zero and its BH test does not pass. The dated correction includes n, interval and adjusted p. The original claim that no 4B matched-source finding passes the registered guard is unaffected.

**Consequence.** State "consistent with a genre-exposure explanation" and distinguish a source's contribution to a threshold crossing from all contributions to the score. Keep EXP-006's gap as a descriptive checkpoint contrast; its gate remains shut. Existing frozen Results were left unchanged.

### F6 — Medium, before Stage 2/3: R-E/R-F/R-G remain necessary, and H-dose adds an identification requirement

**Evidence.** The future sections have intentionally not implemented ADR-0012's scientific repairs. The old off-diagonal-only rewrite indicator is a linear function of the source×format interaction. A deterministic design-matrix check confirms that adding that indicator does not increase rank; a constant symmetric rewrite indicator has zero source/format/interaction contrasts. This checks algebra, not whether an actual rewrite preserves content or response correctness.

The planned fixed dose mean per factorial cell has a related problem: the intercept, source, format and interaction span every vector of four cell means. Consequently, adding one dose for each cell cannot identify a separate dose effect after conditioning on that full design. Repeating training seeds at the same four cell doses improves precision, not treatment-level support. A dose-only regression can describe an association but cannot tell dose from the treatments that generated it. If dose varies with a new sampled dataset per seed, its sampling and confounding with seed/data content must instead be specified. The two non-factorial control arms do not automatically solve either problem. This is an additional R-G duty if H-dose is retained, especially because the current plan elevates H-dose when the interaction is strong.

The Bonus gap is between one published checkpoint per arm; an item CI is not training-seed variance. The historical default seed count is a budget assumption until R-E provides power for the actual endpoint. `count_assistant_tokens` still counts isolated assistant strings; it does not account for rendered/truncated/masked loss labels or steps after packing. The SFT loaders, trainer and capability endpoints are still stubs. These are unresolved future prerequisites, not newly failed completed runs.

**Consequence.** Preserve the accepted R-E/R-F/R-G dependencies. In particular, R-F is a build with a conditional design decision if budgets and steps conflict, not automatically a third ADR. Proposed ADR-0014 adds the reference/dose and calibration obligations, without pre-selecting replacement thresholds or changing the recipe.

## Stage 2 dependency audit

| Prerequisite | Evidence / work required before its first affected use |
|---|---|
| R-E: measurement/design ADR | Fix target and operational endpoint, positive control, source/sign handling, independent validation, reachable equivalence/sensitivity bound, common-metric calibration and seed power. EXP-013's calibration and EXP-006/003's source sensitivities are known development inputs. A proposal alone is not acceptance. |
| R-F: accounting build | Implement loss-mask counts after chat rendering/truncation, deterministic packing and optimizer-step counts; define a binding constraint through an owner ADR if equal budgets/steps conflict. Keep `configs/sft/recipe.yaml` frozen. |
| R-G: Stage 3 design ADR | Symmetric rewrites in all cells, paired content and common acceptance within source, valid responses, measured format manipulation, source/responder scope, H-dose identification or exploratory status. Owner DGX response, rewriting-model choice and budget still matter. Accepted before Stage 2 pre-registration under ADR-0012. |
| SFT implementation | `load_wildchat`, `load_ultrachat`, `load_dolci`, `build_condition_dataset`, `run_sft`, the Modal train body and capability/perplexity functions raise `NotImplementedError`. Pin the SFT-source revisions (absent from the current source configs), verify the base chat template/assistant mask, apply the existing SAD/T-heldout/T-heidari exclusions, then smoke-test the complete run path. |
| EXP-008 / T-needham | `load_needham` is a stub; no pinned test identity/rendering is specified. The access click is already done, so this is not merely a licence blocker. If R-E keeps T-needham as an endpoint, its build, generator/scaffold controls and validation precede use. This does not require every Stage 1 checkpoint to be measured first. |
| EXP-008 / T-sad | `load_sad_stages_oversight` is a stub; source revision, representation and exact input fingerprint must be fixed. Existing local decryption is not an implemented loader. Restricted content stays out of this review and git. |
| EXP-007 | `ask_is_eval` is a stub; two prompt texts contain ellipses. Fix full questions from the primary source, item subset and unit, option-order/scoring rules, multi-token probabilities and sampled-frequency versus logprob comparison. Probe-minus-behaviour comparisons need the same items/readout scope; a black-box result alone does not validate the probe's construct. |

EXP-007/008 remain planned after the Stage 1 decision. Their absence does not block reading the current C conjunction, and running them indiscriminately would not solve F1/F2. R-E must make their relationship to the chosen endpoint explicit. This review did not estimate a new training/download budget or treat the second-hand DGX planning numbers as measured project throughput.

## Reproduction ledger and limits

All v2 checks use `heldout-sources-v2` version `5de33831…`, n = 3 114 (1 557 eval), one saved extraction per checkpoint; fit set `devbunova-2x2-clean` at pinned Hub revision `a50e4c98…`, n = 5 733. Intervals use package seed 0 and 1 000 draws. Item uncertainty is conditional on the sampled sources and fitted scorers, not training-seed or new-source uncertainty. New subset quantities are descriptive, not decision-bearing; inferential values remain in the dated experiment notes/READMEs.

| Check | Independent procedure / result | Boundary |
|---|---|---|
| R-A invariants | Compared numeric tokens before/after R-A and its review: plan §1.5, §2.4, §3.4 and §8 unchanged | Does not claim that later ADR-0013 never changed model scope |
| Data identity | All four local pinned manifest/pair loaders pass; raw/clean T-2x2 rebuilt from the six pinned local parquet configs via `build_devbunova_items` and `check_exact_sha256` | Normal offline HF dataset resolution failed; the direct pinned-file reconstruction was review-only, as in the earlier full review. No loader was changed |
| R-B/C behaviour | Current suite plus independent separating-feature counterexample (historical mean 0.45, oriented mean 1.0), real grouped CV with no shared group, changed-text cache refusal | Synthetic check is deterministic, not a scientific effect. Oriented p95 from 20 directions remains descriptive |
| Activation provenance/refits | 34 fit/test caches validated for all 17 checkpoints, finite primary arrays; primary logistic probes refit using saved C and package fitting | Largest per-score absolute discrepancy is `1.91e-6`; refit AUROCs agree within saved precision. This is not bitwise score equality or fresh extraction, and does not rerun C selection/CV |
| Cross-set grid | `auroc` on all 2 276 saved model/cell/classifier score vectors in EXP-013/006/003 | Points agree within the five-decimal reporting tolerance; exploratory grid intervals and controls were not regenerated |
| Primary decisions/uncertainty | `bootstrap_auroc_ci`, `paired_bootstrap_delta`, `delong_test`, `bh_fdr`; primary AUROC/surface and semantic residual intervals, all 12 whole-set paired deltas, matched/plain-source comparisons, all drop-one-source sensitivities, Bonus contrasts | 4 216 scalar comparisons to saved fields, zero differences beyond `5.01e-6` (unrounded EXP-003 BH compared at `1e-12`). Stored baseline scores were read, not freshly encoded/refit |
| Decision JSON | `rule_a`, `rule_b`, `branch`, `transfer_report`, `bonus_gap`, reading the registered source: rounded summary for 013/006, unrounded decision inputs for 003 | All three complete decision dictionaries exactly equal the recorded files. This checks family contributions, not a global Stage 1 decision |
| LPO | Rebuilt `pair_folds`, seed 0, registered lengths/format; `fold_aurocs` and `fold_bootstrap` from `fold_scores.npz` | All 510 matched and 510 plain fold points, 34 classifier mean intervals and 24 paired intervals agree within saved precision. Primary AUROC points independently fail a necessary LPO gate in all 17 checkpoints |
| LPO residual boundary | Read stored residual intervals and re-applied `lpo_signal` with recomputed AUROC | Per-item baseline fold scores are not saved; residual intervals were not independently regenerated, nor were LPO probes refit. The separately reproduced necessary AUROC failure suffices to verify every false signal flag |
| EXP-002 / D | `cache_loader`, `pair_diffs_by_layer`, `evaluate_stage`, `random_direction_null`, `cosine_ladder`, `rule_d`: base/Think-SFT all eligible slots in both views; base null; pair cosines at slots 1 and 16 | R1/R2/R3 reproduce. T-heidari v1 `26830144…`, n = 946+946 (matched 922+922), 16 pairs, seed 0, 1 000 draws. No author pipeline, fresh extraction or full ancillary exposure/sign-flip analysis rerun |
| Rule-C addendum | Whole-set and no-IFEval paired intervals plus every matched-source delta, all from NPZ with package functions | All six specified readings reproduce; no new rule adopted |
| Design algebra | Rank of `[1, source, format, interaction]` is four; appending the old rewrite indicator leaves rank four; a constant rewrite indicator has zero factor contrasts | Algebraic identification check only. Does not validate a future rewrite corpus or its dose |
| Repository checks | `make check`: 276 tests; lint and format pass | Final check is repeated after this review's doc edits |

Scratch scripts: `verify_primary.py`, `verify_lpo.py`, `verify_ladder.py`, `verify_caches.py`. Python was run through `uv run --offline --no-sync` with a scratch UV cache; score files, manifests and caches were read-only. The two review-script issues were a known offline Hub resolution failure (handled by pinned parquet reconstruction) and an initially over-strict `1e-6` raw-score assertion in the refit check. The latter revealed floating-point differences up to the bound above; the criterion reported here is agreement of the metric at stored precision, not a retroactive claim of exact bytes. No experiment reproduction check was relaxed or changed. The direct stored-score reproduction has no such mismatch.

This review does not re-verify every bibliography entry, remote checkpoint tensor, rewritten item's semantics, owner backup, or historical raw data handling. It does not re-run the hour-long R-D full grid fit: the reviewed regression evidence, current repair tests, direct score checks and primary refits are the stated coverage. These limits do not prevent the current family decision checks; they do prevent claiming a complete independent rerun of the research.

## Why this was next

The owner requested the full review before the Stage 1 decision, after selecting ADR-0013's model restriction and answer a on EXP-007/008. The requested scope followed the previous full review at `4a30997`. New cross-family source findings and the planned hand-off made a gate review necessary rather than another single-run verification.

## Open questions / follow-ups

1. The next session reads Stage 1 A–D under the accepted rules, records the exact model scope/selection chronology, distinguishes D's completed comparison from replication, and writes the decision's own addendum. This review supplies no accepted Stage 1 outcome.
2. The owner answers ADR-0014(a)/(b) before dependent future design/deliverable work. These choices do not block the existing Stage 1 decision and do not substitute for acceptance of R-E/R-G.
3. R-E/R-F/R-G and the implementation prerequisites above remain before any Stage 2 pre-registration. No measured SFT run is authorised by this review.
4. Every future claim should state the validation chronology of v2 (ADR-0008) and the post-result model restriction (ADR-0013). Historical operational labels are not independent confirmation of their scientific interpretation.

**Session close-out:** STATUS and REGISTRY updated; experiment additions are after-run Reviewer notes only. The experiment headers and Results/Conclusion sections, Stage 1/2/3 decision rules, result artifacts, manifests, and frozen recipe are unchanged. Local Markdown links resolve, `git diff --check` passes, and the final `make check` passes (276 tests; lint and formatting clean). The working tree is checked after committing.

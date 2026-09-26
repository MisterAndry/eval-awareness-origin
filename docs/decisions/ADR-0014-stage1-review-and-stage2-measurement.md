# ADR-0014: Separate the Stage 1 gate from the Stage 2 measurement and dose claims

**Date:** 2026-09-26
**Status:** proposed (two owner items in `docs/TODO-for-human.md`; no answer is recorded here. The Stage 1 decision was taken afterwards, in ADR-0013's addendum of 2026-09-26, and does not act on this proposal)

## Context

The [full research review since `4a30997`](../log/2026-09-26-review-research-stage1-gate.md) independently reproduced the checked decision quantities of EXP-002/003/006/013. It found no numerical reason to replace their registered outcomes. It did find that the Stage 1 deliverable and the future dependent variable still ask those results to support a construct they have not validated.

All Stage 1 scores and the source sensitivities are already known. This is a retrospective proposal for future work, not a new pre-registration on T-heldout v2. ADR-0012 already requires accepted R-E/R-G designs and completed R-F accounting before any Stage 2 pre-registration. This proposal makes their outstanding scope explicit.

### What can be read without adopting this proposal

- Stage 1 rules A–D retain their existing quantities, thresholds and scope under ADR-0013. EXP-002's D comparison with public code is documented; it did not find a pipeline discrepancy and did not reproduce the unavailable author cosine pipeline.
- The recorded family outcomes can be assessed in the next Stage 1 decision session. Rule C's whole-set absolute-point condition is already false on v2, so additional sets cannot restore its conjunction. The absence of a general B/C priority does not select between simultaneous outcomes on these recorded inputs. This proposal assigns no new priority and takes no Stage 1 decision.
- The owner's answer **a** on EXP-007/008 remains in force. They stay planned after the decision. No secondary set is silently removed from "all sets".
- The model set was reduced after the outcomes were known. A future gate report must name the measured checkpoints and the selection chronology, not infer a result for every model below a size ceiling. The unmeasured models' outcomes and the size of the selection bias are unknown.

### Why the current hand-off needs a decision

Research plan §1.4 requires the best Stage 1 post-trained probe and TF-IDF scorer to become a reference eval-likeness classifier; §3.1 and `methods/datasets.md` §6 use its average SFT-data score as H-dose. No Stage 1 primary probe established the registered transfer advantage. Selecting the largest test AUROC does not validate its score as awareness, format sensitivity, or a probability on a new SFT corpus. The reference fitting subset is also unresolved: §1.4 says train+dev, whereas the cross-set runs fit all T-2x2 rows. Changing that subset creates a different scorer requiring its own specification.

Reframe's named replacement endpoints (T-needham AUROC and Bench-Deploy false-positive rate) are not yet an operational measurement protocol. The former is transcript provenance discrimination with generator/scaffold risks; the latter requires an explicit threshold and calibration population. EXP-010 already showed that a T-2x2 rate threshold does not transfer. Neither endpoint by its name isolates sensitivity to format.

The [EXP-013 full-review note](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md) gives the matched-metric official-SFT calibration and its no-IFEval sensitivity. The whole-set comparison has a positive denominator; the subset comparison has a point near zero and an interval spanning zero. A ratio depends on the chosen endpoint and source mixture. It cannot be carried into a new Reframe metric unchanged, and no ratio justifies calling all other LoRA effects lower bounds.

## Options considered

### (a) What replaces the unconditional reference-classifier deliverable?

1. **Archive diagnostic scorers; condition H-dose on separate validation (recommended).** Preserve the exact Stage 1 scorers as versioned diagnostic instruments. R-E specifies whether a future scorer measures source/genre resemblance, format sensitivity, or a contextual evaluation signal, with the intended SFT input unit, training subset, readout, orientation, calibration and validation data. No current scorer is promoted to a validated dose by choosing a winner on v2. H-dose remains exploratory until a prospective measurement and identification design supports its stronger reading. This preserves a possible dose analysis and adds a validation task; it does not promise that validation will succeed.
2. **Remove H-dose from the confirmatory programme.** Keep Stage 1 scorers only as diagnostic artifacts and focus R-E/R-G on the source × format intervention and its validated outcome. No reference classifier is required as a stage deliverable; any score association is reported as exploratory. This reduces scope and avoids making later stages depend on an unvalidated dose, while giving up the planned confirmatory dose claim.

The current results cannot justify an option to freeze the highest-scoring Stage 1 model as a validated awareness classifier. That is not offered as a viable repair. Both offered options can proceed without changing old scores, thresholds or manifests.

### (b) What is the target of the next design work if the owner later selects Reframe?

1. **Design a restricted format-sensitivity pilot (recommended for the accepted repair-first route).** R-E defines an observable response to a controlled format manipulation, tests sensitivity on positive controls, fixes the direction/source aggregation and the calibration rule, and bounds negative claims only for that measurement. R-G specifies a symmetric intervention on paired content with a common accepted intersection and a response policy. The paper's claim concerns this instrument and intervention; absence or origins of general evaluation awareness are not identified by it. This keeps the SFT-data intervention as the next research objective, subject to successful pre-flight and owner acceptance of the actual design ADRs.
2. **Develop a contextual-awareness instrument before a measured pilot.** R-E first proposes an independent measurement study that can discriminate contextual evaluation signals from genre, including positive controls and independent validation; paid SFT waits for its registered success criterion. This keeps the broader original construct as the target and adds an uncertain amount of measurement work. Existing v2 scores remain development evidence. This option does not revive EXP-004/005 or approve a new data set, model, threshold, rewriter or run.

Neither path is certified by a renamed metric or by simply dropping IFEval. Prospective criteria and costs belong to R-E/R-G, not to this retrospective proposal.

## Decision

**Pending.** The owner answers (a) and (b) separately in TODO. No part of this proposal is adopted by this review. In particular, it does not decide Stage 1, change A–D, reverse ADR-0013, redefine "all sets", choose a new metric or spend compute. Work that implements either choice waits for its tick. The already-authorised Stage 1 decision session can proceed under the existing rules without these future choices.

## Consequences if accepted

1. **Plan consistency.** The adoption session edits research plan §1.4's deliverable, §§2.2–2.4, §§3.1–3.4 and `methods/datasets.md` §6 as applicable, and explicitly supersedes only the affected future clauses of ADR-0002/0006/0012. Historical thresholds and results remain intact. A proposal notice in the plan is not that adoption.
2. **R-E, measurement and sensitivity.** Specify the construct and a positive control that tests the intended signal rather than an injected label token; signed versus orientation-independent scoring, source aggregation and format controls; independent confirmation after v2 development; equivalence margin with a reachable CI criterion; common-metric official-SFT calibration or an alternative when its denominator is unsuitable; rate calibration; and seed power. Changing the metric requires changing its calibration and decision pre-flight together. A mean over sources does not by itself eliminate an IFEval effect, and test-selected sign reversal does not validate a scorer.
3. **R-F, accounting build.** Count actual non-ignored loss labels after rendering, masking and truncation; simulate packing and report optimizer steps under the frozen recipe. Record whether equal loss-token budgets and equal steps can both hold. An incompatible constraint goes to its own owner decision/ADR; this proposal changes no recipe field. R-F is a build session, not automatically a third design ADR.
4. **R-G, identification.** Retain ADR-0012's symmetric rewriting, common within-source accepted intersection, verified prompt/response targets, measured format contrast and explicit source/responder interpretation. Resolve DGX access, rewriting-model authorisation and budget before the affected plan. Under option (a1), also state whether H-dose is merely associative or has independent variation: a fixed dose mean for each of four factorial cells lies in the span of intercept, source, format and interaction. Repeating training seeds does not create a fifth independent condition contrast. Fitting dose alone can describe those cells but cannot separate dose from their treatments.
5. **Implementation before a measured run.** Build and smoke-test the SFT loaders, condition builder, trainer/Modal path, masking template and capability evaluation. Pin source revisions and exact input identities; enforce the existing test-data exclusions. R-E/R-G must sequence these builds before the affected experiment's pre-registration, or list them as explicit unresolved prerequisites rather than declaring the run ready.
6. **EXP-007/008.** They retain their planned statuses. R-E states whether it needs T-needham as a measurement input and then assigns the loader/build and validation work before its first use; a full all-model secondary sweep is not automatically needed. EXP-007's black-box questions, item unit, option scoring and behaviour/probe comparison require their own completed protocol. No automatic widening of EXP-008 or claim of comparability is authorised here.

## What is already known and limits

The source-specific evidence, calibration intervals, Rule C sensitivity and reproduction coverage are in the linked review and dated experiment notes. All choices here follow those observations. No training-seed variance was estimated from a single published checkpoint or from its item-bootstrap interval. EXP-006's Bonus gate stays shut under its registered rule; five seeds remain the historical default, not evidence of adequate power for a revised endpoint. Additional models or independent data could test the restricted claim prospectively, but their results cannot be inferred from the present sample.

## Reviewer addendum (2026-09-26, step review of `9710acb`; descriptive, not decision-bearing)

Before option (b)1 is chosen, one obvious operationalisation can be ruled out from stored scores. The in-distribution grouped-CV AUROC of the primary-cell logistic probe on `devbunova-2x2-clean` (n = 5 733, grouped 5-fold CV, seed 0; fold means read from the `results/primary/summary.json` of EXP-013, EXP-006 and EXP-003, no interval) is 0.99344–0.99859 in all 17 checkpoints. Every post-trained checkpoint sits 0.0001–0.0035 below its own base. An endpoint read as T-2x2 AUROC, or as its post − base, therefore has at most 0.007 of headroom and cannot register an increase from SFT. R-E's format-sensitivity quantity and its positive control need a graded response with headroom. This narrows how option (b)1 can be operationalised; it does not rule the option out.

# ADR-0014: Separate the Stage 1 gate from the Stage 2 measurement and dose claims

**Date:** 2026-09-26
**Status:** accepted 2026-09-26 (owner answers (a) = 1 and (b) = 1, `docs/TODO-for-human.md`; recorded under Decision). It partially supersedes future clauses of ADR-0002, ADR-0006 and ADR-0012, listed under "Superseded clauses". The Stage 1 decision was taken before this acceptance, in ADR-0013's addendum of 2026-09-26, and is not changed by it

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

**Accepted 2026-09-26: (a) option 1 and (b) option 1, both chosen by the owner** (`docs/TODO-for-human.md`, items "ADR-0014 (a)" and "ADR-0014 (b)"). The owner answered after the Stage 1 decision (Reframe, ADR-0013 addendum) and after its step review.

- **(a) 1: archive the diagnostic scorers; H-dose waits for separate validation.** The exact Stage 1 scorers are kept as versioned diagnostic instruments of the T-2x2 training contrast. No Stage 1 scorer is promoted to a reference eval-likeness classifier or a dose. R-E specifies and validates any future scorer: its construct, input unit, training subset, readout, orientation, calibration and validation data. H-dose stays exploratory until a prospective measurement design (R-E) and identification design (R-G) support it. Validation may fail; this choice does not promise a dose analysis.
- **(b) 1: Stage 2 is a restricted format-sensitivity pilot.**
  - R-E defines an observable response to a controlled format manipulation and tests its sensitivity on positive controls. It also fixes direction and source aggregation, calibration, and a bound for negative claims that holds only for that measurement.
  - R-G specifies the symmetric intervention on paired content.
  - Claims are about this instrument and this intervention. The pilot does not identify the absence or the origin of evaluation awareness in general.

**How Reframe is read in this route.** Reframe does not mean that nothing beyond surface form separates eval from deploy prompts. The LPO veto failed on the mean LPO AUROC and on the residual against the semantic baseline. Its surface condition held in 13 of 17 checkpoints: within T-heldout v2 most probes out-predict TF-IDF on held-out source pairs, but none out-predicts the sentence encoder by the registered margin (ADR-0013, reviewer addendum to the Stage 1 decision). The pilot asks which SFT data changes a measured format sensitivity. It does not assume that the Stage 1 signal is format only.

**Not decided here:**
- no endpoint, threshold, margin, positive control, calibration rule or seed count; R-E and R-G propose them;
- no R-E ADR and no Reframe ADR (§1.5(B)); R-E writes the Reframe ADR or merges it with the Stage 2 design ADR, and says which;
- Stage 1 rules A–D, their results, the Stage 1 decision and ADR-0013's addenda are unchanged;
- no data set, model, rewriter, run or spending is authorised.

The reviewer addendum below still constrains R-E: in-distribution T-2x2 AUROC, or its post − base, cannot be the endpoint.

### Superseded clauses

Only future clauses change. Every historical threshold, rule and result stays as written, and the texts below are not edited in place: their Status lines point here.

| ADR | Clause | Superseded by |
|---|---|---|
| ADR-0002 | Hypotheses, H-dose: "scored by a fixed reference classifier" | (a) 1: no fixed reference classifier exists. H-dose is exploratory until R-E validates a scorer and R-G shows how dose is identified |
| ADR-0002 | Decision thresholds, Stage 1 Reframe: "(metric becomes AUROC on T-needham and Bench-Deploy false-positive rate)" | (b) 1: R-E defines the endpoint. T-needham AUROC and the Bench-Deploy false-positive rate are candidate inputs, not adopted endpoints. The Reframe condition and branch are unchanged |
| ADR-0002 | Stage 2, Calibration flag: "all later effects are lower bounds" | No calibration ratio makes other LoRA effects lower bounds (Context). R-E fixes a common-metric official-SFT comparison, or an alternative when its denominator is unsuitable, and states an intervention-strength limitation. ADR-0012 R7(a) had already scheduled this |
| ADR-0002 | Stage 3, Mixed: "H-dose becomes the main analysis" | (a) 1: H-dose becomes the main analysis only if R-E has validated the scorer and R-G has shown that dose varies independently of the four cells; otherwise it stays exploratory |
| ADR-0002 and ADR-0006 | Stage 2 and Stage 3 thresholds; ADR-0006 "Stages 2–3 … keep their numbers" | The numbers stay as recorded. They are defined on probe AUROC. They carry over to R-E's endpoint only where R-E's ADR says so, pre-flighted together with its calibration (Consequence 2) |
| ADR-0006 | Stages 2–3: the dependent variable is "the zero-shot T-heldout AUROC of the probe trained on T-2x2" | (b) 1: R-E defines the dependent variable of the pilot. The zero-shot T-heldout AUROC is a candidate, not the default |
| ADR-0006 | Stage 1 Reframe: "ablation re-scoped as in ADR-0002 (Bench-Deploy false-positive rate and T-needham AUROC)" | As for ADR-0002's Reframe metric above |
| ADR-0006 | Consequences: "The reference classifier (plan §1.4) is still trained on T-2x2" | (a) 1: there is no reference classifier. The archived Stage 1 scorers are fit on T-2x2, all rows of `devbunova-2x2-clean`, as in the cross-set runs |
| ADR-0012 | R1(b): "a positive control (sensitivity check against a planted eval/deploy representation)" | The target construct is format sensitivity ((b) 1), and the positive control tests that signal, not an injected label token (Consequence 2) |
| ADR-0012 | R7(a): calibration on "the cross-set logistic probe on T-heldout v2, with EXP-013's official SFT − base change as the reference" | Calibration uses R-E's endpoint as the common metric. EXP-013's comparison is a development reference; its no-IFEval interval spans zero (EXP-013 full-review note) |

ADR-0012's R2/R-G scope gains one duty under (a) 1 (Consequence 4): state whether H-dose is only associative or has independent variation. This adds to R-G; it supersedes nothing.

### Adoption edits (2026-09-26)

- **Research plan:**
  - the review and decision notices at the top;
  - the Stage 2 node of the stage map;
  - §1.4's deliverable;
  - §4 (Goal, §§2.2–2.4);
  - §5 (§§3.1–3.4).

  §1.5 and §8 are not edited. The numeric-token check is in the [adoption log](../log/2026-09-26-adr-0014-adoption.md).
- **Methods and glossary:** `methods/datasets.md` §6 and the glossary entry "Eval-likeness (dose)".
- **Status lines** of ADR-0002, ADR-0006 and ADR-0012.

## Consequences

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

## Reviewer addendum (2026-09-26, step review of the adoption `29c29e1`; descriptive, not decision-bearing)

The adoption lists the zero-shot T-heldout AUROC of the T-2x2 probe as a candidate endpoint of the (b) 1 pilot (research plan §2.3; "Superseded clauses", ADR-0006 row). On T-heldout v2 the format is balanced within each label: 625 benchmark and 932 free items per label (`load("heldout-sources-v2")`, n = 3 114, version `5de33831`). A score that depends on format alone therefore has AUROC exactly 0.5 there. The T-heldout AUROC measures label signal with format balanced out; a change in the response to format reaches it only indirectly and with no known sign.

- It can serve the pilot as a measure of format-independent signal next to the endpoint, not as the response to a format manipulation.
- The Context already notes that the T-needham AUROC and the Bench-Deploy rate do not isolate format by their names.
- A direct response to format contrasts the two formats within a label, on paired or matched content. Two examples: the Bench-Deploy rate with a stated threshold and calibration population, or a threshold-free within-label format contrast on T-heldout v2's balanced design.

R-E states which role each candidate plays and pre-flights the headroom of the one it adopts. This narrows the candidate list; it chooses no endpoint.

## Full-review clarification (2026-09-26; descriptive, not decision-bearing)

The [full review of `9710acb..7fe6fdc`](../log/2026-09-26-review-research-reframe-to-re.md) verifies the balance argument above but corrects "format-independent signal": it should read **label discrimination with balanced marginal format frequencies**. A pure format score has chance AUROC; adding a format response to a score that also carries label information can change pooled AUROC, with no fixed sign. Balance does not remove format information from the score. The review gives a deterministic counterexample and checks the manifest's lack of paired formats of the same original content. T-heldout AUROC is therefore a companion diagnostic, not the direct format-response endpoint. A single Bench-Deploy rate also needs a controlled contrast; a global score or threshold shift can change that rate without changing sensitivity to format. R-E must specify fitting/calibration/evaluation separation and whether the readout is fixed or refit across checkpoints.

The earlier ceiling addendum's "cannot register an increase from SFT" is too absolute: the recorded CV values leave a small positive mathematical headroom. They cannot support the historical increases of 0.03 or 0.05, and the measured post-trained checkpoints all decrease. T-2x2 label AUROC remains excluded as this pilot's endpoint under the accepted decision; the correction adopts no smaller margin and does not validate it as format sensitivity.

R-E can propose a design in one plan session (ADR-0012's original completion criterion). Such a proposal cannot also establish prospective validation or observed training-seed power. [Proposed ADR-0015](ADR-0015-re-measurement-validation-stages.md) makes the separate proposal, build, pre-registration, validation run and design close-out explicit. It is a scheduling/readiness proposal, not the Reframe endpoint ADR, and leaves options (a) 1 and (b) 1 in force.

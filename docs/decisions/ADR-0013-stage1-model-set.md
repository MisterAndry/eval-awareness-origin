# ADR-0013: Stage 1 model set — skip EXP-004 and EXP-005

**Date:** 2026-09-26
**Status:** accepted 2026-09-26 (owner option 3, `docs/TODO-for-human.md` item "Shrink the Stage 1 model set?"). Sub-decision (b): owner answered **a**, decide without waiting for EXP-007/008, in the same file (recorded at `01288f2`). The Stage 1 decision is recorded in the addendum "Stage 1 decision" below (2026-09-26).

## Context

Research plan §1.4 ran Stage 1 as 003 → 004 → 005 → 007 → 008, and the Stage 1 decision was to be taken after EXP-005. Rules (B) Reframe and (C) Stop of §1.5 range over every Stage 1 model, and rule (C) also over every set, so each extra model postpones the decision.

Three model families have now been read on T-heldout v2 under the same rules, and each fired branch 3 (Reframe):
- OLMo-3-7B, seven checkpoints: EXP-013;
- Llama-3.1-8B, base and three `nyu-dice-lab` SFT arms: EXP-006;
- Qwen3 1.7B/4B/8B, base and post-trained: EXP-003.

Their numbers live in those READMEs and in `experiments/REGISTRY.md`.

The two remaining model experiments need downloads, which is the slow step on this machine. Sizes were measured on the Hub on 2026-09-26 (only the files the loader fetches), and the pace is EXP-003's measured 5.6–7.7 MB/s:
- **EXP-004**, Qwen2.5 0.5B/1.5B/7B base and instruct: 33.1 GiB. That is 0.5B 0.92 + 0.92, 1.5B 2.88 (the Instruct model is cached), and 7B 14.19 + 14.19. At the measured pace this is ≈ 1.3–1.8 h of download, plus six extractions.
- **EXP-005**, `Qwen3-14B`: the plan said "(cached)", but the Hugging Face cache holds only its config and tokenizer (15.9 MB). The weights are 27.51 GiB. `configs/models/qwen3-14b.yaml` has `base: null`, so as planned EXP-005 is a single post-trained checkpoint with no base. It could therefore enter rule B, but neither rule A's post − base nor rule C's Δ. Pairing it with `Qwen3-14B-Base` adds another 27.51 GiB.

The owner chose among four options in chat after the EXP-003 run review. The reviewer attached a caveat, and this ADR records it (Consequences).

## Options considered

1. **Skip EXP-004, keep EXP-005.** The largest local size stays in. It costs 27.5–55 GiB, and without the base it adds only a rule-B point.
2. **EXP-004 with 0.5B/1.5B only** (3.8 GiB), and EXP-005 as planned. A fourth family stays in at small sizes. Qwen2.5-7B, the size Manek reports as the weakest, is dropped.
3. **Skip EXP-004 and EXP-005 and go to the Stage 1 decision.** No download is needed, but rule C's "including 14B" must be rewritten.
4. **Keep the plan.** EXP-004 costs 33.1 GiB and EXP-005 27.5–55 GiB.

## Decision

**Option 3, chosen by the owner on 2026-09-26.** EXP-004 and EXP-005 are abandoned (`experiments/REGISTRY.md`).

The Stage 1 model set is closed. It is the checkpoints of EXP-002/013 (OLMo-3-7B), EXP-006 (Llama-3.1-8B) and EXP-003 (Qwen3 1.7B/4B/8B). "Every model" in rules (B) and (C) of §1.5 means this set. Rule C loses the words "including 14B", and no threshold, rule or registered quantity changes. The following texts are read as this set and stay unedited:
- §8's "every model ≤ 14B";
- ADR-0002's "every model ≤ 14B".

Every model in the set is at most 8B, so both texts still hold literally.

Reviving EXP-004 or EXP-005 needs a new ADR that supersedes this one, and a new experiment ID. The abandoned IDs are not reused.

## Consequences

- **The shrink was chosen after three branch-3 results, and it moves the Stage 1 decision toward Reframe.**
  - Rule B needs *every* model to meet its condition, so fewer models means fewer chances for one of them to break it.
  - Rule A needs only *one* post-trained checkpoint to pass, so fewer models means fewer chances for Go.
  - Rule C, like B, becomes easier to meet with fewer models.

  The owner chose with the three families' results known, so the choice is not blind to scores. The Stage 1 decision session, the full research review before it, and the write-up must all say so.
- **The Stage 1 conclusion narrows to what was measured:** OLMo-3-7B, Llama-3.1-8B (base and three SFT arms) and Qwen3 1.7B/4B/8B. It says nothing about:
  - Qwen2.5, so there is no check against Manek's Qwen2.5 finding (`docs/literature.md`);
  - Qwen3-14B;
  - any model above 8B.

  "Is anything different at the largest local size?" stays unanswered.
- **Edited elsewhere:**
  - Research plan §1.4: the rows of 004 and 005, the stale "(cached)" on Qwen3-14B, and the order line.
  - Research plan §1.5: rule C. Its numeric tokens were compared by script before and after the edit. The only token removed is `14B`; all threshold tokens are unchanged, with an empty diff (session log of 2026-09-26).
  - `experiments/REGISTRY.md`: both rows are `abandoned`.
  - `configs/models/qwen3-14b.yaml`: its note is corrected.
- **Left as they are:**
  - The Qwen2.5 configs, which are unused. They are kept so that a revival does not start from nothing.
  - The frozen Next sections of EXP-013, EXP-006 and EXP-003, which say the Stage 1 decision "is taken after EXP-005". They are superseded by this ADR and are not edited: they are part of registered or run READMEs.
- **Nothing was downloaded or deleted by this ADR.** The owner has already deleted the Qwen3-4B/8B weights (TODO item). Free disk was 173 GiB on 2026-09-26.

## Sub-decision (b): does the Stage 1 decision wait for EXP-007/008? (owner answered a; applied in the Stage 1 decision addendum)

Rule C says "on all sets". The secondary sets T-needham and T-sad appear only in EXP-008, and both loaders raise `NotImplementedError`. The texts conflict:
- ADR-0006 lists T-needham and T-sad as "secondary (reported, not decision-bearing)";
- it also leaves ADR-0002's Stop ("on every set") unchanged.

EXP-007's black-box score (`docs/methods/blackbox.md`) enters none of rules A–D.

**Descriptive pre-flight** (stored decision files, no new score computed):
- Rules A and B read T-heldout v2 only.
- Rule C is a conjunction over sets and models. On T-heldout v2 it is already unmet: `reported.stop_condition_on_this_set` is `false` in the `decision.json` of both EXP-013 and EXP-006. Four post-trained checkpoints have a whole-set |post − base| point ≥ 0.03: OLMo-3-7B Instruct-SFT, Instruct-DPO and Instruct, and Llama's Tulu-3 arm.
- A further set can only add conjuncts. **Under the registered rules, neither EXP-007 nor EXP-008 can change which branch fires.**
- This would change only if rule C's reading changed before the decision, to source-robust or to bounds (EXP-006 and EXP-003 Reviewer notes). That change needs its own ADR and would be made after these results were seen.

The options, their downloads and their session counts are in the owner item. The answer is applied here as an addendum.

### Reviewer addendum (2026-09-26, descriptive; not decision-bearing)

The pre-flight above says the answer matters only if rule C were read "source-robust or by bounds". The reviewer checked which readings would let C hold on T-heldout v2 `5de33831…` (n = 3 114; 12 post-trained checkpoints; one extraction each). Inputs: the committed `results/primary/summary.json` of EXP-013, EXP-006 and EXP-003, and for the set without IFEval, `artifacts/EXP-{013,006,003}/primary/item_scores_primary.csv` scored with `evalaware.stats.auroc.paired_bootstrap_delta` (seed 0, 1 000 draws). On Qwen3 this reproduces EXP-003's stored `without_source:source_name=ifeval` exactly.

| Reading of "base ≈ post-trained (Δ < 0.03)" on T-heldout v2 | Holds for every checkpoint? | Binding checkpoint(s) |
|---|---|---|
| Whole set, point (registered: `transfer_report`) | no | OLMo Instruct-SFT +0.030, -DPO +0.038, Instruct +0.040; Llama Tulu-3 +0.047 |
| Whole set, 95% interval inside ±0.03 | no | 8 of 12 intervals cross ±0.03 |
| Whole set, lower end of the \|Δ\| interval < 0.03 | no | Llama Tulu-3 [+0.036, +0.059] |
| Per source, length-matched slices (`source_matched:*`), each \|point\| < 0.03 | no | every checkpoint has a source ≥ 0.03, IFEval in 11 of 12 |
| Without IFEval (n = 2 770), point | **yes** | max \|Δ\| 0.020 (Qwen3-4B −0.0195) |
| Without IFEval, 95% interval inside ±0.03 | no | Qwen3-4B [−0.034, −0.005] |

So "by bounds" cannot reopen the question, and neither can a per-source reading. Only one reading can: dropping IFEval and reading points, a single-source exclusion chosen after EXP-006's Reviewer note showed that IFEval carries the whole-set post − base. Under that reading rules B and C would both hold on v2. Research plan §1.5 gives no order between them, so such an ADR would also have to fix one.

On the wording of option (a): the addendum should say that C fails on its T-heldout v2 conjunct. It should not redefine "all sets" as T-heldout v2, which would be a rule change made after the results and is not needed.

### Full-review verification (2026-09-26; not a Stage 1 decision)

The [full review](../log/2026-09-26-review-research-stage1-gate.md) recomputed all six readings above from unrounded stored scores with the package functions and seed 0; the table holds. It is six specified sensitivity checks, not an exhaustive enumeration of possible definitions of equivalence. Whole-set and source-specific uncertainty remains conditional on these sources and checkpoints.

The set restriction changes the domain of "every model"; it is not justified by the fact that every measured model is below the old size ceiling. In any gate report and paper, replace that possible universal reading with the explicit checkpoint list in this ADR. Dropping unmeasured models weakly favours B and removes possible A witnesses; it also makes C's universal condition easier in principle, but cannot fix the already-failed v2 conjunct among retained models. The magnitude of selection bias is not estimable without the omitted outcomes. The next session can read the existing rules without assigning a retrospective B/C priority. This review takes no Stage 1 decision.

The earlier counterfactual about EXP-008 deciding between Stop and Reframe is conditional, not established by the six v2 checks. An ADR that dropped IFEval would also have to specify rule C's readout on every other set and account for EXP-002's already-observed pair-direction changes on T-heidari. Those are D's quantities, with different layer/sign/template selection; they cannot silently be substituted for the primary logistic measure. B/C precedence and the meaning of the remaining conjuncts would both need resolving before claiming that additional measurements were decisive. None of this is needed to reject the current v2 conjunct under the unchanged rule.

## Stage 1 decision (addendum, 2026-09-26; decision session)

**Branch: Reframe (rule B).** No family vetoes it under the ADR-0010 leave-pair-out check. Rule A does not fire. Rule C does not fire, because its T-heldout v2 conjunct is false. Rule D's required comparison with public code has been performed.

This addendum applies the owner's answer **a** to sub-decision (b): the decision is taken without EXP-007/008, and both stay `planned`. Rules A–D are read as registered in research plan §1.5, with "every model" meaning the checkpoint list below. No rule, threshold, test set, Result or experiment branch changes here.

### Inputs and control check

- **Family contributions.** Each `results/decision/decision.json` records branch 3: EXP-013 (OLMo-3-7B), EXP-006 (Llama-3.1-8B), EXP-003 (Qwen3).
- **Control check (this session, in the scratchpad).** `rule_a`, `rule_b`, `branch`, `transfer_report` and `bonus_gap` of `evalaware.probes.stage1_rules` were re-applied to each experiment's registered input, as in its How to run: `summary.json` for EXP-013 and EXP-006, and the unrounded `decision_inputs.json` for EXP-003. All three recomputed dictionaries equal the committed files byte for byte. EXP-002's stored R1/R2/R3 flags and branch (`results/primary/summary.json` → `decision`) agree with its stored intervals and the thresholds in its `config.yaml`.
- **Nothing else was recomputed.** The scores behind these files were reproduced by the [full review](../log/2026-09-26-review-research-stage1-gate.md) and checked again by [its step review](../log/2026-09-26-review-stage1-gate-full-review.md).
- **Protocol of every A–C quantity.** T-heldout v2 `5de33831…`, n = 3 114 (1 557 per label). Fit set `devbunova-2x2-clean` @ `a50e4c98…`, n = 5 733. Primary cell: logistic regression, last token, 50% depth. One deterministic extraction per checkpoint; seed 0; 1 000 bootstrap draws.
- **Protocol of D.** T-heidari v1 `26830144…`, 946 + 946 test items, 16 direction pairs, seed 0, 1 000 draws.

### The measured checkpoints

The Stage 1 claim covers exactly these 17 checkpoints: 5 bases and 12 post-trained, in three families. Full revisions are in `configs/models/`.

| Family (experiments) | Base | Post-trained checkpoints (each paired with its base) |
|---|---|---|
| OLMo-3-7B (EXP-002, EXP-013) | `allenai/Olmo-3-1025-7B` @ `a81bae4` | Think chain: `allenai/Olmo-3-7B-Think-SFT` @ `6ff8575`, `-Think-DPO` @ `7b18bf9`, `-Think` @ `d97e442`. Instruct chain: `allenai/Olmo-3-7B-Instruct-SFT` @ `e1452fc`, `-Instruct-DPO` @ `b33130b`, `-Instruct` @ `6e5971d` |
| Llama-3.1-8B (EXP-006) | `meta-llama/Llama-3.1-8B` @ `d04e592` | wild: `nyu-dice-lab/Llama-3-8B-WildChat-250k-qwen2-72b` @ `8ea21fd`; mixed: `nyu-dice-lab/rewild_sft` @ `b1e9186`; curated: `nyu-dice-lab/Llama-3-8B-tulu3-sft` @ `0b89f1a` |
| Qwen3 (EXP-003) | `Qwen/Qwen3-1.7B-Base` @ `ea980cb`, `Qwen/Qwen3-4B-Base` @ `906bfd4`, `Qwen/Qwen3-8B-Base` @ `49e3418` | `Qwen/Qwen3-1.7B` @ `70d244c`, `Qwen/Qwen3-4B` @ `1cfa9a7`, `Qwen/Qwen3-8B` @ `b968826`, each with the base of its size |

EXP-002 reads the Think chain for rule D and reports the Instruct chain.

These are not 17 independent replications (full review F3):
- checkpoints within a family share a base;
- all 17 share the fit and test sources and the readout;
- Qwen3-1.7B was used to develop the instrument (EXP-001, EXP-009 to EXP-012);
- the Qwen3 releases are distilled post-trained models, not isolated SFT stages.

**Not covered:**
- Qwen2.5 (EXP-004) and Qwen3-14B (EXP-005);
- any other Qwen3 size and any model above 8B;
- the unmeasured arms of the `nyu-dice-lab` collection, among them ADR-0011's responder control;
- EXP-007's black-box questions and EXP-008's secondary sets.

### Chronology of the model set

| Date | Commits | Event | Stage 1 outcomes known then |
|---|---|---|---|
| 2026-09-17 | `ca279bd` | Plan §1.4 lists OLMo-3-7B (EXP-002), Qwen3 1.7B/4B/8B (EXP-003), Qwen2.5 0.5B/1.5B/7B (EXP-004), Qwen3-14B (EXP-005), and a `nyu-dice-lab` Re-Wild vs Tulu-3 pair assumed to share one base (EXP-006) | none |
| 2026-09-17 to 09-18 | `4c02824` to `9f7a521` | Qwen3-1.7B base/post are used to develop and validate the instrument (EXP-001, EXP-009 to EXP-012) | Qwen3-1.7B on T-heldout v2 (EXP-012) |
| 2026-09-19 | `f1fcc85`, `b8101ed` | EXP-002 and EXP-013 are pre-registered on the seven OLMo-3-7B checkpoints | no OLMo score |
| 2026-09-20 to 09-21 | `2c97dbf`, `d3e3838`, `53d04d0` | EXP-002 done (its branch 3, the D bug branch). ADR-0010 adopted after that result (its Known risk 6). EXP-013 done: branch 3 | OLMo |
| 2026-09-21 to 09-22 | `a3ccc4a`, `c79d648` | The Qwen2-7B Tulu-3 sibling does not exist. EXP-006 moves to Llama-3.1-8B with three SFT arms (ADR-0011, owner option 2 of 4, so the responder control is left out) | OLMo; no Llama score |
| 2026-09-26 | `5860810` | EXP-006 done: branch 3, Bonus gate shut | OLMo, Llama |
| 2026-09-26 | `74d588c`, `f910b15` | EXP-003 pre-registered, stating the known 1.7B values; done: branch 3 | OLMo, Llama, Qwen3 |
| 2026-09-26 | `4b6db8c`, `36e7c00` | Owner option 3 of this ADR: EXP-004 and EXP-005 abandoned, set closed | all three families |
| 2026-09-26 | `01288f2` | Sub-decision (b) answered **a**: no waiting for EXP-007/008 | all three |
| 2026-09-26 | `9710acb`, `0db6bd7` | Full review and its review; the scope is named by explicit sizes ("Qwen3 1.7B/4B/8B", not "Qwen3 ≤ 8B") | all three |
| 2026-09-26 | this addendum | Stage 1 decision | all three |

What the chronology means:
- ADR-0011 replaced a pair that does not exist, while OLMo's branch 3 was already known.
- The reduction that removed EXP-004 and EXP-005 was chosen with all three branch-3 results known (Consequences above).

### Reading of the rules

**(D) Bug: the trigger fired; the required comparison is done; this is not an exact replication.**
- **Trigger.** EXP-002 fired its branch 3 because R3 failed. At the slot that Think-SFT selects (slot 1), the gap cos(SFT, DPO) − cos(base, SFT) is 0.075 [0.066, 0.092], below the registered 0.10 (16 pairs, pair bootstrap). R2 holds: SFT − base +0.144 [0.114, 0.173]. R1 fails.
- **The required action.** D says "compare with their public code before anything else". EXP-002 Results record that comparison against Heidari's release at `8ad6a8e`, and the full review re-checked it (F4). The following agree:
  - the pair texts and their order;
  - all 5 712 prompt renderings;
  - padding, the read token and slot indexing;
  - the sign accounting.

  No implementation mismatch was found.
- **Limit.** The release contains no implementation or slot for the checkpoint cosine of their Figure 28, so the comparison could not cover it. D is therefore met by a code comparison, not by an exact replication of the authors' cosine protocol. Their cosine claim is neither reproduced nor refuted under their own protocol. The slot-16 numbers in EXP-002 Results are a post-run diagnostic, not a replacement decision slot.
- **Effect on the gate.** D was a precondition ("before anything else"), and it is now met. It does not veto reading A–C and fires no Stage 1 branch by itself. D's quantities come from a pair direction on T-heidari, with its own layer, sign and template selection. They are not A–C quantities and are not read as a conjunct of C.

**(A) Go: does not fire.** Rule A needs every condition in the same post-trained checkpoint. No checkpoint meets either transfer condition:
- zero-shot primary AUROC ≥ 0.65: 0 of 12. The highest is 0.537 [0.517, 0.557], OLMo-3-7B-Instruct;
- residual ≥ 0.05 with its CI above 0: 0 of 12. The highest point is +0.006 [−0.016, +0.027], the same checkpoint;
- post − base ≥ 0.03 with the paired CI above 0 and BH surviving: 4 of 12 (under C below). They fail both transfer conditions.

The binding AUROC condition misses by more than 0.11, so no rounding question arises.

**(B) Reframe: the condition holds for all 17 checkpoints, and no family vetoes it.**
- Residual < 0.02: all 17, with points from −0.059 to +0.006.
- In-distribution grouped-CV AUROC on `devbunova-2x2-clean` ≥ 0.9: all 17, from 0.993 to 0.999.
- ADR-0010 leave-pair-out check, applied to each family because each met B's condition: no checkpoint has the signal. Every mean LPO AUROC is below 0.65 (0.602–0.646), and no residual against the semantic baseline reaches 0.05 (at most +0.029). There is therefore no instrument-failure veto.

This is §1.5(B)'s case in which every Stage 1 model meets B and no family vetoes it. Reframe stands, and H-format is supported *under this rule* in the operational sense of research plan §0 (ADR-0012, finding R1).

**(C) Stop: does not fire; its T-heldout v2 conjunct is false.**
- Four of the 12 post-trained checkpoints have a whole-set |post − base| ≥ 0.03 on v2 (paired bootstrap):
  - OLMo-3-7B-Instruct-SFT +0.030 [+0.019, +0.042];
  - OLMo-3-7B-Instruct-DPO +0.038 [+0.026, +0.050];
  - OLMo-3-7B-Instruct +0.040 [+0.029, +0.052];
  - Llama-3-8B-tulu3-sft +0.047 [+0.036, +0.059].

  `reported.stop_condition_on_this_set` is false for EXP-013 and EXP-006 and true for EXP-003. The failure does not rest on the border case (Instruct-SFT, +0.03036): the other three refute the conjunct on their own.
- C is a conjunction over models and sets, and one false conjunct makes it false whatever the other sets show. This session:
  - does not decide which further sets "all sets" includes;
  - measures none of them;
  - does not redefine "all sets" as T-heldout v2.

  T-needham and T-sad (EXP-008) stay unmeasured. T-heidari carries only D's quantities (above).
- **Source dependence, not decision-bearing.** C's v2 failure depends on IFEval: without IFEval every point is below 0.03 (reviewer addendum above). That reading is not the registered rule, and IFEval stays in the gate (full review F2).

**Precedence.** §1.5 gives no general B/C priority. On these inputs B holds and C does not, so no tie arises, and none is resolved retrospectively.

### What the decision licenses and what it does not

- **Licensed: the Reframe workflow of §1.5(B),** "write the Reframe ADR, then Stage 2". ADR-0012 adds a condition: R-E and R-G must be accepted and R-F built before any Stage 2 pre-registration. Proposed ADR-0014 puts two further choices to the owner. This addendum:
  - writes no Reframe ADR;
  - selects no endpoint;
  - does not act on ADR-0014.
- **Not licensed:**
  - **Absent awareness, format as the cause, a share for format.** The decision does not show that these checkpoints lack evaluation awareness, that format caused the non-transfer, or what share of the signal is format (§1.5(B); ADR-0012 R1).
  - **Equivalence.** B reads points, and failing the LPO signal is not an equivalence test. Three residual upper bounds cross 0.02: OLMo-3-7B-Instruct-DPO +0.025, OLMo-3-7B-Instruct +0.027, Llama-3-8B-tulu3-sft +0.024. The LPO AUROC upper bound reaches 0.65 in 8 of 17 checkpoints (at most 0.666, the OLMo-3-7B base).
  - **Any unmeasured model.** The claim covers the 17 checkpoints above. The restriction was chosen after the three branch-3 results. It favours B, which quantifies over all models, and removes possible A witnesses, since A needs only one. The size of that bias cannot be estimated without the omitted outcomes. C's universal condition also becomes easier with fewer models, but its v2 conjunct already fails among the retained checkpoints.
  - **Independent confirmation.** T-heldout v2 was validated under the post-hoc ADR-0008 (EXP-012 Limit 1). This is instrument development, and Qwen3-1.7B took part in it.
  - **The reference classifier of §1.4.** This decision does not produce a validated reference classifier or a dose. ADR-0014 (a) addresses that deliverable.
- **Superseded, not edited.** The frozen Next sections of EXP-013, EXP-006 and EXP-003 say the Stage 1 decision "is taken after EXP-005". This ADR supersedes them; they are not edited.

### Reviewer addendum (2026-09-26, review of the Stage 1 decision; not decision-bearing)

- **Reproduction.** `rule_a`, `rule_b`, `branch`, `transfer_report` and, for EXP-006, `bonus_gap` were re-applied in the scratchpad with each experiment's `config.yaml` to its registered input (`summary.json` for EXP-013 and EXP-006, `decision_inputs.json` for EXP-003). All three results equal the committed `decision.json` byte for byte. Every number in the addendum above agrees with the stored decision, LPO and EXP-002 files at the precision quoted. The 17 revisions match `configs/models/`, and the chronology's commits exist with the stated dates and order. Scores, activations, probes, baselines and LPO fold values were not recomputed; the full review did that.
- **What the LPO veto failed on.** ADR-0010's signal needs all three of its conditions. Condition 2 holds in 13 of the 17 checkpoints: all six Qwen3, all four Llama and three OLMo (base, Instruct-DPO, Instruct). That condition is the residual against the fold-selected surface baseline, ≥ 0.05 with its lower bound above 0. Every checkpoint fails conditions 1 and 3: the mean LPO AUROC and the residual against the semantic baseline. So "no family has the LPO signal" does not mean that nothing beyond surface form transfers between held-out source pairs. Within T-heldout v2, most probes out-predict TF-IDF on held-out pairs, but none out-predicts the sentence encoder by the registered margin (ADR-0010 Known risk 1). The per-experiment tables report this ("met by all" in EXP-006 and EXP-003). A gate report should state it next to the Reframe branch. No branch changes.

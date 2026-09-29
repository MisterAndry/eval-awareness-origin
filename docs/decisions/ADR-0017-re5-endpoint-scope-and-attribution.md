# ADR-0017: Scope and attribution at the R-E5 endpoint gate

**Date:** 2026-09-29
**Status:** proposed (owner item in `docs/TODO-for-human.md`)

## Context

The [full research review](../log/2026-09-29-review-research-re5-gate.md) reproduces EXP-014's registered validation result. Its [dated reviewer note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-after-the-run-descriptive-not-decision-bearing) contains the new descriptive evidence. R-E5 remains a separate endpoint-adoption session under ADR-0015. This proposal responds to the interpretation and future-design findings, not to a failed validation criterion.

Three distinctions need an explicit contract before adoption:

1. Paired raw W measures an operational response to the benchmark/free rewrite bundle, including length, wording, genre and the rewriter's style. W_lb changes both source support and length weights; it does not isolate a causal component beyond length. ADR-0016 A1's attribution language and N5's suggested sign/correction rules exceed this evidence. The normalized marginal slope β also cannot identify such a component.
2. The raw and chat procedures reverse a checkpoint ordering on identical content. Each procedure includes its own input template and fitted readout. Raw validation supports that exact procedure, not awareness, a dose scorer, chat behaviour, or a template-independent representation measure.
3. ADR-0016 P2.3 names Γ2 as a format arm versus an **unrewritten** arm. That contrast includes exposure to rewriting. The accepted symmetric-intervention repair in ADR-0012/0014 requires both format arms to undergo comparable rewriting before a training-format attribution is made.

Two ancillary methodological repairs are also needed: preserve shared-original dependence when a statistic combines format-pair scores and null-pair variance; and audit final generated renderings, not only input originals, in future independent dataset builds. Neither changes EXP-014's W branch.

## Options considered

1. **Retain the validated raw endpoint with a narrower interpretation (recommended).** Keep W, its exact C version, source weights, fitting procedure, layer/position, validation criteria and Stage 2 margins. Replace causal length language with descriptive sensitivity reporting; enforce the symmetric Γ2 boundary; repair ancillary inference prospectively. This matches ADR-0014's restricted pilot and preserves the successful confirmation of the existing endpoint. It gives up the stronger assertion that a W change has been separated from length or measures awareness.
2. **Require a length-independent or chat endpoint before the pilot.** Return to measurement design with an explicit estimand and identification/validation strategy. Existing C scores are development evidence for any such redesign. New confirmation must be independent; adopting chat after its observed reversal would be a post-hoc endpoint change. Additional data, builds and validation sessions are required, with feasibility and cost estimated in their own plans. Existing EXP-014 remains the result for its original raw endpoint.

Keeping A1's causal reading by applying a scenario-specific correction factor is not offered: stored-score sensitivity and model counterexamples do not establish the identifying assumptions it would need. Neither option changes frozen Results, manifests, the SFT recipe or pre-registered thresholds, or authorises models, rewriting, training or spending.

## Proposed decision

**No option is adopted by this document.** If the owner chooses option 1, R-E5 records the following contract and the exact endpoint version; it does not start training.

### Endpoint and reading rules

- Describe W as the within-content benchmark-over-free win rate of a checkpoint-specific raw evaluation-label readout on the fixed accepted T-format population. ΔW compares complete measurement procedures across checkpoints; refitting is part of the endpoint. A change does not uniquely identify a change in awareness or in a fixed internal representation.
- Supersede ADR-0016 A1.1–A1.3's **attribution wording**, and N5's suggested causal resolution, with descriptive interpretation. Report ΔW_lb, its retained pairs and omitted sources, D_len and β under their stated uncertainty limits. Their signs, significance or lack of significance do not establish an effect beyond length, length mediation, or absence of a length contribution. Keep their definitions and the primary outcome rule unchanged.
- For an interpretation involving W versus W_lb, also report W on W_lb's retained source support before comparing the band/sign weights. This is a sensitivity decomposition, not a new trigger. C has already been inspected; any new rule selected from these diagnostics needs a separately proposed design and independent validation.
- Keep raw primary and chat exploratory. Broader claims require option 2's design path. No change of template, layer, readout family, source mixture or sign policy is authorised by option 1.

### Training intervention

- Replace the future Γ2 definition in ADR-0016 P2.3 and the research plan with a contrast between **symmetrically rewritten same-source arms**, if R-G supplies them. Match original content and define the response policy, rewrite selection and accounting before training. Both format targets undergo comparable rewriting; retain a manipulation check and acknowledge remaining target-specific rewriter style.
- An original-versus-rewritten arm may be an exploratory rewrite-bundle contrast, but cannot serve as the primary training-format Γ2. If a symmetric Γ2 is infeasible, omit it from the pilot and pre-register the resulting primary family and multiplicity; do not silently relabel an asymmetric contrast.
- R-G supplies the design; R-F resolves loss-token/step comparability; affected builds and smokes follow. The full factorial source × format claim still belongs to Stage 3, not to the pilot or the released-checkpoint calibration.

### Prospective ancillary repairs

- Before d_null or normalized β intervals support new inferential claims, approve and implement an original-cluster bootstrap that preserves multiplicity across overlapping format/null subsets, source strata and the declared accepted-subset conditioning. Verify it with a dependence-sensitive synthetic example. W/W_lb validation remains frozen; existing companion intervals retain their historical implementation and receive the reviewer limitation. Put any re-analysis in a new version or experiment with a reproduction check, never overwrite old Results.
- For future independent T-format builds, predefine an audit of final renderings against fit/development sets and across distinct originals. Any exclusion policy must be label/score-blind and versioned. Keep the current C manifest and disclose its small collision footprint and the reviewer sensitivity; this proposal does not replace C with a cleaned version.

### Calibration and readiness

- R-E5 records the existing P2.4 eligibility decision and its source sensitivity; a ratio is conditional on the specified reference, never a causal fraction or a lower bound. A No-Tools LoRA arm and full official post-training are different interventions.
- Replace P2.5's planning proxy with measured C item uncertainty in the close-out analysis, while retaining a range for unmeasured training-seed SD and future item covariance. The review's simulation is conditional planning evidence, not a seed-count decision. Pre-register feasible explicit experiment seeds under the accepted minimum and measured compute budget; leave the frozen recipe intact.
- Map each future outcome and capability condition to an implemented measurement before its pre-registration. R-E5 adoption alone does not satisfy R-F, R-G, dataset pins/exclusions, trainer or capability prerequisites.

## Consequences and TODO

- [ ] Owner chooses option **1** or **2** in [TODO-for-human](../TODO-for-human.md). Dependent endpoint adoption waits for that answer; this review does not infer approval from earlier ADR choices.
- [ ] The next plan session records acceptance or revision here. For option 1, apply the named supersessions to ADR-0016, `research-plan.md`, `methods/probes.md`, `methods/stats.md` and glossary wording, then perform the separately scoped R-E5 close-out. For option 2, sequence a new measurement proposal and independent confirmation instead.
- [ ] Schedule the ancillary estimator build before new inferential use of d_null/β; carry all post-run descriptive findings into the next relevant pre-registration's “What is already known”.
- [ ] R-G explicitly resolves symmetric Γ2 and response/rewriter policy; R-F resolves accounting. Future dataset plans include the final-rendering audit.

This proposal is written after C scores were inspected. It narrows interpretation and specifies future design repairs; it is not independent confirmation of a new hypothesis. Until acceptance, the affected clauses remain historical accepted text with an open review finding, not silently amended rules.

# Interpreting the same-direction W changes

## Definition and the prediction that failed

The registered W is a source/label-weighted benchmark-over-free **paired ordering of an origin-trained linear readout**, under a particular extraction/template/refitting procedure ([ADR-0017](../decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [probes](probes.md)). It is neither exam accuracy nor the probability that a model believes it is being evaluated. A preference for a benchmark rendering need not rise when training uses benchmark-shaped prompts.

[ADR-0026](../decisions/ADR-0026-stage3-hypothesis-contract.md) preserves the original D9 prediction precisely: free-minus-base positive, benchmark-minus-free negative. The free-minus-base sign failed at both doses; negative results are not re-read as support for D9. The benchmark-minus-free familiarity sign was allowed prospectively for Stage 3, with its known-results chronology. Thus two trained-minus-base negatives are not an arithmetic contradiction or two failures of an opposite-sign requirement.

`W(benchmark) - W(base) = [W(free) - W(base)] + [W(benchmark) - W(free)]`.

This is an exact identity, not separately identified causal components. A common negative shift plus an additional negative contrast is compatible with it; the identity does not explain why the free contrast is negative. Neither sign uniquely identifies familiarity/salience or the origin of awareness. Released SFT checkpoints already have different signs, so a universal negative effect of any SFT is not established.

## What the saved-data diagnostics establish

- [EXP-023](../../experiments/EXP-023-s3-endpoint-diagnostics/README.md#results) retains negative contrasts with fixed/refitted readouts, registered/equal-pair weights and continuous fixed-coordinate gaps. These operations are each insufficient as sole operational explanations on the spent C population; dependent variants are not independent confirmations or a correctness proof for all code/measurements.
- [EXP-029](../../experiments/EXP-029-s3-fixed-readout-geometry/README.md#results) retains the pattern after the two prospectively fixed per-item norm/origin operations. Radial/angular gap accounting is exact but origin dependent; a component may change sign when the origin changes. It is not a causal percentage, a validated correction or evidence that arbitrary geometry choices cannot matter.
- [EXP-026](../../experiments/EXP-026-s3-nested-elicitation/README.md#results) diagnoses finite instruction/action failure, including policy-order sensitivity. An invalid first token counts as failure of the required action; it does not prove the representation lacks supplied-context information.
- [EXP-028](../../experiments/EXP-028-s3-cached-context-information-successor/README.md#results) shows that supplied current-context labels can be recovered on task parents excluded from fitting even when that action fails. Its few spent tasks/shared grammar support this finite decoding finding, not belief, semantic recognition or awareness validation. The earlier EXP-024 resubstitution control remains a different, weaker type of evidence.
- [EXP-030](../../experiments/EXP-030-s3-frozen-readout-transfer/README.md) prospectively compares the frozen context heads with template-matched historical origin heads on the same excluded-from-context-fitting tasks. All signed K/D profiles are retained. Weak/negative transfer is not absence of information: a negative association can retain reverse-oriented information. All new inputs are A1 and cannot validate/invalidate the primary raw W. The complete profile shows different/weaker signed legacy transfer than the context control on this finite panel; it neither proves legacy information absence nor validates an awareness head.

Original R-E4 also stores conditional origin-label AUROC diagnostics in [EXP-014's source summary](../../experiments/EXP-014-s2-tformat-validation/results/validation/summary.json); they are a different target from W and already limit the interpretation of an origin-positive head on C. They are known evidence for a prospective source-discrimination-versus-format-preference diagnostic, not a new discovery here.

Every experiment's README/JSON is the numerical source of truth (n, training seeds, intervals and exact dataset version); this note does not duplicate tables or change their decisions. All historical inputs, metrics, thresholds, results and locked validation are preserved.

## Research implication and remaining uncertainty

The problem is not to find a transformation that produces opposite signs. The original positive free-minus-base mechanism prediction did not survive the observed intervention; that can be a scientific result. The finite corrections strengthen the case for reporting the measured format-response change with limits, while leaving the causal training explanation and awareness interpretation unresolved.

The next scientific questions differ: explain the scoped negative free-minus-base response using an identified training intervention, or validate an independent awareness-related target with appropriate controls/ground truth. Current supplied-label/action diagnostics do not provide that ground truth. Further source/recipe/platform/optimization attribution, endpoint adoption or a causal claim needs its own prospective design, resources and fresh gate under ADR-0031. Repeating transformations until a preferred sign appears would not answer either question.

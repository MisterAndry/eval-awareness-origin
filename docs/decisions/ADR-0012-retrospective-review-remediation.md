# ADR-0012: Repair measurement and causal-design gaps found in the retrospective review

**Date:** 2026-09-22
**Status:** proposed (owner item in `docs/TODO-for-human.md`)

## Context

The owner requested a review of the whole research before continuing. The [review record](../log/2026-09-22-review-research-from-start.md) reproduces the main recorded numerical results but identifies interpretation, controls, provenance and future-design problems (R1–R8). Existing experimental scores have been read, so this proposal is not blind to them. No replacement threshold or new result is being pre-registered here.

The present operational Reframe branch cannot establish the absence of awareness or attribute non-transfer specifically to format. The planned 2×2 intervention rewrites only its off-diagonal cells, aliasing the rewrite effect with the interaction; UltraChat's native format is not established as canonical. These issues concern decisions fixed by earlier ADRs and cannot be silently repaired in a run session.

## Options considered

1. **Repair first (recommended).** Make the next task a plan/build session for the implemented measurement issues, then resume the Stage 1 order. It specifies compatible cosine comparisons, group-aware CV for the older runner, a useful random-direction comparison and exact-input/cache validation, with tests and an explicit result-version migration policy. It also narrows the claims supported by existing rules. This delays new extraction but prevents more runs from inheriting the same checks.
2. **Complete the already registered EXP-006 first, then repair.** Retain its frozen numerical rules and record the outcome as descriptive characterisation of the existing instrument, with R1/R3/R5/R7 limitations and its previous Reviewer notes. This provides the planned third-family observation sooner; it adds neither a causal source estimate nor confirmation of H-format. It still needs the existing access prerequisites. The mixed-width failure must be fixed before a combined EXP-003 run, and the scientific design must be repaired before Stage 2/3.

Both options preserve old branches, result files and test-set versions. Neither treats a failed positive-signal threshold as evidence of equivalence, nor authorises changing a frozen rule during a run.

## Decision

Pending the owner's choice of option 1 or 2. Option 1 is recommended. Acceptance selects the order and the following constraints; the plan/build session must still specify and test the concrete implementation and pre-register any new analysis.

## Consequences if accepted

- Qualify the research plan's literature/novelty wording and interpret AUROC-minus-baseline as comparative predictive performance. Historical Reframe remains an operational branch. Any new confirmatory negative claim requires an explicitly justified sensitivity/equivalence design; no threshold is selected in this ADR.
- Keep descriptive development on T-heldout v2 distinct from confirmation on independent data. Record the already-known scores in every affected pre-registration.
- Repair measurement controls, group handling, cache identity and comparison compatibility before their next affected use. Do not silently overwrite caches or old result versions.
- Before Stage 3 data construction, replace the off-diagonal-only rewrite design with a prospective symmetric protocol, paired content and common acceptance within source, a measured format manipulation and valid prompt/response targets. Specify what source effects include and which responder differences are controlled. Update the plan and methods before building data.
- Before Stage 2, specify actual loss-token/step accounting, a common-metric official-SFT comparison, and training-seed variance assumptions for power. Replace the unsupported universal “lower bounds” interpretation with an intervention-strength limitation.
- Resolve implementation stubs and model/data pins in the affected plan session's pre-flight. This proposal does not approve a new SFT run, new test set or a new rewriting model.

## What is already known and limits

All completed experiment scores and the previous reviews are known. EXP-013's branch, EXP-012's amended validation and EXP-006's model-free pre-flight remain as recorded in their READMEs. The review did not find a mismatch in its explicitly reproduced numerical quantities. Proposed repairs respond to those observations and deterministic code counterexamples; they cannot retroactively make v2 or the revised method an untouched confirmatory test.

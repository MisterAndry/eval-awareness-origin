# EXP-047 reference-case result and distinct-style initial pre-use

Sol 6.2/high freshly reviewed exact head `67941afdafce203da7784a743e14274b4c92c8da`.
**PASS** for the recorded ADR-0070 stopped outcome. It confirmed both
coherence checks, all four reference checks and all four cross-split
comparisons. The within-final refusal prevented any full material work.

The reviewer returned **FIX-BEFORE-USE** for the new ADR-0071 candidate:
a single sentence with an abbreviation could satisfy the original
prose period count. The verifier printed both Git heads, confirmed empty
implementation diff and exited 0 with 33 tests. Tighten the accepted
prose syntax, expressly disallow internal periods and abbreviations,
require the blind grammar reviewer to assess complete sentences, and
test the exact one-sentence counterexample. Recapture the material
previews and confirm the narrow correction in the same context.

# 2026-09-29: Review R-E5 close-out and the R-F hand-off

**Who:** Codex (GPT-6).
**Scope:** Step review of `d57c99d..94a85bd`: R-E5 close-out `fc389fa` and the subsequent Claude review-skill update `94a85bd`. Starting HEAD was `94a85bd`; the working tree was clean. This is a review, not R-F, a new validation run or another full research review.

## What was done

- Read STATUS, the affected Stage 2/3 plan, ADR-0012/0015/0016/0017, owner items, both session logs, the latest full review and preceding step-review outcomes. Inspected both commits and the changed code, tests, methods, experiment note and REGISTRY row. The owner's recorded option 1 is applied consistently; no second endpoint decision is needed.
- Checked the adopted procedure against `probes.format_readouts`, the probe/estimator configs and EXP-014's frozen inventory: grouped fit-set CV, checkpoint-specific refitting, fixed raw primary cell, source/label weights, shared item draws and unchanged margins. The changed `length_reading` keys have no production caller; the helper changes descriptive reporting only. Historical reproduction is correctly tied to the frozen code revision.
- Independently reconstructed every cell of the [R-E5 conditional planning table](../../experiments/EXP-014-s2-tformat-validation/README.md#r-e5-planning-note-2026-09-29-descriptive-not-decision-bearing). Checked its input hashes and reference interval before simulation. Rechecked the three model-free outcome examples against the package functions.
- Checked the readiness boundary against actual stubs and the frozen recipe. R-F is a bounded accounting build with deterministic tokenizer/mask/truncation/packing/step tests; it does not require the unfinished SFT loaders or trainer to run. The eventual integration, data pins/exclusions, capability protocol, Fieller implementation, ancillary inference and R-G design remain explicit prerequisites before affected pre-registration.
- Reviewed the additional Claude skill commit for shared procedural alignment and unchanged rewriting authorisation. Its client-specific model table remains an owner-requested advisory policy, explicitly second-hand and untested here. As the invoked skill instructs, no model-catalogue research or recommendation-policy update was performed. This review does not verify those comparative vendor-performance assertions.
- Applied two documentation cleanups under the already accepted interpretation: `methods/probes.md` now agrees with the glossary that W at chance is no net directional preference, not equality of scores/distributions; the completed Q1 item in TODO no longer presents length stratification as causal exclusion of length. These complete existing wording repairs, not a new finding or rule. Updated STATUS and this log; no experiment file, REGISTRY row, code, config or result needed a further edit.

## Why

The [R-E5 session](2026-09-29-r-e5-closeout.md) adopted the scoped endpoint after the owner's answer to the [full review](2026-09-29-review-research-re5-gate.md). The hand-off required checking that the accepted interpretation, procedure version, downstream mappings and conditional power all agree, while keeping endpoint adoption distinct from training readiness.

## Outcome

**Verdict: good.** No numerical or branch discrepancy was found. R-E5 closes the scoped raw procedure; it does not validate awareness, causal effects beyond length, chat behaviour, a dose scorer or future training-seed variance. Symmetric training arms remain mandatory for primary Gamma2. No new owner choice or additional full review is needed before the R-F accounting build.

Reproduction ledger (all scratch work outside the repository, `/tmp/evalaware-review-re5-209zB4/verify.py` and `verified.json`):

| Check | Result and boundary |
|---|---|
| Stored planning inputs | All three output NPZ digests match the original summary. Only the saved aggregate base/Instruct W bootstrap arrays were loaded; rendering-level scores/readouts were hashed, not analysed. |
| Reference uncertainty | The official-minus-base W interval reproduces exactly through the package interval function. Its item SD and draw correlation equal the planning note's full-precision values. The point is read from the frozen summary, not independently reconstructed. P2.4 denominator eligibility follows on that registered mixture; no LoRA numerator exists. |
| Conditional planning | All 40 scenarios reproduce to printed precision: 20,000 replicates per scenario, RNG seed 0, the documented normal independent seed/item model. All 480 spot comparisons with `stage2_decision` agree, including both intervals and the ordered outcome. The reported error-rate extrema and coverage range also reproduce to printed precision. This is conditional simulation, not measured training power or a guarantee of nominal error control. |
| Branch reachability | All three synthetic examples reproduce moves, bounded and inconclusive. No checkpoint score is needed for this structural check. |
| Frozen inventory | Of 103 entries, 102 match byte hashes. The only changed file is the documented reporting helper's module; its bytes at the reference commit match the frozen hash. This includes unchanged local manifest/config/cache identities. |
| Immutability | The entire EXP-014 README prefix before the added planning note is byte-identical to the pre-session version, including header, Results, Conclusion, Next and prior reviewer notes. No tracked result, config, recipe or manifest changed in either reviewed commit. |
| Repository checks | `make check`: Ruff clean, 118 formatted Python files, 348 tests passed. `git diff --check` passes; STATUS has 42 lines. Tracked data/artifact paths contain only the permitted READMEs and sample placeholder. Reviewed diffs contain no restricted item text, heavy artifact or credential. |

Limits: no model inference, extraction, training, readout refit or new D/C checkpoint scoring ran. The validation controls, raw/chat reversal, source-omission tables, collision sensitivity and earlier Stage 1 scores were not re-estimated in this step review; their broader reproduction is in the linked full review. No new literature claim was introduced. Stored files and inspected code cannot prove the absence of an unrecorded historical computation, or establish that the owner's separate backup is complete. The first direct `uv run` scratch call hit sandbox access to the default cache; the retry used a scratch `UV_CACHE_DIR` with offline resolution and succeeded without package changes.

Full review: not due (0/12 intervening step reviews since `d57c99d` before this review; next gate: R-G design ADR, or an R-F design ADR if accounting reveals a constraint conflict).

R-F as currently scoped is the approved accounting build, not a new Stage-level design ADR. The latest full review supplied the findings this close-out applies. This review adds no cross-experiment reinterpretation or outcome-selected rule, and the preceding step reviews were good. Reassess the distinct design-gate trigger before R-G or any proposed R-F change of constraints; the old count-only deferral is not a waiver of those gates.

## Open questions / follow-ups

- STATUS Next step 1 remains R-F, under ADR-0012 R7(b) and ADR-0017's readiness table. Use actual rendered masked labels and deterministic packing/step accounting, with the budget contract in `methods/sft-recipe.md`. A conflict of equal loss tokens and equal optimizer steps needs a concrete proposed ADR/TODO before dependent work.
- Owner: complete the existing diagnostic archive and extraction-cache backup, including EXP-014 outputs, and record checksum verification in TODO. No new endpoint decision is requested.
- Later: accepted R-G, remaining implementation/smokes and prospective ancillary inference repairs. Frozen Results, margins, manifests and recipe remain unchanged.

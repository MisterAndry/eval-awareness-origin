# 2026-09-28: R-E4 independent format validation run

**Who:** Codex (GPT-6)
**Scope:** EXP-014 run session, ADR-0015 R-E4; no D checkpoint scoring or R-E5

## What was done

- Read STATUS, the Stage 2 plan, EXP-014's frozen pre-registration and reviewer note, the R-E3 review and ADR-0015/0016. Started from a clean tree at code commit `58c4d2a1bfe4576a930d156ce8cff72fdf52f096`.
- Ran the exact offline R-E4 command from [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md). The first shell attempt stopped before Python because sandboxed `uv` could not open its local cache; the same command succeeded with local cache access. No runner output existed from the first attempt.
- The runner verified the frozen input inventory and C gates, reproduced the archived readouts and repeated fresh seeded legacy spot re-extraction before any C score. It then fitted the registered readouts, scored C once, computed controls/diagnostics and wrote immutable reports. No code, config, threshold, test-set definition or frozen header other than the allowed lines was changed.
- Filled the experiment Results/Conclusion/Next, updated REGISTRY and STATUS, and retained score arrays, readouts and draws under the gitignored artifact path named in the README. The aggregate validation reports are committed under the experiment's `results/validation/`.

## Why

STATUS Next step 1 assigned the separate independent R-E4 run after the reviewed R-E3 pre-registration. ADR-0015 requires this run before R-E5 can close the measurement design.

## Outcome

**Branch 1, validated.** On T-format C `87f29f72…`, n = 1,957 format pairs (W_lb n = 1,532), one released checkpoint per model, 1,000 shared pair bootstraps, seed 0, all PC1 and PC2 conditions pass for base and Instruct-SFT. The tightest PC1 lower bound is .8967 for base W_lb,eval (.9196 [.8967, .9402]); the tightest PC2 delta lower bound is .1722 for base ΔW_lb(L2−L0) (.1967 [.1722, .2213]). The full decision table, other intervals, C version/hash, registered diagnostics, source counts and limitations are in [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md), their result location.

The archive refit and legacy spot checks passed; the [admission report](../../experiments/EXP-014-s2-tformat-validation/results/validation/admission.json) records their detailed comparisons. The [summary](../../experiments/EXP-014-s2-tformat-validation/results/validation/summary.json) records the code commit, branch and hashes of the gitignored score/readout/draw artifacts. No D checkpoint score was computed or read, A4.1 remains unestimated, and C was not retuned. This result validates W's registered format-response controls for the measured readouts. It does not validate awareness, a dose scorer or an SFT causal effect.

## Open questions / follow-ups

- R-E5 is the next separate design close-out. It records the endpoint version, assesses the raw/chat and source/length sensitivity and recomputes the P2.5 item-variance input. N5's length-attribution wording remains unresolved before Stage 2 pre-registration.
- R-F, accepted R-G and affected builds/smokes remain prerequisites for Stage 2 pre-registration. The owner backup item in TODO remains open.

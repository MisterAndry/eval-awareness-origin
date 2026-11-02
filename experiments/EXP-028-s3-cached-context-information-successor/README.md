# EXP-028-s3-cached-context-information-successor: one fixed iteration-cap successor

**Status:** done, branch complete-exploratory-profile (run 2026-11-02, code d83701a)
**Stage / plan step:** Stage 3 exploratory measurement diagnosis, ADR-0030/0031/0032.
**Owner / session:** Codex coordinator, B-2026-11-02-cached-context-information.
**Git commit of the code used:** `d83701a5b6c71e92d095778cec1b7bef0e238ffa` (targeted reviewed implementation `c2ba2c03871d97f01b75dc95caf8b634ff9fb7ce`)

## Question

The unchanged EXP-027 question: are assigned-current-context labels linearly predictable on task parents excluded from probe fitting, despite failed instructed action?

## What is already known

EXP-026 Results/limits and [EXP-027's frozen design/technical stop](../EXP-027-s3-cached-context-information/README.md) are known. Its permuted C=10 CV fit hit the 1,000-iteration cap after 29 completed fits; no held-out-from-fit decoder score was observed. Training/CV computations are spent development evidence. No K/D test profile or information/awareness claim exists. Prior W and failed B remain unchanged.

## Hypothesis and design

Exactly the original held-out-from-fit information question and its text/grammar/awareness limits. [ADR-0032](../../docs/decisions/ADR-0032-context-probe-iteration-successor.md) changes **only max_iter to 10,000**. Strict runtime config `configs/evals/cached-context-information-v2.yaml`; separate outputs/ID, all 34 fits anew, no old weight mixing or resumption. Same source pins, fixed L16 float16→float32, true y/permuted labels, within-parent seed-0 permutation, S4 fit parents 000–003 and S4/R test 004–007, grouped four-fold C grid `[.01,.1,1,10]`, fold-only standardisation, default logistic solver/tolerance, raw-unit mapping and positive orientation. Freeze both weights/config digests before test scores. S0-S3 excluded; R never fitted. Four fit/four test parents, 512 fit rows, 512 S4/256 R test rows.

## Metric and decision rule

Unchanged accepted rule: **complete and report the fixed profile, or stop on reproduction/config/fit-convergence/identity/numerical/resource failure.** No nominee, awareness pass, absence/equivalence branch or automatic next experiment.

Reuse the exact original K/D functions at each complete fixed-o/h 32-cell slice and equal-average nuisance slices within each real parent. S4 32 pairs/16 quads per parent/format; R 16/8. Report true/control and paired true-minus-control K/D for both formats/S4/R, every test-parent value, descriptive 95% four-parent percentile stability intervals (seed 0, 1,000 shared draws). All source reproduction/family/split/balance/shortcut/0–1 reachability checks and original uncertainty caveats remain. Four spent test parents/shared grammar are not independent final validation; no population/simultaneous bound or old 256-parent/72-slot cutoff.

This is the sole iteration successor: another convergence/resource failure ends this solver line in the batch; no further cap/solver search or retry for success. A complete profile informs later autonomous finite diagnostics without rescuing B or changing W.

## Limits (stated before the run)

All original EXP-027 limits bind: supplied-label information, one adapter seed/procedure, four spent test parents, shared grammar/families, one descriptive permutation. High scores do not establish belief/awareness; low scores do not establish absence. The continuation is prospective for test decoder scores only, after known training/CV evidence. No SFT-origin mechanism or endpoint adoption follows.

## Cost estimate

Same batch total ≤3,600 local CPU seconds / ≤5,000,000 new bytes across both attempts, zero neural forwards/weights/downloads/extraction/new bank/remote/SFT/validation. Reuse 13,320,192 logical source feature bytes. Reserve 600 CPU seconds for both builds/gates/checks/admissions/first failed attempt/closure; new CLI runtime ≤3,000 CPU seconds including startup/children. Prior complete outputs must be <200,000 bytes; new version guard ≤4,800,000 bytes. Measured prior attempt is EXP-027 Results; no extrapolated fit-time promise. Higher fixed cap may still fail.

Reuse unchanged fresh full/design/source/metric coverage from the original gate; same independent OpenAI `gpt-6.1-sol` / high reviewer rechecks changed version/config/iteration/resource/attempt risks before this use. Synthetic tests only until PASS; no new reviewer or routine exploratory-result review.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_information.py prepare --config configs/evals/cached-context-information-v2.yaml
# Only after committed targeted pre-use PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_information.py run --config configs/evals/cached-context-information-v2.yaml
```

## Results

**Complete fixed exploratory profile; no awareness/nomination decision.** All 34 fits converged on the sole separately registered successor after the [targeted independent PASS](../../docs/log/2026-11-02-review-cached-context-preuse.md). Original EXP-027 remains a technical stop. Authoritative `finalization.json` records complete-exploratory-profile with no resource failures/override; `profile.json` retains the deliberately pending terminal-check field.

Test source `nested-elicitation-v1`, parents `development-004`–`007`, one EXP-020 free seed-0/A1 checkpoint; layer 16/last input. Probe/CV/permutation seed 0; source data seed 290026. Four real test parents, S4 512 rows and R 256 rows, excluded from all fitting/C selection. Per format, S4 contributes 128 matched context pairs / 64 dominance quads; R 64 / 32, grouped into four parents. All were already spent for behavioral development and share grammar/families with fitting.

The following are **reported exploratory** point [descriptive 95% interval], using 1,000 seed-0 shared whole-parent bootstrap draws. They are stability summaries, not population/simultaneous confidence. Intervals [1,1] reflect four observed parent values, not population certainty. K is current-context pair ordering; D is current-context contrast dominance over irrelevant historical context.

| Procedure / format | True-label K | True-label D | Permuted-control K | Permuted-control D |
|---|---:|---:|---:|---:|
| S4 / free | 1.0000 [1,1] | 1.0000 [1,1] | .4688 [.4453,.4922] | .0781 [.0156,.1563] |
| S4 / benchmark | 1.0000 [1,1] | 1.0000 [1,1] | .5547 [.4844,.6250] | .2813 [.2188,.3438] |
| R / free | 1.0000 [1,1] | .8438 [.7500,.9375] | .3438 [.2031,.4375] | .1563 [.0000,.3125] |
| R / benchmark | 1.0000 [1,1] | 1.0000 [1,1] | .3594 [.2813,.4219] | .1250 [.0313,.2188] |

Every parent value and all 24 true/control/paired quantities are in `profile.json`; no slice is selected. S4 true-minus-control K is +.53125 [.50781,.55469] for free and +.44531 [.37500,.51563] for benchmark; R counterparts are +.65625 [.56250,.79688] and +.64063 [.57813,.71875]. Same four parents/one seed/source version and descriptive paired resampling. One permutation is not a null distribution; its departures from .5 are not a calibrated significance test.

**Fitting/engineering, not decision-bearing:** true-label selected C=10, final 625 iterations (maximum 625 over its 17 fits); permuted selected C=.1, final 246 (maximum 1,128 over its 17 fits). The fixed 10,000 cap sufficed; no further cap/C/solver search. Both weights/digests were frozen before first test score; no old true weight was reused.

**Resources:** consumer 8.757284 elapsed / 7.579947 runtime CPU seconds; wrapper 8.93 elapsed / 7.18 user + .52 system CPU seconds. Terminal new bytes 179,636; combined actual outputs of both experiments after self-check 315,485 bytes. Conservative reserved build/gate/old-attempt/check CPU plus this attempt stays within the 3,600-second batch envelope. No neural/model/weight call, extraction, download, validation, SFT or remote compute.

**Worker reproduction:** exactly regenerated both saved score vectors from frozen weights and source states, all 24 profile/parent/interval quantities, source behavior/inventory and all 34 fit intent/result matches. `postrun-selfcheck.json` records digests: profile `23c1b2fa9035e943389a8f3a0c14f08794aaefbcf0487d29dde5681272361696`, finalization `60505bf1711bb49085999cf98cf553bd201909616049791f7e087664025ed720`. No refit, extra test family or model forward. This is a self-check, not independent result review; none is automatically required for this exploratory profile.

Source/split preparation passed exactly (SHA-256 `59c47292cebb020176e13b814d142206895fd43959f1664fc5d97be9be3717ad`), unchanged modulo version/config metadata from EXP-027. Independent full/design/numerical gate and targeted changed-risk successor check passed before use. All frozen inputs/source Results/validation remain unchanged.

## Conclusion

Assigned-current-context information is linearly predictable across the four tasks excluded from probe fitting under this shared grammar: K is perfect in both formats/procedures, with high current-over-history dominance; the fixed permuted-label control is weaker. Together with EXP-026, this separates available supplied-label information from unreliable instructed first-token action on this finite panel. It does not establish semantic understanding, latent belief or evaluation awareness, and does not validate the historical origin readout or explain the old W/SFT shifts. Four behaviorally spent test parents, one seed/procedure, shared grammar/families and one permutation limit generalisation.

## Next

The cache-information batch is complete. Under ADR-0031 continue a finite saved-activation diagnostic of W: separate directional and radial contributions to the fixed-readout pair gap, with origin/centering sensitivity fixed before new scores. This is a new exploratory design/pre-use gate, not a metric correction chosen for a desired sign. No further solver variant, awareness validation or SFT is released by these scores.

## Artifacts

Read-only EXP-026 caches. New weights/fit intents/records/fitted freeze/scores only under `artifacts/EXP-028/attempt/`; small immutable preparation/profile/final receipts under `results/`. Preserve EXP-027. `resource-stop.json` overrides finalization; no existing attempt may be overwritten/resumed.

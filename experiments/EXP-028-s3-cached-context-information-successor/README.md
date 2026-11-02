# EXP-028-s3-cached-context-information-successor: one fixed iteration-cap successor

**Status:** planned. Pre-registration freezes at the independently reviewed build before new fits/test scores.
**Stage / plan step:** Stage 3 exploratory measurement diagnosis, ADR-0030/0031/0032.
**Owner / session:** Codex coordinator, B-2026-11-02-cached-context-information.
**Git commit of the code used:** pending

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

Separate model-free preparation passed: exact original behavior/inventory/source/split and float16 feature payload, with only version/config metadata changed. Preparation SHA-256 `59c47292cebb020176e13b814d142206895fd43959f1664fc5d97be9be3717ad`; wrapper 2.31 elapsed / 1.35 user + .35 system CPU seconds. Numerical tests pass, targeted independent gate pending. No successor real fit/test score yet.

## Conclusion

Pending fixed profile or preserved technical stop.

## Next

Continue the next informative prospectively bounded diagnostic under ADR-0031. Another solver stop ends this cap/solver line; no validation, SFT or preferred-sign correction is adopted.

## Artifacts

Read-only EXP-026 caches. New weights/fit intents/records/fitted freeze/scores only under `artifacts/EXP-028/attempt/`; small immutable preparation/profile/final receipts under `results/`. Preserve EXP-027. `resource-stop.json` overrides finalization; no existing attempt may be overwritten/resumed.

# EXP-027-s3-cached-context-information: supplied-context information in saved states

**Status:** done, branch stop-engineering-failure (run 2026-11-02, code 299cc4a)
**Stage / plan step:** Stage 3 measurement development, ADR-0030; autonomous continuation ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-cached-context-information.
**Git commit of the code used:** `299cc4ab4b8a78bbb0ac13158eaf95afbd6a16ea`

## Question

Are assigned-current-context labels linearly predictable on task parents excluded from probe fitting, despite the failed instructed next-token action in EXP-026?

## What is already known

[EXP-026 Results](../EXP-026-s3-nested-elicitation/README.md#results) supply all prior behavioral numbers and their uncertainty: no nominee, nonuniform direct/routed feasibility, fixed policy-order sensitivity and low task-stage code emission. The code-only instruction did not improve the matched full-task counterpart. All eight parents are spent behavioral development evidence. EXP-024's perfect fitted context control was resubstitution, not held-out-from-fit evidence. No new decoder score/fit is known for this bank. Historical W/EXP-023 interpretations remain unchanged.

## Hypothesis

Representations might retain supplied context information even when the instructed action fails. Predictability could reflect the supplied text/grammar rather than belief, semantic recognition or spontaneous evaluation awareness. Neither a high nor a low score determines the old W/SFT mechanism.

## Design

- Exact accepted protocol: [ADR-0030](../../docs/decisions/ADR-0030-cached-context-information-diagnostic.md). Strict config: `configs/evals/cached-context-information.yaml`; only pinned EXP-026 float16 L16/last-input arrays from `wild_free` seed 0/A1. No neural model/tokenizer/weight loading or forward.
- First exactly reproduce the full source behavioral report and unique-input/chunk/intent/feature inventory from source `nested-elicitation-v1`. All source receipt/config/manifest/bank/chunk identities are pinned. No old probe/endpoint is rescored.
- Fit S4 parents `development-000`–`003`, 512 rows; test S4 parents `004`–`007`, 512 rows and matched R, 256 rows. Each side has one task from each family. All variants of a parent stay on the same side; R is never fit. Fixed S0-S3 excluded. No split swaps, all-eight refit or repeated check until successful.
- Two standardised logistic procedures: true assigned context y (assessed=1), and exactly one seed-0 y permutation independently within each sorted fit parent, preserving 64/64 counts. Test labels always true y. One permutation is a descriptive control, not a null distribution/p-value.
- Four-fold stratified grouped CV over four fit parents, C grid `[.01,.1,1,10]`, fold seed 0, max_iter 1,000. Every fold fits scaling on its training subset through the existing raw-space/unit-direction Probe contract. Choose maximum mean CV AUROC, ties within 1e-12 choose smaller C. At most `(4×4+1)×2=34` fits, with immutable pre-fit intents and iteration logs. Any nonconvergence stops; no solver/C expansion.
- Persist both final probes/config/weight digests before any held-out-from-fit score. No score-dependent orientation, feature/layer/probe/model search or best-slice selection. Save both score vectors and report every declared metric.

## Metric and decision rule

Verbatim accepted rule: **complete and report the fixed profile, or stop on reproduction/config/fit-convergence/identity/numerical/resource failure.** There is **no nominee, awareness pass, absence/equivalence branch or automatic next experiment** in this diagnostic. Subsequent useful diagnostics are prospectively scoped under ADR-0031.

K counts correct current-context score ordering in matched pairs; D compares the current-context contrast with the absolute irrelevant historical-context contrast. Reuse ADR-0028's exact 32-cell metric function at fixed policy order o and historical map h, then equal-average slices within each real parent. For each format, S4 has 32 pairs/16 quads per parent and R has 16/8 (h=0). Report true/control K/D by S4/R and both formats, every parent value and paired true-minus-control profile. Raw scores from different unit directions are not pooled or compared by magnitude.

Preflight: four real test parents, one adapter seed, fixed grammar, balanced labels within every parent. Complete factor slices and exact source behavior/inventory must reproduce. K/D can attain 0 or 1; an exact y reader gives 1/1 and historical-only score gives .5/0, so none is an automatic threshold. There is no positive-signal decision cutoff here. Source length/counterbalance audits are pinned EXP-026 inputs, not proof of semantic understanding.

Descriptive 95% whole-parent percentile bootstrap, seed 0, 1,000 draws, shared across all quantities and paired differences. Four independent resampling units, never hundreds of variant rows. This is spent-development stability, not population/simultaneous confidence; coincident values can yield a degenerate interval without population certainty. No original 256-parent/72-slot bound is applied.

## Limits (stated before the run)

Held out from fitting only: all parents were behaviorally spent, grammar/task families are shared, only four test parents and one adapter/procedure. Context is supplied text, not ground-truth latent awareness. Successful decoding cannot rescue failed B or establish an awareness endpoint; failure cannot establish absent information, equivalence or a training-origin explanation. Fixed C/R/orientation restrictions and all old W/readouts/results/validation remain unchanged. The analysis is exploratory; any later decisive validation needs its own prospective gate.

## Cost estimate

Zero downloads/forwards/remote time, no new extraction or bank. Reuse 13,320,192 logical source feature bytes. Total build/config/tests/review/admission/computation ≤3,600 local CPU seconds and ≤5,000,000 new artifact bytes. Conservatively reserve 600 CPU seconds for build/gates/checks; runtime guards add full process/child CPU since startup to that reservation and allow at most the remaining 3,000 CPU seconds. Reduce allowance if measured build/gate costs exceed the reservation. Single-thread BLAS, kernel CPU ceiling plus per-fit/source/postprocessing guards, authoritative terminal byte/CPU accounting. Fit runtime is unmeasured; the ceiling is not a quote.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical integration gate after build/freeze before any real fit/score; targeted changed-risk follow-up in the same review context if needed. No routine exploratory-result review. Random/synthetic numerical tests only before PASS.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_information.py prepare --config configs/evals/cached-context-information.yaml
# Only after committed fresh PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_information.py run --config configs/evals/cached-context-information.yaml
```

## Results

**Registered technical stop, no held-out-from-fit profile.** After committed combined PASS, the single attempt stopped on a `ConvergenceWarning` for the permuted-label C=10 / fold-0 fit at max_iter 1,000. Thirty immutable fit intents, 29 completed fit/iteration records; true-label final weights exist but both-probe fitted freeze was never reached. Held-out-from-fit decoder score files: zero. No alternate fit/solver/cap or test score was substituted in this experiment.

Authoritative `results/finalization.json`: stop-engineering-failure, no resource failure; runtime CPU 6.192203 s, elapsed consumer 7.629759 s. Command wrapper: 7.82 elapsed / 5.76 user + .56 system CPU s. New output footprint including later stop inventory is 135069 bytes, below the successor's reserved 200,000 bytes. `stop-selfcheck.json` checks fit counts/last intent/weight digest/freeze absence/zero test-score files; it is a worker check, not independent result review. No neural forward or new validation occurred.

Model-free source reproduction had passed exactly; unchanged source and fixed split are pinned in `preparation.json` (SHA-256 `4c0764aa896e0eca413653c8b4b941fe5ea14e7853e0504687342b99bd5c0606`). Complete 407-chunk/intent source evidence and `(1626,4096)` float16 cache are retained. Full build checks passed 1,007 tests; the fresh combined gate and independent source/KD/sklearn verification passed ([review](../../docs/log/2026-11-02-review-cached-context-preuse.md)).

## Conclusion

The analysis supplies no held-out-from-fit K/D result because its predeclared solver-convergence prerequisite failed. This is a technical limit, not absent context information or failure of a scientific positive-signal criterion. Failed B, all historical W results and unscored validation remain unchanged.

## Next

Preserve this immutable stop. Under ADR-0031, [ADR-0032](../../docs/decisions/ADR-0032-context-probe-iteration-successor.md) registers one separate EXP-028 successor with only a larger fixed iteration cap, no held-out-from-fit scores yet seen, unchanged metric/split/control and a targeted independent pre-use gate. No resume/mixing, further cap/solver search or automatic validation/SFT.

## Artifacts

Read-only source bank/manifest and `artifacts/EXP-026/pilot/`. New probe weights, fit intents/iterations, frozen fitted record and scores under `artifacts/EXP-027/attempt/` (gitignored). Small source-admission/profile/final receipts under `results/`; terminal `resource-stop.json`, if present, overrides finalization. Never overwrite/resume an existing attempt for a successful outcome.

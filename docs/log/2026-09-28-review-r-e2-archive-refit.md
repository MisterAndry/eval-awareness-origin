# 2026-09-28: Review R-E2 archive refit and legacy-cache spot check

**Who:** Codex (review-step)
**Scope:** commits `f3e8f71` and `3c02a7f` after the preceding step review `b6b87f6`; build review, no model run

## What was done

- Read STATUS, the Stage 2 plan, ADR-0015/0016, the session log, the owner TODO and the last two step-review outcomes. Inspected both intervening commits. The starting working tree was clean.
- Independently refit the three registered OLMo-3-7B primary readouts from local `L16/last_token` activation arrays with the package's `train_probe`, selected C = 0.01, and compared all scores in archived item order using `auroc`. The fit/test caches contain 5,733/3,114 rows; the test ids and labels match the archived arrays.
- Recomputed SHA-256 for all six fit/test raw activation files and matched each to its post-hoc binding. Inspected the three local spot reports for seed 0, MPS, eight selected batches, 64 rows and 66 arrays per checkpoint; each reports a pass with maximum relative L2 = 0, minimum cosine = 1 and no non-finite mismatch.
- Ran `make check` (ruff, format and 337 tests). The reviewed commits track no raw data, activation or score artifact; their diffs contain no restricted item text, token or private endpoint. Corrected an outdated R-E3 tolerance reference in `docs/methods/probes.md` to the already fixed R-E2 criterion.

## Why

STATUS Next step 1 required archive admission before the first new readout use. This review checks the claimed numerical agreement and the scope of the extraction evidence before the next R-E2 build.

## Outcome

**Verdict: good.** All three deterministic archive comparisons pass. Base, Instruct-SFT and Think-SFT each have maximum absolute score difference `2.384185791015625e-7` and median 0. Their saved/refit AUROCs are `0.4969138896/0.4969138896`, `0.5272758698/0.5272758698` and `0.5128464527/0.5128466589`; the largest AUROC difference is `2.062494405e-7`, below the fixed `5e-6` limit. The score differences are below `1e-5`. These are deterministic agreement checks, with one archived extraction per checkpoint, seed 0 and T-heldout v2 `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`; they are not effect estimates and have no sampling interval.

All six raw-cache hashes equal their bindings. The recorded MPS spot reports pass for all three fit caches. I inspected those reports but did not rerun model extraction, reconstruct the fit Items from parquet, or independently establish that the criterion was written before the archived comparison: its method entry and result first appear in the same commit. The agreement and hash checks support archive use within the stated gate; they do not validate W or evaluation awareness. No D or C checkpoint score was computed in this review. No new paper or external-code claim was made, so `docs/literature.md` did not change. No experiment row was touched. The Stage 1 diagnostic archive backup remains open in TODO.

Full review: due (12/12 step reviews since `7327a0c`; count trigger). The next R-E2 extraction build may proceed meanwhile because this is not a Stage gate.

## Open questions / follow-ups

- STATUS Next step 1 remains the R-E2 extraction build for R-E4, without C scoring. R-E3 must still pre-flight the built sets and fix any tighter tolerance before the R-E4 run.
- The owner can commission the full research review triggered by the count. The unresolved A1 length-flag wording remains for Stage 2 pre-registration.

# 2026-09-23: review of R-D, regression of the repaired code on stored caches (ADR-0012)

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** commit `117b259` (verification session R-D). Re-runs on stored OLMo/Qwen caches in the scratchpad; no Llama-3.1-8B score exists or was read; nothing under `artifacts/` or `data/` written.

## What was done

Reviewed `117b259` against ADR-0012, "Sessions, in order", item R-D, and the session's [log](2026-09-23-r-d-regression-verification.md). Independent checks at `117b259` (code identical to `934c04d`), main tree, `EVALAWARE_DATA_DIR` unset, all outputs in the scratchpad:

- `make check`: 261 passed, lint clean; `git status` clean; only `artifacts/README.md`, `data/README.md` and `data/samples/.gitkeep` are tracked under `data/` and `artifacts/`. The diff contains no user text, restricted item or token.
- **Code since `c79d648`.** `git log c79d648..117b259 -- src scripts configs tests pyproject.toml uv.lock` lists only `eec6d07` (R-B) and `1d48e0b` (R-C), as the pre-run code note says.
- **Bindings.** 57 `raw.binding.json` for 57 `raw.npz`. The 13 `.npz` of `qwen3-1.7b{,-base}` and `olmo3-7b-base` re-hash to their bound `npz_sha256` (0 mismatches).
- **EXP-012 `primary`** (`run_probe_experiment.py --out`, 9.3 min). Every pre-existing leaf of `summary.json` equals the committed file except `runtime.probe_wall_seconds` (540.3 → 560.2 s). `item_scores_primary.csv` (3 114 rows) is byte-identical; `item_scores.npz` has the same 245 arrays, all equal.
- **EXP-013 LPO, `--models olmo3-7b-base`** (`run_leave_pair_out.py --out`). The pre-flight block and the `olmo3-7b-base` entry equal the committed `results/lpo/summary.json` (0 diffs); the only new leaf is `controls.random_direction_null`. The unrounded `decision_inputs.json`, rounded to 5 d.p., equals the summary on all 78 float leaves at matching paths (the session counted 83 leaves, which includes non-floats). OLMo base reads 0.646 [0.626, 0.666], signal False, as stored.
- **EXP-006 pre-flight.** `_model_free` of `run_leave_pair_out.py` on EXP-006's config gives exactly `results/preflight/preflight.json` and EXP-013's, folds `2f04da4aef5143ff30aa521c847e33213847fdeb82cf737d8ed456d4f21197c0`. Step 0: `load()` passes both digests (v2 3 114 items, 1 557 eval; T-2x2-clean 5 733, 2 152 eval).
- **Pre-run note claims.** All four Llama configs declare `base: llama31-8b-base`; `decide_stage1.py` reads `summary.json` unless `--unrounded`; `cv_grouped` is written by the in-distribution branch only; `load_validated` is the single activation reader and discards the origin `validate_store` returns.

Not checked: the EXP-013 `primary` re-run (62 min; the same runner and code path as EXP-012, whose re-run is identical, and the LPO run on the same caches is identical); the `decision_inputs.json` of the two primary runs.

## Why

STATUS Next step 1 is the EXP-006 run; ADR-0012 makes it conditional on R-D showing zero differences in old fields. R-D was unreviewed.

## Outcome

**Verdict: excellent.** The gate ADR-0012 sets for resuming Stage 1 is met, and it reproduces independently on EXP-012 and the EXP-013 LPO run. All three deviations are stated with reasons and none touches a number. No correction repeats an earlier review, so no rule change.

Minor observations (no file change needed):

1. **New-field list is incomplete for EXP-012.** Against EXP-012's stored summary the re-run also adds `n_iter` (116 leaves) and `per_cell_recalibrated` (232) in cross-set classifier rows. Both came with EXP-013's pre-registration (`b8101ed`), before `c79d648`, so they are not changes since EXP-006 was registered and the pre-run note is right to omit them. They are additions only, so the "zero differences in old fields" verdict stands.
2. **"binding (post hoc)" in the pre-run note** is a label, not a printed line. The claim holds, because runners refuse an unbound legacy cache and no legacy cache carries an identity record, so any legacy read went through a binding. The EXP-006 run reads only new Llama caches with identity records; no Llama cache exists yet.
3. **Disk.** 131 GiB free today, against 138 GiB in the disk plan (2026-09-22); the Hugging Face cache is still 159 GiB. The plan's peak (one arm ≈ 30 GiB, caches ≈ 19 GB, exposure corpora ≈ 5 GiB) still fits with the per-arm deletion the plan requires.

## Open questions / follow-ups

- Recording the cache identity origin in each summary (R-D open question) is a small build task for after EXP-006; for EXP-006 it would read "identity record" everywhere.
- The EXP-006 run is ≈ 12–13 h of machine time, mostly download. The run session should start extraction in the background, write an "In progress" line, and follow the disk plan.

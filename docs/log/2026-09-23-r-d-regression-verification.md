# 2026-09-23: R-D, regression of the repaired code on stored caches (ADR-0012)

**Who:** Claude Code (Opus 5.5, medium)
**Scope:** EXP-012 and EXP-013 (read only; re-runs outside the repository), EXP-006 README (pre-run code note below the frozen header), `artifacts/activations/**/*.binding.json` (written, not committed). No code changed and no experiment run. No Llama-3.1-8B score exists.

## What was done

Verification session per ADR-0012, "Sessions, in order", item R-D. The code is at `934c04d`. Everything ran from the main tree with `EVALAWARE_DATA_DIR` unset. Every output went to a temporary directory outside the repository; the session's scratchpad was first used, then withdrawn by the client, so the outputs were copied to a directory under the system temporary directory.

1. **Bindings.** `uv run python scripts/bind_legacy_caches.py --all` took 79 s. It bound all 57 legacy caches (57 `.npz` files, 57 `*.binding.json`; no cache left unbound).
2. **Regression runs.**
   - EXP-012 `primary`: `run_probe_experiment.py --out`, 11.7 min.
   - EXP-013 LPO: `run_leave_pair_out.py --models olmo3-7b-base --out`, 3.0 min.
   - EXP-013 `primary`: `run_probe_experiment.py --out`, 62 min.
3. **Comparison.** A scratch script walked every field of each committed JSON against the re-run. Any change, and any missing field, counts as a difference. It also compared every array of the stored `item_scores.npz` and every row of `item_scores_primary.csv`. For EXP-013 the reference is the committed compact summary plus `artifacts/EXP-013/primary/{summary-full.json,item_scores.npz,item_scores_primary.csv}`. For the LPO run it is the pre-flight block and the `olmo3-7b-base` entry of the committed `results/lpo/summary.json`.
4. **Unrounded inputs.** Every leaf of each `decision_inputs.json`, rounded to 5 decimals, was checked against the summary leaf at the same path.
5. **EXP-006 checks.**
   - The model-free pre-flight was recomputed with the script's `_model_free` into the temporary directory, because `--preflight` would overwrite the committed file.
   - Step 0's digest checks ran: `load()` of both sets, which verifies `sha256` and `exact_sha256`.
6. **Cache provenance.**
   - `validate_store` was called directly on the six caches of `qwen3-1.7b{,-base}` and `olmo3-7b-base` to read the identity origin it returns.
   - The 18 `.npz` files the runs read were re-hashed against their bound `npz_sha256`. This is the stronger check the R-C review offered; it took 22 s.
7. **Pre-run code note** added to the EXP-006 README, below the Reviewer notes and above Artifacts.

## Why

STATUS Next step 1. ADR-0012 requires zero differences in old fields before the EXP-006 run resumes Stage 1.

## Outcome

**Zero differences in every pre-existing field.** The only changed value in any file is `runtime.probe_wall_seconds`, which records wall time and is not a result. EXP-012: 540.3 → 555.7 s. EXP-013: 3 596.3 → 3 454.6 s.

| Check | Reference | Result |
|---|---|---|
| EXP-012 `summary.json` | committed | 0 diffs, 0 missing; new: `direction_cosines`, `model_contrasts` (empty), per-cell `random_direction_null` |
| EXP-012 item scores | committed CSV (3 114 rows), `artifacts/EXP-012/primary/item_scores.npz` (245 arrays) | identical |
| EXP-013 `summary.json` (compact) and `summary-full.json` | committed / artifacts | 0 diffs, 0 missing; new: `random_direction_null`, `compacted.rule_random_direction_null`, cosine `bases`/`eligibility`/`ineligible` (empty), `model_contrasts` (empty) |
| EXP-013 OLMo `direction_cosines` matrices | committed | unchanged; all pairs eligible |
| EXP-013 item scores | artifacts CSV (3 114 rows), NPZ (937 arrays) | identical |
| EXP-013 LPO, `olmo3-7b-base` | committed pre-flight + model entry | 0 diffs; new: `controls.random_direction_null` |
| `decision_inputs.json` rounded to 5 d.p. | same run's summary | 69 / 294 / 83 leaves (EXP-012 / EXP-013 / LPO), 0 mismatches |
| EXP-006 model-free pre-flight | `results/preflight/preflight.json`, EXP-013's | identical, folds digest `2f04da4aef5143ff30aa521c847e33213847fdeb82cf737d8ed456d4f21197c0` |
| EXP-006 step 0, both digests | pinned `sha256` + `exact_sha256` | pass: v2 3 114 (1 557 eval), T-2x2-clean 5 733 (2 152 eval) |
| Identity origin of caches read | — | "binding (post hoc)" for all 6 checked; 18/18 `.npz` re-hash to the bound digest |

## Open questions / follow-ups

- **Reader line.** The R-C log expected the regression runs to print the reader line "binding (post hoc)". They do not: `load_validated` discards the origin that `validate_store` returns, and no summary records it. Step 6 above confirms the origin directly, and the runs could not have read an unbound legacy cache. This affects no number. No code was changed (the session rule). A later build session may log or record the origin; if so, that is a new field.
- The EXP-006 run session follows its How to run as registered. The pre-run code note lists the new fields.
- The binding files are local under `artifacts/` (gitignored). A cache re-extracted later replaces its binding with an identity record.

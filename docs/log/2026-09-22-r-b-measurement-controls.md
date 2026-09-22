# 2026-09-22: R-B, repair the measurement controls (ADR-0012 R3, R4, R6, unrounded decision inputs)

**Who:** Claude Code (Opus 5.5)
**Scope:** `evalaware.probes` (controls, protocol, cross_set, leave_pair_out, compare, stage1_rules), `utils.config`, the probe, LPO, ladder and decision scripts, `make_report.py`, every model config (`base`), `methods/probes.md`, tests. No experiment run, no cache read, no score of a model under test computed, no result or experiment README changed.

## What was done

Build session per ADR-0012 "Repair plan", rows R3, R4 and R6, plus the unrounded decision inputs of review follow-up 4.

- **R3, oriented random-direction null.** `controls.oriented_random_direction_null`: the same 20 directions as `random_direction_aurocs` (shared `random_unit_directions`, identical draws), each sign fixed on the fit data with the fit labels only (+1 if its fit AUROC ≥ 0.5), then scored on the test data. It reports the oriented mean, maximum and 95th percentile (`np.quantile`, linear) and each classifier's test AUROC minus that percentile. The detailed form adds the signed per-direction AUROCs, the fit signs and the oriented AUROCs. It is added as `random_direction_null` in:
  - `protocol.evaluate_cell`: main and transfer blocks; the new `detailed` argument is true for the primary cell;
  - `cross_set.evaluate_cross_set_cell`: detailed in the primary cell. `compact_cells` keeps `oriented_mean` and `oriented_p95` in the other cells and records that under a new key `compacted.rule_random_direction_null`; the old `rule` string is unchanged;
  - `leave_pair_out.evaluate_pair_fold`: detailed in every fold, with probe − p95 computed on the test part exactly as `fold_aurocs` computes the AUROC;
  - `scripts/run_leave_pair_out.py`: `controls.random_direction_null` aggregated over folds by `oriented_null_over_folds`;
  - `scripts/make_report.py`: an "oriented p95 (probe − p95)" column; older summaries print "-".

  `random_direction_mean` is still computed by its old line in every function.
- **R4, grouped inner CV.** `evaluate_classifiers(groups=…)` and `evaluate_cell` (block key `groups_fit`) pass the groups to `select_c`, `cross_validated_auroc` and the shuffled-label CV. `protocol.fit_groups(metas, required=…)` returns the groups. It raises if only some fit items have a group, or if the data set has groups that do not reach the fit items. The in-distribution runner calls it with `required` = "any item of the data set has `meta['group']`" and records `cv_grouped`. The LPO inner CV is unchanged; the ADR row does not cover it.
- **R6, cosine eligibility and `--out`.**
  - `compare.cosine_eligibility` and `direction_cosines(directions, bases)`: a pair is computed only at equal width and the same declared base. Otherwise the matrix entry is `null` and `ineligible` gives the reason (width, missing base, different bases). Nothing is padded or projected.
  - New `ModelConfig.base` field. A base model must name itself (validated). All 26 model configs now declare it; `qwen3-14b` has `null` because its base has no config.
  - The cross-set runner passes the configs' bases and records `eligibility` and `bases` next to the matrix.
  - `scripts/run_probe_experiment.py --out DIR` writes the summary, decision inputs, item scores and full summary into an empty directory outside `experiments/`. It refuses a path inside `experiments/` and cannot be combined with `--version`.
- **Unrounded decision inputs.** `stage1_rules.decision_inputs` / `lpo_decision_inputs` copy the fields the rules read, in the summary's nesting:
  - primary-cell `cv_mean`, `cv_sd`, `c`, `test`, `residual`, `residual_vs_semantic`;
  - whole-set entry and DeLong test of `model_pairs` and `model_contrasts`;
  - for LPO: the signal and the AUROC and residual intervals.

  The cross-set and LPO runners write them unrounded to `decision_inputs.json` (LPO with `--out`: `<name>.decision_inputs.json`). The EXP-002 ladder runner writes its unrounded `decision` block the same way. `scripts/decide_stage1.py --unrounded` reads these files; without the flag it reads `summary.json` as before, and its `inputs` record is unchanged.
- **Docs.** `methods/probes.md` §3 (grouped inner CV, why the CV mean is optimistic, the R-B additions list), §4 (the signed mean is now a historical field; the oriented-null row), §5 (eligibility), §9 (LPO controls).

## Verification

**Old fields against a frozen snapshot.** `tests/snapshots/make_probe_fields_snapshot.py` ran in a scratchpad worktree of `f3118c1`, with that commit's `src/` and `tests/` on the path. It wrote `tests/snapshots/probe-fields-f3118c1.json` (41 KB, synthetic inputs of the existing test builders), which holds:
- `evaluate_cell` on 4 cells with a transfer block;
- `evaluate_cross_set_cell` on 3 problems, one detailed, plus `compact_cells`;
- `evaluate_pair_fold` on 3 folds, with scores;
- `random_direction_aurocs`;
- a same-width `direction_cosines`.

The new tests (`tests/_snapshot.py`) require every field in the snapshot to be exactly equal in the current output; new fields are allowed next to them. They pass. Exact equality holds on this machine (M1 Max, Accelerate); another BLAS may need the snapshot regenerated with the script.

**Tests that fail at `f3118c1`.** The new tests were copied into that worktree and run against its code (`--tb=line`):

| Test | Failure at `f3118c1` |
|---|---|
| R3 `test_cross_set_cell_oriented_null_flags_the_review_counterexample` | the historical mean passes [0.4, 0.6]; then `KeyError: 'random_direction_null'` |
| R3 `test_oriented_null_shows_the_separable_feature`, `…near_chance_on_noise_and_is_deterministic` | `ImportError` (no oriented null) |
| R3 snapshot + new-field tests (`evaluate_cell`, cross-set, LPO fold) | snapshot part passes, the new-field assertion fails / `ImportError` |
| R4 `test_inner_cv_of_evaluate_cell_keeps_every_group_on_one_side` | `AssertionError`: groups on both sides of inner folds (genuine leak) |
| R4 `test_evaluate_classifiers_passes_groups_and_fit_groups_guards_them` | `ImportError` (`fit_groups`) |
| R6 `test_direction_cosines_across_widths_and_bases` | the review's 2048/4096 call raises `ValueError` (matmul) |
| R6 `test_two_width_cross_set_run_completes_and_saves` | the runner fits every cell, then raises `ValueError` in `direction_cosines` |
| R6 `test_out_writes_everything_outside_results` | `--out` unknown to the runner |
| R6 `test_olmo_checkpoints_stay_eligible_for_cosines`, `test_declared_bases_name_base_configs` | `AttributeError: … no attribute 'base'` |
| decision inputs (`tests/test_stage1_rules.py`, four new tests) | collection `ImportError` |

`test_signed_random_direction_mean_hides_a_separable_feature` passes at both commits: it documents the defect (mean 0.45 on the counterexample).

**Other checks.**
- The three existing parallel-equals-sequential tests compare whole outputs, now including the null, and pass.
- The existing cross-set tests pass unchanged.
- `make_report.py` runs on the stored EXP-009 and EXP-013 summaries (old fields; "-" in the new column).
- `make check`: 230 passed; ruff lint and format clean.

## Deviations from the ADR text (all label-blind; no score of a model under test was read)

1. **Per-direction lists only in detailed cells.** They are kept in the primary cell and in every LPO fold. Other cells get the scalars; compact summaries get two scalars. Reason: the 500 KB limit on committed results. EXP-013's compact summary is 431 KB, and full lists in all 462 cells would add about 200 KB.
2. **Two existing tests were edited.**
   - `test_direction_cosines_per_kind` now passes bases: under the new contract, a pair without declared bases is ineligible.
   - The JSON helper of the LPO parallel test now skips dict fields without `scores`, because the new null is such a field.
3. **`compacted.rule` keeps its old string;** the new key sits next to it, so that R-D's field-by-field comparison with EXP-013 does not fail on metadata.
4. **Scope additions** not named in the ADR row, both small: `decide_stage1.py --unrounded`, and the ladder runner's `decision_inputs.json`. The ADR asks runners to save the unrounded decision inputs and later pre-registrations to say which file they read; these make both possible.
5. **The runner's JSON rounding is unchanged.** Summaries still round to 5 decimals. The unrounded inputs are a separate file.

## Why

STATUS Next step 1: R-B under ADR-0012 (accepted, option 1: repair first). R-A is done and reviewed.

## Outcome

- R3, R4 and R6 are repaired, with tests that fail at the reviewed commit and pass now. Old fields equal their snapshot. `methods/probes.md` is updated.
- The runners save unrounded decision inputs.
- Every new field is reported, not decision-bearing, for EXP-006 (ADR-0012 invariant 2). A later pre-registration may use one in a rule only after writing and pre-flighting that rule.

## Open questions / follow-ups

- **R-D must also check:**
  - the old fields of re-runs of EXP-012/013 `primary` and the EXP-013 LPO run; new fields and `decision_inputs.json` are allowed next to them, and rounding `decision_inputs.json` to 5 decimals must give the summary's values;
  - that `direction_cosines` matrices are unchanged for OLMo (all declare `olmo3-7b-base`).
- **EXP-006 pre-run code note (R-D) should list:**
  - `random_direction_null`;
  - `decision_inputs.json` in `results/primary` and `results/lpo`;
  - `direction_cosines` eligibility (the four Llama models share `llama31-8b-base`, so all pairs are eligible);
  - `cv_grouped`, which applies to the in-distribution runner only;
  - that `decide_stage1.py` reads `summary.json` by default, as registered.
- **Re-running EXP-001/009** with the current in-distribution runner would change their CV means and C, because their data sets carry groups. This is intended (R4). Their committed results stay as they are and are not re-run.
- **Scratchpad worktree.** The worktree of `f3118c1` used for the snapshot and fail checks was removed at the end of the session.

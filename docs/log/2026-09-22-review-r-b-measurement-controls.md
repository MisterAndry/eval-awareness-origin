# 2026-09-22: review of R-B (measurement controls, ADR-0012 R3, R4, R6, unrounded decision inputs)

**Who:** Claude Code (Opus 5.5, high), reviewer session (`/review-step`).
**Reviewed:** `eec6d07` (the only commit after `747c2e2`).

## What was done

- Read the diff of `eec6d07` (controls, protocol, cross_set, leave_pair_out, compare, stage1_rules, config, the probe/LPO/ladder/decision/report scripts, `methods/probes.md`, STATUS), its [log](2026-09-22-r-b-measurement-controls.md) and ADR-0012 rows R3, R4, R6 and the R-B session definition.
- `make check`: 230 passed; `git status` clean; nothing under `data/` or `artifacts/` added; no user text, benchmark item or endpoint in the diff.
- **Snapshot regenerated independently.** In a scratchpad worktree of `f3118c1`, `tests/snapshots/make_probe_fields_snapshot.py` wrote a file that equals the committed `tests/snapshots/probe-fields-f3118c1.json` as JSON (byte difference: the trailing newline only). The worktree was removed.
- **Fail-at-`f3118c1` check reproduced.** The current `tests/` run against `f3118c1` code: 15 tests fail (every R3, R4 and R6 test the log lists, the three snapshot-plus-new-field tests and `test_direction_cosines_per_kind`, which now passes bases), and `tests/test_stage1_rules.py` fails at collection. This matches the log's table.
- **R3 and R4 on own synthetic inputs** (package functions, default seeds):
  - one perfectly separating feature, test labels permuted: signed `random_direction_mean` 0.45; oriented mean, max and p95 all 1.0; probe − p95 = 0;
  - pure noise, 50 seeds (fit and test independent, n = 300 each, 32 dims): oriented mean 0.4988 (sd 0.0102);
  - 100 groups × 4 items: 0 groups on both sides of any grouped inner fold (301 group-fold overlaps without groups); `fit_groups` raises on partial groups and on required-but-missing groups, and returns None otherwise.
- **Decision inputs against stored results (no score computed).** On EXP-013's committed `results/primary/summary.json` and `results/lpo/summary.json`: `rule_a` and `rule_b` return identical output on the summary and on `decision_inputs(summary)`; `lpo_decision_inputs` keeps every model's LPO signal unchanged. So `decide_stage1.py --unrounded` reads the same fields.
- Checked the declared `base` of all 26 model configs. The three `nyu-dice-lab` Llama arms declare `llama31-8b-base`, which the EXP-006 README verified from arXiv:2501.18511v2 §3.1 and the Hub `base_model` tags; the Re-Wild Qwen2 arm declares `qwen2-7b-base`; `qwen3-14b` is `null`, so no cosine with it is computed.
- Size check: with 7 models × 15 folds, the per-fold detailed nulls add roughly 0.1 MB to an LPO summary (EXP-013's is 54 KB), so the 500 KB limit holds; the compact cross-set summary gains two scalars per non-primary cell.

## Judgement

- **Protocol (build).** Every "Done when" of R-B holds. The five deviations are label-blind, written down with reasons and do not touch a threshold, a registered file or a decision. Keeping `compacted.rule` unchanged is right for R-D's field comparison.
- **Science.** The oriented null is implemented as ADR-0012 specifies. The sign uses only fit labels, the directions are the same draws as the historical mean, and p95 with 20 draws lies between the two largest values, which `methods/probes.md` says. The CV-optimism note and the historical-field wording keep the new fields from being read as tests. No confound enters, because no number of a model under test changed.
- **Next step.** R-C is small enough for one session; its only external prerequisite, the owner's manifest backup comparison, is done ("same" in TODO).

## Edits by the reviewer

- STATUS header: R-B marked reviewed.

## Outcome

**Verdict: excellent.** The code does what ADR-0012 asks. Both verification claims of the session (snapshot equality, failure at `f3118c1`) reproduce independently, and the decision inputs give identical rule outputs on stored EXP-013 results. No repeated correction, so no rule change.

Not checked: the ladder runner's `decision_inputs.json` (EXP-002 is not re-run here); `make_report.py` on stored summaries (the session did this); behaviour on a BLAS other than Accelerate.

## Open questions

- `--out` refuses only paths inside `experiments/`; R-D should point it at the session scratchpad, not elsewhere in the repository tree (AGENTS.md §7).

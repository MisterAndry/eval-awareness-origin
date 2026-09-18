# 2026-09-18: review of T-heldout build session (c)

**Who:** Claude Fable 5.1 (reviewer between cold sessions), with the owner
**Scope:** Stage 1, EXP-010 pre-registration; documentation only, nothing computed on T-heldout

## What was done
- Read the session (c) commit (`cce3f5d`): EXP-010 README and config, `evalaware.probes.cross_set`, the loader changes, ADR-0006 Consequences, `probes.md` §3–4. `make check` passes (106 tests); `load("heldout-sources")` returns 2 210 items under the pinned digest; no redacted judge string is back in the tree.
- No file of the project was changed by this review apart from this entry. The pre-registration stands as committed.

## Why
The EXP-010 README fixes operationalisations that cannot change after the run; the review checks them before the run session starts.

## Outcome
- Verdict on session (c): good. The set has a version checked by the loader; baseline selection is by grouped CV on the fit set only; the paraphrase-only subset and its threshold are fixed before any number; nine limits are written down; the smoke run stayed on T-2x2 and led to two sensible tooling fixes (single-permutation control demoted to report-only, summary size).
- Operationalisations accepted as pre-registered: S_full = maximum over the ten surface baselines on T-heldout (conservative for a validation check; the residual still subtracts the CV-selected baseline); controls = `random_direction_mean` and `shuffled_label_cv` in the primary cell of both models; D_para ≥ 0.05.
- Noted, not changed: `random_direction_mean` (mean of 20 directions) is a weak control by construction, as in EXP-001 and EXP-009; the two averaged controls plus the reported single-permutation control are enough for a validation experiment.
- Gap to close before the run, not after: the cross-set mode keeps no per-item scores, so post − base on T-heldout has no paired CI. Saving per-item scores (primary cell into `results/`, all cells into `artifacts/`) changes no pre-registered quantity and lets EXP-010's post − base carry a CI without a re-run; the run session should add it and commit it before extracting anything.

## Open questions / follow-ups
- Owner: back up `data/processed/heldout-sources/` (still open in `docs/TODO-for-human.md`); the run needs the private judge server only for a rebuild, not for EXP-010.
- Run session: EXP-010 exactly as the README says; branch outcome decides whether EXP-002 starts.

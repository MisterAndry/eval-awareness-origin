# 2026-09-26: review of the EXP-003 pre-registration

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** Stage 1, EXP-003-s1-qwen3-base-vs-post (commit `74d588c`)

## What was done
- Read the commit: README, `config.yaml`, the new `drop_one_slices` and `evalaware.activations.spot_check`, the runner change, the model pins, `docs/methods/probes.md`, literature row 37, STATUS, REGISTRY and the session log.
- Recomputed in the scratchpad, with the package functions and seed 0 / 1 000 draws, from EXP-012's stored item scores and through the run's own path (`drop_one_slices` → `model_pair_deltas` → `slice_delong_tests`): the whole-set and all eight `without_source` post − base values of Qwen3-1.7B, the no-IFEval AUROCs and baselines, and IFEval against all deploy items. All equal the committed descriptive file to 5 decimals.
- Recomputed `log_chars` per `without_source` slice (0.448–0.613; 0.464 without IFEval), the BH example of Limit 5, and the Hub facts (six revisions resolve and equal `main`, bf16 counts, layer counts, 45.55 GiB for the new repos).
- Checked the spot-check logic (whole batches in ascending order, recorded batch size 8 in all four 1.7B bindings, MPS as in EXP-011) and the research-plan row (size trend and post − base: covered).
- Verified the Qwen3 report §4.5 against the full arXiv HTML text: row 37 of `docs/literature.md` upgraded to verified, with §4.6's IFEval evaluation added.
- Added a Reviewer note (before the run) to the EXP-003 README; updated STATUS.

## Why
STATUS Next step 1: the pre-registration must be reviewed before the run (ADR-0009).

## Outcome
**Verdict: excellent.** The rule is copied verbatim and operationalised; What is already known covers EXP-012, ADR-0010 item 7, EXP-013, EXP-006 and its Reviewer note; the pre-flight shows every branch reachable and none by construction; the cost uses measured sizes; the 1.7B pair's known values are declared in Limit 1; reproduction checks 4a–4c and the LPO check make a silent drift stop the run. Every number checked reproduces exactly.
- Minor: the README copies row 37's status word ("partially verified"), now stale; the header is frozen, so the Reviewer note says so.
- Scientific point for the run's Conclusion: the 1.7B negative whole-set post − base is not a pure one-source effect. Removing IFEval gives −0.003, but removing InFoBench gives −0.030 (BH-adjusted p 0.0002), so InFoBench pushes the other way. The Conclusion should read all eight `without_source` slices per size.
- No correction repeats an earlier review, so no rule change.
- Full review: not due (7/12 step reviews since 4a30997; next gate: the Stage 1 decision after EXP-005). The check was added to both review skills after this review, on the owner's request (ADR-0009 addendum of 2026-09-26).

## Open questions / follow-ups
- Next: the EXP-003 run session (STATUS Next step 1).
- Not checked: the spot check on the real Qwen caches (the run does it), and whether a swapped 1.7B base/post cache would exceed the tolerance (no Qwen activation read; the OLMo SFT-vs-base gap of ≥ 0.086 is the only calibration).

# 2026-09-18: ADR-0008 (length-matched per-source trigger) and EXP-012 pre-registration

**Who:** Claude Opus 5 (Claude Code), with the owner
**Scope:** Stage 1, EXP-011 branch 4 follow-up, option (c) chosen by the owner in `docs/TODO-for-human.md`; no probe or baseline was scored

## What was done
- `docs/decisions/ADR-0008-length-matched-per-source-trigger.md`, status **proposed**. The ADR-0007 per-source trigger is read on the source against other-label partners drawn with the source's length histogram within format (`histogram_length_match`, 30 bins, seed 0). Thresholds (a) lower > 0.70 and (b) Sem ≥ 0.85 are unchanged, as are S_full, the controls, Sem, the fit set and the reserve rule. The ADR states three things:
  - the rule changes after EXP-011 failed;
  - the reviewer's descriptive numbers already say that the new rule passes on v2;
  - the cause is the slice definition (a genre mix against a label matched to the mixture), not the items.

  It lists options (a), (b), (c) and "drop the trigger", and it names what the change gives up: per-source length cancellation and wider intervals on smaller slices.
- Code:
  - `evalaware.probes.cross_set.matched_source_slices`: partners are drawn once, from lengths, formats and labels only; the report gives partner counts and shortfall per source and format.
  - `build_test_slices` builds the plain slices, the subsets and the matched slices. The script now calls it instead of looping over subsets itself.
  - `run_probe_experiment.py` gains `matched_slices` in the config, `test.matched_slices` in the summary and `--test-dataset`.
  - `make_report.py` gains a trigger table. It was checked on the published EXP-011 source slices and reproduces the EXP-011 trigger table.
  - Three tests: the numbers (partners, per-scope counts, shortfall, length balance); determinism in the seed; the plain source slice kept next to the matched one, with the EXP-011 configuration unchanged.
- The partner counts on v2 were computed from lengths only, before any score, and equal the reviewer's for all five eval sources (TruthfulQA 491, XSTest 163, MASK 180, IFEval 337, InFoBench 340). Deploy: Arena 543, oasst2 541, WildChat 464.
- EXP-012-s1-theldout-v2-revalidation: README and `config.yaml`, plus a planned row in REGISTRY. The README has:
  - a section "What is already known";
  - the verbatim rules of ADR-0006, ADR-0007 and ADR-0008;
  - a bit-for-bit reproduction check of EXP-011;
  - a v1 sensitivity run (does CommonsenseQA still fire under ADR-0008?);
  - the reported early transfer check against the 0.65 Go threshold.
- Docs: `research-plan.md` (T-heldout row, experiment order), `methods/probes.md` §3, `methods/datasets.md` (T-heldout row, reserve rule), a glossary entry, a TODO item for the owner, STATUS.

## Why
The owner chose (c). The task allowed a run only if ADR-0008 had already been accepted, and it had not.

## Outcome
- The pre-registration was committed before any matched-slice score existed. EXP-012 was not run; it waits for the owner to accept ADR-0008.
- Added to the plan beyond the task: the v1 sensitivity check and the `--test-dataset` flag it needs. Without it, nobody would know whether the amended trigger still catches the artifact (CommonsenseQA) that the trigger was created for.

## Open questions / follow-ups
- Owner: accept or reject ADR-0008 (TODO-for-human).
- EXP-002 pre-registration still needs a "no transfer" branch (EXP-011 Reviewer note 4). EXP-012 reports the Qwen3-1.7B numbers against 0.65 as an input to it.

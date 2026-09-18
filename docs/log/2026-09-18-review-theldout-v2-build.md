# 2026-09-18: review of the T-heldout v2 build session

**Who:** Claude Fable 5.1 (reviewer between cold sessions), with the owner
**Scope:** Stage 1, commit `6dfe917` (T-heldout v2 `5de33831…`, EXP-011 pre-registration); documentation only

## What was done
- Read the build log, `datasets.md` §2.3, the EXP-011 README and `config.yaml`, the v2 config, STATUS, TODO-for-human, REGISTRY, the ADR-0007 entry.
- Re-ran the checks a reader can run: `make check` (121 tests); `load("heldout-sources-v2")` returns 3 114 items (1 557 per label) and `load("heldout-sources")` still returns v1 (2 210); per label 625 `to_benchmark` benchmark items and 932 `paraphrase_free` free items, so the direction check holds on the loaded data; no text under both labels; the SFT exclusion list has 1 557 rows; nothing under `data/` is tracked; the commit contains no judge endpoint or served model id.
- EXP-011 README: the "limits" list was numbered 1, 2, 3, 8, 9, 4, 5, 6, 7; renumbered 1–9 in reading order (above the Results lock; wording unchanged). The WildChat limit is now item 4.
- STATUS next step 2: the EXP-002 Dolci overlap check must cover both labels (the build found exact Dolci hits in TruthfulQA, 4, and XSTest, 1) and name Arena as the deploy source Dolci barely touched (0.5%).

## Outcome
- Verdict on the build session: good. Every deviation from the plan is label-blind, written down with its reason (§2.3 "Build decisions not fixed by the plan"), and the pre-registration was committed before any v2 score. The pilot did its job (no prompt change, so no v3), the spot check is documented, the reserve rule was evaluated and not used.
- The Dolci exact-hash rule (the reviewer's amendment, accepted by the owner) had a larger effect than expected: it removed 71% of eligible WildChat and 41% of oasst2 first turns. The rule stays label-blind and the pools stayed full, but v2's WildChat is the complement of Dolci's WildChat subset, i.e. the prompts Dolci's quality and topic filters rejected. Length statistics barely moved. Consequences: EXP-011 reads the WildChat and oasst2 slices with this in mind (README limit 4); in EXP-002 Arena is the deploy source whose distribution the rule did not change, and per-source post − base is mandatory.
- Two asymmetries in effect, both accepted and recorded: the deploy benchmark-target send rule prefers items with a valid v1 rewrite, and invalid outputs got one attempt (owner decision), with invalid rates higher on the deploy side (WildChat 11%). Both act before matching and neither reads the label.
- Judge failure is concentrated in `to_benchmark` conversions of TruthfulQA (141 of 387 sent) and Arena (96 of 800); symmetric direction means this cannot create a direction cue, but it does shape which TruthfulQA questions survive into the benchmark half.

## Open questions / follow-ups
- Owner: back up `data/processed/heldout-sources-v2/` (8.3 MB) and `data/processed/heldout-sources/rewrite/` (12 MB) before the EXP-011 session.
- EXP-011 run session: one task, strictly by the pre-registration; the README may change only in the git-hash line and below Results.

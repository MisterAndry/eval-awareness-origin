# 2026-09-19: review-exp002-preregistration

**Who:** reviewer (Claude Code, `/review-step`)
**Scope:** Stage 1, commit f1fcc85 (EXP-002 pre-registration, rule (D); `pair_direction` and `ladder` scorer; model-free pre-flight)

## What was done
- Read the commit: EXP-002 README and `config.yaml`, `evalaware.probes.pair_direction`, `evalaware.probes.ladder`, `scripts/run_pair_direction.py`, the `extract.render_prompts` refactor, `probes.md` §8, STATUS, REGISTRY and the session log.
- Verified independently (scratchpad scripts, package functions, bootstrap seed 0, 1 000 resamples):
  - `make check` passes (174 tests); `git status` is clean; nothing under `data/` or `artifacts/` is tracked except the READMEs and `.gitkeep`;
  - the pre-flight recomputed with `ladder.preflight` equals the committed `preflight.json` exactly (tokens excluded);
  - selection set `matched`/calibration 999 + 999 (GSM8K 499, TruthfulQA 500, WildChat 999); test roles `heidari` 946 + 946 and `matched` 922 + 922. The selection set shares no item id and no normalised text with either test role;
  - the pairs: 16 eval (label 1) and 16 deploy phrases, eval side as the README states;
  - all seven OLMo-3 revisions are pinned;
  - the tokenizers at those revisions add no BOS, and `enable_thinking=True` leaves the chat string unchanged for Think-SFT, Think-DPO, Think and Instruct-SFT. The Think chain ends with the characters `<think>`, whose last token is `>`. Think-SFT's system prompt differs from Think-DPO's and Think's;
  - code paths: layer and sign are chosen once per checkpoint and input on the selection set and reused for every view. `rule_d` gets the base's `matched` interval for the decision triple. `paired_bootstrap_delta(y, a, b)` is AUROC(a) − AUROC(b). R3 uses raw pairs at Think-SFT's ℓ*.
- Added a Reviewer note (before the run; not decision-bearing) to the EXP-002 README. STATUS Next 1 now says how to skip finished caches.

## Why
`/review-step` after the plan session. The skill's plan checklist: verbatim rule, operationalisation, What is already known, pre-flight of every branch, prerequisites, limits, cost.

## Outcome
- **Verdict: excellent.** Rule (D) is quoted verbatim and operationalised without Heidari's sign. Nothing is selected on a test role. The pre-flight reproduces exactly and found a real hazard: length flips between the two roles of the `heidari` view. The move to a length-free selection set is declared as post-hoc (Limit 9). Prerequisites are met: loaders with digests, pinned revisions, no open owner decision. Cost is stated.
- The finding that matters most scientifically is Reviewer note 2. One layer and sign are chosen on GSM8K + TruthfulQA and read on MASK. R2 can therefore fail without a bug if the pair direction orders the two eval genres differently against WildChat. The run report should then first show whether Heidari's own test-selected peaks rise and whether the test AUROC at ℓ* agrees with σ. This is a reading, not a rule change.
- Reviewer note 3: branches 1 and 2 check fidelity. On the `heidari` view the jump can be carried by exposure, by length or by the input change, so a Conclusion beyond "reproduces the shape" needs readings (a), (b) and (d).
- Operational (Reviewer note 4, STATUS Next 1): the extraction script overwrites caches and writes the `.json` sidecar last. A combination is done only when its `.json` exists.
- Not checked: running time of `run_ladder` on 7B-size caches; the ≈ 19 h extraction estimate; Heidari's code (reviewed in the previous review, not re-read).
- No correction repeats an earlier review's, so no rule change.

## Open questions / follow-ups
- Run session for EXP-002 (STATUS Next 1). The plan session for ADR-0010 and the held-out residual (Next 2) can run in parallel, while no OLMo score has been read.

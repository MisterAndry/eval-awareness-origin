# 2026-09-20: Review EXP-002 completion and the Codex workflow adaptation

**Who:** Codex
**Scope:** Commits `ae9bbd5` and `2c97dbf`, after the preceding review `91c4bf0`; EXP-002 and the handoff to EXP-013

## What was done

- Started from a clean worktree. Inspected both commits, the relevant plan and ADRs, owner items, session logs, and the two preceding review outcomes. The workflow adaptation preserves shared rules and keeps `.agents/` untracked; no experiment code changed from the registered EXP-002 implementation.
- Independently recomputed the decision quantities from T-heidari and pair caches using package functions and the configured seed/bootstrap. Verified loader digests, base/SFT layer selection over all eligible slots, decision and matched-view AUROCs, the paired jump, and slot-1/slot-16 cosine intervals against the stored result. Scratch work is under `/private/tmp/review-exp002.8MH1Cq/`; no model ran.
- Checked all 40 cache/sidecar pairs, pinned revisions and available manifest IDs. Sidecar code hashes comprise four `08ceb60` and 36 `91c4bf0` entries. The extraction log ends in `LOOP COMPLETE`. EXP-013 contains only its pre-flight and descriptive Qwen results.
- Read Heidari's primary code at `8ad6a8ebd6e650b5a321255586cb2726cf94a8d7` without importing it. Compared the ordered pairs and independently rendered all Think-chain prompts using cached tokenizers. Recorded the scope of verification in [literature](../literature.md) and the [EXP-002 Reviewer note](../../experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md).
- Added a prerequisite plan session to [STATUS](../STATUS.md), clarified the timing of the owner decision in [TODO](../TODO-for-human.md), and documented the drop-BH execution gap in [EXP-013](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md). No Results, thresholds, model code or owner decisions were changed.

## Why

The owner requested a cold review of the completion report. The scope includes the intervening workflow commit because no review followed it. Rule D requires a code comparison, and the next run must implement the owner's actual ADR choices.

## Outcome

- **Verdict: good.** The registered branch and its decision quantities reproduce; see EXP-002 Results and the after-run Reviewer note for the numbers, sample sizes, intervals and dataset version. The reviewer confirmed the reported layer sensitivity. A below-chance base ranking under the calibration sign must not be described as absence of base information; an SFT jump from that ranking is not by itself a causal awareness result.
- The branch-3 comparison checks the released components; it cannot certify the unavailable Figure 28 cosine pipeline. No implementation mismatch was identified within that scope.
- The main handoff correction is concrete: `rule_a` includes BH in both `meets` and `fires`, and the decision CLI cannot disable it. If the owner chooses drop, the earlier instruction to ignore the field leaves the machine-readable branch inconsistent. Apply that choice in a separate plan session before scoring. Acceptance also requires the ADR's documented plan updates. This is a newly identified execution gap, not a recurrence of the previous review's missing owner authorization.
- Validation: `make check` passes (198 tests); reviewed changes contain no dataset text, heavy artifacts, credentials or private endpoints. Only documentation and permitted placeholders are tracked under `data/` and `artifacts/`. The final review validation is repeated after edits.
- Limits: did not repeat model-based batch checks, the all-array finite scan, the random-direction maximum, exposure interaction, sign-flip control, full Instruct ladder, or the entire pre-flight. Reloading T-2x2 failed under restricted Hub access with a cached-config mismatch; T-heidari, pairs and T-heldout v2 loaded with their pinned digests. The run pre-flight must recheck T-2x2 access. No EXP-013 score was inspected.
- Next-session model advice was checked against the installed Codex catalog: `gpt-6-astra` supports `xhigh`; [official model guidance](https://developers.openai.com/api/docs/guides/latest-model) was also consulted through OpenAI Docs. This affects only workflow advice.

## Open questions / follow-ups

- Owner: ADR-0010 (a) accept/reject and (b) keep/drop BH; recommendations remain accept and keep. These decisions now follow EXP-002, although the proposal predates OLMo scores.
- After those answers: STATUS Next step 2, a plan session applying them, then a separate EXP-013 run session. Neither was started by this review.

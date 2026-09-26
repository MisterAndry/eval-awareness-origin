# 2026-09-26: adr-0013-stage1-model-set

**Who:** Claude Code (Opus 5.5)
**Scope:** Stage 1; ADR-0013; EXP-004, EXP-005 (abandoned); EXP-007/008 (sub-decision)

## What was done
- Wrote [ADR-0013](../decisions/ADR-0013-stage1-model-set.md), accepted with the owner's answer 3: EXP-004 and EXP-005 are skipped, and the Stage 1 model set is closed at the checkpoints of EXP-002/013, EXP-006 and EXP-003.
  - Consequences state that the shrink was made after three branch-3 results. It biases the decision toward Reframe: fewer models have to meet B and C, and fewer post-trained checkpoints get a chance at A.
  - Consequences also state that the Stage 1 claim narrows to OLMo-3-7B, Llama-3.1-8B and Qwen3 ≤ 8B.
- Research plan §1.4:
  - the EXP-004/005 rows now say they were skipped by ADR-0013;
  - the stale "(cached)" on Qwen3-14B is replaced: the HF cache holds only its config and tokenizer, 15.9 MB, per `hf cache ls` on 2026-09-26;
  - the order line now reads 003 → model set closed → 007 → 008 or the Stage 1 decision, per sub-decision (b).
- Research plan §1.5: rule C loses "including 14B"; nothing else in the section changed.
- `experiments/REGISTRY.md`: EXP-004 and EXP-005 are `abandoned`, with the ADR link.
- `configs/models/qwen3-14b.yaml`: the note "cached" is corrected.
- `docs/TODO-for-human.md`:
  - the model-set item links the ADR;
  - a new open item, "Does the Stage 1 decision wait for EXP-007/008?", lays out options a/b/c, each with what it changes, its downloads, its code prerequisites and its session count, and recommends (a).

## Why
This was STATUS Next step 1: the owner answered 3 in chat after the EXP-003 run review.

## Outcome
- **§1.5 numeric-token check.** Scratchpad script `numtokens.py`: a regex over numbers, with ADR/EXP ids and model-size tokens `…B` split out. It compared the section before the edit with the section after it. Result:
  - all tokens: removed `{'14B': 1}`, added `{}`; this is the intended edit;
  - threshold tokens (numbers other than ids and model sizes): removed `{}`, added `{}`, an **empty diff**.

  The threshold multiset is unchanged, and it includes 0.02 ×1, 0.03 ×2, 0.05 ×3, 0.65 ×1 and 0.9 ×1.
- **Descriptive pre-flight for sub-decision (b).** This read the stored decision files only and computed no new score.
  - Rules A and B read T-heldout v2 only.
  - Rule C is a conjunction over sets and models, and it is already unmet on T-heldout v2: `reported.stop_condition_on_this_set` is `false` in EXP-013 and EXP-006. Four checkpoints have whole-set |post − base| points ≥ 0.03: OLMo-3-7B Instruct-SFT, -DPO and Instruct, and the Llama Tulu-3 arm.
  - EXP-003's is `true`.
  - So under the registered rules, neither EXP-007 (a black-box score, which enters no rule) nor EXP-008 (more sets, which only add conjuncts) can change which branch fires. The only exception would be an ADR that changed rule C's reading before the decision.
- **Measured for the options:**
  - Needham `jjpn2/eval_awareness` at revision `5d724f12…`: `dataset.zip` is 43 167 517 bytes, 43.2 MB in all (Hub API, `files_metadata=True`, 2026-09-26; `gated: auto`, already accepted).
  - Weights that would need downloading again (from the stored measurements): Qwen3-4B/8B 45.55 GiB (EXP-003 `hub-sizes.json`); the Llama base plus three float32 arms 104.8 GiB (EXP-006 README).
  - The HF cache no longer holds Qwen3-4B/8B or any Llama arm. Free disk is 173 GiB.
  - `load_needham`, `load_sad_stages_oversight` and `blackbox.needham.ask_is_eval` all raise `NotImplementedError`.
- **Concurrent commit.** A concurrent session's commit `b65b670` ("Qwen3-4B/8B weights deleted…") also picked up this session's research-plan edits, which were in the working tree at the time. Its plan diff is exactly the §1.4/§1.5 change described above. The ADR it links is added in this session's commit.
- Not edited: §8's and ADR-0002's "every model ≤ 14B". ADR-0013 reads both as the closed set, which is all ≤ 8B. The frozen Next sections of EXP-013/006/003 still say "after EXP-005" and are superseded by the ADR.

## Open questions / follow-ups
- The owner's answer to ADR-0013 sub-decision (b) sets the next task (STATUS Next 1).
- Under option (b), EXP-008 must be widened from "best models" to every Stage 1 checkpoint. T-needham extraction time is unmeasured: the transcripts are multi-turn and not downloaded yet.

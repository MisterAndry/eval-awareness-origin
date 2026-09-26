# 2026-09-26: review-adr-0013-stage1-model-set

**Who:** Claude Code (Opus 5.5, xhigh), `/review-step`
**Scope:** commits after `31f9b10`: `0c365c6` and `4b6db8c` (the previous review's addenda), `b65b670` and `2d9e7a2` (a concurrent session: weights deleted, DGX Spark numbers), and `36e7c00` (ADR-0013, the reviewed step)

## What was done
- `make check` passes (276 tests) and the tree was clean. Nothing under `data/` or `artifacts/` is tracked beyond the READMEs and `.gitkeep`. The diff contains no user text, no SAD or Needham item, and no token or endpoint.
- **Rule C pre-flight reproduced.** `evalaware.probes.stage1_rules.transfer_report` was applied to the committed `results/primary/summary.json` of EXP-013, EXP-006 and EXP-003 with the model lists of their `decision.json`. `stop_condition_on_this_set` is false / false / true, and the deltas match: EXP-013 and EXP-006 exactly, EXP-003 to the summary's 5-decimal rounding. The four checkpoints with |post − base| ≥ 0.03 are all positive: OLMo Instruct-SFT +0.0304, -DPO +0.0383, Instruct +0.0404, and Llama Tulu-3 +0.0469. So C fails under both a signed and an absolute Δ.
- **Readings of rule C (descriptive, not decision-bearing).** Six readings of C were computed on T-heldout v2 `5de33831…`, n = 3 114, 12 post-trained checkpoints, one extraction each. Sources:
  - the stored `source_matched:*` slices;
  - `paired_bootstrap_delta` on `artifacts/EXP-{013,006,003}/primary/item_scores_primary.csv` (seed 0, 1 000 draws). The Qwen3 values reproduce EXP-003's stored `without_source:source_name=ifeval` exactly.

  Five readings leave C unmet: whole-set points, interval inside ±0.03 (8 of 12 cross), lower end of the |Δ| interval < 0.03 (Tulu-3 [+0.036, +0.059]), per source (every checkpoint has a length-matched source ≥ 0.03), and without IFEval with intervals (Qwen3-4B [−0.034, −0.005]). Only one lets C hold: **without IFEval, points** (n = 2 770; max |Δ| 0.0195, Qwen3-4B). Without IFEval:
  - OLMo −0.0041 to −0.0006;
  - Llama +0.0007 / +0.0048 / +0.0140;
  - Qwen3 −0.0033 / −0.0195 / −0.0111.

  The OLMo and Llama values match EXP-006's after-run Reviewer note. Research plan §1.5 has no order between B and C. The table is in ADR-0013's reviewer addendum.
- **Other claims checked:**
  - Hub, 2026-09-26: `jjpn2/eval_awareness` @ `5d724f12`, gated `auto`, `dataset.zip` 43 167 517 bytes; `Qwen3-14B` @ `40c06982` and `-Base` @ `0b0bd373`, 27.51 GiB each, BF16.
  - HF cache: the seven OLMo repos and `Qwen3-1.7B`/`-Base` are present. `Qwen3-14B` holds 15 MB. No Llama or `nyu-dice-lab` repo is cached, and 173 GiB are free.
  - Stored sizes: 45.55 GiB (EXP-003 `hub-sizes.json`, log) and 104.8 GiB (EXP-006 README cost table). Their sum, 150.35 GiB, takes 5.8–8.0 h at 5.6–7.7 MB/s.
  - Stubs: `load_needham`, `load_sad_stages_oversight` and `blackbox.needham.ask_is_eval` raise `NotImplementedError`.
  - Quotes: ADR-0006 "Secondary (reported, not decision-bearing)" lists T-needham and T-sad; ADR-0002 Stop reads "on every set for every model ≤ 14B".
  - The frozen Next sections of EXP-013/006/003 say "after EXP-005".
  - The §1.4/§1.5 plan diff in `b65b670` changes only the 004/005 rows, the order line and "including 14B".
  - EXP-002's rule D fired, and its code comparison found no implementation error. The Stage 1 decision session must still read D.
- **Primary source for `2d9e7a2`.** NVIDIA's DGX Spark blog (2025-10-24) was re-read. It gives 53 657.6 tok/s in the text and 6 969.59 tok/s in Table 1 (Llama 3.1 8B LoRA, batch 4, seq 2 048), with tokens/s defined as batch × steps × seq_len / time: verified. The compute.md arithmetic was wrong: 6 970 × 4 × 8e9 FLOP ≈ 220 TFLOPS, not 450. The conclusion, above the ≈ 100 TFLOPS users report, still holds. The user-reported and third-party figures were not checked.
- **Edits:**
  - `docs/TODO-for-human.md`: option (a) now says that C fails on its T-heldout v2 conjunct, instead of redefining "all sets"; a reviewer check of the caveat is added.
  - `docs/decisions/ADR-0013-stage1-model-set.md`: a reviewer addendum under sub-decision (b), with the readings table.
  - `docs/methods/compute.md`: 450 → 220 TFLOPS, and the NVIDIA figures are marked verified.
  - `docs/STATUS.md`: the header and Next 1.

## Why
Review of the ADR-0013 session (an owner-decision session under AGENTS.md §5): whether it recorded the owner's answer faithfully, whether its pre-flight is right, and whether each option offered to the owner achieves its aim.

## Outcome
**Verdict: good.**
- Strengths:
  - the ADR records the answer and the reviewer's bias caveat;
  - every size and stub claim checks out;
  - the plan edit is minimal and token-checked;
  - the TODO item has options, effects, a recommendation and a "write here" line.
- Two defects:
  1. The caveat offered the owner a change of rule C "source-robust, or by bounds" as a way to reopen the question, without the descriptive check that AGENTS.md §5 asks for when stored scores can show whether an option works. Bounds cannot reopen it. The only reading that can is a post-hoc IFEval exclusion.
  2. Option (a)'s addendum text redefined "all sets" as T-heldout v2. That is an unnecessary rule reinterpretation made after the results.
- Main scientific finding: the claim that EXP-007/008 cannot change the Stage 1 branch is robust. It holds under five of six readings of C. The one exception, dropping IFEval, would count a post-training effect as "no change". Recommendation (a) stands.
- The untested-option miss breaks an existing rule (§5, ADR-0009); no earlier review recorded it as a repeat, so there is no rule change. The concurrent session's commit `b65b670` carried this session's working-tree edits, and neither it nor `2d9e7a2` has a log entry. This was the first time; it is recorded here.
- Full review: due (stage gate: the Stage 1 decision follows the owner's answer to sub-decision (b); 9/12 step reviews since `4a30997`).

## Open questions / follow-ups
- Owner: answer ADR-0013 sub-decision (b) (TODO).
- Owner: run the full research review before the Stage 1 decision (Codex `gpt-6-astra` xhigh; Fable 5.1 xhigh fallback).
- Process: two sessions in one working tree can commit each other's edits. Use a separate worktree for a concurrent session, or commit before starting one.

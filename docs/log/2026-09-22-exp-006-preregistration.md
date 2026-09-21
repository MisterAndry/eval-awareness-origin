# 2026-09-22: pre-register EXP-006 on the Llama-3.1-8B source ladder (ADR-0011 accepted)

**Who:** Claude (Claude Code), plan session
**Scope:** Stage 1; ADR-0011, EXP-006, EXP-013 (code note only)

## What was done
- **ADR-0011 accepted** with the owner's answers of 2026-09-21: (a) **option 2** — base + wild (`Llama-3-8B-WildChat-250k-qwen2-72b`) + mixed (`rewild_sft`) + curated (`Llama-3-8B-tulu3-sft`) on `meta-llama/Llama-3.1-8B`; (b) **residual floor** under the §1.5 Bonus. Added its adoption addendum.
- **Pre-registered `experiments/EXP-006-s1-rewild-vs-tulu-pretrained/`** (README + `config.yaml`), with the rule copied verbatim from ADR-0011 Decision, the two owner-resolved values written in (BH over **three** post-trained arms; the residual floor), the ADR-0006/ADR-0002/ADR-0010 rules quoted as EXP-013 quotes them, and the four branches operationalised in `stage1_rules`.
- **Configs:** `configs/models/{llama31-8b-base,tulu3-sft-llama31-8b,rewild-sft-llama31-8b,wildchat-250k-q72-llama31-8b}.yaml` at the pinned revisions; the two Qwen2-7B configs marked pinned and unused.
- **Code the run needs, with tests:** `model_contrasts` in `scripts/run_probe_experiment.py` (a paired ΔAUROC between two arms — `model_pairs` only relates a checkpoint to its `pair_with` base); `evalaware.probes.stage1_rules.bonus_gap` and a `bonus` block in `scripts/decide_stage1.py`; `corpus_turns` now also reads plain text columns; `scripts/check_dolci_overlap.py` generalised and renamed to `scripts/check_sft_exposure.py` (`--block`, `--version`), with a code note appended to EXP-013.
- **Pre-flight (AGENTS.md §6):** recomputed the whole model-free leave-pair-out pre-flight into `results/preflight/preflight.json` — it is identical to EXP-013's stored file (folds digest `2f04da4a…`) — and added `tests/test_stage1_rules.py::test_exp006_config_can_reach_every_branch_and_both_gate_states`, which drives the committed config through `scripts/decide_stage1.py` for all four branches and both gate states on synthetic summaries.
- **Docs:** research plan §1.4 row, order line and the §1.5 Bonus gate; `docs/methods/compute.md` (Llama-3.1-8B line, disk as the binding local constraint); `docs/methods/stats.md` (the seed count is fed only if the gate opens); STATUS; `docs/TODO-for-human.md`.

## Why
STATUS Next step 1: pre-register EXP-006 on the set the owner chose. ADR-0011 was ticked on 2026-09-21.

## Outcome
- EXP-006 is ready to run: ≈ 12–13 h local, USD 0, ≈ 110 GiB of downloads, ≈ 19 GB of caches; each arm's weights are deleted after its extraction (138 GiB free, measured today).
- **Hub facts re-measured today** (metadata only, no weights, no score of any Llama checkpoint): all four revisions still equal `main`; the base is bf16, 14.97 GiB of root safetensors; each arm is float32, 29.93 GiB (= 32.1 GB), so the corrected cost table holds.
- **The gate prerequisite is the reverse of what ADR-0011 assumed.** `meta-llama/Llama-3.1-8B` (manual gate) is already granted to the owner's token — its `config.json` downloads, 32 layers, hidden 4 096 — while all three `nyu-dice-lab` model repos and the wild arm's SFT corpus return 403: `gated: auto` grants automatically but still needs the licence accepted once per repo. Four clicks are now the run's only open prerequisite.
- The exposure check of ADR-0011's Limits is pinned to the arms' own dataset tags: `allenai/tulu-3-sft-mixture` (939 343), `penfever/mmlu-it` `auxiliary_train` (99 842 stems), `penfever/tulu-3-…algebra_20k` (20 000) and the gated `…WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` (983 073, the pool the arms' ≈ 250 k sample came from, so hits are an upper bound).
- No score of any model under test was computed or read in this session. The only numbers produced are model-free (the leave-pair-out pre-flight, identical to EXP-013's).

## Open questions / follow-ups
- The run session must read the four gated model cards' Axolotl configs at step 0 and record any difference (EXP-006 Limit 5); the paper states one recipe but the per-checkpoint configs were never readable.
- EXP-006 has no secondary fit-set run (`devbunova-2x2` as published): that would cost four more extractions, so per-source post − base findings rest on two conditions instead of EXP-013's three (Limit 10).
- If the clicks are not done, the next session is the EXP-003 plan session, which needs nothing from the owner.

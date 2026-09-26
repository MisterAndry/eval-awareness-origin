# 2026-09-26: EXP-003 pre-registration (Qwen3 1.7B/4B/8B, base vs post-trained)

**Who:** Claude Code (Opus 5.5, high)
**Scope:** Stage 1, EXP-003-s1-qwen3-base-vs-post (plan session, STATUS Next step 1)

## What was done
- Wrote the [EXP-003 README](../../experiments/EXP-003-s1-qwen3-base-vs-post/README.md) and `config.yaml`. Rules A–C of research plan §1.5 are copied verbatim and unchanged; BH runs over the three post-trained sizes (ADR-0010 b); the decision reads the unrounded `decision_inputs.json`.
- Put EXP-006's after-run Reviewer note (post − base carried by IFEval in OLMo and Llama) in What is already known. Registered post − base without IFEval, and without each other source, as reported, not decision-bearing.
- Computed the descriptive Qwen3-1.7B numbers from EXP-012's stored item scores (package functions, seed 0, 1 000 draws): `results/preflight/descriptive-qwen3-1.7b-without-ifeval.json`. Limit 1 says the rule was written after they were seen.
- Code, with tests:
  - `evalaware.probes.cross_set.drop_one_slices` and the runner key `drop_slices`: the whole test set without one source, scored, paired and DeLong-tested in its own BH family;
  - `evalaware.activations.spot_check` and `scripts/check_cache_spot.py`: the seeded spot re-extraction that ADR-0012 R5 requires for reused legacy caches. It re-extracts whole extraction batches, so padding is unchanged;
  - `tests/test_spot_check.py`, drop-slice tests in `tests/test_cross_set.py` (unit and runner level), and `test_exp003_config_can_reach_every_branch` in `tests/test_stage1_rules.py`.
- Pinned the Qwen3-4B/8B revisions (base and post) in `configs/models/`. Read the sizes, dtype and layer counts from the Hub API (`results/preflight/hub-sizes.json`).
- Recomputed the model-free LPO pre-flight: `results/preflight/preflight.json` is identical to EXP-013's and EXP-006's.
- Calibrated the spot-check tolerance descriptively on OLMo-3-7B, a model not under test (`results/preflight/spot-calibration/`).
- Added `docs/literature.md` row 37 (Qwen3 report §4.5: the small models are post-trained by strong-to-weak distillation; partially verified). Updated `docs/methods/probes.md`, REGISTRY and STATUS.

## Why
STATUS Next step 1 after the EXP-006 run review. The owner's task asked for four things: the Reviewer note in What is already known, post − base without IFEval as a reported quantity (with the 1.7B number computed descriptively and declared in Limits), no change to rules A–C (a source-robust rule is R-E's ADR), and measured download sizes plus a planned spot re-extraction of the legacy 1.7B caches.

## Outcome
- **Qwen3-1.7B, descriptive** (T-heldout v2, n = 3 114). The whole-set post − base −0.015 [−0.029, −0.002] reproduces EXP-012. Without IFEval (n = 2 770) it is −0.003 [−0.016, +0.010], DeLong p = 0.65. IFEval against all deploy items scores base 0.277 and post 0.220: post-training moves IFEval further toward "deploy", the opposite of OLMo and Llama.
- **Spot-check calibration** on OLMo-3-7B base, 8 batches of 8:
  - the v2 cache and the `devbunova-2x2-clean` cache re-extract bit for bit;
  - against the SFT checkpoint's cache (a wrong cache), every key differs by relative L2 error ≥ 0.086.

  The registered tolerance is ≤ 0.02 with cosine ≥ 0.9995.
- **Cost:** 45.55 GiB of bf16 downloads (4B-Base 7.503, 4B 7.507, 8B-Base 15.267, 8B 15.271 GiB), about 6 h local and about 17.4 GB of new activations. It fits in the 181 GiB free. The 1.7B weights are already in the HF cache.
- **Pre-flight:** every branch is reachable, and none fires by construction. The 1.7B pair's rule quantities are already known (A fails, B holds, no LPO signal), so branches 1 and 2 are decided by the 4B and 8B pairs.
- `make check` passes (276 tests).

## Open questions / follow-ups
- **Next: review, then the run.** The next session is the `/review-step` review of this pre-registration, then the EXP-003 run session. The run reproduces EXP-012's 1.7B rows and ADR-0010's 1.7B LPO values, and stops on any difference or on a spot-check failure.
- **BH quirk (Limit 5).** The 1.7B DeLong p is two-sided and belongs to a negative post − base, yet it can lower another size's BH-adjusted p. The rule is ADR-0010 as registered. If this matters, it belongs to R-E, not to this experiment.
- **Distillation data unknown.** Whether Qwen3's distillation data contain IFEval-style constraint prompts is not stated in the passages read (row 37).

# 2026-09-19: exp002-preregistration

**Who:** agent (Claude Code, plan session)
**Scope:** Stage 1, EXP-002-s1-olmo3-7b-stage-ladder (Heidari replication, rule (D))

## What was done
- **Scorer:** `evalaware.probes.pair_direction` (direction from pairs, sign-free layer and orientation selection, Youden threshold, random-direction null, pair-bootstrap cosines, sign-flip control, rule (D), lexical analogue) and `evalaware.probes.ladder` (checkpoints × input variants × views, stage differences with DeLong and BH-FDR, exposure and the exposure × chain contrast, the model-free pre-flight, the cache loader with a revision check). The contract is `docs/methods/probes.md` §8.
- `activations.extract.render_prompts` (the chat template used by extraction, now shared) and `token_lengths` (token counts without a model).
- Thin script `scripts/run_pair_direction.py` (`--preflight`; `--version primary` recomputes the pre-flight and stops on any difference). Tests: `tests/test_pair_direction.py` (22 tests on synthetic activations).
- **EXP-002 pre-registered:** `experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md` and `config.yaml`. The REGISTRY row points to it.
- **Pre-flight without a model** was computed and committed: `results/preflight/preflight.json` (length, words, lexical pair analogue, surface baselines from calibration to test, exposure partitions, token counts). The numbers are in the README (What is already known).
- The OLMo-3 tokenizers at the pinned revisions were read. `enable_thinking=True` does not change any rendered template, and no BOS is added, so the existing `chat` template equals Heidari's input. Think-SFT's system prompt differs from Think-DPO's and Think's. No activation and no model score was computed.

## Why
STATUS Next step 1 (plan session): pre-register EXP-002 as the Heidari replication and write the direction-from-pairs scorer, fixing chains, inputs, orientation, layer selection, pre-flight, exposure and extraction before any OLMo number.

## Outcome
- **Rule (D), independent of Heidari's sign.** The layer maximises |AUROC − 0.5| on a selection set, and the sign is read there. Every test number is an "oriented AUROC", with Heidari's raw AUROC (1 − ours) reported next to it. The rule is read on the Think chain, with Heidari's inputs and the `heidari` view:
  - R1: the base separates (lower bound > 0.5, above 20 random directions, same sign as SFT, and also on the `matched` view);
  - R2: SFT − base ≥ 0.03 with the paired lower bound > 0;
  - R3: cos(SFT, DPO) − cos(base, SFT) ≥ 0.10 with the pair-bootstrap lower bound > 0.

  Branch 1 = all three; branch 2 = R2 and R3 without R1; branch 3 = (D).
- **Pre-flight finding that changed the design.** In the `heidari` view, length separates the labels in opposite directions in the two roles: characters 0.382 on calibration (GSM8K + TruthfulQA shorter than WildChat) vs 0.628 on test (MASK longer). A sign chosen on that calibration role could be a length sign. Selection therefore uses the `matched` calibration role (characters 0.499). The README records this choice as made after model-free numbers were seen (Limit 9).
- Lexical analogue of the pair direction: near chance on every role (0.44–0.51). Surface baselines from calibration to test: at most 0.56 (`heidari`) and 0.63 (`matched`). Exposure groups differ in length (0.455–0.570), which qualifies the exposure contrasts.
- Cost of the run: ≈ 19 h of local extraction for all four sets and seven checkpoints (EXP-002 alone ≈ 11 h), ≈ 102 GB of downloads, ≈ 74 GB of caches.

## Open questions / follow-ups
- Next: run session for EXP-002 (STATUS Next 1). The ADR-0010 and held-out-residual plan session (Next 2) can run in parallel, before any OLMo score is read.
- R3 is expected to hold for any direction (Limit 4). The sign-flip control decides whether it says anything specific.
- Which Instruct-chain Δ Stage 2 calibrates against is left to the Stage 2 pre-registration.

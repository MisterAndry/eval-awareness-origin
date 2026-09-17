# STATUS: read this first

_Last updated: 2026-09-17 (session: run EXP-001)._

## Where we are

- **Stage 0 (bootstrap) is complete** (plan, literature, methods, ADR-0001..0003, package, configs, tests).
- **Stage 1 started. EXP-001 (smoke) is done and passed**: T-2x2 → grouped splits → activations (Qwen3-1.7B-Base and Qwen3-1.7B) → surface baselines → probes → controls → `results/summary.json` runs without manual intervention; random-direction and shuffled-label AUROC in 0.42–0.56 in all 58 cells of both models. `load_devbunova_2x2` and `extract_residual` are now tested against real data and models (extraction is finite and batch-invariant up to bf16 noise).
- T-2x2 is now pinned and redefined by **ADR-0004**: Hub commit `a50e4c9`, explicit text columns, 5 733 rows (not 12 240), splits grouped by duplicate text and ShareGPT id. Qwen3-1.7B model revisions pinned.

## Blocked / waiting on a human

1. **Decision needed before EXP-002 (write an ADR).** EXP-001 found that T-2x2 as published is separable by source artifacts: TF-IDF AUROC 0.953 and probe AUROC ≈ 0.99 from layer 1 in both base and post-trained models (lowercased MuTual text with `m :`/`f :` markers in `casual_eval_mutual`; GSM8K `Problem:/Solution:` and `Options:` in `bench_eval` vs `Choices:` in rewritten deploy cells). With the best baseline at 0.95, residual ≤ ~0.05, so the ADR-0002 Go rule is nearly unreachable by construction. Options in the EXP-001 README "Next": normalise the artifacts in T-2x2 (and re-check TF-IDF/L1 AUROC), or change the primary quantity.
2. `docs/TODO-for-human.md`: the owner ticked `jjpn2/eval_awareness` access and `.env` with `HF_TOKEN` (2026-09-17; not yet exercised by code). Still open: decrypt SAD, Modal token, DGX Spark answer.

## Next step (Stage 1, in this order)

1. Resolve blocker 1 (ADR; possibly a normalised T-2x2 variant as a new dataset config + re-check of baselines on the full 5 733 items, no model needed for TF-IDF).
2. **`EXP-002-s1-olmo3-7b-stage-ladder`**: replicate Heidari et al. on OLMo-3-7B Base → Instruct-SFT → Instruct-DPO → Instruct (+ Think chain), full T-2x2. Decision rules in `docs/research-plan.md` §Stage 1.
3. **`EXP-006-s1-rewild-vs-tulu-pretrained`**: first find the Tulu-3-trained sibling of `rewild-qwen2-7b-wildchat-250k` and add its config.
4. Then EXP-003 → 004 → 005 → 007 → 008.

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must add them (script or `run_probe_experiment.py`).
- Pin `revision` in every model config before its first measured run (only the two Qwen3-1.7B configs are pinned).
- Mean-pool activations are dominated by a ~3 000-magnitude first-token activation from L3 on (Qwen3); mass-mean mean-pool probes are therefore weak. Consider excluding the first token from mean pooling (method change → ADR) before mean-pool numbers are reported.
- Probe runs on the full set: EXP-001 took 152 s for 2 000 items × 2 models; the full 5 733 items × 4–7 OLMo checkpoints (d = 4 096) will be much slower; C selection (4 × 5 folds per cell) dominates.
- `--limit` smoke results never enter claims; measured Stage 1 experiments run the full sets.

## In progress

(nothing)

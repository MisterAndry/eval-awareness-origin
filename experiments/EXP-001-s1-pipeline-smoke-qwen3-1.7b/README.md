# EXP-001-s1-pipeline-smoke-qwen3-1.7b (smoke): end-to-end test of the probe pipeline

**Status:** planned
**Stage / plan step:** Stage 1, steps 1.1–1.3 of `docs/research-plan.md`
**Owner / session:** (next session)
**Git commit of the code used:** (fill in when run)

## Question
Does the pipeline (dataset loading → activation extraction → surface baselines → probes → controls → results) run end to end on a small cached model pair, and do the controls behave (random-direction and shuffled-label AUROC ≈ 0.5)?

## Hypothesis
None: this is an engineering check, not a scientific result. Numbers from this experiment must not be quoted as evidence.

## Design
- Models: `qwen3-1.7b-base`, `qwen3-1.7b` (configs/models). Only `Qwen/Qwen3-1.7B` is in the local HF cache; the base model (~3.4 GB) downloads on first use.
- Test set: `devbunova-2x2` (T-2x2), template `raw`, all layers, both positions.
- Probe config: `configs/probe/default.yaml`.
- Conditions and seeds: n/a. Controls: shuffled labels, 20 random directions, surface baselines (all), TF-IDF.

## Metric and decision rule
Pre-registered rules (ADR-0002) do not apply: this is a smoke test (ADR-0002 §Scope). Local pass/fail rule: pipeline runs without manual intervention; `results/summary.json` exists; for every layer/position cell: `random_direction_mean` (on standardised features) within 0.40–0.60 and `shuffled_label` within 0.40–0.60; surface baselines and per-cell eval rates (including the Bench-Deploy false-positive rate) are reported. If a probe AUROC on the test split is far above every control, the pipeline is not leaking. Any failure → fix the code and re-run under `results/v2/`.

## Cost estimate
Local only. First run ≈ 45–90 min on M1 Max (model download 3–8 min, extraction 10–25 min per model for 2 000 items × 29 layers × 2 positions, probing 3–10 min); re-runs ≈ 40 min. Disk with `limit: 2000`: 2 000 × 2 048 × 2 bytes × 58 arrays ≈ 0.5 GB per model in `artifacts/activations/`; ≈ 2.9 GB per model for the full set.

## How to run
```bash
uv run python -c "from datasets import get_dataset_config_names as g; print(g('viliana-dev/eval-awareness-2x2'))"  # confirm the six config names and inspect one row's fields before anything else
uv run python scripts/build_dataset.py --dataset devbunova-2x2            # manifest + counts
uv run python scripts/extract_activations.py --model qwen3-1.7b-base --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/extract_activations.py --model qwen3-1.7b      --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/run_probe_experiment.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
uv run python scripts/make_report.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
```
`config.yaml` sets `limit: 2000` and `limit_seed: 0`; both the extraction and the probe script read them, subsample stratified by label × split × cell, and tag the activation cache with `limit2000-seed0`, so the item lists cannot diverge. Remove `limit` for a full run (12 240 items).

## Results
(none yet)

## Conclusion
(none yet)

## Next
EXP-002-s1-olmo3-7b-stage-ladder.

## Artifacts
`artifacts/activations/qwen3-1.7b-base/devbunova-2x2/raw-limit2000-seed0.npz`, `artifacts/activations/qwen3-1.7b/devbunova-2x2/raw-limit2000-seed0.npz`.

# STATUS: read this first

_Last updated: 2026-09-17 (session: repository bootstrap)._

## Where we are

- **Stage 0 (bootstrap) is complete**: repository structure, `docs/research-plan.md`, verified `docs/literature.md`, method notes, pre-registration (ADR-0002), base-model decision (ADR-0003), package skeleton with contracts, configs, unit tests.
- Two onboarding dry runs by fresh agents (2026-09-17; the second on the model that will implement the project) confirmed the read order works and that EXP-001 can be executed from the files alone. Their findings (limit handling, CV protocol, artifact paths, experiment order, bf16 pooling, dataset pinning field, per-cell false-positive rates, standardised controls) were fixed; the rest is listed under Known gaps.
- **No model has been run and no dataset has been downloaded.** Everything under `src/evalaware/activations/` and `src/evalaware/data/loaders.py` is written but untested against real models/data; the first Stage 1 experiment is a smoke test for exactly that.

## Blocked / waiting on a human

See `docs/TODO-for-human.md`: accept gated HF datasets (`jjpn2/eval_awareness`), decrypt SAD locally, create `.env` with `HF_TOKEN`. None of these block the first experiment (it uses the ungated Devbunova 2×2 set).

## Next step (Stage 1, in this order)

1. **`EXP-001-s1-pipeline-smoke-qwen3-1.7b`** (folder exists, status `planned`): make `load_devbunova_2x2` and `extract_residual` work end to end on `Qwen/Qwen3-1.7B-Base` vs `Qwen/Qwen3-1.7B`, run surface baselines, probes and controls. Success = pipeline runs, random-direction AUROC ≈ 0.5, shuffled-label AUROC ≈ 0.5, results land in `results/`. Not a scientific result.
2. **`EXP-002-s1-olmo3-7b-stage-ladder`**: replicate Heidari et al. on OLMo-3-7B Base → Instruct-SFT → Instruct-DPO → Instruct (+ Think chain). Decision rules in `docs/research-plan.md` §Stage 1.
3. **`EXP-006-s1-rewild-vs-tulu-pretrained`** (cheap, informative): first find the Tulu-3-trained sibling model of `rewild-qwen2-7b-wildchat-250k` in the nyu-dice-lab WildChat-50M collection and add its config under `configs/models/`.
4. Then EXP-003 → 004 → 005 → 007 → 008 (order from `docs/research-plan.md` §1.4). After EXP-002/003: freeze the reference classifier (plan §1.4).

## Known gaps to close during Stage 1

- After EXP-001 confirms the Devbunova config and field names, pin `revision` (Hub commit SHA) in `configs/datasets/devbunova-2x2.yaml` and record it in the README (ADR-0002 requires a fixed version).
- `evalaware.probes.compare` (cosine / transfer matrices), `stats.auroc.delong_test` and `stats.multiplicity.bh_fdr` are implemented and tested but not yet called by any script; EXP-002 (multi-checkpoint) must add a script or extend `run_probe_experiment.py` to use them.
- `load_devbunova_2x2` resolves the text field heuristically (`text`/`prompt`/`question`/`input`/`query`); set it explicitly once inspected.
- `--limit` smoke results never enter claims; measured Stage 1 experiments run the full sets.

## In progress

(nothing)

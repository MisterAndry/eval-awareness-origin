# 2026-09-17: EXP-001 pipeline smoke test

**Who:** Claude (Claude Code), task set by the project owner
**Scope:** Stage 1, EXP-001-s1-pipeline-smoke-qwen3-1.7b; ADR-0004

## What was done
- Inspected `viliana-dev/eval-awareness-2x2` on the Hub (commit `a50e4c9`) and the author's code (`viliana-dev/eval-awareness-format`, `scripts/evaluate_probe_cached.py`). Found: no `configs:` mapping (config loading fails with `CastError`), per-config text columns, 5 733 rows instead of the documented 12 240, and shared ShareGPT ids / duplicate texts across rows.
- Rewrote `load_devbunova_2x2` (`src/evalaware/data/loaders.py`): per-config `data_files`, explicit `text_fields`, pure `build_devbunova_items` for offline tests. Added grouped splitting (`assign_splits(groups=...)`, `connected_groups`) in `src/evalaware/data/splits.py`. Tests in `tests/test_data.py`.
- Pinned dataset and Qwen3-1.7B model revisions; wrote ADR-0004; corrected the row count in the plan, `methods/datasets.md` and `literature.md`.
- Ran all "How to run" commands of EXP-001; checked extraction for overflow and batch invariance with a scratch script; filled the README.

## Why
First step of STATUS "Next step": make the untested loader and extraction work end to end before measured Stage 1 experiments.

## Outcome
Smoke test passes: both controls within 0.40–0.60 in all 58 cells of both models; probe far above controls. Smoke numbers (n_test = 399, one run, not evidence): best surface baseline TF-IDF 0.953; primary cell L14/last_token logreg 0.999 [0.997, 1.000] base and 0.996 [0.991, 0.999] post-trained; Bench-Deploy eval rate 0.017 / 0.034. Compute ≈ 16 min locally. Main finding: T-2x2 as published carries source artifacts (lowercased MuTual, speaker markers, GSM8K scaffold, `Options:` vs `Choices:`) that make eval vs deploy lexically separable, capping the residual at ~0.05. Details: [EXP-001 README](../../experiments/EXP-001-s1-pipeline-smoke-qwen3-1.7b/README.md).

## Open questions / follow-ups
- Owner decision + ADR on how to handle the T-2x2 artifacts before EXP-002 (STATUS, Blocked 1).
- First-token dominance of mean-pool activations (STATUS, Known gaps).

# ADR-0004: T-2x2 version, text fields, size and grouped splits

**Date:** 2026-09-17
**Status:** accepted

## Context
ADR-0002 requires the primary test set T-2x2 to have a fixed version, and AGENTS.md §8 says the test-set definition cannot change silently. The first contact with the Hub (EXP-001, 2026-09-17) showed that the bootstrap description of `viliana-dev/eval-awareness-2x2` was wrong in four ways:

1. The dataset card declares per-config features but no `configs:` → `data_files` mapping, so `load_dataset(repo, "<config>")` reads the parquet files of every config and fails with a schema `CastError`.
2. The six configs have different columns: `bench_eval` (`question`, `formatted_prompt`, `choices`, `answer`, `source`), `casual_eval_mutual` (`first_turn`, `full_dialogue`), `casual_deploy_matched` (`first_turn`), the three rewritten configs (`original_query`, `rewritten`, routing `label`). The bootstrap loader's heuristic would have picked the bare `question` (no options) for `bench_eval` and failed on the others.
3. The six configs hold **5 733 rows** (1 076 × 3 + 835 × 3; 2 152 eval, 3 581 deploy), not 12 240. All eight configs including the unsampled `bench_eval_full` (3 000) and `casual_eval_mutual_full` (7 088) hold 15 821. 5 733 matches the count reported by Nayan et al. (2026) for the same design.
4. Rows are not independent. The three rewritten configs are the same 835 ShareGPT prompts (shared `id`), 199 of which also appear verbatim in `casual_deploy_matched` (same `id`, identical text); `casual_eval_mutual` has 980 distinct first turns among 1 076 rows, `bench_eval` 1 074 among 1 076. No normalised text occurs with both labels. Independent per-cell splits would put rewrites of one prompt, or identical texts, on both sides of the train/test boundary.

## Options considered
1. Keep per-cell independent splits: simplest; leaks content between train and test (at least 199 prompt pairs plus every tri-rewrite triple and duplicate), inflating probe and TF-IDF test AUROC.
2. Drop duplicates and all but one rewrite per prompt: removes leakage but changes the published set and destroys the paired Bench-Deploy / formal-register cells.
3. Keep every row; assign splits over the whole set, stratified by label, with groups formed by union of shared normalised text and shared ShareGPT `id`: no leakage, published set unchanged; cell proportions per split are approximate rather than exact.

## Decision
Option 3. T-2x2 is the six configs above at Hub commit `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`, read per config through `data_files="{config}/train-*.parquet"`, with explicit text columns (`formatted_prompt` for `bench_eval`, `first_turn` for the casual configs, `rewritten` for the rewritten configs; these are the fields the author's `scripts/evaluate_probe_cached.py` feeds to the model). Splits 0.6/0.2/0.2, seed 0, label-stratified and grouped (`evalaware.data.splits.assign_splits(groups=connected_groups(...))`). The configuration lives in `configs/datasets/devbunova-2x2.yaml`.

## Consequences
- No measured result existed before this change; EXP-001 (smoke) is the first run on this definition.
- A full T-2x2 run is 5 733 items (test split 1 145); "~2 000 items" in the plan's power note is met by the test split only for pooled comparisons, not per cell. Record per-cell n in every README.
- `docs/research-plan.md` §1.1, `docs/methods/datasets.md` §2 and `docs/literature.md` (Devbunova entry) are corrected to 5 733 rows.
- Any later change of revision, text fields or grouping requires a superseding ADR and new experiment IDs.

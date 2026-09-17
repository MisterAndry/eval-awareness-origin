# 2026-09-17: EXP-009 T-2x2 artifact audit and SAD decryption

**Who:** Claude (Claude Code), tasks set by the project owner in the same session as EXP-001
**Scope:** Stage 1; EXP-009-s1-t2x2-artifact-audit; ADR-0005; SAD (T-sad) data

## What was done
- Added label-blind normalisation `evalaware.data.normalize` (speaker markers; detokenisation and sentence case for caseless text; one benchmark scaffold) and the `devbunova-2x2-clean` config with identical splits. Tests in `tests/test_normalize.py`, `tests/test_data.py`.
- Added `evalaware.probes.protocol` (shared probe evaluation, paired-bootstrap residual CI, cross-format transfer indices) and `surface_baseline_scores`; `run_probe_experiment.py` gained `--dataset` and `transfer`. A re-run of EXP-001 with the new code reproduced its summary exactly.
- Pre-registered EXP-009 (commit `fa336c8`), then ran it on the full set (5 733 items, Qwen3-1.7B base and post-trained, both variants). Wrote ADR-0005 and a limitation note in `docs/research-plan.md` §1.1.
- Decrypted only `sad/stages/oversight/structs.zip` from the owner's download into gitignored `data/raw/sad/stages/oversight/structs/`, following the authors' `unzip.sh` password; recorded the batch structure (no item text) in `configs/datasets/sad-stages-oversight.yaml`.
- Recorded the owner's decision to speed up probes by CPU parallelism, not a torch rewrite (STATUS Next 1).

## Why
EXP-001 showed that T-2x2 caps the ADR-0002 residual; the owner asked to try removing the artifacts or changing the primary metric, and to decrypt SAD.

## Outcome
Rule branch 3 fired. Best in-distribution baseline 0.973 → 0.969 after cleaning (needed ≤ 0.85). Mean best transfer baseline on the clean set 0.781 (needed ≤ 0.75). In-distribution residual with 95% CI (n_test = 1 145, one extraction per model, probe seed 0): +0.026 [0.019, 0.034] base and +0.026 [0.019, 0.033] post-trained as published; +0.028 [0.021, 0.037] and +0.023 [0.015, 0.032] clean. Clean-set transfer in the primary cell is at chance (0.49–0.56, n_test 374–437). The labels are separated by content, not only by layout. Compute 66 min locally. Details: [EXP-009 README](../../experiments/EXP-009-s1-t2x2-artifact-audit/README.md).

## Open questions / follow-ups
- Owner: choose a replacement primary quantity or a content-matched test set (STATUS Blocked 1).
- CPU parallelism of probe fitting before EXP-002.

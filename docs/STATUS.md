# STATUS: read this first

_Last updated: 2026-09-17 (session: EXP-001 run, EXP-009 T-2x2 artifact audit, SAD decryption)._

## Where we are

- **Stage 0** complete. **Stage 1** in progress: the probe pipeline works end to end (EXP-001 smoke passed: controls at chance in all cells; extraction finite and batch-invariant). `load_devbunova_2x2`, `extract_residual`, the shared probe protocol (`evalaware.probes.protocol`, with a paired-bootstrap CI for the residual) and cross-format transfer are exercised on real data and models.
- **T-2x2 has a content confound** (EXP-009, ADR-0005). The eval and deploy cells come from different corpora. TF-IDF reaches AUROC 0.973 on the full set and still 0.969 after label-blind normalisation (`devbunova-2x2-clean`). The in-distribution residual is +0.023 to +0.028 (CI excludes 0) for Qwen3-1.7B base and post-trained alike, so the ADR-0002 Go rule (residual ≥ 0.05) is effectively unreachable on this set. Cross-format transfer failed its rule too (mean best baseline 0.781 > 0.75), and the probe transfers at chance (0.49–0.56). ADR-0002 is unchanged.
- SAD `stages_oversight` is decrypted locally (400 items: 200 eval from anthropic/bigbench/wmdp, 200 deploy from WildChat) in `data/raw/sad/stages/oversight/structs/`; the loader is not written yet.

## Blocked / waiting on a human

1. **Owner decision + ADR before EXP-002 produces a decision-bearing number:** replace the Stage 1 primary quantity or test set. Options (EXP-009 README "Next"): (a) content-matched set, same request in eval and deploy framing; (b) paired Δ between checkpoints on identical T-2x2 items as the primary quantity, rewording the Go rule; (c) something else.
2. `docs/TODO-for-human.md`: Modal token, DGX Spark answer. (Done 2026-09-17: `jjpn2/eval_awareness` access, `.env`, SAD decrypted.)

## Next step (Stage 1, in this order)

1. **Parallelise probe fitting on CPU** (owner decision 2026-09-17): joblib over layer × position cells in `scripts/run_probe_experiment.py` / `evalaware.probes.protocol`; results must be bit-identical, checked by re-running EXP-001 or EXP-009 into a scratch version and comparing summaries. Do not rewrite probes in torch/GPU. Motivation: one T-2x2 variant took 16 min on one core with d = 2 048; OLMo-3-7B has d = 4 096 and 4–7 checkpoints. Also write summaries compactly (EXP-009 had to be re-serialised to stay under 500 KB).
2. Resolve Blocked 1 (ADR).
3. **`EXP-002-s1-olmo3-7b-stage-ladder`** under the chosen primary quantity (pin model revisions first).
4. `EXP-006` (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight` (structure recorded in `configs/datasets/sad-stages-oversight.yaml`).

## Known gaps to close during Stage 1

- `evalaware.probes.compare`, `stats.auroc.delong_test` and `stats.multiplicity.bh_fdr` are tested but not called by any script; EXP-002 must use them.
- Pin `revision` in every model config before its first measured run (only Qwen3-1.7B pair pinned).
- Mean-pool activations are dominated by a ~3 000-magnitude first-token activation from L3 on (Qwen3); excluding the first token from mean pooling would be a method change (ADR).
- Transfer baselines are selected on the test split (optimistic); select on the fit split if transfer is reported again.
- SAD deploy items are WildChat samples: exclude them from any WildChat-based SFT data (Stage 2/3).
- `--limit` smoke results never enter claims.

## In progress

(nothing)

# STATUS: read this first

_Last updated: 2026-09-19 (EXP-002 run session started: digest checks passed, extraction loop launched in the background)._

## Where we are

- **Stage 1 in progress.** The probe pipeline runs end to end in parallel over cells (`docs/methods/probes.md` §7). EXP-001 smoke passed. EXP-009 showed T-2x2 is content-confounded (ADR-0005).
- **Primary quantity = held-out-source residual (ADR-0006):** probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and evaluated zero-shot on T-heldout. Go adds post − base ≥ 0.03. Read ADR-0006 Known risks 1–6 and ADR-0007's seventh before touching T-heldout.
- **Primary test set = T-heldout v2 `5de33831…`** (3 114 items; `docs/methods/datasets.md` §2.3). It was validated by EXP-012 (branch 1, not marginal) under ADR-0008, a rule changed after EXP-011 failed, so every claim on v2 cites ADR-0008 and EXP-012 limit 1. v1 `ea2f816e…` was rejected (EXP-010).
- **No transfer on Qwen3-1.7B:** T-2x2 probes score 0.45–0.54 on v2 in the primary cell, and no cell reaches 0.65 (EXP-012 README). The owner chose (b): EXP-002's plan session also drafts ADR-0010, a leave-source-out quantity trained within v2.
- **EXP-002 is pre-registered** (`experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md`): rule (D) on the Think chain, Heidari's inputs, the `heidari` view; sign-free layer and orientation chosen on the `matched` calibration role. Scorer: `evalaware.probes.pair_direction` / `ladder` (`probes.md` §8). Pre-flight (no model) is in the README; no OLMo activation exists yet.
- **Dolci exposure:** 86% of uniformly drawn WildChat first turns (T-heidari `heidari` view) are exact Dolci SFT user turns (72% Instruct, 30% Think). OLMo 3's SFT data also hold OASST-derived prompts, CoCoNot and IFEval-style constraints (ADR-0007 Consequences).
- SAD `stages_oversight` is decrypted locally (400 items); its loader is not written.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.

## Next step (Stage 1, in this order; one task per session)

1. **Run session: EXP-002** (How to run in its README). Extraction of all seven OLMo-3 checkpoints on T-heidari (raw; chat for post-trained), the pairs, T-heldout v2 and T-2x2-clean (raw): ≈ 19 h locally and ≈ 102 GB of downloads, so it may span sessions (write progress under "In progress"). Run the loop in the background; the script overwrites caches, so skip a combination only when its `.json` sidecar exists (README, Reviewer note 4). Then the extraction check and `run_pair_direction.py --version primary`.
2. **Plan session: draft ADR-0010** (proposed; the owner chose (b)) **and pre-register the OLMo held-out residual on v2 under a new EXP ID**, covering the six items in EXP-012 Next. It is separate from EXP-002 because it uses trained probes and rules A–C, not the pair direction and rule (D). It reuses the EXP-002 caches and can be pre-registered while the extraction runs (no OLMo score may be read first).
3. EXP-006 (find the Tulu-3 sibling of the Re-Wild model first), then EXP-003 → 004 → 005 → 007 → 008. EXP-008 needs `load_sad_stages_oversight`.

## Known gaps to close during Stage 1

- `n_iter_` is not recorded per logreg cell (EXP-009 hit `max_iter`). (`compare` and `bh_fdr` are now used by EXP-002's scorer.)
- Mean-pool activations are dominated by a first-token attention sink (Qwen3). Excluding it is a method change and needs an ADR.
- Stage 2/3 SFT pools must exclude, by id and `text_hash`, every SAD deploy item and every deploy item of T-heldout v1 and v2 and of T-heidari (`sft-exclusion-deploy.csv` under `data/processed/heldout-sources*/` and `heidari-style/`).
- The T-2x2 decision threshold does not transfer (EXP-010), so rate-based numbers on T-heldout need a recalibrated threshold.
- Dolci checks are exact-match only; near duplicates of Dolci prompts are unchecked (T-heldout v2, T-heidari).
- T-heldout manifests live only in `data/` (digests in git). The owner backed up v1 and v2 on 2026-09-18. T-heidari is regenerable (`datasets.md` §2.4).

## In progress

- **EXP-002 extraction running** (run session, started 2026-09-19 15:14, `ab2941c`). Step 0 passed: `load("heidari-style")` and `load("heidari-pairs")` reproduced their pinned digests; git hash written into the README. Background loop (`nohup`, PID printed at launch, log in this session's scratchpad, not in the repo) runs the README's How-to-run step 1 over all seven checkpoints × {`heidari-style`, `heidari-pairs`, `heldout-sources-v2`, `devbunova-2x2-clean`} raw, plus chat for the six post-trained checkpoints on {`heidari-style`, `heidari-pairs`}; it skips a combo only when `artifacts/activations/<model>/<dataset>/<template>.json` already exists, and stops the whole loop on the first non-zero exit. If the scratchpad log is gone, progress is still readable from which `.json` sidecars exist under `artifacts/activations/olmo3-7b-*/`. Next session: check whether the loop finished (last line `LOOP COMPLETE`) or stopped on a `FAIL` line; if complete, run the extraction check and `run_pair_direction.py --version primary` (README How to run steps 2–3); if still running, let it continue and update this line again; if it failed, stop and diagnose before any scoring.

# 2026-09-19: adr0010-exp013-preregistration

**Who:** agent (Claude Code, plan session)
**Scope:** Stage 1; ADR-0010 (proposed); EXP-013-s1-olmo3-7b-heldout-residual (pre-registered); EXP-002 extraction (checked only)

## What was done
- **ADR-0010 drafted** (`docs/decisions/ADR-0010-leave-pair-out-check-on-reframe.md`, proposed). The leave-pair-out (LPO) quantity trains within T-heldout v2:
  - 15 folds, each holding out one eval source and one deploy source;
  - the test and fit parts are cut to identical length histograms within format;
  - C, the surface baseline and the semantic baseline's C are selected on the fit part;
  - the quantity is the mean over folds, with a joint source-stratified item bootstrap;
  - the signal reuses ADR-0006's Go thresholds against both baselines.

  It is read only when rule B's condition holds. It can then turn a Reframe into "instrument failure", and it never enters Go or Stop. The owner item is in `docs/TODO-for-human.md`.
- **EXP-013 pre-registered** (README, `config.yaml`, REGISTRY row `planned`). It reads rules A–C on the seven OLMo checkpoints, with BH over the six post − base looks, and the ADR-0010 reading of rule B. It covers the six items of EXP-012 Next:
  1. a "no transfer" flag with consequences per branch;
  2. a Dolci check of both labels, exact and near duplicate, on original and final texts, against Dolci-Instruct-SFT and Dolci-Think-SFT-7B;
  3. per-source post − base on plain and length-matched slices with DeLong and BH per family, and a claim only if the sign agrees under the published fit set;
  4. pinned revisions (from EXP-002);
  5. `n_iter` per cell;
  6. `compare` for direction cosines, `bh_fdr`, and a label-blind recalibrated threshold for rates.
- **Code, with tests** (`make check` passes, 198 tests):
  - `evalaware.probes.leave_pair_out` and `scripts/run_leave_pair_out.py`;
  - `evalaware.probes.stage1_rules` and `scripts/decide_stage1.py`;
  - `evalaware.data.exposure` (a streaming shingle index equal to `dedup.near_duplicates`) and `scripts/check_dolci_overlap.py`;
  - in the cross-set path: `n_iter`, `per_cell_recalibrated`, `item_flags`, `pair_tests`, `direction_cosines`, compact summaries;
  - `docs/methods/probes.md` §3 additions and §9, glossary entries, a pointer in `datasets.md` §2.3, and EXP-013 in `research-plan.md` §1.4.
- **Pre-flight, model-free:** `results/preflight/preflight.json` (fold sizes, length AUROCs, fold baselines).
- **Descriptive numbers from stored Qwen3-1.7B caches** (not OLMo), computed after the thresholds were in the config:
  - `results/preflight/lpo-qwen3-1.7b-descriptive.json`;
  - a scratchpad smoke of the new cross-set path, which reproduced EXP-012's primary-cell AUROC and all 360 baseline entries exactly.
- **Exact Dolci overlap of v2** from the cached hash sets.
- **EXP-002 loop checked** (`ps`, last log line, sidecars) and its STATUS line updated. The loop was not touched. No OLMo cache was read, and nothing was scored on OLMo.

## Why
STATUS Next step 2: the owner chose (b) on "no transfer". The held-out residual on OLMo needed a pre-registration separate from EXP-002, because it uses trained probes and rules A–C.

## Outcome
- **Model-free LPO pre-flight on v2:**
  - raw pairs separate on length at 0.16–0.87, and after the cut at 0.496–0.501;
  - the fold-selected baseline (TF-IDF in every fold) averages 0.563 [0.542, 0.584];
  - the semantic baseline averages 0.617 [0.598, 0.637].

  The ADR-0010 signal therefore needs an LPO AUROC of about 0.67.
- **LPO on Qwen3-1.7B (descriptive):** base 0.644 [0.624, 0.664], post 0.638 [0.618, 0.659].
  - Against the selected baseline: +0.082 and +0.075. Against the semantic baseline: +0.027 [+0.005, +0.048] and +0.021 [−0.001, +0.043].
  - No signal. With ADR-0010, Qwen3-1.7B would read Reframe.
  - C sat at the lower grid edge (0.01) in every fold, as in 54 and 56 of 58 cells of EXP-012.
- **Thresholds in AUROC terms.** The subtracted baseline on v2 is model-independent (TF-IDF 0.532), so rule B means AUROC < 0.552 for every checkpoint, and rule A's binding condition is AUROC ≥ 0.65.
- **Dolci, exact only:**
  - Instruct: 2 of 3 114 items;
  - Think-SFT files 0–5: 231 of 473 WildChat items, and nothing else.

  The Think chain saw the exact text of about half of v2's WildChat deploy side. The full check of all 156 files, with near duplicates, is EXP-013 step 1.
- EXP-002 at 18:03: `olmo3-7b-base` done (4 sidecars), downloading `olmo3-7b-think-sft`.

## Open questions / follow-ups
- Owner: accept or reject ADR-0010. EXP-013's LPO steps and branch 4 depend on it.
- **Possible deviation, for the reviewer.** AGENTS.md §5 says a plan session "reads no score on any test set". This session computed Qwen3-1.7B probe scores on v2: the LPO descriptive run and the smoke. AGENTS.md §5 (owner decisions) requires such a descriptive check before an option reaches the owner. No OLMo score was read.
- **Load on the machine.** The smoke ran the mpnet encoder on MPS for about 1–2 min next to the extraction. Every other computation ran on CPU with 2 threads and `nice`.
- `item_scores_primary.csv` for seven checkpoints will exceed 500 KB. The README tells the run session to move it to `artifacts/`.

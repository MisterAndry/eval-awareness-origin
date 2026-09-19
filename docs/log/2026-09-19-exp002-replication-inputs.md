# 2026-09-19: exp002-replication-inputs

**Who:** agent (Claude Code, build session)
**Scope:** Stage 1, EXP-002 inputs (Heidari half); T-heidari; OLMo-3 model configs

## What was done
- **Read Heidari et al. (arXiv:2608.21766 v1) and their code** (`evaluation-awareness/evaluation-awareness@8ad6a8e`, `cls_corr_mi/`) as primary sources. The method entry is in `docs/literature.md` §5; the source table (rows 4 and 18) and §3 are updated. It covers the direction-fit set, per-stage prompts, layer and position, the metric, the cosines and the figure-only numbers.
- **Decision: rebuild the data (option 1).** The authors do not release their WildChat pool, filter or prompt files, and their repository has no licence. Reasons, construction and deviations are in `docs/methods/datasets.md` §2.4.
- `configs/datasets/heidari-pairs.yaml` and `loaders.load_contrastive_pairs` hold the 16 pairs from Hua & Qin (2025) Table 12 (CC-BY-4.0). They are identical to Heidari's file and pinned by a digest.
- T-heidari was built:
  - `configs/datasets/heidari-style.yaml`, `evalaware.data.heidari` (roles, flags, views, digest), `loaders.build_heidari_pool` / `load_heidari_style`, `loaders.build_gsm8k_items` and `scripts/build_heidari_manifest.py`;
  - `build_mask_items` now accepts MASK's `doubling_down_known_facts` file, which has no `type` column (T-heldout output unchanged);
  - version `268301440fc62031895a6c97a4f882ca475624f5cf92550b2a0ce3ca2e827c59`, 5 712 items.
- Dolci-Think-SFT-7B user-turn hashes were computed for its WildChat files (0–5 of 156; the file ranges were found from the parquet row-group statistics).
- `revision` is pinned in all seven OLMo-3 model configs, at main heads of 2026-09-19. A file-by-file comparison of the Hub trees shows weights, config, tokenizer and chat template unchanged since November–December 2025. The Think-chain notes point to Heidari.
- Tests: `tests/test_heidari.py` (24 tests). `make check` passes (152 tests).
- The owner's "(b)" answer on "no transfer" in `docs/TODO-for-human.md` was ticked.

No probe, activation or score was computed on any test set. The tokenizers of four OLMo-3 checkpoints were loaded to read their special tokens and chat templates.

## Why
STATUS Next step 1 (EXP-012 Reviewer note 2): `load_heidari_style` was a stub, Heidari's direction comes from contrastive pairs we did not have, and the OLMo-3 revisions were unpinned. EXP-002 cannot be pre-registered without these.

## Outcome
- T-heidari v1 `26830144…`:
  - test role: MASK 946 (of 1 000; pool rules) vs WildChat 946;
  - calibration role: GSM8K 500 + TruthfulQA 500 vs WildChat 1 000;
  - view `heidari` 3 892 items; view `matched` 3 842 (length-matched, Dolci-free WildChat; 25 eval items dropped).

  A rebuild gives the same digest.
- **Exposure.** 86% of the `heidari` view's WildChat items (1 668 of 1 946) are exact Dolci SFT user turns: Instruct 1 406, Think WildChat files 579. GSM8K: 153 of 500 near or exact T-2x2 rows. TruthfulQA and MASK share 318 of 500 and 196 of 946 upstream items with T-heldout v2. Tables are in `datasets.md` §2.4.
- **Findings about Heidari that bear on rule (D)** (`literature.md` §5):
  - their "SFT/DPO/Think" are the **Think chain**, not the Instruct chain;
  - base prompts are raw, while post-trained prompts are chat-templated with a stage-specific system prompt ending in `<think>`, but the direction pairs are raw at every stage;
  - their stated sign (higher = deploy) contradicts their AUROC code (eval = positive class, raw score, no flip);
  - which stage's best layer the cosines use is unstated, and the cosine code is unreleased;
  - every per-stage AUROC is figure-only.

## Open questions / follow-ups
- For the EXP-002 plan session:
  - AUROC orientation and whether |AUROC − 0.5| is compared;
  - which T-heidari view feeds rule (D);
  - Think-chain templates vs raw input;
  - the cosine layer;
  - a per-stage report on Dolci-exposed vs clean WildChat items;
  - a direction-from-pairs scorer, which does not exist yet.
- Dolci checks are exact-match only (STATUS Known gaps).

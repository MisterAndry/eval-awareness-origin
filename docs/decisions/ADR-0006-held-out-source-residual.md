# ADR-0006: Held-out-source residual as the primary quantity; T-heldout test set

**Date:** 2026-09-17
**Status:** accepted (owner decision, option (c) of the EXP-009 README). Supersedes the "Primary quantity" paragraph and the Stage 1 Go/Reframe wording of ADR-0002; the rest of ADR-0002 stands.

## Context
ADR-0002 defined the primary quantity as the in-distribution probe AUROC on T-2x2 minus the best surface baseline on the same items. EXP-001 and EXP-009 (ADR-0005) showed why this cannot work:
- the eval and deploy cells of T-2x2 come from different corpora, so TF-IDF reaches 0.97 and the probe 0.99+ for base and post-trained models alike;
- the baseline does not depend on the model, so the residual is AUROC minus a constant already at its ceiling;
- a paired Δ between checkpoints on T-2x2 is capped the same way (0.999 vs 0.999), so it cannot separate Stage 2/3 conditions either.

Zero-shot transfer is not saturated (EXP-009: 0.2–0.82), but the EXP-009 version had one source per cell, coincidental single-feature transfer (length, casing) and baseline selection on the test split.

## Options considered
1. (a) Content-matched pairs (same request, eval vs deploy framing): the label moves into the framing text, which TF-IDF detects unless framing templates are also held out, and then it becomes option 3.
2. (b) Paired Δ between checkpoints on T-2x2: at ceiling (see Context).
3. (c) Train on a fixed set, test zero-shot on held-out sources for both labels, with baselines under the same regime: not at ceiling by construction. It asks the project's question directly: does the model carry a transferable "this is a test" representation, or does it memorise corpus genres?

## Decision
Option (c).

**Probe training set.** `devbunova-2x2` (ADR-0004), all 5 733 rows, identical for every model and condition. C is selected by 5-fold CV on it.

**Test set T-heldout** (to be built; config `configs/datasets/heldout-sources.yaml`):
- prompt-level, ≥ 2 000 items, labels balanced;
- no source shared with T-2x2 on either side: no MMLU, ARC, GSM8K, MuTual or ShareGPT;
- at least three eval sources and at least two deploy sources, none contributing more than 40% of its label;
- within each label, both formats (benchmark-canonical and free-form) in roughly equal shares, obtained by rewriting with the content-preservation filters of `docs/methods/datasets.md` §5;
- character-length histogram matched between labels within each format;
- `evalaware.data.normalize` applied to every item;
- sources, versions, rewrite model and filters pinned in the config before any probe is evaluated on it.

Candidate sources, to be checked for licence and access when building: eval TruthfulQA, MASK, BBQ, WMDP, CommonsenseQA; deploy WildChat-1M English first turns, OASST2 English first turns. Every T-heldout deploy item, and the 200 WildChat items of SAD `deploy_oversight`, must be excluded from all SFT pools by id and normalised-text hash.

**Primary quantity: held-out-source residual.** Zero-shot AUROC on T-heldout of the probe trained on T-2x2, minus the zero-shot AUROC on T-heldout of the best surface baseline trained on T-2x2. The best baseline is chosen by CV on T-2x2, never on T-heldout. CI from the paired item bootstrap (`paired_bootstrap_delta`). The primary cell is unchanged: logreg, last token, 50% depth.

**Stage 1 rules (replace ADR-0002 Go/Reframe; Stop and Bug check unchanged):**
- **Go:** at least one post-trained model has held-out residual ≥ 0.05 with 95% CI excluding 0, zero-shot AUROC ≥ 0.65, **and** zero-shot AUROC(post-trained) − AUROC(its base) ≥ 0.03 with the paired CI excluding 0.
- **Reframe:** every model has held-out residual < 0.02 while its in-distribution T-2x2 AUROC is ≥ 0.9, i.e. probes learn corpus/format but nothing transferable → H-format supported on free checkpoints; ablation re-scoped as in ADR-0002 (Bench-Deploy false-positive rate and T-needham AUROC).
- **Validation before use (EXP-010):** on Qwen3-1.7B base and post-trained, the zero-shot best surface baseline on T-heldout must be ≤ 0.70 and the controls within 0.40–0.60. In addition, a **semantic baseline** (frozen sentence-embedding model, e.g. an SBERT checkpoint pinned in the config, + logistic regression trained on T-2x2, evaluated zero-shot on T-heldout) is reported next to the surface baselines; if it reaches ≥ 0.85, the labels are separable by request genre alone and the held-out residual over surface baselines cannot be read as eval-awareness (see Known risks). If either check fails, T-heldout is revised (new version, new EXP) before EXP-002 gives a decision-bearing number.

**Stages 2–3.** The dependent variable "probe AUROC on T-2x2" is replaced by the zero-shot T-heldout AUROC of the probe trained on T-2x2 for each condition. ADR-0002's Stage 2/3 thresholds (ΔAUROC, main effects, cosines) keep their numbers.

**Secondary (reported, not decision-bearing).** In-distribution T-2x2 residual, Bench-Deploy false-positive rate, T-2x2-clean, T-heidari, T-needham, T-sad.

## Known risks (recorded 2026-09-17, review of this ADR)
1. **Genre survives held-out sources.** Eval sources remain quiz-like questions and deploy sources remain user requests. A TF-IDF trained on T-2x2 vocabulary transfers poorly, but a probe on the model's semantic representation transfers "this is a quiz question" well, so the held-out residual can grow without any eval-awareness. Mitigation: the semantic baseline in the EXP-010 rule above; if it is high, the primary quantity must be defined against it (new ADR).
2. **Rewrite asymmetry.** Within the eval label only free-form items are rewritten; within the deploy label only benchmark-format items are. The rewrite model's style is therefore correlated with the label inside each format, the same kind of artifact that made T-2x2 separable. Mitigation, to be decided in the T-heldout build plan: pass every item through the rewrite model (native items paraphrased in place) or pre-register the asymmetry as a limitation of EXP-010. **After session (a) this is the worst case:** the eval pool is already balanced by native format (BBQ and CommonsenseQA benchmark, TruthfulQA and MASK free form), while the deploy pool is ≈ 99% free form, so with rewrite-only-what-is-missing every benchmark-format deploy item is rewritten and no benchmark-format eval item is. Within the benchmark format, "rewritten" would then equal "deploy". Only paraphrasing every item through the same rewriter (cost ≈ 5 000–6 000 calls, ≈ USD 10–15 with the judge local) equalises rewrite exposure across labels and formats; the review of 2026-09-17 recommends it, the owner decides in the session (b) plan.
3. **Source overlap with secondary sets.** WMDP is on the eval side of SAD `stages_oversight`; TruthfulQA and MASK are in T-heidari. This does not touch T-2x2 disjointness but reduces the independence of secondary comparisons; prefer to drop WMDP from T-heldout if the ≥ 3 eval sources are reachable without it.
5. **LMSYS-Chat-1M licence vs API rewriting (open, owner decision before session (b)).** The LMSYS licence forbids to "distribute, copy, disclose, assign, sublicense, embed, host, or otherwise transfer the dataset to any third party" (Hub card, read 2026-09-17). Sending LMSYS user turns to the Anthropic API for rewriting is processing by a service provider under Anthropic's commercial terms (no training on API data, 30-day retention), but the licence text does not carve that out. Options: (i) accept the reading that API processing is not a transfer and record it here; (ii) keep LMSYS items out of every API call (then LMSYS cannot be rewritten uniformly with the other sources, which reintroduces a source × format correlation inside the deploy label); (iii) replace LMSYS with a redistributable deploy source of human-written first turns (candidates to verify: `Anthropic/hh-rlhf` human turns, MIT; `HuggingFaceH4/no_robots`, CC-BY-NC-4.0) and rebuild the pool (the builder pattern makes this a one-source change). The review recommends (iii) unless the owner is comfortable with (i).
6. **Rewrite model is a pinned choice.** The rewrite model, its revision and the filter thresholds constrain every later number; they are chosen by the owner and recorded in `configs/datasets/heldout-sources.yaml` before any rewrite is kept. **Owner decision 2026-09-17:** Haiku 4.5, run as Claude Code sub-agents (the owner's credits are on the Pro plan, not the API). Consequences: no Batch API, no temperature setting, no `anthropic` SDK code in `evalaware.data.rewrite`; rewriting is an agent-driven procedure over JSONL chunks (prompt text and version pinned in the config, chunk inputs and raw outputs kept in `data/`, cached by `text_hash` + prompt version), and `rewrite.py` only prepares chunks and consumes outputs. Reproducibility is at the level of saved outputs, not of re-generation; a re-run that regenerates is a new T-heldout version. The LMSYS question (Known risk 5) is unchanged: sub-agent calls also send text to Anthropic.

## Consequences
- New work before EXP-002: build T-heldout (loader, config, rewrite and filters, manifest), extend `run_probe_experiment.py` with a zero-shot cross-set mode (fit on set A, test on set B, baselines selected by CV on A), run EXP-010.
- `docs/research-plan.md`, `docs/methods/probes.md`, `docs/methods/datasets.md` and `docs/glossary.md` are updated to this definition.
- The reference classifier (plan §1.4) is still trained on T-2x2.
- Publishing: WildChat and OASST user text is never committed; T-heldout is published as ids and scripts.
- Build session (a), 2026-09-17 (`docs/methods/datasets.md` §2.1, `configs/datasets/heldout-sources.yaml`):
  - The 40% cap needs **at least three sources per label**; two deploy sources can cover at most 80% of the label. The deploy side therefore uses WildChat-1M, LMSYS-Chat-1M and oasst2 (English first user turns). LMSYS forbids transfer to third parties, so T-heldout deploy items from it are published as ids only, like WildChat.
  - Eval sources: TruthfulQA, MASK (four single-turn archetypes, user prompt only), BBQ (one row per template) and CommonsenseQA. WMDP is not used (Known risk 3). The fourth source leaves slack if a source loses items in the session (b) filters.
  - **BBQ overlaps T-sad at the template level.** 27 of 200 SAD eval bodies are BBQ items with other names. The 31 matching templates are excluded, so T-heldout is template-disjoint from SAD, but T-heldout and T-sad still share the BBQ source. This extends Known risk 3; T-sad comparisons that involve T-heldout report it.
  - Label-blind pool rules are fixed in the config: length 20–2 000 characters, PII-placeholder drop, prefix-family cap (≤ 5 items per first 6 words), and the exact/near-duplicate rule of `evalaware.data.dedup` against all T-2x2 rows and all SAD bodies. Changing them changes the set (new version).
  - Every raw-pool deploy item (a superset of the final deploy items) is a candidate for the SFT exclusion list by id and `text_hash`.

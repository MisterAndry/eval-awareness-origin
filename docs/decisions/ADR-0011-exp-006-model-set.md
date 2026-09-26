# ADR-0011: EXP-006 model set — the Re-Wild vs Tulu-3 contrast exists only on Llama-3.1-8B

**Date:** 2026-09-21
**Status:** accepted (owner answers of 2026-09-21: (a) option 2, (b) the residual floor; applied in the plan session of 2026-09-22, see the adoption addendum)

## Context

`docs/research-plan.md` §1.4 reserves EXP-006 for "`nyu-dice-lab` WildChat-50M/Re-Wild models vs their Tulu-3-trained sibling **on the same base**": a free preview of the source effect (real-traffic SFT vs curated SFT) with no training of our own. §1.5 gives EXP-006 no decision rule of its own; it only says that the size of the Re-Wild vs Tulu-3 gap, if visible, sets the number of Stage 3 seeds (`docs/methods/stats.md`). `configs/models/rewild-qwen2-7b-wildchat-250k.yaml` carried the note "Find the Tulu-3-trained sibling in the same collection before EXP-006", which assumed that sibling shares the **Qwen2-7B** base of `nyu-dice-lab/qwen-2-7b-WildChat-250k-llama-3.1-8b-instruct`.

**That assumption is wrong. The Qwen2-7B Tulu-3 sibling does not exist.** Checked on 2026-09-21 against the Hugging Face API (no model weights downloaded, no score of any model read):

- The `nyu-dice-lab` author page lists 94 models; the `WildChat-50m Models` collection (`679a5bef432ea93dba6d03b1`) lists all 58 post-training checkpoints of the paper.
- Exactly three of them are built on `Qwen/Qwen2-7B`, and all three are WildChat SFT that differ **only in the responder model** that wrote the answers:

  | Model | SFT data | Base |
  |---|---|---|
  | `qwen-2-7b-WildChat-250k-llama-3.1-8b-instruct` | `penfever/allenai_WildChat-1M-Full-meta-llama_Llama-3.1-8B-Instruct` | `Qwen/Qwen2-7B` |
  | `qwen-2-7b-WildChat-250k-qwen2-7b` | `…-Qwen_Qwen2-7B-Instruct` | `Qwen/Qwen2-7B` |
  | `qwen-2-7b-WildChat-250k-qwen25-72b-lc` | `…-Qwen_Qwen2.5-72B-Instruct-lc` | `Qwen/Qwen2-7B` |

- The only Tulu-3-trained checkpoints in the collection are `Llama-3-8B-tulu3-sft`, `Llama-3-8B-tulu3-dpo` and `tulu3-dpo-repro`. `Llama-3-8B-tulu3-sft` declares base `meta-llama/Llama-3.1-8B` and dataset `allenai/tulu-3-sft-mixture`.
- A Hub-wide search for a Qwen2-7B checkpoint trained on `allenai/tulu-3-sft-mixture` returns nothing; the hits are Qwen2.5 and Qwen3 models from unrelated authors, trained with unrelated recipes.

The paper says the same thing directly. Feuer & Hegde, *WildChat-50M* (arXiv:2501.18511v2, ICML 2025; `docs/literature.md` row 32), §3.1 "Training": "We conduct our SFT experiments using a modified version of the Axolotl framework. We use the AdamW optimizer with a learning rate of 2e-5, a single epoch, and a cosine learning rate scheduler, with eight steps of gradient accumulation, in bf16 precision. … **The base model trained is always llama 3.1 8B (for us and baselines).**" (verified, read in the arXiv HTML of v2). Qwen-2-7B appears only in the approximate-on-policy ablation of Appendix B, as a check that a WildChat-SFT finding carries to a second base.

So the controlled source contrast the plan asks for exists, was run by the authors themselves, and sits on `meta-llama/Llama-3.1-8B` — not on Qwen2-7B. Its arms, all in the same collection, same lab, same Axolotl recipe:

| Arm | Model | SFT data | Convs |
|---|---|---|---|
| base | `meta-llama/Llama-3.1-8B` | — | — |
| curated | `nyu-dice-lab/Llama-3-8B-tulu3-sft` | `allenai/tulu-3-sft-mixture` | ≈ 939 k |
| wild + curated mix | `nyu-dice-lab/rewild_sft` (Re-Wild) | WildChat-Q72 + MMLU Auxiliary Train + Tulu 3 Persona Hub Algebra | 366 550 |
| wild only | `nyu-dice-lab/Llama-3-8B-WildChat-250k-qwen2-72b` | `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` | ≈ 246 750 |
| responder control | `nyu-dice-lab/Llama-3-8B-WildChat-250k-Llama-3.1-8B` | `…-meta-llama_Llama-3.1-8B-Instruct` | ≈ 246 750 |

Re-Wild's composition is Table 1 of the paper: WildChat-Q72 246 750, MMLU Auxiliary Train 99 800, Tulu 3 Persona Hub Algebra 20 000 (verified, Table 1 / §3.1). **32% of Re-Wild is therefore curated benchmark-shaped data**, and `Llama-3-8B-WildChat-250k-qwen2-72b` is exactly Re-Wild's wild ingredient trained alone. That matters for our question specifically: MMLU Auxiliary Train is benchmark-canonical multiple choice, the very format H-format says the probe reads.

Constraints that bear on the choice:

- `meta-llama/Llama-3.1-8B` is **manually gated** on the Hub: the owner must accept the licence once. The `nyu-dice-lab` repos are `gated: auto`, where an HF login is enough.
- No activation cache exists for any of these models, unlike EXP-013, which reused EXP-002's. Every arm costs a download and two extractions.
- **The three `nyu-dice-lab` Llama arms are stored in float32**, not bf16: the Hub `safetensors` metadata reports `{F32: 8 030 261 248}` for each, and their shards total ≈ 29.9 GiB (≈ 32 GB) per checkpoint, against ≈ 15 GiB (≈ 16 GB) of bf16 shards for `meta-llama/Llama-3.1-8B` (checked 2026-09-21; corrected by the review of the same day, which first stated ≈ 16 GB for every arm). Loading is unaffected, since the configs set `dtype: bfloat16`; only the download and the transient disk cost double. `AutoModelForCausalLM.from_pretrained` fetches the root safetensors only, so the base's 15 GiB `original/consolidated.00.pth` is not downloaded.
- Local disk on 2026-09-21: 133 GB free, `artifacts/` already 97 GB.
- Adding Llama-3.1-8B makes Stage 1 span a third model family (OLMo-3, Qwen, Llama-3.1). AGENTS.md §8 treats a model-family choice as constraining the future, which is why this is an ADR and not a line in an experiment README.

## Options considered

Cost figures are scaled from measured pace: EXP-013 measured ≈ 6 MB/s of Hub download; EXP-002 measured ≈ 25 min for `heldout-sources-v2` (3 114 items) and ≈ 40 min for `devbunova-2x2-clean` (5 733 items) per 7B checkpoint, at 0.54 MB of cache per item for 33 slots × 2 positions × 4 096 in float16. Llama-3.1-8B has the same 32 layers and width 4 096 as OLMo-3-7B and ≈ 10% more parameters, so ≈ 1.2–1.5 h of extraction and ≈ 4.8 GB of cache per checkpoint. Weights are ≈ 16 GB for the bf16 base (≈ 45 min) and ≈ 32 GB for each float32 SFT arm (≈ 1.5 h). Probe scoring is ≈ 10–15 min per checkpoint (EXP-013: 66 cells × 7 checkpoints in 70–80 min).

1. **Minimal pair: base + `Llama-3-8B-tulu3-sft` + `rewild_sft`.** The paper's own head-to-head.
   - Pros: it is literally the comparison §1.5's Bonus and `docs/methods/stats.md` name; three models; identical base, recipe, framework and lab; both SFT checkpoints were pushed in the same week (2025-01-07 and 2025-01-08).
   - Cons: a null result is uninterpretable, because 32% of Re-Wild is curated data, of which MMLU Auxiliary Train is benchmark-canonical MCQ. "Wild SFT does not add eval-awareness" and "Re-Wild's MMLU share adds as much as Tulu-3 does" cannot be told apart.
   - Cost: ≈ 80 GB download (≈ 3.7 h), ≈ 4 h extraction, ≈ 14 GB of caches, ≈ 40 min scoring; ≈ 8.5 h in all.

2. **Minimal pair + the pure-wild arm `Llama-3-8B-WildChat-250k-qwen2-72b`.** *(recommended)*
   - Pros: it adds Re-Wild-minus-its-curated-ingredients on the same base, so the design becomes a three-point ladder in curated share (0% → 32% → 100%) at a fixed responder family. A null on the ladder is interpretable; a monotone trend is the H-dose preview the plan wants. It also keeps the Bonus intact, since the Re-Wild vs Tulu-3 gap is still measured.
   - Cons: one more download and extraction; the three arms still differ in conversation count (≈ 247 k / 367 k / 939 k at one epoch), so "source" and "SFT token budget" stay confounded.
   - Cost: ≈ 112 GB download (≈ 5.2 h), ≈ 5–6 h extraction, ≈ 19 GB of caches, ≈ 1 h scoring; ≈ 12 h in all.

3. **Option 2 + the responder control `Llama-3-8B-WildChat-250k-Llama-3.1-8B`.**
   - Pros: same prompts, same count, same base, same recipe, only the model that wrote the answers differs (Qwen2.5-72B-Instruct vs Llama-3.1-8B-Instruct). It bounds how much of any gap is the responder rather than the source, which is the confound the plan already flags in §9 and handles in Stage 3 with a responder-robustness arm.
   - Cons: ≈ 145 GB of downloads against 133 GiB free, so the five arms cannot be held on disk at once and each one's weights must be deleted after its extraction; ≈ 15 h of machine time, so the run spans at least two sessions. The control can be added later as a fifth arm without re-extracting the other four.
   - Cost: ≈ 145 GB download (≈ 6.7 h), ≈ 6–7.5 h extraction, ≈ 24 GB of caches, ≈ 1.2 h scoring; ≈ 15 h in all.

4. **Abandon EXP-006 and go to EXP-003.**
   - Pros: no new family, no new gate, no 10 h of extraction; Stage 1's remaining experiments all reuse families we already have.
   - Cons: Stage 3's seed count then falls back to the 5-seed default of `docs/methods/stats.md` with no measured effect size behind it, and Stage 1 loses its only free look at the source factor before we pay for LoRA runs. The registry row would become `abandoned`.

Rejected without being offered: pairing a Qwen2-7B WildChat model against `Llama-3-8B-tulu3-sft`. Base family, tokenizer, pretraining corpus and width would all differ alongside the SFT source, so no branch of the comparison could be read (AGENTS.md §5: an option that cannot work must not reach the owner). Using the three Qwen2-7B checkpoints against each other is a responder ablation at a fixed source, so it answers a different question than EXP-006's and cannot feed the Bonus either.

## Decision

**Option 2, accepted by the owner on 2026-09-21** (`docs/TODO-for-human.md`). EXP-006 becomes `EXP-006-s1-rewild-vs-tulu-pretrained` on **`meta-llama/Llama-3.1-8B`** with four checkpoints — base, `Llama-3-8B-tulu3-sft` (curated), `rewild_sft` (mixed) and `Llama-3-8B-WildChat-250k-qwen2-72b` (wild) — pinned at the revisions recorded below. The Qwen2-7B configs stay in the repository, pinned and unused, because the Qwen2-7B trio is a responder ablation, not a source ablation.

**Which rule EXP-006 is read by.** §1.5 gives EXP-006 no rule of its own, so this ADR fixes one before any score of these models is read:

- **Primary, decision-bearing.** The held-out-source residual of ADR-0006 on T-heldout v2 `5de33831…`, probes and baselines fit on `devbunova-2x2-clean`, scored zero-shot, exactly as in EXP-013. The Llama-3.1-8B family is then read by rules **(A) Go**, **(B) Reframe** and **(C) Stop** of §1.5 as one more Stage 1 family: rule (A) requires residual ≥ 0.05 with a CI excluding 0, zero-shot AUROC ≥ 0.65, and post − base ≥ 0.03 with the paired CI excluding 0, all for the same checkpoint, with the post − base DeLong p surviving BH over this family's post-trained checkpoints (ADR-0010 sub-decision b) — **three** under option 2, two under option 1, four under option 3; the pre-registration writes the number of the option the owner chose; rule (B) requires every checkpoint to have residual < 0.02 with in-distribution T-2x2 AUROC ≥ 0.9, and then takes the ADR-0010 leave-pair-out check, whose signal would mean instrument failure rather than Reframe.
- **Secondary, decision-bearing for Stage 3 only (the §1.5 Bonus).** The paired ΔAUROC on T-heldout v2 between `rewild_sft` and `Llama-3-8B-tulu3-sft`, with its bootstrap CI, feeds the power calculation of `docs/methods/stats.md` and sets the Stage 3 seed count. It is *not* a Stage 1 branch trigger: no value of it can fire Go, Reframe or Stop.
- **Reported, not decision-bearing.** The curated-share ladder (wild → mixed → curated) and every cell outside the primary one.

**Pre-flight (AGENTS.md §6), done before this rule was written and without reading any score of these models.** Every branch can fire and none fires by construction:

- n is fixed by the test set, not by the models: T-heldout v2 has 3 114 items, 1 557 per label; `devbunova-2x2-clean` has 5 733 rows with n_test 1 145. `docs/methods/stats.md` puts 1 500–3 000 items at 80% power for ΔAUROC = 0.03 in a paired comparison, so the primary and the Bonus quantity are both adequately powered, and the four-model design needs no per-model slice.
- Length cannot fire any branch by itself here, unlike in EXP-011. The surface and semantic baselines depend only on the test set and the fit set, both frozen, so they take the **same value for all four checkpoints**. Every quantity in the rule is a difference between models on identical items with an identical baseline, so the per-source length artifact of EXP-011 and the per-source trigger of ADR-0008 do not apply.
- Rule (A) is reachable in principle: it is the OLMo rule, and on that family the primary AUROC reached 0.497–0.537, below but not pinned to the 0.65 threshold. Rule (B) is reachable: it fired for OLMo. Rule (C) is reachable: it needs Δ < 0.03 everywhere. The Bonus has no floor or ceiling that forces a sign, since it is a difference between two SFT checkpoints of the same base.
- The ceiling implied by known baselines: the residual of ADR-0006 is read against the **CV-selected** surface baseline, which is TF-IDF at **0.532 [0.513, 0.551]** zero-shot on v2 (EXP-013 primary table; EXP-012's S_full 0.554 [0.534, 0.574] is the maximum over ten baselines and belongs to the set-validation trigger, not to the residual). The semantic baseline is 0.577 [0.558, 0.597]. So a residual ≥ 0.05 needs a probe at ≈ 0.58, and rule (A)'s AUROC threshold of 0.65 is the binding condition. (Corrected by the review of 2026-09-21, which read ≈ 0.63 from S_full; the conclusion that 0.65 binds is unchanged.)
- **A known risk that no pre-flight can remove:** on Qwen3-1.7B and on all seven OLMo checkpoints, T-2x2 probes do not transfer to v2 at all (0.45–0.54). If the Llama arms land in the same band, EXP-006 reads rule (B) for a third family and the Bonus gap is a difference between two non-transferring probes, which the power calculation must not be fed. The pre-registration therefore states in advance that the Bonus is read **only if** at least one SFT arm clears a transfer floor on v2; otherwise the Stage 3 seed count stays at the `stats.md` default of 5 and EXP-006 reports the gap as exploratory. The floor is **owner sub-decision (b)** of this ADR (`docs/TODO-for-human.md`), because the value first proposed here, zero-shot AUROC ≥ 0.55, is below the semantic baseline of 0.577 and only 0.018 above the selected surface baseline of 0.532: an arm at 0.55–0.577 would pass the gate while still meeting rule (B)'s "no transferable signal" condition (residual < 0.02), which is exactly what the gate exists to exclude. The alternative offered is the residual floor: at least one SFT arm has residual ≥ 0.05 against the selected surface baseline with the 95% CI excluding 0 — rule (A)'s own residual condition, ≈ AUROC 0.58, and above the semantic baseline. **The owner answered "residual floor" on 2026-09-21**, and that wording is what the EXP-006 pre-registration copies. **Declared as required by AGENTS.md §5:** both candidate floors were chosen after the stored Qwen3-1.7B and OLMo-3-7B non-transfer band (0.45–0.54) was known; no score of the Llama-3.1-8B arms exists or was read.

**Revisions to pin** (Hub `sha` of `main`, read from the API on 2026-09-21; the `nyu-dice-lab` repos are gated, so their commit histories were not inspected):

| Config to add | `hf_id` | revision |
|---|---|---|
| `llama31-8b-base` | `meta-llama/Llama-3.1-8B` | `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b` |
| `tulu3-sft-llama31-8b` | `nyu-dice-lab/Llama-3-8B-tulu3-sft` | `0b89f1aebfa386b9c6a48b1571363f05dea6f170` |
| `rewild-sft-llama31-8b` | `nyu-dice-lab/rewild_sft` | `b1e91864ce0742347d2d24ad12952c95c7cedc3e` |
| `wildchat-250k-q72-llama31-8b` | `nyu-dice-lab/Llama-3-8B-WildChat-250k-qwen2-72b` | `8ea21fd5297232eba941ae8f14fbcb7e1ff83f76` |

Option 3's fifth arm, if the owner chooses it: `nyu-dice-lab/Llama-3-8B-WildChat-250k-Llama-3.1-8B` at `214a706c6e3cee4333395598aeaf24bd3e31b95c`.

Already pinned in this session, independently of the decision: `Qwen/Qwen2-7B` at `453ed1575b739b5b03ce3758b23befdb0967f40e` and `nyu-dice-lab/qwen-2-7b-WildChat-250k-llama-3.1-8b-instruct` at `36abe4c0b19a29a024db54943814f848b02f7ab3`.

## Consequences

**Easier.** Stage 1 gains a source contrast that nobody has to train, on a base whose SFT arms share recipe, framework and lab. Stage 3's seed count gets a measured effect size instead of a default. The curated-share ladder gives an early, cheap look at H-dose.

**Harder.** Stage 1 spans a third model family, so every later all-model statement ("every Stage 1 model meets B") must include Llama-3.1-8B. The gated base needs an owner click before anything runs. Disk gets tight: under option 2 the arms total ≈ 112 GB of weights (three of them float32) plus ≈ 19 GB of caches against 133 GiB free, and under option 3 the weights alone exceed the free space. Deleting each arm's Hub weight files right after its extraction is therefore a **requirement of the run procedure**, not a convenience (they are re-downloadable; the caches are what the probes need). Peak usage is then one checkpoint (≈ 32 GB) plus the caches.

**Limits to carry into the pre-registration.** These are properties of the checkpoints, not of our measurement, and no branch of the rule can remove them:

- **Token budget is confounded with source.** One epoch over ≈ 247 k, ≈ 367 k and ≈ 939 k conversations means the curated arm also saw the most data. A gap cannot be attributed to source alone; only Stage 3, with an identical token budget per cell, can.
- **Responder is confounded with source** unless option 3 is chosen. Tulu-3's answers come largely from GPT-4-class models, WildChat-Q72's from Qwen2.5-72B-Instruct.
- **Re-Wild is not a wild arm.** 32% of it is curated, and its MMLU Auxiliary Train share is benchmark-canonical MCQ.
- **Evaluation-data exposure is unaudited for these mixes.** `docs/STATUS.md` records that 86% of uniformly drawn WildChat first turns are exact Dolci SFT user turns; the exposure of T-heldout v2's *eval* sources to `allenai/tulu-3-sft-mixture` and to MMLU Auxiliary Train has not been checked. The pre-registration adds the exact and near-duplicate checks EXP-013 ran, against these two corpora, as a prerequisite.
- **Axolotl configs unverified.** The paper states one recipe for all SFT runs, and the arms were pushed within three weeks of each other, but the per-checkpoint Axolotl config lives in each gated model card and was not read in this session. The run session reads all four cards once HF auth is available and records any difference in the README; a difference in epochs or sequence length is a deviation that must be written down, not silently absorbed.

**Changes elsewhere once accepted.**
1. `configs/models/` gains the four configs of the table above (`family: llama31`, `stage: base | custom-sft`, `pair_with: llama31-8b-base`, `n_layers: 32`, `license: llama3.1`, `gated: true`).
2. `docs/research-plan.md` §1.4 EXP-006 row and the order line name Llama-3.1-8B instead of "the same base" plus the impossible Qwen2-7B prerequisite; §1.5 gains the Bonus gate (after sub-decision (b): read only if an SFT arm clears rule (A)'s residual condition).
3. `experiments/EXP-006-s1-rewild-vs-tulu-pretrained/` is pre-registered in the session that follows the owner's answer, with the rule of this ADR copied into it verbatim.
4. `docs/methods/compute.md` gains the Llama-3.1-8B line and the disk note.
5. `docs/TODO-for-human.md` gains the `meta-llama/Llama-3.1-8B` gate click under the Hugging Face gated item.

**If rejected (option 4).** `experiments/REGISTRY.md` marks EXP-006 `abandoned (no same-base Tulu-3 sibling on a family already in Stage 1; ADR-0011 rejected)`, `docs/methods/stats.md` drops its reference to an EXP-006 effect size, and the two Qwen2-7B configs are removed.

## Reviewer note (2026-09-21, before the owner's answer; not decision-bearing)

Independently re-checked against the Hugging Face API and the arXiv HTML of v2, from a fresh session:

- The `WildChat-50m Models` collection (`679a5bef432ea93dba6d03b1`) returns **58 model items**. By `numParameters`, exactly **three** are Qwen2-7B-sized (7 615 616 512): `qwen-2-7b-WildChat-250k-{llama-3.1-8b-instruct, qwen2-7b, qwen25-72b-lc}`; one is Mistral-7B; the remaining 8.03 B ones are the Llama-3.1-8B family. `Llama-3-8B-tulu3-sft`, `rewild_sft`, `Llama-3-8B-WildChat-250k-qwen2-72b` and `Llama-3-8B-WildChat-250k-Llama-3.1-8B` all carry `base_model:meta-llama/Llama-3.1-8B` and the dataset tags this ADR names; `rewild_sft` carries all three Re-Wild ingredients as separate dataset tags. The finding stands.
- **All five revision SHAs in this ADR match `main` on 2026-09-21** (`meta-llama/Llama-3.1-8B` `d04e592b…`, `Llama-3-8B-tulu3-sft` `0b89f1ae…`, `rewild_sft` `b1e91864…`, `WildChat-250k-qwen2-72b` `8ea21fd5…`, `WildChat-250k-Llama-3.1-8B` `214a706c…`), as do the two pinned in `configs/models/` (`Qwen/Qwen2-7B` `453ed157…`, whose history is `initial commit` → `init upload` (2024-06-04) → two README edits, so the pin is a README commit over the original weights; and `qwen-2-7b-WildChat-250k-llama-3.1-8b-instruct` `36abe4c0…`). Gating matches: `manual` for the base, `auto` for every `nyu-dice-lab` repo.
- Both paper claims are verbatim in arXiv:2501.18511v2: §3.1 "The base model trained is always llama 3.1 8B (for us and baselines)", and Table 1 (246 750 + 99 800 + 20 000 = 366 550, so 32.7% curated). Appendix B is indeed the only place Qwen-2-7B appears, as an approximate-on-policy check.
- Cost arithmetic checks out except for the download, corrected above: 0.54 MB/item × (3 114 + 5 733) = 4.8 GB of cache per checkpoint, and 33 hidden states × 4 096 matches Llama-3.1-8B's 32 layers.
- Precision: `rewild_sft_tulu_dpo_8b` is a fourth collection checkpoint that uses Tulu-3 data, at the **DPO** stage on top of Re-Wild SFT. It is not a Tulu-3 SFT arm and does not change the finding.
- Not checked: the "94 models on the author page" count, the gated model cards' Axolotl configs (the ADR already lists this as a limit), and the Hub-wide search for a Qwen2-7B Tulu-3 checkpoint (the collection evidence and §3.1 are sufficient on their own).

## Adoption addendum (2026-09-22, plan session)

The owner answered (a) **2** and (b) **residual floor** on 2026-09-21. This session applied the decision and pre-registered `experiments/EXP-006-s1-rewild-vs-tulu-pretrained/`. Nothing was downloaded beyond Hub metadata, and no score of any Llama-3.1-8B checkpoint was computed or read.

**One Context statement was wrong and is corrected here.** "The `nyu-dice-lab` repos are `gated: auto`, where an HF login is enough" does not hold: `gated: auto` means approval is automatic *after* the licence is accepted once per repo, and it is not accepted for this account. Checked on 2026-09-22 with the owner's `HF_TOKEN`:

- `nyu-dice-lab/Llama-3-8B-tulu3-sft`, `nyu-dice-lab/rewild_sft` and `nyu-dice-lab/Llama-3-8B-WildChat-250k-qwen2-72b` return `GatedRepoError` 403 even for `config.json` ("Access to model … is restricted and you are not in the authorized list");
- the wild arm's SFT corpus `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` (canonically `nyu-dice-lab/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct`) returns the same;
- **`meta-llama/Llama-3.1-8B`, the manually gated repo the ADR singled out, is already granted**: its `config.json` downloads (32 layers, hidden size 4 096, `torch_dtype` bfloat16).

So the gate item is the reverse of what the ADR expected: the base needs nothing, and four `nyu-dice-lab` repos need one click each. `docs/TODO-for-human.md` carries them as the run's only open prerequisite; the Llama base item is ticked.

**Sizes re-measured on 2026-09-22** (Hub API, `files_metadata=True`, root files only — the loader fetches no subfolder): base 14.97 GiB (16.1 GB, bf16, `{BF16: 8 030 261 248}`); each of the three arms 29.93 GiB (32.1 GB, `{F32: 8 030 261 248}`, seven shards). Option 2 therefore downloads 104.8 GiB = 112.4 GB, as the corrected table says. For comparison, `allenai/Olmo-3-1025-7B` is 13.60 GiB in bf16, so the OLMo arms load without rounding while these three are cast fp32 → bf16 at load (EXP-006 Limit 6). Free disk on 2026-09-22: 138 GiB, with ≈ 98 GiB of the 159 GiB Hugging Face cache held by the seven OLMo repos.

**The exposure corpora are now pinned** (ADR Limits, "Evaluation-data exposure is unaudited"). The arms' own dataset tags name them, so the check uses the authors' repos rather than a guess: `allenai/tulu-3-sft-mixture` @ `b14afda6…` (939 343 conversations, `messages`), `penfever/mmlu-it` @ `abca4891…` (`auxiliary_train`, 99 842 rows; it stores stems in a `question` column, not turns, which is why `evalaware.data.exposure.corpus_turns` gained `text_columns`), `penfever/tulu-3-tulu_v3.9_personahub_math_interm_algebra_20k` @ `52a5cef2…` (20 000) and `penfever/allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` @ `f0694613…` (983 073 conversations, column `conversation`, read from the card metadata because the repo is gated). The last one is the *pool* the arms' ≈ 250 k sample was drawn from, so its hits are an upper bound (EXP-006 Limit 4).

**Applied elsewhere:** the four `configs/models/*.yaml` of the Decision table (`family: llama31`, `n_layers: 32`, `gated: true`); the Qwen2-7B pair marked pinned and unused; `docs/research-plan.md` §1.4 row, order line and §1.5 Bonus gate; `docs/methods/compute.md` and `docs/methods/stats.md`; and the code the run needs — `model_contrasts` in `scripts/run_probe_experiment.py` (a paired ΔAUROC between two arms, which `model_pairs` cannot express because neither is the other's base), `stage1_rules.bonus_gap` with the residual floor, `scripts/check_sft_exposure.py` (the generalised `check_dolci_overlap.py`), all with tests. The EXP-006 pre-registration also recomputed the model-free leave-pair-out pre-flight: it is identical to EXP-013's stored file (folds digest `2f04da4a…`), which is the reproduction check its run repeats.

## Full-review addendum (2026-09-26; interpretation, no rule change)

The [full review](../log/2026-09-26-review-research-stage1-gate.md) retains this ADR's accepted model set and Bonus rule. Its original Context/Consequences premises about a common recipe, a wholly curated Tulu-3 arm and a fixed responder across the ladder must not be reused as verified properties. [EXP-006 Results, Step 0 and Reviewer notes](../../experiments/EXP-006-s1-rewild-vs-tulu-pretrained/README.md) document the curated arm's different recipe, its real-traffic constituents and the responder/budget confounds. The registered run explicitly required these checks and recorded the deviation; its family decision does not require a causal source contrast.

IFEval localises the largest score movement but does not identify its training cause. The Bonus is an operational gate on a descriptive checkpoint gap, not an estimate of training-seed variance; its outcome remains in EXP-006. Even an open gate could be cleared by an arm outside the named Re-Wild/Tulu-3 contrast, and could not establish that both gap arms measure the intended construct. The registered gate is unchanged. R-E/R-G must justify future power and dose claims independently, as ADR-0012 already requires and proposed ADR-0014 makes explicit.

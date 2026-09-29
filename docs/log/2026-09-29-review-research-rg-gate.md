# 2026-09-29: Full research review at the R-G gate

**Who:** Claude Code (Opus 5.5, xhigh), at the owner's request (TODO item "Full research review before R-G?", answer **run**). Codex (GPT-6) wrote the R-E5 close-out (`fc389fa`), its step review (`f7d86cf`) and the R-F build (`5007be2`). Claude (Opus 5.5) wrote the review-skill update (`94a85bd`) and the R-F step review (`09025a9`). This review is independent of the model family that wrote R-E5 and R-F. It shares its family with the R-F step review and the skill update.
**Scope:** The changes since the last full review, `d57c99d..09025a9` (five commits), together with the Stage 1, measurement and intervention foundations they touch, and the prerequisites of R-G and of the first Stage 2 pre-registration. The scope follows the Open questions of the [R-F step review](2026-09-29-review-r-f-accounting.md). The working tree held the owner's uncommitted TODO edits: **run** for this review and **1** for ADR-0018.

## Why and verdict

The next session is the Stage-level R-G design ADR (review-step §6, Stage gate), and the last full review preceded R-E5. This review follows the model of the [2026-09-22](2026-09-22-review-research-from-start.md) and [pre-R-E5](2026-09-29-review-research-re5-gate.md) reviews, restricted to what changed since then and what those changes touch. Auto-memory served only as workflow background, not as evidence.

**Verdict.**
- **Good** for the reviewed range. The R-E5 close-out and the R-F accounting build follow their contracts. Every decision-bearing number checked reproduces exactly with the current package, and the proposed ADR-0018 is well formed.
- **Satisfactory** for readiness to write R-G. Two high-severity prerequisites are recorded nowhere in the repository:
  - the frozen LoRA recipe cannot learn OLMo's untrained chat control tokens (G1);
  - the ≥ 5-seed symmetric pilot costs several times the documented budget, and its rewriting volume exceeds the one authorised rewriting route (G2).

  Four further findings bear on how R-G must be written. The consequences are in [proposed ADR-0019](../decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md).

This review did not run R-G, and did not change a margin, threshold, manifest, frozen Result or `configs/sft/recipe.yaml`. It ran no model inference, extraction, rewriting, judge call, training or paid compute, and downloaded nothing.

## What was examined

- **Commits.**
  - `fc389fa`: ADR-0017's acceptance and the R-E5 close-out, and their edits to ADR-0016, the research plan, `methods/probes.md`, `methods/stats.md`, the glossary, `datasets.md`, EXP-014's R-E5 note and `stats.paired_format.length_reading`.
  - `94a85bd`: the review-skill alignment, checked against the Codex skill; only client-specific parts differ.
  - `f7d86cf`: the R-E5 step review.
  - `5007be2`: R-F's `data.sft_accounting`, `data.sft_mixes`, `SFTAccountingConfig`, `configs/sft/accounting.yaml`, the budget contract in `methods/sft-recipe.md`, tests, and proposed ADR-0018.
  - `09025a9`: the R-F step review and its ADR-0018 reviewer note.
- **Foundations re-read.** ADR-0012 R2/R7 (the R-F and R-G duties), ADR-0014/0015, ADR-0016 P2.3–P2.6 and addendum A1–A4, research plan §§2–5 and §8, `methods/datasets.md` §§2.6, 4–6, `methods/compute.md`, the SFT condition and dataset configs, and the open TODO items.
- **Not re-examined.** Stage 1 results, EXP-001–013 and the T-format builds are unchanged in the range, and the pre-R-E5 review covered them.
- **Literature.** No new literature claim entered the range. The TRL/Transformers documentation links that R-F marks as verified were not re-read. The review relies on the R-F step review's reading of the installed sources and on the passing collator-parity test.

### Reproduction ledger

All computations ran in the session scratchpad with `uv run --offline --no-sync` and offline Hub flags, using package functions and the pipeline's seeds.

| Layer | Operation | Outcome and boundary |
|---|---|---|
| EXP-014 outputs | SHA-256 of `draws.npz`, `readouts.npz`, `scores.npz` against `summary.json` | all three match |
| Decision table | `load("t-format-c")`, `format_pairs`/`null_pairs`, `bootstrap_plan`, `estimate_paired` on the saved scores, `control_intervals`, `validation_branch` | 16 intervals, maximum absolute difference 0; validated. This used the current package, after the R-E5 edit of an inventory-bound file, so that edit changed no estimator output. |
| Official contrast and omissions | `contrast_draws`, `leave_one_source_out_contrasts`, `interval` | W .0361 [.0172, .0567], W_lb, D_len and β as in Results; item SE .010206614893846045 and correlation .4279951641287731 as in the R-E5 note; all seven omissions match the pre-R-E5 table. Think-SFT − base: −.1423 [−.1632, −.1187]. |
| R-E5 planning table | Its stated vectorised procedure, with `stage2_decision` checks at replicates 0, 1, 100, 1000 | all 40 cells equal |
| Planning extension (G3) | same procedure at true ΔW .0361 and .02 | new, descriptive; table in [EXP-014's R-G-gate note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-r-g-gate-descriptive-not-decision-bearing) |
| ADR-0018 reviewer note 4 | C length census from `format_pairs` | benchmark longer in .673–.784 of pairs for six sources and .973 for SimpleQA; median log character ratios .067–.115 and .571; matches |
| ADR-0018 pre-flight | `tests/test_sft_mixes.py` in `make check` | passes |
| G1–G2, G5–G6 inputs | weight rows and tokenizer files of the pinned OLMo snapshots; one local WildChat shard; Dolci hash sets; C style census | ADR-0019 Evidence |

These checks do not re-verify: the stored activations (the pre-R-E5 review re-projected them bitwise); archive admission; the judge's semantics; actual TRL `SFTTrainer` collation, loss normalisation or scheduler behaviour; or any real SFT pool beyond the sampled shard.

## Findings, ordered by severity

Each finding's evidence is in ADR-0019. They are summarised here with their consequence.

### G1 — High, before the template audit and trainer build: the frozen LoRA cannot learn the base's chat control tokens

The pinned base has no chat template. The official Instruct-SFT template has no generation spans, and R-F's renderer correctly rejects it. In the base weights, `<|im_start|>` and `<|im_end|>` have untrained output rows, near-identical to 13 other unused added tokens: L2 distance ≤ 3.5e-4 at row norm 0.836. The recipe freezes `lm_head` and `embed_tokens`. A loss label on `<|im_end|>` is therefore nearly unlearnable, yet R-F counts it as supervision, so equal counted loss tokens need not mean equal learnable supervision across arms with different multi-turn shares. R-F's fail-closed design caught the missing spans; nothing in the repository addressed the weights. ADR-0019 option A asks the owner for a loss policy. The recommended option masks untrained control tokens and changes no recipe value.

### G2 — High, before R-G fixes arms and seeds: pilot compute and rewriting volume are unreconciled

- **Throughput.** `methods/compute.md`'s 5–7 k tokens/s would need 69–97% of the A100's dense BF16 peak under the recipe's gradient checkpointing. The rate also applies to all processed tokens, not only loss tokens.
- **Cost.** With a WildChat sample's measured prompt and response lengths, a pilot run is ≈ USD 3–7, not USD 1.5–2.5. A pilot with Γ1, a calibration arm and a symmetric Γ2 at ≥ 5 seeds is 20–26 runs, ≈ USD 60–180, against USD 15–25 in the plan and USD 30 of monthly credit.
- **Rewriting.** A symmetric same-source pair of arms needs ≈ 67 k rewrite requests, ≈ 7.7 × C's. The authorised Haiku route does not cover SFT items.

ADR-0019 option B asks for the compute route, and requirement R6 asks R-G to fix, before any score, which arm is dropped first if the budget binds. `methods/compute.md` now carries a correction pointer; the numbers stay in ADR-0019 until a trainer smoke measures one run.

### G3 — Medium, pre-registration planning: power was not evaluated at the observed reference magnitude

The planning tables evaluate "moves" only at a true ΔW of .05. At the official Instruct-SFT point (.0361), Γ1 "moves" with probability at most ≈ .72 at any τ or seed count, and "bounded" (then Strengthen) takes most of the rest. A "bounded" or "inconclusive" Γ1 is thus a likely outcome even if a LoRA matched full SFT, and the Strengthen ladder's cost belongs in the plan. δ_move and δ_eq stay as accepted. Requirement R2 asks the pre-registration to report this sensitivity under its chosen seeds.

### G4 — Medium, R-G interpretation: no predicted sign, and a training/measurement context gap

P2.3 allows a predicted direction but does not demand one. Without one, a two-sided Γ2 result cannot bear on H-format. The mechanism in the research plan implies a sign, but the plan never writes it down. The released checkpoints are suggestive but confounded: Instruct-SFT +.036 and Think-SFT −.142 on raw W, with the ordering reversed under chat. Training uses the chat template while raw W reads bare prompts, so a null-like Γ1 cannot separate "no effect" from "no transfer". Requirement R1 asks R-G to state both before scores.

### G5 — Medium, R-G design: the format manipulation is coupled to the measurement

- C's benchmark renderings are 88.8% `Problem:` scaffold and 11.2% multiple choice. Multiple choice is mostly SimpleQA, at most 3.6% of any deploy source, and its scaffold is shared with the fit set after normalisation.
- An SFT benchmark arm from C's rewriter and prompt shares generator and scaffold with C. Devbunova's routing shares scaffolds with the fit set instead.
- Shared responses are incongruent with multiple-choice targets.
- The rewriter-style issue was already noted in the ADR-0016 Q2 answer. The review adds the style composition, the coupling to the fit set and the response-congruence consequence. Requirement R4 asks for the operationalisation, a cross-generator reading or a scoped claim, and the fixed-readout transport as a reported companion.

### G6 — Low, SFT-source build: the readout's fit set is missing from the SFT exclusion rules

`devbunova-2x2` is not listed. Measured exact overlaps are small: 1–2 rows with Dolci-Instruct user turns, 3–6 with the locally hashed Dolci-Think files, and 3–6 with three of 14 WildChat shards; near duplicates were not computed. Training on fit-set prompts changes the model exactly where its refit readout is fitted. Requirement R3 adds the fit set to every exclusion list and asks for per-arm overlap counts.

### Process note

The owner's uncommitted tick of **1** on ADR-0018 left a proposed ADR without an open TODO item, so `make check` fails in the working tree. STATUS assigns the recording of that answer, and the matching plan §2.1 and method edits, to R-G's first step. This session's attempt to record it was blocked by the client's auto-mode permission check. The tick was left untouched and uncommitted, and the answer is not applied. The commit contains only this review's changes: see "Files changed" below.

## Research foundations

- **Stage 1.** The operational Reframe and its limits are unchanged; nothing in the range touches them.
- **Endpoint.** The scoped raw W endpoint, adopted by R-E5 under ADR-0017, reproduces exactly from stored scores with the current code. Its scope is a response to the benchmark/free rewrite bundle, read through a readout refit for each checkpoint. That remains the right frame: ΔW measures a change of the whole procedure, not of awareness.
- **What the pilot can say.** At most it can say whether this LoRA recipe moves that procedure (Γ1), and whether training-prompt format does so at fixed content and responses (symmetric Γ2). G4's missing sign, G3's resolution and G5's coupling decide how much a Γ2 result can say about H-format.
- **What the sequence got right.**
  - R-E5 kept margins and Results frozen and scoped the claim.
  - R-F measured rendered labels rather than strings and failed closed on a template without spans, which is exactly what exposed G1.
  - ADR-0018 named the token/step conflict with an exact counterexample instead of choosing silently.

## Readiness for R-G and the first Stage 2 pre-registration

| Dependency | State and next action |
|---|---|
| ADR-0018 (budget equality) | Owner wrote 1 (uncommitted tick). R-G's first step records it, accepts the ADR, and updates plan §2.1 and `methods/sft-recipe.md` together. |
| ADR-0019 (this review) | Owner answers A (control-token loss policy) and B (compute route); R1–R6 then bind R-G and the pre-registration. |
| R-G design ADR | After ADR-0019's answer. It carries ADR-0012 R2's owner choices (response policy, SFT rewriter, manipulation-check metric, budget), ADR-0017's symmetric Γ2, H-dose status and R1–R6, plus the design-matrix unit test and the manipulation-check pre-flight on T-2x2 cells. |
| Template, trainer and Modal/DGX | `sft.train` and `sft.modal_app` are stubs. The build needs an audited template under answer A, trainer parity with R-F's rows and steps, and a tiny-model smoke that includes control-token positions. Under B1 there is also a DGX ADR and a measured run. |
| SFT data | UltraChat, WildChat and Dolci configs have no pinned revision, and their loaders are stubs. Exclusions: SAD, T-heldout v1/v2, T-heidari, T-format D and C, and now T-2x2 (R3). T-heidari/Dolci near overlap is still open. |
| Capability | `evals.capability` functions are stubs. The MMLU subset, scoring, comparator and uncertainty, the perplexity rise policy and the 3–5-point gap are unresolved. |
| Statistics | The ancillary shared-original bootstrap comes before any new d_null/β inference. Seed-mean paired draws in the runner, Fieller before any ratio, and the Stage 3 factorial estimator are still to be built. Report the selected C per checkpoint: L0 selected the lower grid edge 0.01 in all three EXP-014 checkpoints. |
| Persistence | The owner's backup of the activation and score archive (TODO) is still open. |

## Reproduction recipes and limits

- **Planning table.** For each cell, reset `numpy.random.default_rng(0)`. Draw seed effects of shape 20,000 × arms × seeds with SD τ, then 20,000 item errors with SD v = .010206614893846045. The point is the true value plus the arm-1 seed mean, minus the arm-2 seed mean for Γ2, plus the item error. Compute P2.3's Welch interval and TOST interval at α' = .025 and the ordered outcomes. Check against `stage2_decision` with two-point item draws ±v/√2.
- **Fit-set overlap.** `text_hash` of `load_devbunova_local` items against the pinned hash-set files and against a hash set built from the user turns of the local WildChat shards (English, non-toxic).
- **Pool lengths.** 4,991 conversations sampled with seed 0 from `train-00000-of-00014`, filtered to English and non-toxic, tokenized with the pinned OLMo `tokenizer.json` on raw strings.
- **Control tokens.** `safetensors` rows of `lm_head.weight` and `model.embed_tokens.weight` at the pinned snapshots; norms, pairwise cosines and L2 distances.
- **Limits.** Costs are arithmetic, not measured. The pool statistics cover one shard, without the template. The fit-set overlap is exact-match only. No real SFT pool, template audit, trainer run, rewrite yield or judge behaviour on SFT data was measured.

## Files changed and outcome

- **Added:** this log; [ADR-0019](../decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md) (proposed) and its TODO item; EXP-014's dated R-G-gate note; the REGISTRY pointer.
- **Updated:** the "Chat template" row of `methods/sft-recipe.md` and a correction pointer in `methods/compute.md`; the full-review TODO item, marked completed; STATUS.
- **Unchanged:** code, configs, frozen Results, manifests, thresholds and the recipe; ADR-0018's status and the owner's tick on it.

Validation:
- `make check` on the committed tree, checked in a temporary worktree of the staged tree: Ruff clean, 120 files formatted, 357 tests passed.
- `make check` in the working tree additionally fails `test_proposed_adr_has_open_owner_item` for ADR-0018, and only because of the owner's pre-existing tick.
- The EXP-014 header, Results, Conclusion, Next and earlier notes are unchanged. STATUS is within 45 lines.

Full review: not due (this session is the requested R-G-gate full review; reconsider at the first Stage 2 pre-registration, the first run that spends Modal budget, or a new cross-experiment or quality trigger).

## Open questions / follow-ups

- **Owner:**
  - answer ADR-0019 A and B;
  - decide whether the next session, R-G, records ADR-0018 (as STATUS plans) or whether it should be recorded earlier;
  - complete the archive backup.
- **R-G (plan, after the ADR-0019 answer):** apply ADR-0018 first, then write the symmetric design with R1–R6, the ADR-0012 R2 owner choices and the design-matrix and manipulation-check pre-flights.
- **Before the pilot pre-registration:** the template audit and trainer smoke with a measured run cost; SFT-source pins and exclusions, including T-2x2; the capability protocol; the ancillary bootstrap; Fieller; the sensitivity report of R2.

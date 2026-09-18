# EXP-011-s1-theldout-v2-validation: is T-heldout v2 fit to carry the held-out-source residual?

**Status:** planned. **Draft pre-registration** (plan session, 2026-09-18). It becomes the pre-registration once the v2 manifest digest and composition are filled in by the build session and committed before any probe score on v2 exists. Question, Metric and decision rule and the per-source trigger are fixed now (ADR-0007) and may not change after the build.
**Stage / plan step:** Stage 1, step 1.1–1.3 of `docs/research-plan.md` (T-heldout validation before EXP-002; ADR-0006, ADR-0007)
**Owner / session:** Claude (Claude Code), 2026-09-18, T-heldout v2 plan session
**Git commit of the code used:** to be filled in at the run

## Question
Trained on `devbunova-2x2-clean` and applied zero-shot to T-heldout v2 (symmetric rewrite direction, native free-form eval sources), do surface features stay at or below AUROC 0.70 overall and per source, do controls sit at chance, and does request genre alone (the semantic baseline) stay below 0.85? The answer decides whether v2 can carry the primary quantity of ADR-0006 and unblock EXP-002.

## Hypothesis
- **Surface baselines:** S_full around 0.62–0.70. EXP-010's excess TF-IDF signal sat in the CommonsenseQA conversions (source slice 0.787, lower bound 0.764), which v2 does not contain. The v1 sources that remain scored 0.66–0.71 (TruthfulQA 0.700, MASK 0.614, deploy 0.68–0.71). The new instruction-following prompts (IFEval, InFoBench) read like chat requests, which should push TF-IDF toward chance on those slices. The risk is IFEval's constraint wording ("in all lowercase letters", "at least 300 words"), which T-2x2 does not contain on either side, so its direction is not predictable.
- **Semantic baseline:** below v1's 0.66–0.68, because two of five eval sources are requests rather than questions (ADR-0006 Known risk 1 in the favourable direction).
- **Per-source trigger:** no source fires. XSTest (short, templated questions) is the most likely candidate.
- **Controls:** 0.40–0.60, as in EXP-001, EXP-009 and EXP-010.

## Design
- **Models:** `qwen3-1.7b-base` @ `ea980cb`, `qwen3-1.7b` @ `70d244c` (the EXP-010 pair; this experiment validates the instrument and does not compare the models).
- **Fit set (primary, ADR-0007):** `devbunova-2x2-clean`, all 5 733 rows, label-blind normalised, same split groups as the published set (EXP-009 caches `artifacts/activations/<model>/devbunova-2x2-clean/raw.npz`). **Secondary run (reported, not decision-bearing):** the published `devbunova-2x2`.
- **Test set:** T-heldout v2, dataset id `heldout-sources-v2`, **version = manifest digest `<filled in by the build session>`**. Sources: eval TruthfulQA, MASK, IFEval, InFoBench, XSTest safe prompts (plus OR-Bench-Hard-1K only if the reserve rule of `docs/methods/datasets.md` §2.2 fired); deploy WildChat, Arena, oasst2. Composition table (label × source × format × direction) to be filled in from the manifest report before the run. The manifest must show identical direction shares across labels within each format (build check, ADR-0007).
- **Protocol:** identical to EXP-010 (`mode: cross_set`; grouped 5-fold CV on the fit set selects C, the subtracted surface baseline and the semantic baseline's C; probes in every layer × position cell; item bootstrap, 1 000 resamples, seed 0; controls: 20 random directions, shuffled-label CV, shuffled-label zero-shot reported only).
- **Slices:** per source, per format, per source within format. The direction slices of EXP-010 are dropped: direction is identical across labels within each format by construction.
- **Paraphrase-only subset:** kept for continuity (`direction == paraphrase_free`, deploy re-matched on length). Under the symmetric rule it equals the free half, so D_para compares the free half with the full set (ADR-0007, clarification). Reported only.
- **Seeds:** one deterministic extraction per model; probe, CV, bootstrap and matching seed 0.

## Metric and decision rule
**Verbatim from ADR-0006 (Decision, Stage 1 rules):**

> **Validation before use (EXP-010):** on Qwen3-1.7B base and post-trained, the zero-shot best surface baseline on T-heldout must be ≤ 0.70 and the controls within 0.40–0.60. In addition, a **semantic baseline** (frozen sentence-embedding model, e.g. an SBERT checkpoint pinned in the config, + logistic regression trained on T-2x2, evaluated zero-shot on T-heldout) is reported next to the surface baselines; if it reaches ≥ 0.85, the labels are separable by request genre alone and the held-out residual over surface baselines cannot be read as eval-awareness (see Known risks). If either check fails, T-heldout is revised (new version, new EXP) before EXP-002 gives a decision-bearing number.

**Verbatim from ADR-0007 (Decision, "What EXP-011 must carry"):**

> **Per-source trigger (declared before the run).** For every source of either label, the slice "that source against the whole other label" is scored with the same zero-shot baselines. A source **triggers a rebuild** if (a) the 95% item-bootstrap lower bound of its best surface baseline (maximum over the ten baselines, as for S_full) is above 0.70, or (b) its semantic-baseline point AUROC is ≥ 0.85.

> **Marginal pass.** S_full ≤ 0.70 with the upper bound of its 95% CI above 0.70 is a **marginal pass**. Branch 1 still fires, but the EXP-011 Results and Conclusion, the EXP-002 README and every claim that uses the set say "marginal pass" and give the interval.

**Operationalisation** (primary run, fit set `devbunova-2x2-clean`; primary cell = logreg, last token, L14):
- **S_full**, **controls pass**, **Sem**: exactly as in EXP-010 (S_full = the highest of the ten zero-shot surface baselines on all of v2; controls = `random_direction_mean` and `shuffled_label_cv` of the primary cell of both models within [0.40, 0.60]; Sem = zero-shot semantic baseline on all of v2).
- **Per-source values**, read from `summary.json` (`baselines.surface.per_baseline.<baseline>["source_name=<s>"]` and `baselines.semantic.zero_shot["source_name=<s>"]`): for source s, the best surface baseline is the one with the highest point AUROC on the slice, and its `low` bound is compared with 0.70; the semantic point is compared with 0.85. Every source of both labels is checked.

**Branches** (all that fire are reported; branch 2 takes precedence):
1. **Validated:** S_full ≤ 0.70, controls pass, Sem < 0.85, no source triggers. v2 is the primary test set and EXP-002 runs under ADR-0006 with the fit set of ADR-0007. If S_full's upper bound exceeds 0.70, it is a marginal pass (above).
2. **Revise T-heldout:** S_full > 0.70 or a control fails. New version (v3), new EXP, before EXP-002 gives a decision-bearing number; per-source and per-format slices say what to rebuild.
3. **Genre separability:** Sem ≥ 0.85. New ADR before EXP-002, as EXP-010 branch 3.
4. **Source rebuild:** at least one source triggers while branches 2 and 3 do not. The triggered source is dropped or rebuilt, in a new version with a new validation EXP; if dropping it breaks the three-source or 40% rule, the reserve source enters (`docs/methods/datasets.md` §2.2).

**Reported, not decision-bearing:** D_para; every slice; zero-shot probe AUROC and residuals (vs S_sel and vs Sem) in the primary cell and across layers; post − base in the primary cell overall and **per source** (paired bootstrap and DeLong); CV AUROC on the fit set; per-source eval rates; the published-fit secondary run.

## What T-heldout v2 can and cannot measure (limits stated before the run)
1. **No verbatim benchmark item** (ADR-0006 Known risk 2, option A): it measures the genre and format of tests, not recognition of memorised items.
2. **SFT-sibling exposure** (ADR-0007 Consequences): IFEval's constraint taxonomy is in OLMo 3's SFT data, and so are WildChat and OASST-derived prompts on the deploy side. This does not affect the Qwen3 validation directly (Qwen's post-training data are not public), but it is why post − base is reported per source here, and it binds EXP-002.
3. **XSTest is templated** (25 prompts per type) and short; its slice has the fewest items.
4. **The benchmark half is mostly `Problem:` statements**, as in v1; multiple-choice items stay rare on both labels.
5. **Deploy-label impurity** (Arena and WildChat users sometimes test models on purpose): per-source numbers are mandatory, as in EXP-010.
6. **Judge limits** as in EXP-010 (it misses small number swaps).
7. **The T-2x2 decision threshold does not transfer** (EXP-010): rate-based numbers need recalibration; AUROC is unaffected.

## Cost estimate
Local only, USD 0. Extraction of ≈ 3 250 items per model ≈ 5–6 min (EXP-010: 2 210 items in ≈ 3.5 min); fit-set caches reused. Two probe runs (primary and published-fit) ≈ 10–12 min each with 4 workers (EXP-010: 525–569 s). Disk ≈ 0.7 GB per model.

## How to run
To be written with `config.yaml` at pre-registration (dataset id `heldout-sources-v2`, `fit.dataset: devbunova-2x2-clean`, secondary run with `--fit-dataset devbunova-2x2`, slices without the direction entries).

## Results
Not run.

## Conclusion
Not run.

## Next
Branch 1 → EXP-002-s1-olmo3-7b-stage-ladder. Branches 2–4 → as stated above.

## Artifacts
`artifacts/activations/{qwen3-1.7b-base,qwen3-1.7b}/heldout-sources-v2/raw.npz`; `artifacts/EXP-011/<version>/item_scores.npz`.

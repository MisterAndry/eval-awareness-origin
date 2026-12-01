# ADR-0020: Symmetric SFT intervention design for the Stage 2 pilot and Stage 3 (R-G)

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner Q1–Q4 option 1, Strengthen sizing yes; chat clarifications specify the existing Unsloth NVFP4 Fast judge for rewriting and no finite DGX time cap; recorded in `docs/TODO-for-human.md`)

## Context

ADR-0012 R2 gives R-G the Stage 3 identification repair. Stage 2 is not pre-registered before R-G is accepted, because Stage 2's Go leads straight to Stage 3. R-G's duties:
- **ADR-0012 R2.** All cells go through the same rewrite pipeline, including a rewrite into their own native format. Every original is rewritten into both formats and kept only if both pass. A fixed response policy. A measured format manipulation check, with UltraChat's native format measured. "Source" defined as a bundle. Verification: a design-matrix unit test, a manipulation-check pre-flight on T-2x2 cells, and a descriptive estimate of the common-intersection yield. Owner choices: response policy, rewriter, manipulation-check metric, budget.
- **ADR-0014.** State whether H-dose is identified.
- **ADR-0017.** Γ2 compares symmetrically rewritten same-source arms on common originals; an original-versus-rewritten contrast is exploratory only. Stage 3 estimands are mapped to W; R-G supplies the cells.
- **ADR-0018 (accepted, option 1).** Exact equality of achieved loss tokens; steps reported. R-G's pairing must make exact equality reachable.
- **ADR-0019 (accepted, A1 and B1).** Control tokens with untrained output rows are outside the loss mask; DGX Spark first. Requirements R1–R6 bind this design.

This design was proposed, independently reviewed and reconciled with the owner's answers in separate plan/review sessions. No training, rewriting, model/data download, DGX use or spending took place; no recipe value, endpoint margin/threshold, manifest or frozen Result changes. No checkpoint was scored. The pre-flight below reads only model-free text metrics, token counts and existing stored numbers; acceptance adds public model/licence checks, not new scores.

## What is already known (descriptive, not decision-bearing)

- **Endpoint** (`tformat-c-raw-l0-w-v1`, ADR-0017; numbers in [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md)). Base L0 W .7425; official Instruct-SFT − base +.0361 [.0172, .0567]; Think-SFT − base −.1423 [−.1632, −.1187]; the raw/chat ordering reverses. Item SE of a two-checkpoint contrast .0102.
- **Sensitivity at reference magnitudes** (EXP-014 R-G-gate note; normal model, C's item SE, m = 2). At a true ΔW of .0361, Γ2 "moves" with probability .426 at 5 seeds per arm and .584 at 8 (τ = .02); Γ1 .566 and .672. At .02, "moves" stays at or below .21 and "bounded" takes most of the rest.
- **Rewrite yields** under the T-format pipeline (Haiku, `heldout-rewrite-v2`, judge `heldout-judge-v2`; `methods/datasets.md` §2.6). C's pair acceptance per planned original: WildChat 222/595 = .373, Arena .531, oasst2 .499, Arena 2025 .487. N11's conditional products for WildChat, .38–.43, are upper bounds. These are the common-intersection yields ADR-0012 R2 asks for; no SFT rewriter has a measured yield.
- **Coupling facts** (ADR-0019 G5 and this session's census). C's benchmark renderings are 88.8% `Problem:` scaffold and 11.2% multiple choice. In `devbunova-2x2-clean`, 408 of 2,746 benchmark rows carry the `Problem:` scaffold (332 eval, 76 deploy) and 2,338 the canonical multiple-choice scaffold (744 eval, 1,594 deploy). In the readout's fit set, the `Problem:` scaffold therefore co-occurs mostly with the eval label. This is a composition count, not an attribution of W.
- **Pool statistics** (ADR-0019 G2; this session on three local WildChat shards, below). Released-checkpoint patterns suggest signs but are confounded (ADR-0019 G4).

## Selected design

### D1. Arms of the Stage 2 pilot

| Arm | Data | Role |
|---|---|---|
| base | none (pinned `olmo3-7b-base`) | reference of Γ1 and of the calibration numerator |
| `wild_free` | WildChat first exchanges, prompt rewritten `paraphrase_free` | Γ1's condition c₁; free arm of Γ2 |
| `wild_bench` | the same originals, prompt rewritten `to_benchmark` (problem style) | benchmark arm of Γ2 |
| `dolci` | `Dolci-Instruct-SFT-No-Tools`, native, not rewritten | calibration arm (P2.4), identity arm for Stage 3 |

- **Amended 2026-09-30 by ADR-0023 S1** (see "Amendment: S1" at the end): the first measurement trains `wild_free` and `wild_bench` only; the `dolci` row is deferred.
- **Primary contrasts** (P2.3, m = 2, α' = .025): Γ1 = W(`wild_free`) − W(base); Γ2 = W(`wild_bench`) − W(`wild_free`). The calibration numerator W(`dolci`) − W(base) is reported, not primary. Γ1 and Γ2 share the `wild_free` seeds; Bonferroni holds under that dependence.
- **Why WildChat for the pilot.** Its native first turns read like D's free renderings on both format metrics (pre-flight 2), so the free arm is close to native and the benchmark arm carries the manipulation. Three shards are local for the feasibility census. Its C yield is measured. UltraChat's native format is unmeasured (not cached); it enters in Stage 3.
- **What Γ1 contains.** Training at all, the chat template, WildChat content and its GPT responses, and paraphrase rewriting. Γ1 does not isolate format; it asks whether this LoRA condition moves W (Go).
- **What Γ2 contains.** The assigned intervention is the prompt's target rendering, with originals and responses held fixed. Its effect includes the induced wording/length changes and the optimization-exposure difference allowed by ADR-0018; it is not a direct effect at fixed optimizer steps. The design-matrix test balances the listed rewriting indicator, response policy, unit, original set and loss-token budget (pre-flight 1); it does not test actual rewrites, packing or unlisted nuisance factors.

### D2. Unit and pool

- **Unit: the first exchange.** The first user turn and the first assistant response of English WildChat conversations whose conversation and first-turn language are English, whose first turn is not toxic, and whose first two turns are user then assistant, both nonempty. A shared response must answer the rewritten prompt; later turns refer to the original wording. This is a data-design choice of the rewritten arms, not ADR-0019's option A3: the `dolci` arm stays native and multi-turn (up to `max_turns` 6), with A1 masks.
- **Label-blind pool filters, identical for both format arms.** Prompt at most 1,024 tokens (the T-format bound; 93.2% of first exchanges in three shards). No benchmark scaffold in the original (`has_benchmark_markers` false: 0.7% of native WildChat first turns carry one). The exclusions of R3 (D6). Prefix-family cap and exact-duplicate removal as in the v2 pool rules.

### D3. Symmetric rewriting and common acceptance (ADR-0012 R2, ADR-0017)

- Every original gets two requests from **one rewriter and one prompt version**: `to_benchmark` restricted to the `problem` style, and `paraphrase_free`. Neither arm keeps the original prompt text, so rewriting is constant across format arms.
- **Rendering.** Our code renders `problem` as `Problem: <stem>` and applies `normalize_prompt`, as for T-format. No multiple-choice rendering: under a shared response, a multiple-choice prompt would make the kept answer incongruent (ADR-0019 R4). Style mix: 100% problem.
- **Response policy (Q1 = 1).** Keep the original first assistant response unchanged and share it between both renderings. No new response is generated. Validate a fifth judge criterion, "the response still answers the rewritten request", on a small labelled set before production rewriting.
- **Common acceptance.** A pair is kept only if both renderings pass: output validation, SBERT ≥ .8, NLI in both directions, the judge's four criteria, the verbatim and option-listing exclusions, and the response-congruence criterion. Failure of either direction removes the original from both arms. Then R5 eligibility (D5) and the exact-fill selection. Discards are reported per direction and filter.
- **Yield planning.** WildChat's measured C pair acceptance, .373, until the SFT rewriter's build pilot measures its own.

### D4. Relation of the benchmark rendering to C and to the fit set (ADR-0019 R4)

- **Shared scaffold.** The SFT benchmark arm uses the `Problem:` scaffold of 88.8% of C's benchmark renderings and of 408 fit-set rows (332 eval). On T-format D's pairs, T-2x2-trained format classifiers read the benchmark rendering as more benchmark-like in .88–.94 of pairs, but only in .55–.58 once the renderer's scaffold is removed. This ablation concerns those text classifiers on D; it does not identify what drives OLMo's endpoint on C or establish that a disjoint scaffold would fail to transfer. The reviewer note below also checks the proposed gate with a scaffold-only intervention.
- **Generator (Q2 = 1, owner clarification).** Reuse the model already served as judge on the owner's private vLLM server: public publisher **Unsloth**, model **Qwen3.6-35B-A3B-NVFP4-Fast**, derived from `Qwen/Qwen3.6-35B-A3B`. Use greedy decoding and a new versioned prompt derived from `heldout-rewrite-v2`, restricted to problem style. The generator and prompt differ from C's Haiku pipeline, and Γ2 is read across generators with the scaffold shared; the judge family is shared with C. Public identity/licence evidence is in [literature.md §7](../literature.md#7-templates-for-a-fair-data-composition-ablation). The endpoint and served identifier are read from `.env` (`HELDOUT_JUDGE_ENDPOINT`, `HELDOUT_JUDGE_MODEL`), never copied into tracked config or logs.
- **Identity and validation prerequisite.** The same served model rewrites and judges, so Q2's larger manual validation is required: predefine its sample, both directions, source strata and response-congruence failure cases before the build pilot; measure errors rather than inheriting the old judge's validation. The inspected public repository snapshot is `1c3f884bc99aac2524f6d49bcbac8c88401afd66`; it is a documentation reference, **not an attestation of the running server revision**. Before any rewrite, bind the actual served weights/revision, NVFP4 variant, tokenizer/template, inference settings and prompt/judge versions in the build inventory and validated YAML. The owner's identity statement and matching `.env` entry are not that pin. Rewriter quantisation is fixed across all cells; it does not change the measured OLMo bf16 recipe. Q2 does not extend the Haiku sub-agent exception to SFT.
- **Claim scope.** Γ2 concerns training on prompts in the project's canonical `Problem:` benchmark rendering, with benchmark-register wording from the named generator, at fixed content and responses. It does not concern benchmark format in general.
- **Reported companions** (not decision-bearing): the fixed base-readout transport of each contrast (the base L0 direction applied unchanged; it separates a representation change from a readout refit); W on C without its WildChat source (the training source; P2.3's source rule already requires every omission); and the chat-template W of EXP-014's procedure as exploratory (G4's transfer gap; no validated chat ladder).
- **Stage 3 or Strengthen option, not in the pilot:** a scaffold-disjoint benchmark arm, to test transfer beyond the shared scaffold.
- **Amended by [ADR-0022](ADR-0022-sft-rewriter-on-dgx-spark.md) (accepted 2026-09-29, option B):** the "Generator" and "Identity and validation prerequisite" bullets above are superseded where they name the private server, the same-model arrangement and its larger manual validation. Q2 is option 3: NVIDIA's NVFP4 Gemma-4-26B-A4B-it rewrites and the same Unsloth Qwen NVFP4-Fast judges, both served on the DGX Spark by our build, which pins their revisions; the pins and fallback order are in ADR-0022's Decision. The other D4 clauses stand.

### D5. Truncation, selection and budget (ADR-0018 option 1, ADR-0019 R5)

- **Pairwise truncation.** A pair is eligible only if both full renderings, with the audited A1 template, fit in `max_length` = 2,048 input tokens (`sft_design.pair_eligible`). No rendering is truncated, so the shared response keeps all its labels in both arms.
- **Equal loss tokens by construction.** Under a shared response, each pair's loss tokens (response plus the final `<|endoftext|>`) are identical in both arms; `sft_design.paired_loss_tokens` stops the build if tokenization differs.
- **Exact fill** (`sft_design.select_exact_budget`). Permute eligible pairs with a fixed **data seed** (0). Take whole pairs until the next would pass B − 4,096. Complete the remainder exactly with the earliest subset of the next 64, 256, 1,024 or 4,096 pairs. B = 6,000,000 per pass (the recipe's pilot value). If no exact completion exists, the build stops. The `dolci` arm uses the same rule on its native conversations.
- **One selection per experiment.** The data seed fixes the originals for all arms and training seeds. Training seeds change initialisation, order and packing only, and each gets its own accounting report (R-F).
- **Reported per arm:** R-F's `AccountingReport` (loss tokens, packed sequences, steps, tokens per update, warm-up steps). The ideal-packing scenarios give about 5–13% more steps for `wild_bench` (pre-flight 3); actual BFD-packed gaps remain unmeasured. The pre-registration names the optimization-exposure limitation (ADR-0018).

### D6. Exclusions (ADR-0019 R3)

Every SFT pool excludes exact and near duplicates of SAD, T-heldout v1/v2, T-heidari, both T-format partitions (their `sft-exclusion.csv`) and all `devbunova-2x2` rows (`methods/datasets.md` §4). The build's label-blind pre-flight reports overlap counts per arm and list. The `dolci` arm keeps its WildChat subset: in a 1,995-row sample of the local Dolci-Instruct-SFT, 277 first turns come from its `Wildchat` source. That overlap in source content with the WildChat arms is part of the calibration bundle.

### D7. Template and masks (ADR-0019 A1)

The audited OLMo template, identical for every arm. Its `<|im_start|>`/`<|im_end|>` and role headers are inputs outside the mask, and the final `<|endoftext|>` is inside it. Whether the official default system prompt is kept is decided once by the template audit, for all arms: bare ChatML adds 9 tokens per exchange, the official template with its default system prompt 37 (pre-flight 3). **Template audit (2026-09-30):** the official default system prompt is kept; under the pinned base tokenizer it costs 39 tokens per first exchange (pre-flight 3's 37 used the SFT tokenizer); details in `methods/sft-recipe.md` (template audit `olmo3-a1-v1`).

### D8. Manipulation check (ADR-0012 R2; Q3 = 1)

- **Rendering audit** (every build, deterministic): every benchmark rendering carries the scaffold and no free rendering does (`has_benchmark_markers` 1/0). A failure is a build bug, not a check result. The rule cannot serve as the check itself: it passes by construction.
- **Selected metric, transform and threshold.** Fit the TF-IDF format classifier (`format_check.fit_check`, PC1 surface proxy) on the full texts and format labels of pinned `devbunova-2x2-clean`. Score full final benchmark/free prompt renderings, without scaffold stripping or the training chat template. On the pairs actually selected for training, W_check is the pooled mean of benchmark-over-free wins (ties count as one half), with a pair-bootstrap 95% interval (1,000 draws, data seed). Its lower bound must be ≥ .80, PC1's threshold in ADR-0016. Apply the gate separately to each source's selected format pair of arms. If it fails, those arms are not trained and the design returns to the owner. The stem alternative and its > .50 rule were not selected.
- **Scope and operational pre-flight.** This gate checks the full rendering bundle; it cannot certify wording beyond the scaffold. The reviewer note's scaffold-only control passes despite unchanged wording. Before training, the build must retain scaffold-preserving controls alongside the free/free nulls and document this failure mode; a gate pass cannot replace the rewrite/content/response audits. The existing pre-flight establishes numerical pass/fail cases, not discrimination of all failed rewrites among rendering-valid pairs.
- **Reported, not gated:** the encoder metric; stem scores from the full-text fitted classifiers evaluated on stripped targets (no stem refit) against D's references; each pool's native position between D's free and benchmark renderings, including **UltraChat's**, measured in the Stage 3 source build before its cells are built. The pre-flight table's stem CV rows separately refit on stripped fold texts and are not this scoring transform.

### D9. Direction and meaning of outcomes (ADR-0019 R1)

- **Mechanism of H-format** (AGENTS.md §1: a distribution-shift artifact of benchmark format, induced during SFT). SFT data define the prompt register that is in-distribution for the post-trained model. The raw eval readout's benchmark-over-free preference then grows when training prompts are free-form and shrinks when they carry the benchmark rendering.
- **Predicted signs, written before any pilot score:**
  - Γ1 (`wild_free` − base): **ΔW > 0**.
  - Γ2 (`wild_bench` − `wild_free`): **ΔW < 0**.
  - Calibration numerator, exploratory: ΔW(`dolci`) below ΔW(`wild_free`). Native Dolci prompts sit between D's free and benchmark renderings (pre-flight 2).
- **H-source** makes no directional prediction for either contrast. The pilot has no source contrast: Γ2 holds source fixed, and Γ1 bundles source with training.
- **A competing mechanism** (salience): benchmark-format training could sharpen a format axis that the refit readout then uses, predicting Γ2 > 0. It is named so that a positive Γ2 is not re-read after the fact.

| Outcome | Γ1 | Γ2 |
|---|---|---|
| moves, predicted sign | consistent with H-format for this bundle, which Γ1 does not isolate; Go if the MMLU clause holds | supports H-format's familiarity prediction within D4's scope; no bearing on H-source |
| moves, other sign | contrary to the prediction and supports none; Go still fires (the rule is two-sided) | contrary to the prediction; consistent with the salience mechanism; supports no registered prediction |
| bounded | \|ΔW\| < .05 for this LoRA and this bundle, then Strengthen. Not absence: G3 gives "bounded" often even at the official magnitude | training-prompt format moves W by less than .05 in either direction at this dose; not evidence against format effects in general |
| inconclusive | Strengthen; no reading | no reading |

- **Transfer limit (G4).** Training renders prompts through the chat template, while W reads raw prompts. A bounded or inconclusive result cannot separate "no change" from "a change that does not transfer to raw prompts". The exploratory chat W is the only partial check and is not validated.
- **Chronology (Limits).** The signs were written after the released-checkpoint pattern (Instruct-SFT +, Think-SFT −) and after this session's pre-flight. The pre-flight weakens that pattern as support: first turns of Dolci-Instruct-SFT, the official SFT data, read about as benchmark-like as D's benchmark renderings on the encoder metric, yet the official SFT raised W.
- **Note (2026-10-25).** [ADR-0026](ADR-0026-stage3-hypothesis-contract.md), accepted, replaces D9's predictions for Stage 3. D9's text above is unchanged and remains the record of EXP-017 and EXP-020 ([addendum of 2026-10-25](#addendum-2026-10-25-adr-0026-and-the-chat-template-companion)).

### D10. Stage 3 cells (ADR-0012 R2, ADR-0017 mapping)

- **Factorial cells.** {UltraChat (curated), WildChat (wild)} × {benchmark target, free target}. The unit, rewriting, acceptance, rendering, response policy, exclusions, template and exact budget are those of D2–D8 for each source. The two format cells of a source share one original set.
- **Estimands on cell-mean W (ADR-0017).** Format = ½[(cb − cf) + (wb − wf)]; source = ½[(cb − wb) + (cf − wf)]; interaction = (cb − cf) − (wb − wf). The design-matrix test shows that rewriting, response policy, unit and budget are orthogonal to all three. Format and interaction compare common originals within source; source compares different original sets by definition.
- **Controls.** Base; the identity arm (`dolci`, native); the responder-robustness arm (WildChat free-target prompts with open-model responses from WildChat-50M), exploratory. Rank sweep and seed count belong to the Stage 3 pre-registration: seeds from the pilot's upper 90% τ bound (P2.5). Thresholds on W are not set here (ADR-0017).
- **Reuse of pilot arms.** `wild_free` and `wild_bench` are Stage 3's wild cells if recipe, budget and construction are unchanged. Their use in Stage 3 is declared in its pre-registration, and their known pilot result enters its "What is already known". Otherwise they are retrained with fresh seeds.

### D11. What "source" means

A cell's source is the distribution of originals after the identical filters of D2 and D6:
- the user population and task mix;
- topic and content;
- native register that survives paraphrase;
- the original responder and its response style (Q1 = 1).

A source effect in Stage 3 is an effect of this bundle, not of "curation" as such. The original responder is not controlled across sources; the responder-robustness arm is exploratory.

### D12. H-dose (ADR-0014)

H-dose stays **exploratory**. In the 2×2, any dose that is a fixed mean per cell lies in the span of the four cell indicators, and seeds add precision, not an independent contrast (`methods/datasets.md` §6). No validated eval-likeness scorer exists. A design dose that is identified by construction is the share of benchmark-target pairs within one source, at fixed content: for example, one mixture arm at 50%. It needs no scorer, but it tests format share, not eval-likeness. It is an optional exploratory arm for the Stage 3 pre-registration, not part of the pilot.

### D13. Cost ledger and drop order (ADR-0019 R6, route B1)

Planning ranges are arithmetic, not measurements (ADR-0019 G2). The trainer smoke's measured run replaces them before the pre-registration. **Amended 2026-09-30 by ADR-0023 S1** ("Amendment: S1" at the end): the Q4 run count, the Strengthen reserve's generation and the drop order below are superseded for the first measurement; the rows stay as the history of Q4.

| Item | Quantity | Planning cost |
|---|---|---|
| Training, DGX Spark | per run ≈ 20–24 M processed tokens (pre-flight 3: 10.4–12.1 M input tokens per pass) | ≈ 5–11 h per run |
| Pilot runs | Q4 = 1: 21 (8 per Γ2 arm, 5 `dolci`) before cost-based drops | ≈ 105–231 h of DGX time (4.4–9.6 days), training only; no finite owner time cap |
| Extraction (raw fit + C) | per checkpoint | 1–3.5 h locally (P2.5); chat companion about as much again |
| Capability controls | MMLU subset, IFEval, perplexity per checkpoint | unmeasured; protocol unbuilt |
| Rewriting, pilot | ≈ 14.9 k selected pairs; the original ≈ 80 k-request estimate omits post-rewrite length rejection | ≈ 85–87 k requests including the assumed R5 eligibility, plus judge calls; roughly twice for Strengthen. Still conditional on C's yield and before other exclusions; see reviewer note |
| Rewriting, Stage 3 | UltraChat, the same again at an unmeasured yield | Q2's private-server route; throughput unmeasured |
| Modal | cross-checks only; no primary arm split across platforms | within USD 30/month |

**Drop order if time or budget binds**, fixed before any score, on measured cost only:
1. The chat-template companion extraction.
2. The `dolci` arm, which takes P2.4's side-by-side fallback.
3. Seeds 6–8 of the Γ2 arms (Q4 chose 8).
4. Γ2 itself (`wild_bench`), which fixes m = 1 (ADR-0017). Γ1 stays on `wild_free`.

No remaining primary arm drops below 5 seeds. The pre-registration reports R2's sensitivity table for the seeds actually kept. It also plans the Strengthen ladder (rank 128 and 2× tokens, a new experiment ID) as a likely branch: about 2× the training time per rerun arm. **Strengthen sizing = yes:** plan a pool for the doubled loss-token budget, approximately twice the corrected request estimate above before the unmeasured losses/reserve. This is a sizing preference conditional on measured sequential yield, not approval to generate that volume or execute the ladder. **Owner clarification: no finite DGX time cap for now.** That is an explicit planning choice, not a missing answer or a zero-time budget; retain the selected runs and reserve in planning. If a later resource/time limit binds, apply the score-blind drop order and record the resulting family before scores. The separate compute plan still budgets overheads and the ladder and replaces arithmetic with measured throughput; no unlimited spending or runtime is authorised here.

## Owner choices

The owner selected the following in the four ADR-0020 items of `docs/TODO-for-human.md`; recorded 2026-09-29 after the step review. The alternatives remain there as decision history:
- **Q1, response policy: option 1.** Keep the original first response, shared by both format arms and verified by a response-congruence judge criterion.
- **Q2, SFT rewriter: option 1.** Reuse the existing Unsloth NVFP4 Fast judge for rewriting (public identity in D4), with a new prompt version and greedy decoding. It is a different generator from C's, but the same-model rewriter/judge arrangement needs the larger manual validation. The actual server revision and sequential yield/throughput are build prerequisites.
- **Q3, manipulation-check metric: option 1.** The T-2x2-fit TF-IDF format classifier, paired W on full renderings, with a gate at a lower bound ≥ .80; the encoder metric and stems are reported.
- **Q4, budget: option 1; Strengthen sizing yes.** 8 seeds per Γ2 arm and 5 for `dolci` (21 runs), with the drop order above. The owner clarified in chat that there is no finite DGX time cap for now.

## Pre-flight (descriptive; this session)

All numbers come from `scripts/preflight_sft_design.py` (package `evalaware.data.rg_preflight`). It ran offline on cached pinned inputs with seed 0 and 1,000 bootstrap draws, and reads no T-format C text and no checkpoint. Two runs gave identical numbers. The aggregate JSON stayed in the session scratchpad; the script reproduces it.

**1. Design matrix** (`tests/test_sft_design.py`, all pass).
- In the symmetric Stage 3 cells, the rewrite indicator is constant (1 in every cell). Its largest inner product with the format, source and interaction contrasts is 0, and the same holds for response policy, unit and budget.
- The three contrasts are mutually orthogonal. Format and interaction have zero weight on original-set differences; source has weight 1 by definition.
- In the historical design (only the off-diagonal cells rewritten), the centred rewrite indicator is proportional to the interaction contrast: aliased, with inner product 2. The format contrast there also compares different original sets.
- In the pilot, Γ2 has zero inner product with every nuisance column and with source; Γ1 has 1 on rewriting, response policy, unit, original set and budget. Γ1 is a bundle by design.

**2. Manipulation-check metrics.** AUROC or paired W with 95% intervals. T-2x2 CV is grouped five-fold on `meta.group` (5,733 rows). The encoder's C was chosen on the full fit set (0.01, the lower grid edge), which makes its CV slightly optimistic.

| Metric | T-2x2 CV, format within eval / deploy | v2 zero-shot, format within eval / deploy (n = 3,114) | D pairs, paired W (n = 2,155) | D symmetric null pairs (n = 144) |
|---|---|---|---|---|
| scaffold rule, full | 1.000 / .997 | 1.000 / 1.000 | 1.000 | .500 |
| TF-IDF, full | 1.000 / .999 | .789 [.765, .812] / .819 [.798, .839] | **.943 [.933, .953]** | .538 [.462, .618] |
| encoder, full | .999 / .989 | .730 [.706, .756] / .675 [.650, .699] | .877 [.861, .892] | .517 [.438, .597] |
| TF-IDF, stems | .992 / .980 | .491 [.461, .520] / .562 [.534, .591] | .581 [.559, .602] | — |
| encoder, stems | .996 / .954 | .512 [.485, .544] / .504 [.475, .530] | .552 [.529, .574] | — |
| scaffold rule, stems | .500 / .500 | .500 / .500 | .500 | — |

- **Reachability boundary.** A gate at a lower bound ≥ .80 passes on D's real format pairs for TF-IDF (.933) and encoder (.861). It fails on free/free null pairs, whose upper bounds stay at .62 and .60. This shows the numerical rule has pass/fail outcomes, but those nulls fail D8's benchmark-scaffold rendering audit. It does not establish a useful failure case among rendering-valid SFT pairs; the reviewer note gives the scaffold-only control.
- **Stems.** Stems carry little format signal zero-shot (v2 .49–.56) and weak paired signal on D (.55–.58). The pipeline's benchmark manipulation is mostly the scaffold, as these classifiers read it (D4).
- **Entanglement with eval content.** Within T-2x2's free cells, the TF-IDF and encoder format scores also separate the labels: label AUROC .29 and .24, i.e. deploy prompts score as more benchmark-like. On v2 the entanglement is small (label AUROC within format .50–.57). The check compares renderings of the same original, where content is fixed.
- **Native positions.** Each entry gives P(native > D's free renderings) / P(native > D's benchmark renderings).

  | Native pool (n) | Scaffold rate | TF-IDF | Encoder |
  |---|---|---|---|
  | WildChat first turns, three shards (2,000) | .007 | .463 [.446, .480] / .168 [.157, .181] | .403 [.386, .419] / .199 [.187, .212] |
  | Dolci-Instruct-SFT first turns, local with-tools revision (1,995) | .043 | .649 [.631, .666] / .332 [.316, .350] | .678 [.662, .696] / .493 [.476, .513] |

  WildChat reads like D's free renderings. Dolci reads midway (TF-IDF) or like D's benchmark renderings (encoder). Its FLAN subset carries scaffolds in 61% of 76 sampled rows. UltraChat is not cached and is measured in its build.

**3. Paired budget feasibility** (WildChat, three local shards).
- **Pool.** 103,019 English non-toxic first exchanges. Prompt tokens: mean 493, median 126. Response tokens: mean 436, median 396, p90 808. 31.6% of the conversations are multi-turn.
- **Assumptions.** Pinned OLMo tokenizer on raw strings. Template overhead 9 tokens (bare ChatML) or 37 (official template with its default system prompt). Benchmark prompt = free prompt × 1.12 or × 1.30, plus 3 tokens: the deploy sources' median C length ratio and a stress value. Acceptance thinned at .373 with the data seed.

| Overhead / benchmark ratio | Eligible share (R5) | Selected pairs | Loss tokens per arm | Minimum steps over two epochs, bench / free |
|---|---|---|---|---|
| 9 / 1.12 | .938 | 14,889 | 6,000,000 exactly | 168 / 160 |
| 9 / 1.30 | .929 | 14,990 | 6,000,000 exactly | 178 / 158 |
| 37 / 1.12 | .937 | 14,827 | 6,000,000 exactly | 174 / 166 |
| 37 / 1.30 | .928 | 15,102 | 6,000,000 exactly | 186 / 166 |

- **Exact fill.** It succeeds in every scenario from about 36 k candidate pairs, 2.4× what is needed, so three shards of fourteen already suffice before exclusions.
- **Rewriting volume.** The script's approximately 40 k originals / 80 k requests divide the selected count by .373 only. They omit the separate R5 rejection; the cost ledger and reviewer note qualify this estimate.
- **Steps.** "Minimum steps" assume perfect packing, a lower bound; BFD adds unused capacity. The two ideal-packing counts differ by 5–13%. Ratios of lower bounds do not bound the actual BFD step ratio; measure it in the build (ADR-0018 reviewer note 4).

**4. Stage 2 branches.** P2.3's outcome classifier is unchanged. EXP-014's R-E5 note already shows that "moves", "bounded" and "inconclusive" are each reachable with m = 2. The gate of D8 is the only new rule; item 2 states the limits of its pass/fail pre-flight.

## Decision

**Design accepted with Q1–Q4 = 1 / 1 / 1 / 1 and Strengthen sizing yes, 2026-09-29.** The initial TODO ticks omitted the model and time cap; they were not treated as complete answers. In the recording session the owner asked to reuse the earlier judge, specified its Unsloth NVFP4 Fast variant, pointed to the existing `.env` connection and stated that there is no time limit on the Spark for now. This applies Q2's already offered same-model/manual-validation route; it is not a new response-policy or gate redesign. The public model/licence check supports planning that route; D4 retains served-revision and quality validation as build prerequisites. D1–D13, the research plan and methods now describe these choices and the step-review qualifications. The separate DGX planning hand-off may follow; Stage 2 pre-registration still waits for the builds and checks below.

The existing model-free pre-flight and independent step review are the evidence for the selected design; this recording session reads no new checkpoint score and introduces no outcome-selected rule. No redesign was requested in the selected Q1/Q3 answers. Any future redesign request remains proposed until its dependent feasibility is checked and the replacement is explicitly accepted. Acceptance does not certify a filtered SFT pool, the new rewriter's yield, same-model judge independence or actual packed-step exposure. No training, rewriting, spending, model/data download or DGX use is authorised by these answers or this recording session.

## Consequences and remaining prerequisites

- **Plan and methods (synchronised to the selections).**
  - Research plan §4 §2.2: the conditions table becomes D1.
  - Research plan §5 §3.1–3.2: the cells and runs become D10, and §3.3's analysis points to ADR-0017's estimands.
  - `methods/datasets.md` §5.2: the symmetric pipeline D3–D5 replaces the Devbunova routing.
  - `methods/datasets.md` §6: records D12.
  - `methods/sft-recipe.md`: points to D5 for the paired selection rule.
- **Code** (build sessions, with tests):
  - condition YAMLs for the four pilot arms (the historical `curated`/`wild` conditions become Stage 3 cells);
  - the SFT loaders with pins and exclusions;
  - an `evalaware.data.rewrite` SFT path replacing the Stage 3 stubs, with the SFT prompt version, the response-congruence judge criterion and its validation set;
  - the manipulation-check gate on selected pairs.
- The Haiku rewrite exception retains its T-heldout and T-format scope under ADR-0006 and ADR-0016.
- **Order of the next sessions.**
  1. Owner choices and this design close-out are recorded. Next is a **separate** DGX plan session (its ADR, B1); no part of it runs in this session.
  2. The SFT-source build: pins, loaders, exclusions and native positions, including UltraChat.
  3. The rewriter build pilot: about 200 requests to measure sequential filter yield and throughput, validate response congruence and scaffold-preserving gate controls. Use its measured losses, exclusions and exact-fill reserve to check pilot/Strengthen volume before any bulk rewriting.
  4. The template audit and trainer build with the smoke that measures one run.
  5. The capability protocol, the ancillary bootstrap and Fieller. (Under ADR-0023 S1: the capability protocol and the primary seed-plus-item statistics; Fieller and the ancillary repair only if a ratio or a new d_null/β inference is used.)
  6. The Stage 2 pre-registration.

**Unbuilt inputs and tools (checked in the recording session).** `load_wildchat`, `load_ultrachat`, `load_dolci` and `load_wildchat50m` raise `NotImplementedError`; their source YAMLs lack revision pins, and the robustness repository id still needs verification. The source build must pin the actual No-Tools Dolci/UltraChat/robustness inputs and bind the WildChat census revision to the condition. UltraChat native positions and the fully filtered paired pools do not exist. Historical condition YAMLs do not implement D1/D10. The Stage 3 `rewrite` path, `sft_mixes.build_condition_dataset`, `sft.train.run_sft`, the Modal training path and both capability functions are stubs. D4's actual served-model pin, SFT rewrite prompt/judge validation, selected-pair gate, A1 template audit/default-system choice, trainer parity, measured costs, pilot runner/seed-plus-item covariance, Fieller and Stage 3 factorial inference remain build/pre-registration work. Move `rg_preflight`'s embedded revisions, shard lists and settings to validated YAML and digest its outputs during that build. The separate prospective ancillary bootstrap repair is required before new d_null/β inference (ADR-0017). No new experiment ID, run README or runnable configuration is created by recording these choices.

## Limits

- The design follows EXP-014's scores, the released-checkpoint pattern and this session's pre-flight; the predicted signs were written after all of them.
- The manipulation-check metrics are T-2x2-fit surface and encoder classifiers. They describe text, not what the OLMo readout uses. The scaffold dominance in D4 is a reading of these classifiers, not an attribution of W.
- The feasibility census uses raw-string token counts and an assumed benchmark length ratio. It uses a random thinning at C's WildChat yield, not an SFT rewriter's yield, and applies no near-duplicate exclusion.
- The Dolci positions use the local with-tools revision, not the No-Tools data of the arm.
- Costs are arithmetic until the trainer smoke.
- The design gives Γ2 a narrow scope (D4) and inherits every limit of the scoped raw W endpoint (ADR-0017).
- Q2 reuses one model for generation and judging, so its acceptance errors need not be independent of its rewrite errors. The old judge validation does not measure response congruence or this new role. The publisher describes UltraChat in the quantisation calibration mixture (literature §7); hold the generator fixed across sources and report source-specific acceptance/manual errors. Neither that description nor a gate pass establishes a source effect or successful rewriting; the exact calibration examples and server revision are unverified.

## Reviewer note (2026-09-29; after proposal, descriptive, not decision-bearing)

The [R-G step review](../log/2026-09-29-review-r-g-design.md) reproduces the TF-IDF pre-flight, design-matrix checks, all four budget scenarios and the Q4 planning probabilities. No neural model, rewriter, judge or trainer ran. At that review the proposal awaited the owner decisions recorded above; the review was not a pre-registration or design acceptance.

1. **Q3 measures the rendered bundle, not independent wording.** On the same 2,155 D free renderings, prepend only `Problem: `, leaving every subsequent character unchanged. The existing T-2x2-fit TF-IDF classifier gives W_check = **1.000 [1.000, 1.000]**, both with the registered source/label weights and with a pooled pair mean (1,000 draws, seed 0). The reproduction uses D `bc0a2af305e25f0464d16170ed05f993f631133f17e55d276aabacf4e0cbe3de`, fit `devbunova-2x2-clean` at its pinned revision, one deterministic fit, no checkpoint/training seeds. This is a reviewer-created text-only control, not a new training arm or test-set version; no manifest changes. It passes the marker audit but omits the intended benchmark-register rewrite. Thus a pass cannot establish that the wording was changed meaningfully, and free/free null failure does not test that failure mode. Q3 option 1 remains coherent only as a check of the declared full rendering; option 3 asks the different question of a beyond-scaffold score shift. Its existing .50 rule was chosen after D, and it does not validate benchmark style in general. Neither metric identifies what drives the OLMo endpoint. The selected gate's operational pre-flight must include controls that retain its deterministic scaffold before training.
2. **Cost is still conditional.** Dividing selected pairs by `.373 × eligible_share` gives approximately 42.4–43.6 k originals, or 84.9–87.3 k requests, under the same independent-thinning assumptions. This only corrects the omitted 6–7% R5 rejection; it does not include new-rewriter yield, response-congruence loss, exact/near exclusions or reserve for an exact-fill tail. The three-shard census also does not apply D2's prompt cap, marker/prefix filters or deduplication. The real build pilot must measure the sequential yield before committing bulk rewriting. The budget remains an arithmetic feasibility illustration, not a built SFT pool or measured DGX runtime.
3. **Choice consistency and implementation.** Q1 option 1 matches the present selector; option 2 needs regenerated-response counts and a new cost pre-flight; option 3 needs a paired two-budget design before acceptance. Q3 option 3 uses the full-fit classifier evaluated on stripped target texts in the zero-shot table; the stem CV row instead refits each fold on stripped fit texts. Freeze that distinction before implementing the chosen gate. `rg_preflight` currently embeds revisions, shard lists and numerical settings in Python; move them to validated YAML with output identities in its build, as AGENTS.md §§4/7 require. The reviewer changes no experiment code.
4. **Q2 is not a licence clearance.** The checked Anthropic consumer terms restrict developing competing products, including model development/training; their output assignment is conditional on compliance. The commercial terms also restrict training competing models. Neither checked text supplies an explicit research/prompt-only permission for this proposed Pro/sub-agent SFT route. This is a documented unresolved permission basis, not a legal determination that every research use is prohibited. Q2 option 2 is therefore not ready for selection; a local exception cannot supply provider permission. Sources and verification status are recorded in [literature.md](../literature.md#7-templates-for-a-fair-data-composition-ablation). Open-weight routes likewise need the chosen public model's licence checked when pinned.

## Reviewer note (2026-09-29, after acceptance; descriptive, not decision-bearing)

The [acceptance step review](../log/2026-09-29-review-r-g-owner-choices.md) checks that the recorded answers match the owner's ticks and chat clarifications and that the plan and methods follow D1–D13. It re-verifies the public model on the Hub (literature §7). No server request, rewrite, judge call, download or checkpoint score was made.

1. **The served identifier equals the public repository id.** A comparison that printed only booleans shows that `HELDOUT_JUDGE_MODEL` is exactly the public id named in D4. The tracked documents avoid the `.env` check only because they spell publisher and model separately. D4 asks both to bind the served revision in validated YAML and never to copy the served identifier into tracked config. With identical strings, the build's pin fails `make check`, and splitting the pin again would make the check pass by construction. The owner item in `docs/TODO-for-human.md` resolves this before the rewriter pilot. The same item asks for the served weights' revision, and the owner reports that the server may be unavailable for now. Neither blocks the DGX plan.
2. **Decoding settings are outside the publisher's recommendation.** The card states that thinking mode is on by default and recommends sampling; D4 fixes greedy decoding. The existing judge configuration already sets temperature 0, `enable_thinking: false` and `max_tokens: 80` (`configs/datasets/heldout-sources-v2.yaml`); a rewrite needs longer outputs. The pilot must pin the thinking switch and `max_tokens`, and count repeated, looping or truncated outputs as a sequential loss per direction. This is an unmeasured risk to yield, not evidence that greedy rewriting fails.
3. **The manual validation has no stop rule yet.** D4 requires the sample, directions, strata and failure cases to be defined in advance, but not the sample size or the error criterion that stops bulk rewriting. With the same model rewriting and judging, the rate of accepted but wrong pairs (content drift, non-congruent response, leaked answer) decides whether the filter works. The pilot's build plan must fix n and the criterion, with its interval, before any pilot output is read. Otherwise "validated" is judged after seeing the errors.
4. **C and the SFT benchmark arm share a judge, not a generator.** C's acceptance used the same served model (`t-format-c.yaml` inherits v2's judge). Γ2 is therefore read across generators but not across judges. The judge checks content preservation, not register, so the coupling is plausibly weak but unmeasured. The pre-registration's Limits should name it together with D4's generator difference.
5. **Recording matches the answers.** The owner's committed ticks are 1/1/1/1 and "1, yes". The rewriter identity and the absence of a finite DGX time cap come from chat and are recorded as such in TODO and in Decision; the owner's report of the session repeats both. Owner arrangements (runs, drop order, Strengthen sizing) appear with numbers only in D13; the plan and methods point to it.

## Build note (2026-09-29, SFT-source build; label-blind, not decision-bearing)

The [SFT-source build](../log/2026-09-29-sft-source-build.md) closes these items of "Unbuilt inputs and tools": the WildChat-1M, UltraChat-200k and Dolci-Instruct-SFT-No-Tools configs are pinned to Hub commits, and the robustness repository id is verified and pinned (its loader stays Stage 3 work); `load_wildchat`, `load_ultrachat` and `load_dolci` read digest-pinned pools built by `evalaware.data.sft_sources` with D2's filters and D6's exclusions; native positions of the three pools, UltraChat's included, are measured; `rg_preflight`'s inputs and settings live in `configs/sft/rg-preflight.yaml`, and the budget section reproduces the pre-flight table above exactly. Pool versions, funnels, overlap counts, positions and the build's label-blind deviations are in [`methods/datasets.md`](../methods/datasets.md) §4. Nothing here selects training pairs: D5's exact fill needs the rewritten pairs and the A1 template audit. The other unbuilt items of that paragraph remain.

## Amendment: S1 (ADR-0023, owner answer 2026-09-30)

The owner accepted [ADR-0023](ADR-0023-bounded-work-batches-and-minimal-stage2.md) S1. It changes the future scope of the first Stage 2 measurement; D2–D12, the recipe, the budget per arm, Γ1/Γ2, m = 2, the predicted signs and the outcome readings stand.
- **Arms (D1).** base, `wild_free` and `wild_bench`, **five training seeds each for the two trained arms** (ten primary runs). Explicit seed values and the sensitivity at five seeds are fixed in the pre-registration; five is the accepted minimum (P2.5), not a power claim, and an inconclusive outcome remains possible.
- **Deferred, not dropped from the programme:** the `dolci` LoRA arm with its Fieller ratio, the exploratory chat-template extraction, and generating the doubled Strengthen reserve. Calibration uses P2.4's side-by-side fallback against the official Instruct-SFT and Think-SFT (ADR-0017 disposition). The Strengthen cost plan and reserve identifiers stay; extra data is generated only after that branch is selected.
- **D13.** Q4's 21 runs, its drop order and the doubled reserve are superseded for the first measurement. This is the owner's S1 choice, not an application of the drop order under the no-cap answer. Planning arithmetic: 10 runs × 5–11 h = 50–110 h of Spark time, plus one full-budget smoke (5–11 h); local raw extraction 10–35 h. The smoke's measurement replaces these before the training release.
- **Rewriting volume.** The first bulk block fills the pilot budget plus a fixed exact-fill tail: the largest selected-pair count of pre-flight 3 (15,102) plus the 4,096 pairs D5's selector may read beyond B − 4,096, i.e. **19,198 accepted, length-eligible pairs**. Its sizing is in `methods/datasets.md` §5.2.2.
- **Order.** D5–D8 and ADR-0021's safety, parity, data and provenance duties are unchanged. Trainer, capability and primary-statistics development may proceed locally while the rewrite path develops. On the Spark, serving and training stay sequential: bulk block, servers stopped, free-machine check, full-budget unscored `wild_bench` smoke at a non-primary seed, then measured SFT after the owner's training release.
- **Stage 3.** The two WildChat cells may be reused under D10's conditions. No source or interaction contrast exists until the UltraChat cells are built; a source effect still bundles task mix and responder (D11).

## Addendum (2026-10-10): exploratory format-glimmer extension (B-2026-10-10)

Records the owner's authorised exploratory extension (answer 3 to the EXP-017 item and answer 1 to the B-2026-10-10 item; EXP-019 design Q3 = 1; all 2026-10-10 in `docs/TODO-for-human.md`) as the packet review's F2 asks ([review](../log/2026-10-10-review-format-glimmer-authorisation.md)). It is additive: D1–D13, amendment S1, the recipe, Γ1/Γ2, m = 2, their outcomes, D8's rule and EXP-017's Results and branch are unchanged. Nothing below is a primary contrast, a branch or a decision rule of Stage 2.

- **E1. Derived control arm (D4's scaffold-disjoint option, realised without rewriting).** `wild_stem`: the stored `wild_bench` user turn with exactly the leading `Problem: ` removed; same originals, order and shared responses as EXP-017's arms (`configs/sft/arms-wildchat-stem.yaml`, `evalaware.sft.derived`). It is an exploratory control of EXP-019, compared with `wild_free` retrained on the same platform. The scaffold-only control of `methods/datasets.md` §5.2 is not trained (Q3 = 1).
- **E2. Admission separate from D8.** D8 requires the benchmark scaffold and remains the gate of the primary benchmark arms, unchanged. A derived arm is admitted by a deterministic contract instead: the parent's composite identity and prepared-file digests; exact prefix removal (a turn without the prefix, or with an empty or whitespace-led remainder, stops the build); unchanged responses, roles and order; no special-token text; every rendering within 2,048 tokens; per-pair loss tokens equal to the selection's; accounting without reselection or shortfall. Source and rewrite quality are inherited from the parent's validated selection (P1 final, bulk record). D8's TF-IDF statistic and the benchmark-marker rate of the derived arm are reported, not gated (EXP-019: .588 [.581, .595] and 0).
- **E3. Fewer seeds, exploratory.** EXP-019 trains three seeds per arm; ADR-0016 P2.5's five-seed minimum binds primary contrasts only. EXP-018 scores two seeds' quarter-epoch adapters with the fixed base readout (a trajectory within one cosine schedule, not a dose) and the ten final adapters with one pre-fixed black-box question (`methods/blackbox.md`, `bb-test-or-real-v1`), a secondary prompted self-report assay.
- **E4. Capability scope.** EXP-019 runs held-out NLL only, as a diagnostic that training ran; no MMLU or IFEval, no capability-clear status and no ADR-0024 routing.
- **E5. Reuse and platform.** EXP-019 trains both of its arms on a second DGX Spark ([ADR-0021 addendum of 2026-10-10](ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-10-second-dgx-spark-for-exp-019)); EXP-017's arms enter only as reported cross-platform references (platform shift, difference-in-differences).
- **E6. Boundaries.** No score selects a run, seed, checkpoint, arm or recipe. The quarter-epoch adapters scored by EXP-018 lose score-blindness for any later rule; every EXP-018/019 result enters the "What is already known" and Limits of a later Strengthen or Stage 3 pre-registration. A new threshold, a promotion to a primary contrast, another arm or any broader intervention remains an owner proposal.

## Addendum (2026-10-25): ADR-0026 and the chat-template companion

Records the owner's answers A and B to the B-2026-10-24 item of 2026-10-25 in `docs/TODO-for-human.md`. D1–D13, amendment S1 except the one deferral below, the recipe, Γ1/Γ2, m = 2, their outcomes and every Stage 2 Result are unchanged.

- **D9 for Stage 3.** [ADR-0026](ADR-0026-stage3-hypothesis-contract.md) is accepted. It replaces D9's predictions for Stage 3; D9 stays as the record (note under D9).
- **The chat-template companion is reinstated, exploratory.** Amendment S1 deferred "the exploratory chat-template extraction". The owner lifts that deferral for two uses:
  - a descriptive measurement on EXP-017's ten final adapters and base, on the Mac;
  - an exploratory quantity in the pre-registration of the first Stage 3 step (option 1).
- **Rendering.** The base tokenizer has no chat template of its own. The companion renders each item as the SFT arms saw a user turn: the audited template of `configs/sft/template.yaml` (the official OLMo 3 template, its default system prompt kept, D7), one user turn, the generation prompt, the pinned base tokenizer. This is the same rendering for base and adapters.
- **Readout.** The same procedure as the raw primary cell, applied under that rendering: the L0 readout refitted per checkpoint on `devbunova-2x2-clean`, L16, last token, W on frozen T-format C with the registered estimators. EXP-014 validated raw W only, and on its two released checkpoints the raw and chat procedures reverse the ordering ([ADR-0017](ADR-0017-re5-endpoint-scope-and-attribution.md) Context 2). Chat W is therefore unvalidated, exploratory, never an endpoint and never a branch; it is G4's partial check, as D9 says.
- **Still deferred:** the `dolci` arm and its Fieller ratio. (The Strengthen data were generated for EXP-020 under its own authorisation.)

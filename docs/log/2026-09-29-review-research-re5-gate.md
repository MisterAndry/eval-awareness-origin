# 2026-09-29: Full research review before R-E5

**Who:** Codex (GPT-6; independent of the Claude-authored R-E design/build sequence).
**Scope:** STATUS Next step 1; `7327a0c..19b7dd7753434710aa2c7130a4cbcf2650a410bd`, 32 commits, plus affected Stage 1, measurement and intervention foundations. Owner requested this review on 2026-09-29 and subsequently asked to continue. Starting working tree was clean.

## Why and verdict

R-E5 is the Stage-level endpoint-adoption gate after EXP-014, distinct from the previously deferred review-count trigger. The coverage follows the [2026-09-22 full review](2026-09-22-review-research-from-start.md), restricted to changes since the [previous full review](2026-09-26-review-research-reframe-to-re.md) and their dependencies. Personal context was consulted only for workflow, not as research evidence.

**Verdict: good for reproducibility and the registered EXP-014 result; satisfactory for readiness to adopt the endpoint.** No deciding numerical discrepancy was found. The remaining high-severity problems concern the interpretation of length and the future training intervention. Successful raw positive controls do not settle them. Recommend retaining the narrowly scoped raw W endpoint through [proposed ADR-0017](../decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), then performing the separate R-E5 close-out after the owner's choice. Stage 2 pre-registration and training remain premature.

This review does not run R-E5, accept an ADR, revise thresholds, replace manifests or alter frozen Results. No model inference, rewrite/judge call, extraction, training, paid compute or download was performed. Local tokenizers were used only to check already saved text lengths.

## What was examined

The commit inventory and relevant diffs cover ADR-0015/0016 and acceptance notes; T-format source, sizing, rewrite and manifest builds; estimator/readout/archive code; extraction contracts; EXP-014 pre-registration, run and reviews; plan/methods/glossary changes; owner choices and follow-up state. The protocol chain is proposal → accepted specification → builds → pre-registration → validation → pending close-out. Build adjustments were recorded before C checkpoint scores; no evidence was found of C-driven control or threshold changes. Stored artifacts cannot establish the absence of unrecorded computation.

The affected foundations were re-read: ADR-0002/0006/0008/0009/0010/0012–0015; the Stage 1 decision and EXP-003/006/013 summaries; earlier exposure/source and non-transfer qualifications; test provenance; the frozen recipe and Stage 2/3 prerequisites. Earlier experimental Results and the SFT recipe did not change in the reviewed range. Unchanged smoke/archived experiments were checked for their role through the registry and previous full-review findings, not rerun independently.

### Reproduction ledger

All calculations used the repository package, explicit registered seeds and local saved inputs. Scratch work was outside the repository at `/tmp/evalaware-re5-review-0SXaIt`. The numerical home for new score sensitivities is the [EXP-014 full-review note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-after-the-run-descriptive-not-decision-bearing); frozen Results remain the home of the registered decision table.

| Layer checked | Independent operation | Outcome and boundary |
|---|---|---|
| Input/output identity | Hash EXP-014's frozen inventory and output NPZs; validate cache metadata and aligned item IDs | All 103 input hashes and three output hashes match. This establishes the available inputs, not historical run chronology. |
| Saved activations → scores | Apply serialized directions/biases through `Probe.scores` to validated raw/chat L16 matrices, with the registered numerical-thread setting | All 76 vectors bitwise equal. No refitting, model extraction or repeat spot check. |
| Scores → validation | `bootstrap_plan`, `estimate_paired`, report/contrast/control functions under the frozen estimator config | All 76 aggregate reports, 720 bootstrap arrays, both registered contrasts and 16 deciding intervals reproduce exactly; same branch. Label AUROC diagnostics also reproduce. |
| Model-free pre-flight | Reconstruct D's census/length report and all six `length_model_report` scenarios; compare frozen pre-flight | Exact agreement. No D checkpoint score read/computed. A4.1's joint design-failure probability remains unestimated, as disclosed before C scoring. |
| Stage 1 branch inputs | Reapply `rule_a`, `rule_b`, `branch`, `transfer_report` and EXP-006 `bonus_gap` to each experiment's specified summary/decision-input file | EXP-003/006/013 decision dictionaries match exactly. The LPO signal flags are read from saved summaries, not newly estimated. |
| Stage 1 scores supporting the re-scope | Recompute primary label-AUROC intervals and post/base paired differences, pooled within-label format AUROC and source-stratified format-AUROC points | All 17 primary label intervals and 12 post/base label intervals reproduce to stored precision. The format headroom used in ADR-0016 reproduces. This does not re-estimate residual/baseline or LPO intervals, rerun grouped CV, or independently validate the readout family. |
| Additional sensitivities | Same package estimators and shared draws for raw/chat contrasts, source omissions and N5 decomposition; conditional P2.5 simulation checked against `stage2_interval` | Post-run descriptive evidence only; no new decision rule. Recipes are below and numerical tables are in the README note. |

The earlier residual/LPO reproduction bounds, post-hoc model-set restriction, missing original fitted archive objects and absence of saved LPO baseline item scores remain in force. This review does not upgrade a prior summary-level check into an independent refit. The saved admission report, runner ordering and unchanged input hashes support EXP-014's admission claim; fresh model checks were expressly outside scope.

### T-format provenance and construction

Using `plan_partition`, local pinned pools and exclusions, the review regenerated both plans in memory and matched their digests. C's saved selection/freshness report matches. D derives from the pinned v2 originals and has no analogous fresh-source selection stage. The offline Hub resolver for the fit set was bypassed only inside the scratch process by using the package's pinned local-parquet loader; repository code was not changed.

`heldout_build.kept_items`, local tokenization and `accept_pairs` reconstruct every assembled manifest field, semantic digest, exact fingerprint and SFT-exclusion row from stored rewrite/filter outputs. Dataset versions remain solely in [datasets.md §2.6](../methods/datasets.md). Build accounting:

| Partition | Plan request rows, including reused D halves | Originals in plan | Filter-passing renderings before pair assembly | Assembled renderings | SFT-exclusion rows | Maximum raw tokens |
|---|---:|---:|---:|---:|---:|---:|
| D | 6,746 | 3,114 | 5,708 | 4,830 | 7,921 | 716 |
| C | 8,703 | 4,017 | 5,711 | 4,409 | 8,397 | 485 |

These are complete deterministic censuses, not sampled estimates: no seed uncertainty or CI applies. No rendering exceeded the frozen context limit. C's maximum fully rendered chat lengths were 468 tokens for Instruct and 488 for Think; truncation therefore does not explain the raw/chat difference. Both confirmation size and model-free precision gates reproduce.

The rewrite model/prompt contract, separate requests for relatives, stored refusals/invalid outputs, filter cutoffs and paired acceptance were inspected. Saved outputs permit deterministic reconstruction; an unpinned hosted serving backend does not promise identical future generations. Both-format acceptance selects a population that is easy enough to rewrite and pass the judge. The review did not independently rejudge semantic equivalence or audit every prompt's meaning. Equal source weighting does not make the selected sources representative of all evaluation/deployment contexts.

Original-level C freshness and zero final C/fit exact/near overlap are supported by the local audit. Final output uniqueness is weaker than original freshness; F6 describes the limited exceptions. Raw restricted text, item IDs and private judge details are not published here.

## Findings, ordered by severity

### F1 — High, before endpoint adoption: N5 cannot identify a change beyond length

**Evidence:** [ADR-0016 A1 and N5](../decisions/ADR-0016-reframe-format-response-endpoint.md), `stats/paired_format.py`'s length-balanced aggregation, the frozen A4 scenarios and the README note's common-source decomposition. W_lb excludes a source, truncates length-ratio support and changes within-source weights. The observed D_len can mostly reflect source support, and opposing support/weight terms can cancel in the official contrast. A4 supplies both a pure-loading change that satisfies A1's necessary “beyond length” condition and a fixed-loading shift whose D_len interval excludes zero.

**Consequence:** neither A1's flag, its sign, nor a correction factor from one normal-noise scenario identifies causal length mediation. The normalized β is also a marginal association and its denominator can change. The earlier Q1 motivation that length-quintile matching makes a contrast “not a length artefact” must likewise be read as sensitivity evidence, not causal exclusion of length. An interval containing zero is not proof that the length channel is unchanged. This does **not** invalidate W as a total response to the paired rewrite intervention or alter PC1/PC2.

**Required disposition:** proposed ADR-0017 replaces the attribution with descriptive sensitivity language if option 1 is accepted. Preserve the estimand and primary rule. A stronger length-independent target requires a new identification design and independent confirmation, not a post-hoc C correction.

### F2 — High, before a primary Γ2 is designed: asymmetric rewriting has re-entered the plan

**Evidence:** ADR-0016 P2.3 says “same-source unrewritten arm”; [research plan §2.4](../research-plan.md#24-decision-rules-adr-0002) repeats it. ADR-0012 R2/R-G and ADR-0014 require a symmetric intervention. In an additive illustration, rewritten benchmark versus original free measures a format contribution plus a rewriting contribution; matching originals alone does not separate them. Real interactions only strengthen this identification problem.

**Consequence:** the proposed training-format contrast can confound format with paraphrasing, selection and rewriter style, reproducing the earlier repair finding. The raw measurement's symmetric pairs do not fix an asymmetric SFT intervention.

**Required disposition:** ADR-0017 explicitly requires symmetrically rewritten same-source Γ2 arms, with response policy and manipulation check resolved by R-G. Otherwise name the comparison as an exploratory rewrite-bundle effect or omit Γ2. This review records the proposal; it does not silently supersede the accepted text or spend compute.

### F3 — Medium, mandatory scope restriction at adoption: raw/chat ordering reverses

**Evidence:** the README note's paired raw/chat contrasts use identical C content and show opposite signs with disjoint zero-excluding intervals. Chat also refits the readout, so these results jointly concern the template/readout procedure. Token-length checks rule out truncation in these caches.

**Consequence:** EXP-014 supports the registered raw instrument under its positive controls, not a stable ranking across elicitation contexts. PC2 deliberately demonstrates sensitivity of the classifier family to its fitting contrast; it does not show that L0 measures awareness. Fitting one classifier per checkpoint makes the fitted procedure part of the estimand. There is no base-chat calibration or chat PC1/PC2 validation.

**Required disposition:** make raw/template/readout specificity explicit in the adopted endpoint. Chat remains exploratory. A preference for chat after seeing C would require a new measurement design/confirmation, not an alternative reading of branch 1.

### F4 — Medium, before future companion inference: shared originals are split by the bootstrap

**Evidence:** `src/evalaware/stats/paired_format.py:80` samples format and null indices separately, as ADR-0016 P2.1 specifies. The C tables overlap at the original level. For d_null and normalized β, numerator and denominator therefore share data while bootstrap multiplicities do not. The README's deterministic synthetic example demonstrates that this changes uncertainty; it does not estimate the corrected C interval.

**Consequence:** historical companion intervals omit a covariance component. Its sign need not always widen or narrow the CI. W/W_lb, their paired differences and EXP-014's registered branch do not use the null denominator and are unaffected. The code follows the contract; this is an estimator-design issue, not an undocumented implementation deviation.

**Required disposition:** prospectively specify shared-original resampling across accepted subsets and test dependence-sensitive cases before new inferential use. Keep existing Results immutable and describe current companion intervals as approximations; no model rerun is needed for this repair.

### F5 — Medium, R-E5 planning: calibration eligibility and power are conditional

**Evidence:** the existing official-reference eligibility rule passes on the registered source mixture, but source omissions change the point-threshold crossing while every omission retains a positive interval. The measured W item SE and checkpoint correlation differ from the unpaired FA planning proxy. The README's conditional simulation substitutes the measured item SE without pretending to measure future training-seed variance.

**Consequence:** no source carries the sign of the official contrast; particular sources determine eligibility under its threshold. A ratio remains mixture/reference dependent. Full official post-training and the proposed No-Tools Dolci LoRA arm are not identical treatments. Five seeds are an accepted minimum, not evidence of adequate power under every plausible variance. Item-bootstrap precision is not seed replication.

**Required disposition:** R-E5 records these limitations and updates conditional planning under unchanged margins; the eventual pre-registration chooses explicit feasible seeds and a measured budget. No lower-bound, causal-fraction or measured-power claim follows from this review.

### F6 — Low for the present branch, prospective build repair: final rewrites can collide

**Evidence:** the package's existing exact/shingle audit detects a small C/D null-only match and within-C near matches between distinct originals. The exact footprint and scratch-only omission check are in the README. All controls survive removal of affected original groups. No final C/clean-fit hit was found under this matcher.

**Consequence:** the original freshness check does not ensure disjoint final generated text. The current footprint is not evidence that the branch fails or that independent originals were selected from D. The matcher also cannot certify absence of semantic near overlap.

**Required disposition:** keep C frozen with the limitation; require a predefined final-rendering audit for future independent versions. Do not retroactively create a cleaned confirmation set after seeing scores.

## Research foundations and literature

The operational Stage 1 Reframe remains the accepted branch for the explicit measured model set. It does not establish absence of awareness, an equivalence bound, format as the cause of non-transfer, or a decomposition of probe AUROC. A failure to exceed a semantic baseline by a margin is not absence of signal beyond that baseline. The earlier model-set restriction and IFEval sensitivities remain relevant and were not erased by changing endpoints.

The project can ask whether a controlled SFT intervention changes an operational format response. Released-checkpoint comparisons and corpus-provenance labels alone cannot answer where awareness comes from. The benchmark/free rewrite bundle, checkpoint-specific probe and selected source mixture delimit the quantity. Equal label/source weights and symmetric rendering improve the contrast, but do not identify a latent construct or make curated/wild source equivalent to synthetic/human origin. The simple sign-based W is insensitive to positive affine score rescaling; null normalization and fitted-readout geometry answer different questions.

Primary sources were rechecked for the affected claims and recorded in [literature.md](../literature.md): Devbunova's single-contrast versus paired-training result and stated awareness boundary; SimpleQA's human authorship/model screening/light edits; OR-Bench's generation/rewrite/moderation pipeline; LongFact's pinned generation README. These support the measurement motivation and source descriptions, not a length-independent OLMo endpoint or causal training explanation. Pinned Hugging Face card URLs for additional licence rechecks could not be retrieved by the browser; the earlier recorded licence checks are retained without claiming independent re-verification. No new legal conclusion is drawn.

## Readiness and session boundaries

| Dependency | Readiness / next action |
|---|---|
| EXP-014 confirmation of the specified raw procedure | Reproduced from saved inputs; preserve branch and limitations. |
| Endpoint adoption, N5 and scope | Owner ADR-0017 choice, then separate R-E5 design close-out. Its version record and Stage 2/3 mapping are not performed by this review. |
| Ancillary d_null/β uncertainty | Prospective approved estimator amendment/build before new inferential use; historical Results unchanged. |
| R-F accounting | Still needed: actual rendered assistant loss tokens, masks, packing and optimizer-step comparison. `count_assistant_tokens` on isolated strings does not settle the rendered loss accounting. Any equal-token/equal-step conflict needs an ADR. |
| R-G intervention and dose | Still needed before Stage 2 pre-registration: symmetric format arms, response policy, rewriter/style relation, manipulation check and identified dose or exploratory H-dose. |
| SFT data | UltraChat, WildChat and Dolci configs lack pinned revisions; loaders and condition construction are stubs. Complete pins, licences/exposure/exclusions and builds. Include T-format in exclusions, not only earlier test sets. T-heidari/Dolci near overlap remains open. |
| Training and capability | `sft/train.py`, `sft/modal_app.py` and capability functions are stubs. Define capability subset/version, prompt/answer scoring, baseline and the preserved MMLU condition; build and smoke before the affected pre-registration. |
| Seeds and compute | Recipe's original seed list is provisional under ADR-0016; use explicit experiment seeds without altering the frozen recipe. Measure actual downloads/runtime/budget. DGX access does not authorise its use without an ADR. |
| Optional candidates | Needham/SAD loaders and black-box paths remain unfinished; EXP-007/008 are not prerequisites of the W endpoint unless selected for a later companion claim. |
| Persistence | T-format backup was marked complete by the owner; activation/readout/score backup still needs the owner's checksum record. No claim of independent backup integrity beyond locally available hashes. |

The next pre-registration must put this review's post-run sensitivities in “What is already known”. A new endpoint or decision rule cannot use C as fresh confirmation after these scores have been seen. Reuse of the same frozen C to measure the prospectively specified pilot is distinct from claiming independent confirmation of a redesigned instrument.

## Reproduction recipes and limits

The scratch scripts use `uv run --offline --no-sync python` with offline Hub flags. `verify.py` loads EXP-014's `summary.json`, output arrays and configs, asserts the inventory, calls the paired estimators and compares reports/draws. `reapply.py` uses `primary_matrix` and `Probe.scores`. `data.py` rebuilds plans/acceptance/exclusions in memory from pinned caches and stored judge scores. `stage1.py` uses the package's AUROC/bootstrap and decision functions, seed 0 and 1,000 draws. These scripts are scratch checks, not new pipeline commands.

For the new score tables, compute `contrast_draws` and `leave_one_source_out_contrasts` from each L0 estimate on the same `bootstrap_plan`. Set ΔW_common to the no-SimpleQA contrast; subtract arrays before taking percentile endpoints to obtain the two N5 terms. The reported item SE uses `std(ddof=1)` of the official difference draws; correlation uses the base/Instruct W draws. Do not bootstrap two checkpoint contrasts independently.

For conditional power, RNG seed 0 draws independent Normal(0, τ²) seed effects for each trained arm and Normal(0, v²) item noise for each replicate. Add the seed-mean contrast and item noise to the stated true Δ; use `stage2_interval`'s variance and Welch degrees of freedom, m=2, and apply the existing ordered moves/bounded rules. The vectorized calculation was checked against the package formula; 20,000 replicates per cell. These assumptions are planning assumptions, not data-derived seed variance.

For final-text overlap, apply `ShingleIndex` with its existing defaults to all C renderings versus D/clean-fit and within C, excluding intended same-original relatives from the within-set census. Recompute the six deciding raw readouts after omitting whole affected original groups in scratch, then apply the unchanged control function. This sensitivity is not a second registered confirmation and produces no replacement manifest.

No judge semantics, full source-population representativeness, remote rewrite-model identity or original model activation values were independently re-established. No new claim is made about unseen sources, model families or training seeds.

## Files changed and outcome

Added this log and proposed ADR-0017/TODO choice; appended the EXP-014 descriptive note and an ADR-0016 review pointer; updated the registry, STATUS and stale plan/stats pointers; recorded primary-source verification in literature. No package, experiment config, frozen result, recipe, threshold or manifest was changed.

Validation: `make check` passed: Ruff clean, 118 Python files already formatted, 346 tests passed. `git diff --check` is clean; local documentation links resolve; edited documents contain no Cyrillic text. The EXP-014 header, Results, Conclusion and Next are byte-for-byte unchanged, and the diff contains no result/config/manifest/code edits or restricted item text. STATUS remains 45 lines. The owner's only new design action is the ADR-0017 choice; the archival backup action remains open. Endpoint adoption waits for that choice and its separate plan session under the repository's owner-decision protocol.

Full review: not due (this session completes the requested pre-R-E5 Stage-gate review; reconsider at the next distinct R-F/R-G design gate, first Stage 2 pre-registration, or a new cross-experiment/quality trigger).

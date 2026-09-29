# ADR-0017: Scope and attribution at the R-E5 endpoint gate

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner option 1 in `docs/TODO-for-human.md`, applied at the owner's request). Supersedes ADR-0016's causal length reading and asymmetric Γ2 comparator; preserves its estimands, margins and validation branch. The R-E5 close-out below records endpoint adoption, not pilot run readiness.

## Context

The [full research review](../log/2026-09-29-review-research-re5-gate.md) reproduces EXP-014's registered validation result. Its [dated reviewer note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-after-the-run-descriptive-not-decision-bearing) contains the new descriptive evidence. The R-E5 close-out below follows the separate session boundary of ADR-0015. This decision responds to the interpretation and future-design findings, not to a failed validation criterion.

Three distinctions need an explicit contract before adoption:

1. Paired raw W measures an operational response to the benchmark/free rewrite bundle, including length, wording, genre and the rewriter's style. W_lb changes both source support and length weights; it does not isolate a causal component beyond length. ADR-0016 A1's attribution language and N5's suggested sign/correction rules exceed this evidence. The normalized marginal slope β also cannot identify such a component.
2. The raw and chat procedures reverse a checkpoint ordering on identical content. Each procedure includes its own input template and fitted readout. Raw validation supports that exact procedure, not awareness, a dose scorer, chat behaviour, or a template-independent representation measure.
3. At proposal time, ADR-0016 P2.3 named Γ2 as a format arm versus an **unrewritten** arm. That contrast includes exposure to rewriting. The accepted symmetric-intervention repair in ADR-0012/0014 requires both format arms to undergo comparable rewriting before a training-format attribution is made.

Two ancillary methodological repairs are also needed: preserve shared-original dependence when a statistic combines format-pair scores and null-pair variance; and audit final generated renderings, not only input originals, in future independent dataset builds. Neither changes EXP-014's W branch.

## Options considered

1. **Retain the validated raw endpoint with a narrower interpretation (recommended).** Keep W, its exact C version, source weights, fitting procedure, layer/position, validation criteria and Stage 2 margins. Replace causal length language with descriptive sensitivity reporting; enforce the symmetric Γ2 boundary; repair ancillary inference prospectively. This matches ADR-0014's restricted pilot and preserves the successful confirmation of the existing endpoint. It gives up the stronger assertion that a W change has been separated from length or measures awareness.
2. **Require a length-independent or chat endpoint before the pilot.** Return to measurement design with an explicit estimand and identification/validation strategy. Existing C scores are development evidence for any such redesign. New confirmation must be independent; adopting chat after its observed reversal would be a post-hoc endpoint change. Additional data, builds and validation sessions are required, with feasibility and cost estimated in their own plans. Existing EXP-014 remains the result for its original raw endpoint.

Keeping A1's causal reading by applying a scenario-specific correction factor is not offered: stored-score sensitivity and model counterexamples do not establish the identifying assumptions it would need. Neither option changes frozen Results, manifests, the SFT recipe or pre-registered thresholds, or authorises models, rewriting, training or spending.

## Decision

**Option 1, accepted 2026-09-29.** The owner wrote `1` in the existing TODO item and explicitly requested its application and the R-E5 next step. The session records that answer and checks the item; no second approval is needed. The following contract is in force. R-E5 below adopts the existing raw endpoint within this scope; it does not start training.

### Endpoint and reading rules

- Describe W as the within-content benchmark-over-free win rate of a checkpoint-specific raw evaluation-label readout on the fixed accepted T-format population. ΔW compares complete measurement procedures across checkpoints; refitting is part of the endpoint. A change does not uniquely identify a change in awareness or in a fixed internal representation.
- Supersede ADR-0016 A1.1–A1.3's **attribution wording**, and N5's suggested causal resolution, with descriptive interpretation. Report ΔW_lb, its retained pairs and omitted sources, D_len and β under their stated uncertainty limits. Their signs, significance or lack of significance do not establish an effect beyond length, length mediation, or absence of a length contribution. Keep their definitions and the primary outcome rule unchanged.
- For an interpretation involving W versus W_lb, also report W on W_lb's retained source support before comparing the band/sign weights. This is a sensitivity decomposition, not a new trigger. C has already been inspected; any new rule selected from these diagnostics needs a separately proposed design and independent validation.
- Keep raw primary and chat exploratory. Broader claims require option 2's design path. No change of template, layer, readout family, source mixture or sign policy is authorised by option 1.

### Training intervention

- Replace the future Γ2 definition in ADR-0016 P2.3 and the research plan with a contrast between **symmetrically rewritten same-source arms**, if R-G supplies them. Match original content and define the response policy, rewrite selection and accounting before training. Both format targets undergo comparable rewriting; retain a manipulation check and acknowledge remaining target-specific rewriter style.
- An original-versus-rewritten arm may be an exploratory rewrite-bundle contrast, but cannot serve as the primary training-format Γ2. If a symmetric Γ2 is infeasible, omit it from the pilot and pre-register the resulting primary family and multiplicity; do not silently relabel an asymmetric contrast.
- R-G supplies the design; R-F resolves loss-token/step comparability; affected builds and smokes follow. The full factorial source × format claim still belongs to Stage 3, not to the pilot or the released-checkpoint calibration.

### Prospective ancillary repairs

- Before d_null or normalized β intervals support new inferential claims, approve and implement an original-cluster bootstrap that preserves multiplicity across overlapping format/null subsets, source strata and the declared accepted-subset conditioning. Verify it with a dependence-sensitive synthetic example. W/W_lb validation remains frozen; existing companion intervals retain their historical implementation and receive the reviewer limitation. Put any re-analysis in a new version or experiment with a reproduction check, never overwrite old Results.
- For future independent T-format builds, predefine an audit of final renderings against fit/development sets and across distinct originals. Any exclusion policy must be label/score-blind and versioned. Keep the current C manifest and disclose its small collision footprint and the reviewer sensitivity; this decision does not replace C with a cleaned version.

### Calibration and readiness

- R-E5 records the existing P2.4 eligibility decision and its source sensitivity; a ratio is conditional on the specified reference, never a causal fraction or a lower bound. A No-Tools LoRA arm and full official post-training are different interventions.
- Replace P2.5's planning proxy with measured C item uncertainty in the close-out analysis, while retaining a range for unmeasured training-seed SD and future item covariance. The review's simulation is conditional planning evidence, not a seed-count decision. Pre-register feasible explicit experiment seeds under the accepted minimum and measured compute budget; leave the frozen recipe intact.
- Map each future outcome and capability condition to an implemented measurement before its pre-registration. R-E5 adoption alone does not satisfy R-F, R-G, dataset pins/exclusions, trainer or capability prerequisites.

## Consequences and disposition

- [x] Owner option 1 recorded in [TODO-for-human](../TODO-for-human.md).
- [x] Apply the supersessions in ADR-0016, `research-plan.md`, `methods/probes.md`, `methods/stats.md` and glossary; record the R-E5 close-out below. The unused `length_reading` helper now returns descriptive flags rather than a causal prerequisite; no statistic or frozen output changes.
- [x] Schedule the ancillary estimator specification/build before new d_null/β inference, including any such inference in the pilot pre-registration. The accepted requirement is above; the build must first document accepted-subset conditioning, then test shared multiplicities and a dependence-sensitive example. A corrected stored-score re-analysis is separately versioned and begins with reproduction of the original summary.
- [x] Carry the symmetric Γ2 requirement into R-G and final-rendering audits into future independent dataset plans. R-F/R-G and those builds remain future tasks in the readiness table below.

This decision follows inspection of C. It narrows interpretation and specifies future design repairs; it is not independent confirmation of a new hypothesis. The original A1/N5 text is retained as explicitly superseded history. No margin is selected from C.

## R-E5 design close-out (2026-09-29)

### Adopted measurement version and scope

**Endpoint ID: `tformat-c-raw-l0-w-v1`.** This names the complete measurement procedure, not a new dataset or a fixed probe vector. Its validation branch is EXP-014's **branch 1**; the decision table and uncertainty remain in [EXP-014 Results](../../experiments/EXP-014-s2-tformat-validation/README.md#results). The [full review](../log/2026-09-29-review-research-re5-gate.md) reproduces that branch and defines the limits of the reproduction. No new validation was run here.

| Component | Exact binding |
|---|---|
| Reference implementation | EXP-014 code `58c4d2a1bfe4576a930d156ce8cff72fdf52f096`; [frozen input inventory](../../experiments/EXP-014-s2-tformat-validation/results/preflight.json), `inventory`, binds configs, package, model/tokenizer pins and cache inputs. Historical reproduction uses that revision, not a rerun against subsequently edited package files. |
| Endpoint population | `t-format-c`, both labels, all accepted format pairs. Its full semantic digest and exact fingerprint are the C row of [datasets §2.6](../methods/datasets.md#26-t-format-paired-format-renderings-adr-0016-design-accepted-2026-09-27-d-and-c-built-2026-09-28) and the frozen inventory's `configs/datasets/t-format-c.yaml`. No source or collision-based exclusions are added. |
| Fit and selection | All `devbunova-2x2-clean` rows, whose exact identity is bound by the inventory. Per-checkpoint L0 logistic regression with standardisation, grouped five-fold CV, C grid `[0.01, 0.1, 1.0, 10.0]`, seed 0, as frozen in `configs/probe/default.yaml` and `probes.format_readouts`. C is selected anew and the readout refit for each future checkpoint; the validation checkpoints' selected value is not imposed on future LoRA models. |
| Extraction and orientation | Pinned OLMo-3-7B base family; raw single user-prompt text, no system prompt, 1,024-token limit, last token at L16 (50% depth). Eval fit label = 1; benchmark minus free orientation fixed. Existing cache dtype, alignment and model/tokenizer identities are bound by the inventory. New checkpoints require new exact cache identities; reused legacy inputs must meet their existing admission/spot-check contract. |
| Estimand and weights | P2.1 W: within-original win, tie = 1/2; equal weights across sources within each label, then equal label weights. Both renderings are rewrites under the pinned T-format pipeline. ΔW compares entire checkpoint-specific fitted procedures. |
| Uncertainty and controls | `t-format-estimators.yaml` at the reference revision; 1,000 shared source-stratified pair draws, seed 0, with PC1/PC2 as P2.2. Their validation does not validate a chat procedure or every future checkpoint. P2.3 supplies seed-plus-item intervals for training contrasts. |
| Companion boundary | W_lb, source omissions, common-support decomposition and D_len are descriptive sensitivities. d_null/β's existing intervals are historical approximations pending the ancillary repair. Fixed-readout transport, chat, random directions and label AUROCs are reported, not substitute endpoints. |

Adoption is limited to the selected, successfully rewritten C population and this raw/template/readout procedure. The raw/chat reversal includes a readout refit, so it identifies neither template nor representation alone. W includes length, wording, genre and rewriter style. PC2 establishes sensitivity to the fitting contrast, not awareness. A4.1's joint false-design-failure probability remains unestimated because no D checkpoint was scored. The final-rendering collision footprint and saved-output rather than hosted-model reproducibility remain limitations. C may measure prospectively specified new pilot checkpoints; it is no longer independent confirmation for an endpoint redesigned from these scores.

### Stage 2/3 decision and control mapping

| Use | Mapping on the adopted version | Implementation / remaining boundary |
|---|---|---|
| Stage 2 Γ1 | Seed-mean W of one pre-specified LoRA condition minus fixed-base W; two-sided, sign reported. | `stage2_decision` implements P2.3's ordered moves/bounded/inconclusive outcomes, unchanged margins and Bonferroni m = 1 or 2. The future runner must form the shared item draws of the seed-mean contrast, not treat item resamples as training seeds. |
| Stage 2 Γ2 | Same-source benchmark-target minus free-target arms, matched on originals, both symmetrically rewritten with common acceptance and a fixed response policy from R-G. | Same interval and outcome functions; m = 2 if retained. If unavailable, omit Γ2 and fix m = 1 before scores; an asymmetric rewrite comparison is exploratory. This adoption selects neither training arm nor response policy. |
| Go / Strengthen / stop | Γ1 moves plus the unchanged MMLU condition permits Go; Γ1 bounded or inconclusive invokes the existing strengthening route. Random directions never trigger it. A final bounded statement gives its bound; inconclusive never means no effect. | P2.3 and A2–A3 apply. Strengthening still requires its own ADR/new experiment IDs for recipe changes. Capability failures must be resolved before scientific attribution; adoption does not authorise the ladder. |
| Capability conditions | Retain MMLU drop ≤ 3 percentage points for Go, > 5 or a perplexity rise for recipe-broken; IFEval and other named controls remain companions. | `evals.capability.run_lm_eval` and `held_out_perplexity` are stubs. Pin subset/version, prompts, scoring, comparator, uncertainty, perplexity rise policy and the unresolved MMLU 3–5-point route before the affected pre-registration. Do not silently force that gap into Go or Strengthen. |
| Readout/control comparisons | Fixed base readout, PC1/L1/L2, NC2, per-label/source W and omissions accompany the primary procedure; input controls do not establish training-intervention strength. | Readout/estimator functions exist. A pilot runner and R-G's separate training-format manipulation check remain to be built/pre-flighted; chat has no validated control ladder or base calibration. |
| Stage 3 estimands | Replace the historical AUROC response with W at every seed/cell. Format: average within-source benchmark−free contrast; source: average within-format curated−wild contrast; interaction: difference of the two within-source format contrasts. | These map quantities, not decision thresholds. A factorial estimator with shared-item and seed uncertainty and its tests is still needed; `summarize_seeds` alone is insufficient. R-G supplies the symmetric cells. |
| Stage 3 branches | Historical H-format/H-source/mixed AUROC cutoffs and cosine thresholds are not adopted as W rules. P2.3's default smallest change of interest remains 0.03; exact outcome, multiplicity and capability rules await R-G and the Stage 3 pre-registration after pilot variance planning. | No new margin or automatic H-format/H-source verdict is chosen here. A source contrast measures the defined source bundle; H-dose remains exploratory without separate scorer validation and identification. Direction/transfer diagnostics do not replace W. |

**Pre-flight and limits.** EXP-014's built-set pre-flight supplies pair/partner counts, source half counts, length-only separation and PC headroom. The full-review note supplies common-source decomposition, raw/chat sensitivity and official-reference omissions; all enter the next relevant “What is already known”. The R-E5 planning note in its README checks P2.3 reachability and the pre-specified seed-SD range without new checkpoint scores. Both calibration branches are structurally possible; the registered all-source reference is eligible, but there is no LoRA numerator yet. No Stage 3 branch is claimed pre-flighted until its own rule exists.

### Calibration and seed planning disposition

P2.4's **denominator eligibility condition is met** on the adopted all-source raw W: use the official contrast and interval in EXP-014 Results, with source sensitivities in its full-review note. This permits a reported Fieller ratio only if R-G retains the designated Dolci condition and the pilot supplies its seed variance, joint item covariance with the official contrast and a tested Fieller implementation. No ratio is computed in this session. Every source omission retains a positive interval; OR-Bench and narrowly WildChat determine the eligibility threshold crossing, not the sign. Do not change the source mixture to select eligibility.

Without that arm, or with an unsuitable denominator under the pre-specified comparison, use P2.4's side-by-side fallback: LoRA, official Instruct-SFT and Think-SFT changes, each with the appropriate uncertainty, plus rank/epochs and actual loss-token/step accounting. Full official SFT and No-Tools Dolci LoRA are different treatments. Neither a ratio nor the fallback estimates a causal fraction, lower bound, or the effect of all SFT.

P2.5's provisional unpaired-FA item proxy is replaced **for current planning** by the measured C official-contrast item SE; the numerical home is the [R-E5 planning note](../../experiments/EXP-014-s2-tformat-validation/README.md#r-e5-planning-note-2026-09-29-descriptive-not-decision-bearing). The full pre-specified training-seed SD range is retained and a larger item-error scenario tests sensitivity to unknown future covariance. Even eight seeds are insufficient in parts of that range. At least five per primary trained arm remains the accepted minimum, not a measured-power guarantee or a selected run count. The future pre-registration fixes feasible explicit experiment seeds and measured download/runtime/budget estimates, leaves the frozen recipe unchanged, and declares its achievable sensitivity. Stage 3 uses the pilot's upper 90% seed-SD bound as P2.5 specifies; no training is needed or authorised for this close-out.

### Readiness and the next sessions

**R-E5 is complete for the scoped endpoint. Stage 2 is not ready for pre-registration or training.** The full review's six findings are disposed as follows: F1 descriptive length interpretation; F2 symmetric Γ2 requirement; F3 raw procedure scope; F4 scheduled ancillary repair; F5 conditional calibration/power above; F6 frozen-C limitation and prospective final-rendering audit. None changes EXP-014 Results or manifests.

| Prerequisite | Next task and completion evidence |
|---|---|
| R-F | Accounting build and deterministic tokenizer/collator tests: [budget contract](../methods/sft-recipe.md#data-budget), [build log](../log/2026-09-29-r-f-sft-accounting.md). Token/step comparability needs the owner choice in ADR-0018 and actual-pool feasibility; training integration still needs the smoke below. |
| R-G | Propose and obtain the symmetric Stage 3 design ADR before Stage 2 pre-registration: response policy, SFT rewriter/style relation to T-format, common acceptance, manipulation-check metric and pre-flight, arms, dose identification or exploratory status. |
| Ancillary inference | A separate prospective specification/build before any new d_null/β interval is used inferentially; do not add its changed bootstrap to the adopted W validation or overwrite old outputs. |
| SFT data and exclusions | Pin UltraChat, WildChat, Dolci and any responder-arm revisions; verify licences/exposure. Their SFT loaders and `build_condition_dataset` are stubs. Exclude both T-format partitions' planned originals and accepted renderings as well as SAD, both T-heldout versions and T-heidari; resolve T-heidari/Dolci near overlap. |
| Trainer and smokes | Build `sft.train`, `sft.modal_app`, template/mask integration and capability functions, then the relevant tiny-model engineering smokes. No measured training in this plan session. DGX use needs its own ADR. |
| Statistics and runner | Integrate seed-mean paired draws, all primary/secondary reporting, common-support sensitivities and calibration; implement/test Fieller before using a ratio. Before Stage 3, implement/pre-flight the factorial estimator and its decisions. |
| Future test versions | Predefine final-rendering exact/near audits against fit/development and across distinct originals, a score/label-blind exclusion policy and new digests. Existing C remains frozen. |
| Persistence / optional work | Owner archive backup/checksums remain open. Needham/SAD loaders and black-box paths are optional, not blockers of this endpoint; EXP-007/008 retain their registry entries. |

No additional owner design answer was needed to close R-E5. At that close-out the owner action was the already listed archive backup; subsequent R-F conflicts or R-G choices get their own concrete ADR/TODO items (R-F: ADR-0018).

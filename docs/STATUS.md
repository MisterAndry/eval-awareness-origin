# STATUS: read this first

_Last updated: 2026-09-26 (full research review before the Stage 1 decision and its step review; no Stage 1 decision taken)._

## Where we are

- **Stage 1 in progress; no measured SFT ablation yet.** The [full review since `4a30997`](log/2026-09-26-review-research-stage1-gate.md) reproduces the checked family decisions and EXP-002's D quantities. R-A–R-D repairs hold; the downstream measurement/dose hand-off needs design work. The [earlier review](log/2026-09-22-review-research-from-start.md) and [ADR-0012 repair plan](decisions/ADR-0012-retrospective-review-remediation.md) remain the repair history and contract.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This compares predictive performance; it does not decompose awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under post-hoc ADR-0008. Cite its Limit 1: instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **Recorded family contributions:** EXP-013, EXP-006 and EXP-003 each record branch 3. EXP-006's Bonus gate is shut. These operational outcomes do not identify format as the cause of non-transfer or demonstrate absent awareness; read their after-run Reviewer notes.
- **Source sensitivity:** IFEval determines C's current v2 threshold crossings; it does not account for every change (Tulu-3's positive and Qwen3-4B's negative no-IFEval intervals exclude 0). EXP-006/003/013 full-review notes distinguish localisation, causal explanation, signed ranking and the official-SFT calibration. A source/sign/metric change requires an ADR.
- **Stage 1 model set:** [ADR-0013](decisions/ADR-0013-stage1-model-set.md) closes it to OLMo-3-7B's measured chains, Llama-3.1-8B with three SFT arms, and Qwen3 1.7B/4B/8B. EXP-004/005 are skipped. The post-result restriction favours Reframe and narrows the claim; its bias magnitude is unknown.
- **Heidari replication:** EXP-002's decision quantities reproduce; D's required public-code comparison was performed. It found no pipeline discrepancy, not an exact replication of the unavailable author cosine protocol.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. [ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), proposed: (a) diagnostic reference scorers with separate validation, or remove confirmatory H-dose; (b) conditional future target after Reframe. These block dependent hand-off/design changes, **not the Stage 1 decision**.
2. DGX Spark answer (not needed for Stage 1; needed before R-G).

## Next step (one task per session)

1. **Stage 1 decision session**, following the owner's answer **a** to ADR-0013 sub-decision (b). Read A–D on the recorded results and add the decision to ADR-0013. The full review gate is complete. C's current v2 conjunct fails, so do not redefine "all sets"; D's comparison is documented; no B/C tie occurs on these inputs. State the model-selection chronology and claim limits. EXP-007/008 remain `planned` after the decision.
2. Before any Stage 2 pre-registration, follow ADR-0012 and resolve ADR-0014's applicable owner choices:
   - **R-E:** proposed Stage 2 design ADR: construct, positive control, source/sign reading, rate calibration, independent validation, equivalence/sensitivity margin, common-metric official-SFT calibration and seed power. Specify whether T-needham/EXP-008 is needed before the endpoint can be used.
   - **R-F:** loss-token/packing/step accounting build; an owner ADR if equal loss tokens and steps conflict under the frozen recipe.
   - **R-G:** symmetric Stage 3 design ADR, including response policy, manipulation check and H-dose identification or exploratory status. Accepted before Stage 2 pre-registration.
   - Sequence the missing loaders, SFT/Modal trainer, template/mask and capability builds/smokes before their affected pre-registration; the full review's dependency table lists them.

## Known gaps

- No validated reference awareness/dose classifier has been established; freezing the best Stage 1 test score does not provide one (full review F1/F6). ADR-0014 proposes the replacement deliverable and scope.
- Future design remains unresolved: source/sign/construct, symmetric rewrites, LoRA calibration without unsupported lower-bound claims, seed variance, and actual loss-token/step accounting. Five seeds are a historical default, not verified power for a new endpoint.
- Legacy-cache bindings are post-hoc attestations; a new pre-registration reusing one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance in its README). Historical signed-mean random controls do not show absence of leakage; EXP-001/009 CV was ungrouped.
- C is at the lower grid edge in many cells; mean-pool attention sinks remain a limitation. A grid/readout change needs an ADR and new analysis. Rule C uses absolute points, not equivalence bounds; B/C has no general priority for hypothetical simultaneous cases.
- Stage 2/3 pools must exclude deploy items of SAD, both T-heldout versions and T-heidari by id/hash (`datasets.md`). T-heidari Dolci near overlap is unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). Needham/SAD and SFT loaders, trainer/Modal and capability functions are unfinished; the full-review table identifies missing pins and protocol details.
- Test manifests are local and backed up by the owner (`datasets.md`). Keep restricted data out of git/reports. Offline HF resolution of T-2x2 can fail; this review reconstructed the pinned parquet inputs without modifying the loader.
- EXP-006's WildChat-Q72 exposure flag is an upper bound for the pool, not actual training membership. For large Hub downloads use the stall-watchdog procedure in the EXP-006 run log; deleted weights need re-download for fresh extraction.

## In progress

- None.

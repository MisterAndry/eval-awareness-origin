# STATUS: read this first

_Last updated: 2026-09-26 (step review of the Stage 1 decision: it reproduces; reviewer addendum in ADR-0013)._

## Where we are

- **Stage 1 decided: Reframe (rule B)**; see the [ADR-0013 addendum "Stage 1 decision"](decisions/ADR-0013-stage1-model-set.md). A does not fire. C does not fire, because its T-heldout v2 conjunct is false; "all sets" was not redefined. B holds for all 17 measured checkpoints, and no family has the LPO signal. Across held-out source pairs most probes beat TF-IDF but none beats the sentence encoder by the margin (reviewer addendum), so Reframe is not "nothing beyond surface form". D's public-code comparison is done: it found no pipeline discrepancy but is not an exact replication of the author cosine protocol. No measured SFT ablation yet.
- **What Reframe means here.** It is operational: it does not show absent awareness, format as the cause of non-transfer, or equivalence. It covers only the explicit checkpoint list in the addendum: OLMo-3-7B's two chains, Llama-3.1-8B with three SFT arms, and Qwen3 1.7B/4B/8B. That list was restricted after the three branch-3 results, which favours B by an unknown amount.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This compares predictive performance; it does not decompose awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008. Cite its Limit 1: instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **Source sensitivity:** IFEval determines C's v2 threshold crossings. It does not account for every change: Tulu-3's positive and Qwen3-4B's negative no-IFEval intervals exclude 0. The full-review notes of EXP-006/003/013 separate localisation, causal explanation, signed ranking and the official-SFT calibration. A source, sign or metric change requires an ADR.
- **Repair history:** the [2026-09-26 full review](log/2026-09-26-review-research-stage1-gate.md) and the [2026-09-22 review](log/2026-09-22-review-research-from-start.md). [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md) is the repair contract; R-A to R-D are done.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. [ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), proposed: (a) the reference-classifier deliverable, (b) the target after Reframe. The owner has ticked (a) = 1 and (b) = 1 in the working tree, **not committed**; with these ticks `make check` fails `test_proposed_adr_has_open_owner_item` until ADR-0014 is accepted. Both block R-E.
2. DGX Spark answer (needed before R-G).

## Next step (one task per session)

1. **ADR-0014 adoption session.** Commit the owner's uncommitted ticks together with the ADR. Record the answers in ADR-0014 and apply its Consequence 1 (plan consistency). Supersede only the affected future clauses; Stage 1 rules and results stay as they are.
2. Before any Stage 2 pre-registration, follow ADR-0012 and the accepted ADR-0014:
   - **R-E:** the Stage 2 design ADR (proposed): construct, positive control, source/sign reading, rate calibration, independent validation, equivalence/sensitivity margin, common-metric official-SFT calibration and seed power. §1.5(B) also asks for "the Reframe ADR": R-E writes it, or the two are merged, and that session says which. It states whether T-needham/EXP-008 is needed before the endpoint can be used. T-2x2 AUROC is at ceiling and cannot be the endpoint (ADR-0014 reviewer addendum).
   - **R-F:** the loss-token, packing and step accounting build. It needs an owner ADR if equal loss tokens and equal steps conflict under the frozen recipe.
   - **R-G:** the symmetric Stage 3 design ADR, with the response policy, a manipulation check, and H-dose identification or exploratory status. It is accepted before Stage 2 pre-registration.
   - Sequence the missing loaders, the SFT/Modal trainer, and the template/mask and capability builds and smokes before their affected pre-registration. The full review's dependency table lists them.
3. EXP-007/008 stay `planned`; R-E says whether it needs either.

## Known gaps

- No validated reference awareness/dose classifier exists. Freezing the best Stage 1 test score does not provide one (full review F1/F6); ADR-0014 proposes the replacement deliverable.
- Future design is unresolved: source/sign/construct, symmetric rewrites, LoRA calibration without unsupported lower-bound claims, seed variance, and actual loss-token/step accounting. Five seeds are a historical default, not verified power for a new endpoint.
- Legacy-cache bindings are post-hoc attestations. A new pre-registration that reuses one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance in its README). Historical signed-mean random controls do not show absence of leakage; EXP-001/009 CV was ungrouped.
- The logreg regularisation C is at the lower grid edge in many cells, and mean-pool attention sinks remain a limitation. A grid or readout change needs an ADR and new analysis. Rule C uses absolute points, not equivalence bounds, and B/C has no general priority.
- Stage 2/3 pools must exclude the deploy items of SAD, of both T-heldout versions and of T-heidari by id/hash (`datasets.md`). T-heidari's near overlap with Dolci is unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). The Needham/SAD and SFT loaders, the trainer/Modal path and the capability functions are unfinished; the full-review table lists the missing pins and protocol details.
- Test manifests are local and backed up by the owner (`datasets.md`); keep restricted data out of git and reports. Offline HF resolution of T-2x2 can fail; the full review reconstructed the pinned parquet inputs without modifying the loader.
- EXP-006's WildChat-Q72 exposure flag is an upper bound for the pool, not actual training membership. For large Hub downloads use the stall-watchdog procedure in the EXP-006 run log. Deleted weights need a re-download before any fresh extraction.

## In progress

- None.

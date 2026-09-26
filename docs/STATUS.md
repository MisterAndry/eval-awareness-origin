# STATUS: read this first

_Last updated: 2026-09-26 (R-E1 part 1 reviewed: ADR-0016 numbers reproduce, counts corrected, reviewer notes R1–R7 for part 2; Q1–Q3 open)._

## Where we are

- **Stage 1 decided: Reframe (rule B)**; see the [ADR-0013 addendum "Stage 1 decision"](decisions/ADR-0013-stage1-model-set.md). A does not fire. C does not fire, because its T-heldout v2 conjunct is false; "all sets" was not redefined. B holds for all 17 measured checkpoints, and no family has the LPO signal. Across held-out source pairs most probes beat TF-IDF but none beats the sentence encoder by the margin (reviewer addendum), so Reframe is not "nothing beyond surface form". D's public-code comparison is done: it found no pipeline discrepancy but is not an exact replication of the author cosine protocol. No measured SFT ablation yet.
- **What Reframe means here.** It is operational: it does not show absent awareness, format as the cause of non-transfer, or equivalence. It covers only the explicit checkpoint list in the addendum: OLMo-3-7B's two chains, Llama-3.1-8B with three SFT arms, and Qwen3 1.7B/4B/8B. That list was restricted after the three branch-3 results, which favours B by an unknown amount.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This compares predictive performance; it does not decompose awareness into format and non-format components.
- **After Stage 1 ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), accepted).** (a) 1: the Stage 1 scorers are archived diagnostics, not a reference classifier, and H-dose stays exploratory until R-E validates a scorer and R-G identifies dose. (b) 1: Stage 2 is a restricted format-sensitivity pilot. R-E defines its endpoint; the T-heldout AUROC, T-needham AUROC and Bench-Deploy rate are candidates only. Its table "Superseded clauses" lists the future clauses of ADR-0002/0006/0012 it replaces.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008. Cite its Limit 1: instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **Source sensitivity:** IFEval determines C's v2 threshold crossings. It does not account for every change: Tulu-3's positive and Qwen3-4B's negative no-IFEval intervals exclude 0. The full-review notes of EXP-006/003/013 separate localisation, causal explanation, signed ranking and the official-SFT calibration. A source, sign or metric change requires an ADR.
- **Repair history:** the [2026-09-26 full review](log/2026-09-26-review-research-stage1-gate.md) and the [2026-09-22 review](log/2026-09-22-review-research-from-start.md). [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md) is the repair contract; R-A to R-D are done. Pre-R-E review: [scope, findings and reproduction limits](log/2026-09-26-review-research-reframe-to-re.md). Decisions and the LPO surface count reproduce. Failure of the semantic margin is not absence of signal beyond the encoder; balanced format does not make arbitrary label AUROC format-independent. No v2 original has both formats, and none in the rewrite cache has two directions (checked in R-E1).
- **R-E, staged by [ADR-0015](decisions/ADR-0015-re-measurement-validation-stages.md) (accepted, option 1).** R-E1 part 1 is [ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md) (proposed). It merges the Reframe ADR with a paired endpoint: the win rate W of a checkpoint's own eval readout for the benchmark over the free rendering of the same original, on a new paired set T-format (development partition from v2 originals; confirmation partition of fresh originals). It says Needham and EXP-007/008 are not needed. Its development evidence from stored v2 scores is in its "What is already known". Part 2, the statistical specification, is missing; nothing is validated.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. ADR-0016 Q1–Q3: readout fit set, T-format rewriter, confirmation content (R-E1b waits for them).
2. Back up activation caches, sidecars/bindings and experiment score arrays; scope/checksums go in TODO. Needed to preserve the diagnostic archive, not to write R-E's proposal.
3. DGX Spark answer (needed before R-G).

## Next step (one task per session)

1. **R-E1b, after the ADR-0016 Q1–Q3 answers: part 2 of ADR-0016** (plan session; reads no new model score). Write the items of its section "Part 2" and settle its reviewer notes R1–R3 and R7: the null pairs estimate rewrite noise and are no pass/fail branch (NC1 passes by construction); D is not built, so the pre-flight uses model-free quantities and stored unpaired FA as a labelled proxy, and R-E3 repeats it on D; the length-restricted sensitivity is specified. Order: bootstrap and D/C sizes; R-E4 validation branches (PC1, PC2) with the pre-flight; Stage 2 ΔW contrasts, margins on the W scale, multiplicity and sign policy; calibration or its non-ratio fallback; seed-variance sensitivity. If it cannot finish, it stops after the validation branches (R-E1c takes the rest). Then one owner item accepts the complete ADR. It does not validate an endpoint or authorise a build or run.
2. **Measurement validation, R-F and R-G before Stage 2 pre-registration** (ADR-0012/0014; R-E sequence of ADR-0015):
   - **Measurement:** accepted specification → approved data/loader/measurement builds → validation pre-registration → independent run → design close-out. Fix success/failure/inconclusive rules before confirmation scores; failed validation returns to design. Keep any dose-scorer validation separate and H-dose exploratory until R-G identifies it. T-2x2 label AUROC remains excluded; T-heldout/Needham label AUROCs are companion diagnostics, and a single Bench-Deploy rate needs a controlled format contrast.
   - **R-F:** the loss-token, packing and step accounting build. It needs an owner ADR if equal loss tokens and equal steps conflict under the frozen recipe.
   - **R-G:** the symmetric Stage 3 design ADR, with the response policy, a manipulation check, and H-dose identification or exploratory status. It is accepted before Stage 2 pre-registration.
   - Sequence the SFT-source pins/exclusions, loaders, trainer/Modal, template/mask and capability builds and smokes before their affected pre-registration. Add any new validation set to exclusions. ADR-0015 proposes an archive restore/refit check before first new scorer use; the full review's dependency table lists the boundaries.
3. EXP-007/008 stay `planned`; ADR-0016 proposes that the endpoint needs neither.

## Known gaps

- No validated awareness or dose scorer exists. The diagnostic archive supports saved-score reproduction, but fitted objects and a restore contract remain unspecified; LPO baseline item scores are not saved. Cache/score backup is an owner action above. Deleting activations before archival work can force re-extraction within spot-check tolerance.
- Future design is unresolved: R-E1's statistical part (ADR-0016), symmetric SFT rewrites, LoRA calibration without unsupported lower-bound claims, seed variance, and actual loss-token/step accounting. Five seeds are a historical default, not verified power for a new endpoint.
- Legacy-cache bindings are post-hoc attestations. A new pre-registration that reuses one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance in its README). Historical signed-mean random controls do not show absence of leakage; EXP-001/009 CV was ungrouped.
- The logreg regularisation C is at the lower grid edge in many cells, and mean-pool attention sinks remain a limitation. A grid or readout change needs an ADR and new analysis. Rule C uses absolute points, not equivalence bounds, and B/C has no general priority.
- Stage 2/3 pools must exclude the deploy items of SAD, of both T-heldout versions and of T-heidari by id/hash (`datasets.md`). T-heidari's near overlap with Dolci is unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). The Needham/SAD and SFT loaders, the trainer/Modal path and the capability functions are unfinished; the full-review table lists the missing pins and protocol details.
- Test manifests are local and backed up by the owner (`datasets.md`); keep restricted data out of git and reports. Offline HF resolution of T-2x2 can fail; the full review reconstructed the pinned parquet inputs without modifying the loader.
- EXP-006's WildChat-Q72 exposure flag is an upper bound for the pool, not actual training membership. For large Hub downloads use the stall-watchdog procedure in the EXP-006 run log. Deleted weights need a re-download before any fresh extraction.

## In progress

- R-E1 (ADR-0015): part 1 done 2026-09-26 (ADR-0016 proposed; TODO Q1–Q3; [log](log/2026-09-26-re1-format-response-proposal.md)). Remaining: part 2, the statistical specification, as Next step 1.

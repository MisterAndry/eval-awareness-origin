# STATUS: read this first

_Last updated: 2026-09-26 (step review of the ADR-0014 adoption: consistent; two stale method texts fixed; full review due before R-E)._

## Where we are

- **Stage 1 decided: Reframe (rule B)**; see the [ADR-0013 addendum "Stage 1 decision"](decisions/ADR-0013-stage1-model-set.md). A does not fire. C does not fire, because its T-heldout v2 conjunct is false; "all sets" was not redefined. B holds for all 17 measured checkpoints, and no family has the LPO signal. Across held-out source pairs most probes beat TF-IDF but none beats the sentence encoder by the margin (reviewer addendum), so Reframe is not "nothing beyond surface form". D's public-code comparison is done: it found no pipeline discrepancy but is not an exact replication of the author cosine protocol. No measured SFT ablation yet.
- **What Reframe means here.** It is operational: it does not show absent awareness, format as the cause of non-transfer, or equivalence. It covers only the explicit checkpoint list in the addendum: OLMo-3-7B's two chains, Llama-3.1-8B with three SFT arms, and Qwen3 1.7B/4B/8B. That list was restricted after the three branch-3 results, which favours B by an unknown amount.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This compares predictive performance; it does not decompose awareness into format and non-format components.
- **After Stage 1 ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), accepted).** (a) 1: the Stage 1 scorers are archived diagnostics, not a reference classifier, and H-dose stays exploratory until R-E validates a scorer and R-G identifies dose. (b) 1: Stage 2 is a restricted format-sensitivity pilot. R-E defines its endpoint; the T-heldout AUROC, T-needham AUROC and Bench-Deploy rate are candidates only. Its table "Superseded clauses" lists the future clauses of ADR-0002/0006/0012 it replaces.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008. Cite its Limit 1: instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **Source sensitivity:** IFEval determines C's v2 threshold crossings. It does not account for every change: Tulu-3's positive and Qwen3-4B's negative no-IFEval intervals exclude 0. The full-review notes of EXP-006/003/013 separate localisation, causal explanation, signed ranking and the official-SFT calibration. A source, sign or metric change requires an ADR.
- **Repair history:** the [2026-09-26 full review](log/2026-09-26-review-research-stage1-gate.md) and the [2026-09-22 review](log/2026-09-22-review-research-from-start.md). [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md) is the repair contract; R-A to R-D are done.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer (needed before R-G).

## Next step (one task per session)

1. **Full research review before R-E** (Stage gate of the review skill §6; scope `9710acb..HEAD` and R-E's prerequisites; Codex). The owner decides whether to run it; if skipped, R-E is step 1.
2. **R-E**, then R-F and R-G, before any Stage 2 pre-registration (ADR-0012, ADR-0014):
   - **R-E:** the Stage 2 design ADR (proposed): construct, positive control, source/sign reading, rate calibration, independent validation, equivalence/sensitivity margin, common-metric official-SFT calibration and seed power. §1.5(B) also asks for "the Reframe ADR": R-E writes it, or the two are merged, and that session says which. It states whether T-needham/EXP-008 is needed before the endpoint can be used. T-2x2 AUROC is at ceiling and cannot be the endpoint (ADR-0014 reviewer addendum). Under ADR-0014 (a) 1 it also specifies any future scorer and its validation; under (b) 1 its target is a format response with headroom and positive controls. Reframe is not "nothing beyond surface form" (ADR-0013 reviewer addendum). T-heldout AUROC is blind to a format-only response (ADR-0014 reviewer addendum of the adoption review).
   - **R-F:** the loss-token, packing and step accounting build. It needs an owner ADR if equal loss tokens and equal steps conflict under the frozen recipe.
   - **R-G:** the symmetric Stage 3 design ADR, with the response policy, a manipulation check, and H-dose identification or exploratory status. It is accepted before Stage 2 pre-registration.
   - Sequence the missing loaders, the SFT/Modal trainer, and the template/mask and capability builds and smokes before their affected pre-registration. The full review's dependency table lists them.
3. EXP-007/008 stay `planned`; R-E says whether it needs either.

## Known gaps

- No validated awareness or dose scorer exists. The Stage 1 scorers are archived diagnostics (ADR-0014 (a) 1); nobody has yet specified which fitted objects, if any, must be serialised beyond configs, commits and caches. The caches (`artifacts/activations/`, 131 GB; no off-machine copy is recorded) are the archive's only exact input: deleting them turns a refit into a re-extraction within spot-check tolerance.
- Future design is unresolved: source/sign/construct, symmetric rewrites, LoRA calibration without unsupported lower-bound claims, seed variance, and actual loss-token/step accounting. Five seeds are a historical default, not verified power for a new endpoint.
- Legacy-cache bindings are post-hoc attestations. A new pre-registration that reuses one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance in its README). Historical signed-mean random controls do not show absence of leakage; EXP-001/009 CV was ungrouped.
- The logreg regularisation C is at the lower grid edge in many cells, and mean-pool attention sinks remain a limitation. A grid or readout change needs an ADR and new analysis. Rule C uses absolute points, not equivalence bounds, and B/C has no general priority.
- Stage 2/3 pools must exclude the deploy items of SAD, of both T-heldout versions and of T-heidari by id/hash (`datasets.md`). T-heidari's near overlap with Dolci is unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). The Needham/SAD and SFT loaders, the trainer/Modal path and the capability functions are unfinished; the full-review table lists the missing pins and protocol details.
- Test manifests are local and backed up by the owner (`datasets.md`); keep restricted data out of git and reports. Offline HF resolution of T-2x2 can fail; the full review reconstructed the pinned parquet inputs without modifying the loader.
- EXP-006's WildChat-Q72 exposure flag is an upper bound for the pool, not actual training membership. For large Hub downloads use the stall-watchdog procedure in the EXP-006 run log. Deleted weights need a re-download before any fresh extraction.

## In progress

- None.

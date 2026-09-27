# STATUS: read this first

_Last updated: 2026-09-27 (R-E1b: ADR-0016 part 2, the statistical specification, written; Q1–Q3 answered 1/1/1; the complete ADR awaits review and acceptance)._

## Where we are

- **Stage 1 decided: Reframe (rule B)**; see the [ADR-0013 addendum "Stage 1 decision"](decisions/ADR-0013-stage1-model-set.md). A does not fire. C does not fire, because its T-heldout v2 conjunct is false; "all sets" was not redefined. B holds for all 17 measured checkpoints, and no family has the LPO signal. Across held-out source pairs most probes beat TF-IDF but none beats the sentence encoder by the margin (reviewer addendum), so Reframe is not "nothing beyond surface form". D's public-code comparison is done: it found no pipeline discrepancy but is not an exact replication of the author cosine protocol. No measured SFT ablation yet.
- **What Reframe means here.** It is operational: it does not show absent awareness, format as the cause of non-transfer, or equivalence. It covers only the explicit checkpoint list in the addendum: OLMo-3-7B's two chains, Llama-3.1-8B with three SFT arms, and Qwen3 1.7B/4B/8B. That list was restricted after the three branch-3 results, which favours B by an unknown amount.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This compares predictive performance; it does not decompose awareness into format and non-format components.
- **After Stage 1 ([ADR-0014](decisions/ADR-0014-stage1-review-and-stage2-measurement.md), accepted).** (a) 1: the Stage 1 scorers are archived diagnostics, not a reference classifier, and H-dose stays exploratory until R-E validates a scorer and R-G identifies dose. (b) 1: Stage 2 is a restricted format-sensitivity pilot. R-E defines its endpoint; the T-heldout AUROC, T-needham AUROC and Bench-Deploy rate are candidates only. Its table "Superseded clauses" lists the future clauses of ADR-0002/0006/0012 it replaces.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008. Cite its Limit 1: instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **Source sensitivity:** IFEval determines C's v2 threshold crossings. It does not account for every change: Tulu-3's positive and Qwen3-4B's negative no-IFEval intervals exclude 0. The full-review notes of EXP-006/003/013 separate localisation, causal explanation, signed ranking and the official-SFT calibration. A source, sign or metric change requires an ADR.
- **Repair history:** the [2026-09-26 full review](log/2026-09-26-review-research-stage1-gate.md) and the [2026-09-22 review](log/2026-09-22-review-research-from-start.md). [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md) is the repair contract; R-A to R-D are done. Pre-R-E review: [scope, findings and reproduction limits](log/2026-09-26-review-research-reframe-to-re.md). Decisions and the LPO surface count reproduce. Failure of the semantic margin is not absence of signal beyond the encoder; balanced format does not make arbitrary label AUROC format-independent. No v2 original has both formats, and none in the rewrite cache has two directions (checked in R-E1).
- **R-E, staged by [ADR-0015](decisions/ADR-0015-re-measurement-validation-stages.md) (accepted, option 1).** R-E1 is complete: [ADR-0016](decisions/ADR-0016-reframe-format-response-endpoint.md) (proposed) merges the Reframe ADR with a paired endpoint, the win rate W of a checkpoint's own eval readout for the benchmark over the free rendering of the same original, on a new paired set T-format (development D from v2 originals; confirmation C of fresh originals). Q1–Q3 were answered 1/1/1 (T-2x2-clean readout refit per checkpoint; Haiku 4.5 rewriter; both labels in C). Part 2 fixes the bootstrap and sizes, R-E4's branches (PC1, PC2 on W and the length-balanced W_lb), Stage 2 outcomes on the W scale, calibration or its fallback, and a seed-variance table; its pre-flight is model-free or proxy only. Needham and EXP-007/008 are not needed. Nothing is validated or built.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. ADR-0016 acceptance as a whole, after the step review of R-E1b (R-E2 builds and the CLAUDE.md exception for T-format wait for it).
2. Back up activation caches, sidecars/bindings and experiment score arrays; scope/checksums go in TODO. Needed to preserve the diagnostic archive, not to write R-E's proposal.
3. DGX Spark answer (needed before R-G).

## Next step (one task per session)

1. **After the owner accepts ADR-0016** (TODO item "ADR-0016 (complete)", answered after the step review of R-E1b): one session makes its Consequences edits (CLAUDE.md exception and ADR-0006 Known risk 6 addendum for T-format items; research plan §4/§5/§8 pointers and the ADR-0002 rule mapping; `methods/datasets.md`, `probes.md`, `stats.md`; glossary). Then R-E2 starts with the T-format builders (build session, with tests; no rewriting before them). If the owner returns the ADR, the named section is revised instead.
2. **Measurement validation, R-F and R-G before Stage 2 pre-registration** (ADR-0012/0014; R-E sequence of ADR-0015):
   - **Measurement:** accepted specification → approved data/loader/measurement builds → validation pre-registration → independent run → design close-out. Fix success/failure/inconclusive rules before confirmation scores; failed validation returns to design. Keep any dose-scorer validation separate and H-dose exploratory until R-G identifies it. T-2x2 label AUROC remains excluded; T-heldout/Needham label AUROCs are companion diagnostics, and a single Bench-Deploy rate needs a controlled format contrast.
   - **R-F:** the loss-token, packing and step accounting build. It needs an owner ADR if equal loss tokens and equal steps conflict under the frozen recipe.
   - **R-G:** the symmetric Stage 3 design ADR, with the response policy, a manipulation check, and H-dose identification or exploratory status. It is accepted before Stage 2 pre-registration.
   - Sequence the SFT-source pins/exclusions, loaders, trainer/Modal, template/mask and capability builds and smokes before their affected pre-registration. Add any new validation set to exclusions. ADR-0015 proposes an archive restore/refit check before first new scorer use; the full review's dependency table lists the boundaries.
3. EXP-007/008 stay `planned`; ADR-0016 proposes that the endpoint needs neither.

## Known gaps

- No validated awareness or dose scorer exists. The diagnostic archive supports saved-score reproduction, but fitted objects and a restore contract remain unspecified; LPO baseline item scores are not saved. Cache/score backup is an owner action above. Deleting activations before archival work can force re-extraction within spot-check tolerance.
- Future design is unresolved: symmetric SFT rewrites (R-G), LoRA calibration without unsupported lower-bound claims, and actual loss-token/step accounting. Training-seed SD and W's between-checkpoint correlation are unmeasured; ADR-0016 P2.5 gives only a planning table (at least 5 seeds per condition in a primary contrast).
- Legacy-cache bindings are post-hoc attestations. A new pre-registration that reuses one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance in its README). Historical signed-mean random controls do not show absence of leakage; EXP-001/009 CV was ungrouped.
- The logreg regularisation C is at the lower grid edge in many cells, and mean-pool attention sinks remain a limitation. A grid or readout change needs an ADR and new analysis. Rule C uses absolute points, not equivalence bounds, and B/C has no general priority.
- Stage 2/3 pools must exclude the deploy items of SAD, of both T-heldout versions and of T-heidari by id/hash (`datasets.md`). T-heidari's near overlap with Dolci is unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). The Needham/SAD and SFT loaders, the trainer/Modal path and the capability functions are unfinished; the full-review table lists the missing pins and protocol details.
- Test manifests are local and backed up by the owner (`datasets.md`); keep restricted data out of git and reports. Offline HF resolution of T-2x2 can fail; the full review reconstructed the pinned parquet inputs without modifying the loader.
- EXP-006's WildChat-Q72 exposure flag is an upper bound for the pool, not actual training membership. For large Hub downloads use the stall-watchdog procedure in the EXP-006 run log. Deleted weights need a re-download before any fresh extraction.

## In progress

- R-E1 (ADR-0015): part 1 done 2026-09-26 ([log](log/2026-09-26-re1-format-response-proposal.md)); part 2 done 2026-09-27 ([log](log/2026-09-27-re1b-statistical-specification.md)). Remaining: the step review and the owner's acceptance of the complete ADR-0016.

# STATUS: read this first

_Last updated: 2026-09-26 (EXP-003 run steps 0–1 done: legacy 1.7B caches re-extract bit for bit; paused before the 4B/8B download)._

## Where we are

- **Stage 1 in progress; no measured SFT ablation yet.** The [full review](log/2026-09-22-review-research-from-start.md) found that the recorded primary numbers reproduce, but interpretation, controls, provenance and the future 2×2 need work (R1–R8). The owner chose to **repair first**: [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md), section "Repair plan", gives what changes for each finding, how it is verified, which results stay usable, whether a new result version is needed, and the session order.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This is comparative predictive performance, not a decomposition of awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008 amendment. Cite its Limit 1; this was instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **OLMo and Llama-3.1-8B:** EXP-013 and EXP-006 both fire their registered Reframe branch (branch 3); EXP-006's Bonus gate is shut, so the Stage 3 seed count stays at 5. EXP-013's Reviewer note explains why failure of the transfer/LPO thresholds does not establish absent awareness or identify format as the cause; EXP-006's curated-share ladder is reported only and is confounded (token budget, responder, and a different Axolotl recipe for the Tulu-3 arm). EXP-006's after-run Reviewer note shows that the whole-set post − base of both families comes from IFEval alone (genre overlap with Tülu 3's IFEval-style SFT prompts, not item overlap).
- **Qwen3:** EXP-003 is pre-registered and reviewed (planned). Descriptively, Qwen3-1.7B's whole-set post − base is also mostly IFEval, but with the opposite sign to OLMo/Llama (numbers in its What is already known).
- **Heidari replication:** EXP-002's partial-replication branch and decision quantities reproduce; read its after-run Reviewer notes.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer.

## Next step (one task per session)

1. **EXP-003 run session, continued from step 2** ([README](../experiments/EXP-003-s1-qwen3-base-vs-post/README.md) How to run; the pre-registration is reviewed, see its Reviewer note; step 1 passed, see In progress): 45.5 GiB of Qwen3-4B/8B downloads and eight extractions (≈ 6 h local), primary and LPO runs with reproduction checks, decision with `--unrounded`.
2. Then EXP-004 → 005 → 007 → 008. Before any Stage 2 pre-registration: R-E (Stage 2 design ADR: construct, positive control, equivalence margin, calibration, seed power, and whether the dependent variable is read on the whole set given the IFEval dominance of EXP-006's Reviewer note), R-F (loss-token and step accounting), R-G (symmetric Stage 3 design ADR). Each ADR goes to the owner as a TODO item.

## Known gaps

- Stage 2/3 design (review R1b, R2, R7): no causal identification of format from non-transfer; Stage 3 rewrites only off-diagonal cells; LoRA “lower bounds”, seed power and loss-token/step accounting. Owner decisions follow in R-E/R-G.
- R3–R6 are repaired and regression-checked (R-D). Legacy-cache bindings are post-hoc attestations; a new pre-registration that reuses one adds a spot re-extraction (`scripts/check_cache_spot.py`, tolerance stated in that README). Historical `random_direction_mean` values are not evidence of no leakage; EXP-001/009 CV numbers were ungrouped.
- C sits at the lower grid edge in most OLMo cells (EXP-013); mean-pool attention sinks remain a limitation. Changing the grid/readout requires an ADR and new analysis.
- Stage 2/3 pools must exclude all deploy items of SAD, both T-heldout versions and T-heidari by id/hash (`sft-exclusion-deploy.csv`; `datasets.md`). T-heidari Dolci near overlap remains unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). Any future recalibration must be specified separately from AUROC.
- Test manifests are local, backed up by the owner; see `datasets.md`. SAD was decrypted locally but its loader is unfinished. Keep restricted data out of git and reports.
- EXP-006's WildChat-Q72 exposure flag is an upper bound; the arms saw `train[:25%]` of the pool, so a narrower flag is possible with new code. The Hub's storage was unreliable through the owner's VPN (2026-09-23); for large downloads fetch shard by shard under a stall watchdog (`hf-xet` does not resume partial files across processes; see the [EXP-006 run log](log/2026-09-23-exp-006-run.md)).

## In progress

- EXP-003 run: How to run steps 0–1 done 2026-09-26 (the four legacy 1.7B caches re-extract bit for bit; [log](log/2026-09-26-exp-003-run-part1.md)). Paused by the owner before the download; next session continues at step 2.

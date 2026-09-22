# STATUS: read this first

_Last updated: 2026-09-22 (R-B done and reviewed: oriented random-direction null, grouped inner CV, cosine eligibility, unrounded decision inputs; next R-C)._

## Where we are

- **Stage 1 in progress; no measured SFT ablation yet.** The [full review](log/2026-09-22-review-research-from-start.md) found that the recorded primary numbers reproduce, but interpretation, controls, provenance and the future 2×2 need work (R1–R8). The owner chose to **repair first**: [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md), section "Repair plan", gives what changes for each finding, how it is verified, which results stay usable, whether a new result version is needed, and the session order.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This is comparative predictive performance, not a decomposition of awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008 amendment. Cite its Limit 1; this was instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **OLMo:** EXP-013 retains its registered Reframe branch. Its Reviewer note explains why failure of the transfer/LPO thresholds does not establish absent awareness or identify format as the cause.
- **Heidari replication:** EXP-002's partial-replication branch and decision quantities reproduce; read its after-run Reviewer notes.
- **EXP-006** is pre-registered under ADR-0011 and waits for repair sessions R-C and R-D (R-A done, [log](log/2026-09-22-r-a-claims-wording.md); R-B done and reviewed, [log](log/2026-09-22-r-b-measurement-controls.md): its new fields are reported, not decision-bearing, for EXP-006). Hub access to all four `nyu-dice-lab` repos and the base model works (HTTP 200, 2026-09-22). No arm has been scored.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. DGX Spark answer. (The T-heldout manifest backup comparison is done: the owner wrote "same"; see TODO.)

## Next step (one task per session)

1. **R-C** (build: R5 exact input fingerprints, cache identity validation, legacy bindings).
2. **R-D** (regression on EXP-012/013 stored caches, zero differences in old fields, then the pre-run code note in the EXP-006 README; the R-B log lists what R-D also checks and what the note names).
3. Then the EXP-006 run session as registered, then EXP-003 → 004 → 005 → 007 → 008. Before any Stage 2 pre-registration: R-E (Stage 2 design ADR: construct, positive control, equivalence margin, calibration, seed power), R-F (loss-token and step accounting), R-G (symmetric Stage 3 design ADR). Each ADR goes to the owner as a TODO item.

## Known gaps

- Stage 2/3 design (review R1b, R2, R7): no causal identification of format from non-transfer; Stage 3 rewrites only off-diagonal cells; LoRA “lower bounds”, seed power and loss-token/step accounting. Owner decisions follow in R-E/R-G.
- Measurement code (R5) until R-C: manifest digests omit exact text/metadata; cache readers do not validate all inputs. R3/R4/R6 are repaired in code (R-B) but not yet regression-checked on stored caches (R-D). Historical `random_direction_mean` values are not evidence of no leakage; EXP-001/009 CV numbers were ungrouped.
- C sits at the lower grid edge in most OLMo cells (EXP-013); mean-pool attention sinks remain a limitation. Changing the grid/readout requires an ADR and new analysis.
- Stage 2/3 pools must exclude all deploy items of SAD, both T-heldout versions and T-heidari by id/hash (`sft-exclusion-deploy.csv`; `datasets.md`). T-heidari Dolci near overlap remains unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). Any future recalibration must be specified separately from AUROC.
- Test manifests are local, backed up by the owner; see `datasets.md`. SAD was decrypted locally but its loader is unfinished. Keep restricted data out of git and reports.
- EXP-006's downloads and disk sequencing are recorded in its README and `docs/methods/compute.md`; read them before extraction.

## In progress

- None.

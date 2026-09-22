# STATUS: read this first

_Last updated: 2026-09-22 (ADR-0012 accepted, option 1: repairs first; repair plan R-A to R-G written)._

## Where we are

- **Stage 1 in progress; no measured SFT ablation yet.** The [full review](log/2026-09-22-review-research-from-start.md) found that the recorded primary numbers reproduce, but interpretation, controls, provenance and the future 2×2 need work (R1–R8). The owner chose to **repair first**: [ADR-0012](decisions/ADR-0012-retrospective-review-remediation.md), section "Repair plan", gives what changes for each finding, how it is verified, which results stay usable, whether a new result version is needed, and the session order.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This is comparative predictive performance, not a decomposition of awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008 amendment. Cite its Limit 1; this was instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **OLMo:** EXP-013 retains its registered Reframe branch. Its Reviewer note explains why failure of the transfer/LPO thresholds does not establish absent awareness or identify format as the cause.
- **Heidari replication:** EXP-002's partial-replication branch and decision quantities reproduce; read its after-run Reviewer notes.
- **EXP-006** is pre-registered under ADR-0011 and waits for repair sessions R-A to R-D. Hub access to all four `nyu-dice-lab` repos and the base model works (HTTP 200, 2026-09-22). No arm has been scored.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **Backup comparison of the T-heldout manifests** (an action, needed before session R-C pins exact fingerprints). R-A and R-B do not wait for it.
2. DGX Spark answer.

## Next step (one task per session)

1. **R-A** (docs only, ADR-0012 R1a + R8): narrow the research plan's §0, §1.5(B) and §5.4 wording, the glossary "residual", the `methods/probes.md` interpretation and the closing paragraph of `literature.md`. The numeric tokens of the rule sections must stay identical (record the empty diff in the log).
2. **R-B** (build: R3 oriented random-direction null, R4 grouped inner CV, R6 cosine eligibility and `--out`, unrounded decision inputs), then **R-C** (build: R5 exact input fingerprints, cache identity validation, legacy bindings), then **R-D** (regression on EXP-012/013 stored caches, zero differences, then the pre-run code note in the EXP-006 README).
3. Then the EXP-006 run session as registered, then EXP-003 → 004 → 005 → 007 → 008. Before any Stage 2 pre-registration: R-E (Stage 2 design ADR: construct, positive control, equivalence margin, calibration, seed power), R-F (loss-token and step accounting), R-G (symmetric Stage 3 design ADR). Each ADR goes to the owner as a TODO item.

## Known gaps

- Stage 2/3 design (review R1b, R2, R7): no causal identification of format from non-transfer; Stage 3 rewrites only off-diagonal cells; LoRA “lower bounds”, seed power and loss-token/step accounting. Owner decisions follow in R-E/R-G.
- Measurement code (R3–R6) until R-B/R-C: the signed random-direction mean hides separation; early in-distribution CV omitted groups; manifest digests omit exact text/metadata; cache readers do not validate all inputs; all-pair cosine crashes across widths. Current cross-set CV is grouped, and inspected caches/primary scores agree.
- C sits at the lower grid edge in most OLMo cells (EXP-013); mean-pool attention sinks remain a limitation. Changing the grid/readout requires an ADR and new analysis.
- Stage 2/3 pools must exclude all deploy items of SAD, both T-heldout versions and T-heidari by id/hash (`sft-exclusion-deploy.csv`; `datasets.md`). T-heidari Dolci near overlap remains unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). Any future recalibration must be specified separately from AUROC.
- Test manifests are local, backed up by the owner; see `datasets.md`. SAD was decrypted locally but its loader is unfinished. Keep restricted data out of git and reports.
- EXP-006's downloads and disk sequencing are recorded in its README and `docs/methods/compute.md`; read them before extraction.

## In progress

- None.

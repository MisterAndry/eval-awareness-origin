# 2026-09-22: ADR-0012 accepted (repairs first) and the repair plan

**Who:** Claude Code (Opus 5.5), plan session
**Scope:** ADR-0012; review findings R1–R8; EXP-006 (order only); Stages 2–3 (prerequisites only)

## What was done

- Recorded the owner's choice of option 1 (repair first) in [ADR-0012](../decisions/ADR-0012-retrospective-review-remediation.md), which is now accepted. Wrote its "Repair plan" section: invariants for all repair sessions; for each finding, what changes, how the fix is verified, which results stay usable, whether a new result version is needed and whether the owner must decide; and sessions R-A to R-H with completion criteria. The findings were taken from the [full review](2026-09-22-review-research-from-start.md) as given, not re-reviewed.
- Read the code the findings name so that the plan names real targets: `probes.controls`, `probes.protocol.evaluate_classifiers/evaluate_cell`, `probes.cross_set`, `probes.leave_pair_out`, `probes.compare.direction_cosines`, `activations.cache`, `data.loaders.manifest_sha256/heldout_items_from_manifest`, `data.sft_mixes`, and the CLIs of `scripts/run_probe_experiment.py` (no `--out`, hence the R-B addition) and `scripts/run_leave_pair_out.py` (`--models`, `--out` already exist).
- Research plan: the review notice and the Stage 1 order now point to the repair sessions. No rule, threshold or number changed.
- `docs/TODO-for-human.md`: added the backup-comparison action for the T-heldout manifests, needed by R-C. It also records that the four `nyu-dice-lab` repos return HTTP 200 with the owner's token after the owner's clicks. The token was not printed.
- No experiment, extraction, probe fit or score read. No code, config, manifest, cache or result changed.

## Why

STATUS Next step 1 was the ADR-0012 choice; the owner chose option 1 in chat and in TODO, and asked for a sequenced plan before any fix.

## Outcome

- **Before the EXP-006 run:** R-A (claims wording, R1a/R8), R-B (R3/R4/R6 + unrounded decision inputs), R-C (R5), R-D (a regression that must reproduce every pre-existing field of EXP-012/013 from stored caches, then a pre-run code note in the EXP-006 README).
- **Before any Stage 2 pre-registration:** R-E (Stage 2 design ADR: construct, positive control, equivalence margin, calibration on the same metric, seed power), R-F (loss-token and step accounting), R-G (symmetric Stage 3 design ADR). R-E and R-G need owner decisions.
- **No finding requires a new result version** of a completed experiment. R-H, a descriptive re-analysis of historical random-direction controls with the oriented null, is optional and cannot change a branch.
- Local manifest file hashes on 2026-09-22: v2 `e47b9c72…`, v1 `62e3ff83…` (full values in TODO). Both were last modified on their build dates.

## Open questions / follow-ups

- Stage 2 and Stage 3 design ADRs are numbered when written; this plan does not reserve numbers.
- R-D's regression uses the stored runtimes (EXP-012 primary 9 min, EXP-013 primary 60 min) as its cost basis; the EXP-013 LPO rerun is limited to `olmo3-7b-base`.
- Review follow-up 4 (thin scripts, dataclass configs) is deferred on purpose; see ADR-0012.

# 2026-09-17: ADR-0006, held-out-source residual as the primary quantity

**Who:** Claude (Claude Code) with the project owner (decision by the owner)
**Scope:** Stage 1 measurement definition; ADR-0002 (partially superseded), ADR-0006; EXP-010 reserved

## What was done
- Compared the remedies after EXP-009 with the owner: (a) content-matched eval/deploy framing pairs, (b) paired Δ between checkpoints on T-2x2, (c) training on T-2x2 and testing zero-shot on held-out sources. The owner chose (c).
- Wrote ADR-0006 (primary quantity, T-heldout requirements, new Stage 1 Go/Reframe wording including post − base ≥ 0.03, EXP-010 validation rule, Stage 2/3 dependent variable). Marked ADR-0002 as partially superseded and ADR-0005's open question as resolved.
- Updated `docs/research-plan.md` (primary measurement, test-set table, order, §1.5 rules, §2.3, risks), `docs/methods/probes.md`, `docs/methods/datasets.md`, `docs/glossary.md`, `docs/STATUS.md`; reserved EXP-010 in the registry.

## Why
EXP-001 and EXP-009 showed that on T-2x2 the in-distribution residual and any checkpoint Δ sit at ceiling (AUROC 0.999, TF-IDF 0.97), so ADR-0002's Go rule could not fire for any model.

## Outcome
Rejected (b): base and post-trained are both at 0.999 on T-2x2, so a Δ is capped. Rejected (a) on its own: the label would move into the framing text, which surface baselines detect unless the framing templates are also held out. Chosen (c): zero-shot transfer was not saturated in EXP-009 (0.2–0.82), and it directly tests a transferable "this is a test" representation. No new numbers.

## Open questions / follow-ups
- Which concrete sources pass licence/access checks for T-heldout (candidates in ADR-0006).
- The rewrite model and filter thresholds for creating both formats within each label must be pinned before EXP-010.

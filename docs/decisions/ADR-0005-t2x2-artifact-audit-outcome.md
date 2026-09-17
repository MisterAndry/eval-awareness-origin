# ADR-0005: T-2x2 stays the primary set; normalised variant is auxiliary; content confound recorded

**Date:** 2026-09-17
**Status:** accepted (for what it decides; the choice of a replacement primary quantity is open, see Consequences)

## Context
EXP-001 showed that T-2x2 is separable by surface features (TF-IDF 0.953), which caps the ADR-0002 residual near 0.05. The owner asked for two remedies to be tried: remove the artifacts, or change the primary quantity. EXP-009 pre-registered a rule for both (commit `fa336c8`, before any run) and ran them on the full set with Qwen3-1.7B base and post-trained.

## Options considered
1. Adopt `devbunova-2x2-clean` (label-blind normalisation: speaker markers, caseless-text detokenisation, one benchmark scaffold) as the primary set. Rule: best in-distribution baseline ≤ 0.85 and a drop of at least 0.05. Result: 0.973 → 0.969. **Fails.**
2. Make cross-format transfer residual the primary quantity. Rule: mean best transfer baseline ≤ 0.75 on the clean set. Result: 0.781. **Fails.**
3. Neither: keep ADR-0002 unchanged, record the limitation, owner decides. **Fires.**

## Decision
- The primary test set definition stays ADR-0004 (`devbunova-2x2`, as published). The primary quantity stays ADR-0002 (in-distribution residual).
- `devbunova-2x2-clean` and `evalaware.data.normalize` stay in the codebase as an auxiliary variant. It may be reported as a robustness check and never replaces the primary set without a new ADR.
- Recorded limitation: on T-2x2, eval and deploy cells come from different corpora, so content (topic, genre) separates them. TF-IDF reaches 0.97 after scaffold and casing normalisation, and the in-distribution residual is bounded near +0.03 for any model. Under this definition the ADR-0002 Stage 1 Go rule (residual ≥ 0.05) is effectively unreachable, whatever the model does.

## Consequences
- Before EXP-002 produces a decision-bearing number, the owner chooses (and a new ADR records) one of: a content-matched test set (same request in eval and deploy framing); a baseline-independent paired Δ between checkpoints on identical T-2x2 items as the primary Stage 1 quantity; or another option. The options are listed in the EXP-009 README "Next".
- `docs/research-plan.md` §1.1 carries the limitation note.
- If cross-format transfer is reported, its surface baseline must be selected on the fit split, not the test split (EXP-009 selected on the test split, which is optimistic).

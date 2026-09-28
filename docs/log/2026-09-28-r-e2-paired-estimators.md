# 2026-09-28: R-E2 paired estimators and controls

**Who:** Codex (GPT-6, default effort)
**Scope:** R-E2 estimator build, ADR-0016 P2.1–P2.3 and A1

## What was done

- Added the registered parameter config and `stats.paired_format`: W, W_lb, per-label/source and leave-one-source-out values and intervals, pooled FA, d_null, null controls, length slope beta, aligned pair-cluster bootstrap, D_len, Stage 2 intervals/outcomes and R-E4 branch classifier.
- Added `probes.format_readouts`: fit-set L0, PC1, L1 and L2 selection, label-blind ladder hash, oriented random directions, and fixed-readout application restricted to a common base.
- Added synthetic tests for ties, strictly increasing score transforms, monotone length scores, the N6 D_len fixture with at least 20 pairs in each half, N7's null split, the exact slope, outcome boundaries and readout controls. Updated `methods/probes.md`, `methods/stats.md` and `methods/datasets.md`.

## Why

This was STATUS Next step 1 after the pinned D/C manifest builds. It implements the estimators before any checkpoint score on C. The D directional nulls have arm A fixed to a v2 rendering; mixing them with symmetric pairs would change the rewrite-noise denominator and null interval interpretation.

## Outcome

- D uses symmetric null pairs for d_null, attenuation and null-W interval counts, as C does. Directional D pairs are separately reported for the selection diagnostic. The null bootstrap preserves both counts within source. This resolves N7 without reading a checkpoint score.
- Every W_lb estimate lists excluded source names, labels and in-band half counts. The pinned manifest's model-free omissions are eval/XSTest on D and eval/SimpleQA on C (`methods/datasets.md` §2.6); the W and W_lb source mixtures differ.
- N6's zero-D_len fixture has at least 20 pairs in both halves of each source. Tests cover equal half sizes and equal half win rates separately. No model on C or D was evaluated. `make check` passed; the next task is the separate archive refit check.

## Open questions / follow-ups

- R-E3 must pre-flight built D/C and A4 before C scoring. The length-flag wording in ADR-0016 reviewer N5 remains for Stage 2 pre-registration; `length_reading` reports only A1's necessary condition and flag.

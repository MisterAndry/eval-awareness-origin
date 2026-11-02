# ADR-0035: Signed corpus-origin ordering versus paired-format preference

**Date:** 2026-11-02
**Status:** accepted (bounded coordinator choice under owner autonomy ADR-0031; fresh pre-use gate required)

## Question and known evidence

W compares two formats of the same content; within-format source-label AUROC orders different origins at fixed rendering. These are different supervised/operational targets. Does the signed origin ordering change together with, or differently from, W after the existing SFT interventions? No new metric must restore a desired sign.

EXP-014's stored R-E4 summary already reports base/Instruct/Think conditional label AUROCs. In particular the original positive label convention is limited even before the new LoRA arms. These are known design evidence; no new trained-arm AUROC is inspected. EXP-023/029 retain negative W/gap under finite operational corrections; EXP-030 distinguishes context-head versus origin-head signed target transfer without validating awareness/raw W. All C data/old W are spent.

## Fixed family and rule

Separate EXP-031, exactly eight families: both original refit and fixed base readouts × original macro W, pooled positive-origin AUROC at benchmark rendering, pooled AUROC at free rendering, and their paired benchmark-minus-free difference. Only the 1,957 format pairs enter each rendering cohort; null-only items excluded. Existing scores/labels/index order/orientation unchanged; base and five seeds per arm. No new head, sign flip, fitting, transformed scores, conditional subset/source or metric selection. AUROC pools the fixed source mix within each class; W retains registered source/label macro weights. Their magnitudes are not interchangeable.

Use existing package AUROC definition/ties and the exact existing source-stratified whole-format-pair draws (1,000, seed0), shared across renderings/readouts/checkpoints. Difference uses paired draws. Base/checkpoints item-percentile95% intervals; trained means/all three contrasts unchanged five-seed Welch seed-plus-item algebra. All estimates exploratory/unadjusted/dependent on spent C, not new validation/familywise inference. Pooled source composition fixed; no attempt to identify source/genre/length causes.

Reproduce original summaries/reports/arrays exactly, and the already-known base conditional AUROCs/intervals from R-E4 before any trained-checkpoint AUROC. Freeze source/pins/cohort counts. Preparation may evaluate only that declared known base, never a new trained-arm AUROC. Full profile or technical/resource stop is the sole rule; no positive-signal/absence/equivalence/awareness/endpoint branch.

Higher signed AUROC need not mean more available information when the starting orientation is below .5; reverse association can retain information. Do not choose a reversed label/readout after outputs or call .5 equivalence. The labels are corpus provenance, not actual perceived evaluation context, exam accuracy or awareness ground truth. Neither improvement nor decline establishes a training mechanism or corrected awareness measure.

## Resources and gate

Saved scalar scores only (about3MB already inventoried in EXP-023), no activations/weights/models/new inputs/refits/neural/downloads/validation/SFT/remote. Total build/gates/source/run/checks ≤3,600 local CPU seconds, ≤5MB new artifacts; conservative600-second build/gate/check reservation plus ≤3,000 guarded runtime. Reuse reviewed immutable terminal protocol. Estimate runtime on score-blind synthetic shapes only if needed; ceiling is not a quote.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical integration review after build/source freeze before new trained-arm AUROCs; no worker history/personal memory. Independently verify source/baseline reproduction, pooled-versus-macro targets, pair cohort/shared bootstrap/seed algebra, tie/reverse cases and actual admission/attempt/resource boundary. No new real trained AUROC before PASS, old source/baseline reproduction and synthetic oracles only. No routine exploratory-result review/owner permission stop. Retain all old results/branches/validation.

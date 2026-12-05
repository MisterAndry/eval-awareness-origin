# ADR-0099: Use batch size one for every EXP-072 measurement

**Date:** 2026-12-05
**Status:** accepted 2026-12-05

## Context

EXP-071 established that the native OLMo generation path can change outputs
when rows of different lengths share a batch. The EXP-072 behavioral protocol
already requires one active row on every turn. The historical EXP-067 MMLU and
IFEval reference used batches larger than one, so it is not a valid
decision-bearing baseline for a comparison that must hold batching fixed.

## Decision

Run every EXP-072 measurement with `batch_size=1`, including MMLU, IFEval,
WildChat NLL and all behavioral episodes. Recompute the base and EXP-070
adapter capability outputs on the same pinned inputs, MPS runtime, tokenizer,
generation settings and batch size. Use the paired fresh base-versus-adapter
outputs for capability deltas. Keep the EXP-067 summary as historical context.

## Consequences

The missing historical EXP-067 item exports no longer block a fresh paired
capability run. The new baseline and adapter outputs are decision-bearing for
EXP-072 and must have their own item-alignment receipts and independent result
review. The old EXP-067 batch settings and scores cannot be used as the
decision baseline for this experiment.

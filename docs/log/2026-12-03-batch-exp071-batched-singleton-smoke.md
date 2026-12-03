# 2026-12-03: EXP-071 batched versus singleton smoke

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed
**Scope:** EXP-071-s3-batched-vs-singleton-smoke

## What was done

- Read `AGENTS.md`, `docs/STATUS.md`, the linked singleton batch log, the
  EXP-068 and EXP-069 registrations and run records, and the native generation
  modules used by both experiments.
- Confirmed clean `main` at `e3464541074fe973333116a7d7528b4f5174e21c` and
  created branch `exp/071-batched-vs-singleton-smoke`.
- Reserved EXP-071 in the registry and added its smoke registration, config,
  preparation path, comparison module, script, and unit tests.

## Why

The owner authorized a bounded local engineering smoke to isolate batch shape,
left padding, slot position, and active-row removal before any decision about a
singleton re-computation. The current STATUS had no open scoring authorization,
so this batch is recorded separately and does not alter EXP-068 or EXP-069.

## Outcome

No model generation, download, training, Spark action, or active Spark-session
operation has occurred. The working tree contains the planned EXP-071 files on
the dedicated branch. The comparison code is pending independent pre-use
review.

## Open questions / follow-ups

- Run `make check` and obtain the fresh read-only gpt-6.2-sol/high review of the
  registration, fixtures, and numerical comparison path.
- After review, prepare the receipt, run the one local MPS smoke within the
  two-hour ceiling, replay it, and record exact results and limits.
- Update STATUS and this log with the reviewed head, result digests, review
  record, and final disposition.

Disposition: review.

## Pre-use review

The fresh read-only [pre-use review](2026-12-04-review-exp071-preuse.md)
passed exact code head `fc2797df36950907d44eebbaa9fea92cbc4e929b`. It verified
model and generation parity with EXP-068/069, the nine preparation fixtures,
all 19 registered condition families and slots, left padding and masks,
active-row removal, comparison categories, top-five divergence receipts,
resource limits, and the full repository check with 1,749 tests. No model
generation or Spark operation occurred during review. Next is the one local
MPS smoke and offline replay. Disposition: continue.

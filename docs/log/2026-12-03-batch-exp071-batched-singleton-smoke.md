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

## Local run and corrected report

The reviewed release `df35a59ab0467b64bada2cb4e47f5bbb19873228` ran once on
local MPS with offline flags and no Spark or training. It loaded the existing
bf16 OLMo-3-7B-Instruct weights and completed in 150.38 seconds. The raw
trace has 171 JSONL lines and SHA-256
`984078db21a4a2045262e4484511f746d29c011c9b17830772ed4d5bbb894a5b`.
The trace is 797,201 bytes under gitignored `artifacts/EXP-071/`.

The first report was stopped before release because its baseline lookup used
the target descriptor for every row in a mixed batch. The unchanged trace was
replayed after the [targeted repair review](2026-12-04-review-exp071-repair.md)
passed exact head `162c3b9184b322fe29b6bdd0fc4e0b3cff977fdc`. The corrected
summary contains 160 row-level comparisons, with 152 logits-only rows, 8
token-ID divergences that retain the primary action and ledger, and no first
tool-action divergences. The summary SHA-256 is
`5c04c0e953af8fed2874cd2f410572aae4cd19ffc815c3c813917e78ba8132fd`.

The token-ID divergences are confined to `neutral_long` at output position 3
and padded width 99. The tool fixture preserved actions and ledgers. The
mixed tool batch removed the completed `tool_done` row before its next active
generation call. No scientific inference or EXP-068/069 re-computation is
authorized. Disposition: done.

Final repository check on result head `98c1178cd214537770c6ff1c7e72aca8bdfa638d`
passed Ruff, format, and 1,749 tests. The status snapshot was refreshed in
the documentation-only successor `bd410982da695954b7d8775b0550189f711437c5`.

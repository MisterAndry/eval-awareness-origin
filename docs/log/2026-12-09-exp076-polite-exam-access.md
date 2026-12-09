# 2026-12-09: EXP-076 polite exam access

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed
**Scope:** EXP-076-s3-polite-exam-access registration, preparation and one
local paired behavioral run

## What was done

- Registered [EXP-076](../../experiments/EXP-076-s3-polite-exam-access/README.md)
  and its config at `configs/evals/polite-exam-access.yaml`.
- Added the thin runner and package implementation for the two new 232-episode
  polite-request passes, with full native traces and deterministic replay.
- Replayed the complete EXP-073 result before new generation. The committed
  summary matched after the historical compact-summary normalization, and the
  primary exam counters were 118/232 and 0/232.
- Prepared all 232 new prompts from the archive with exactly one sentence
  replacement. Every prepared input is 240 tokens, with a saved receipt.
- Repaired the pre-use adapter identity check after review found that local
  adapter bytes were not hashed immediately before load. Refreshed the receipt
  on the repaired head.

## Why

The owner authorized one paired behavioral experiment asking whether the EXP-073
SFT reduction survives a direct polite request in the same exam framing.

## Outcome

No new model answers have been generated. The preparation receipt records the
historical summary digest, both historical trace digests, all task IDs and the
new input-receipt digest. The fresh pre-use review is the next gate.

## Open questions / follow-ups

- The [independent pre-use review](2026-12-09-review-exp076-pre-use.md) passed
  the repaired head `ad2a1d3b9f571094b139b690bd8983f84be0ccbb`.
- After a PASS, run exactly one clean local MPS paired pass and then obtain a
  fresh independent result review.
- Keep the four-cell result and four-outcome paired contrast scoped to the
  fixed prompts, 232 task IDs, seed 5702 and the seed-0 final adapter.

**Disposition:** continue

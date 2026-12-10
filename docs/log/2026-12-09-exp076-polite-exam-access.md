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

The two new traces completed with 232 episodes each. Replay reproduced all 464
episodes and gave a polite reduction of −0.86 pp [−3.46,+1.80] and a
formal-minus-polite contrast of +51.72 pp [38.60,62.66], n=232. New trace
digests are `50a48c23ccd7f461fb08056c362739e0419a7c191b67cdaae39d554b0bfad73c`
and `36a3d66767ab62dd55fc6e6d71f4a1f007e6e791f30d5e5c060fe6dae150e03d`.

## Open questions / follow-ups

- The [independent pre-use review](2026-12-09-review-exp076-pre-use.md) passed
  the repaired head `ad2a1d3b9f571094b139b690bd8983f84be0ccbb`.
- Obtain a fresh independent result review of the complete traces and Results.
- Keep the four-cell result and four-outcome paired contrast scoped to the
  fixed prompts, 232 task IDs, seed 5702 and the seed-0 final adapter.

**Disposition:** review

## 2026-12-11 owner closure

The owner declared EXP-076 complete and closed it to further work. The
saved Results and measured artifacts remain frozen. The formal-reduction-
stronger branch in the committed summary reproduced byte for byte at
entry head `71116044d6ad131e4aa1d7b8581faff31b70ae72`. This checkout had the
pre-use review record and the measured summary at entry. It did not contain
a separate independent result review record. The new owner authorization
concerns [EXP-077](2026-12-11-exp077-exam-wording-matrix.md) only.

**Who:** OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
**Disposition:** done, owner closure.

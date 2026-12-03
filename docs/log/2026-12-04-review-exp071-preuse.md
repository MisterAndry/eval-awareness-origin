# 2026-12-04: EXP-071 pre-use review

**Who:** Fresh read-only OpenAI gpt-6.2-sol/high reviewer, exact serving variant undisclosed
**Scope:** EXP-071 registration, fixture design, preparation receipt, and numerical comparison code

## Verdict

PASS for the exact reviewed head `fc2797df36950907d44eebbaa9fea92cbc4e929b`.
The review was read-only and did not run model generation, touch Spark, or
modify repository files. The worker and reviewer are separate OpenAI Codex
sessions. The review covers this gate only and is not a result review.

## Coverage and checks

- `_source` verifies the pinned AllenAI OLMo-3-7B-Instruct revision
  `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`, bf16 model metadata, seed 5702,
  1,024-token generation cap, cached greedy generation, EOS and padding
  settings, and exact generation-dict equality with the saved EXP-068 summary.
- The preparation receipt contains nine fixtures, neutral lengths 67, 69, 75,
  99 and 118 tokens, all-ones unpadded masks, and the EXP-068 ordered
  `list_files`/`open_file` schemas. Its 19 condition families cover every
  target slot, duplicate rows, mixed lengths, and the active-row-removal case.
- `generate_batch` left-pads input IDs, zero-pads attention masks, sends both
  to MPS, and records unpadded IDs, padded width, masks, output IDs, argmax
  IDs, and top-five scores. `_episode_batch` removes completed rows while
  preserving active order.
- The comparison functions and four unit tests cover exact tokens, logits-only
  differences, token-only differences, first tool-action differences, first
  divergence, slot matching, and tool-ledger equality. Full `make check` on
  the reviewed tree passed Ruff, format, and 1,749 tests.
- The registered 7,200-second alarm and two-hour local-only limit are within
  the owner-authorized scope. The heavy trace is outside git at
  `artifacts/EXP-071/trace.jsonl`.

## Limits and next gate

The review does not establish runtime equality and does not authorize any
scientific inference or EXP-068/069 re-computation. The next gate is the one
local MPS smoke followed by offline replay, summary generation, and a result
record that reports exact technical outcomes and remaining limits.

Disposition: completed (pre-use registration and engineering comparison gate).

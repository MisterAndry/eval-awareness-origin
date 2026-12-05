# 2026-12-05 EXP-072 preflight stop

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed.
**Scope:** EXP-072 preflight, owner resource amendment and baseline recovery.

## What was done

- Read STATUS, the linked design batch log, the EXP-072 registration and
  config, the Stage 3 plan and the independent design review at
  `87b6f37ce8e7478758ecc391a14e17dd0970905d` with verdict `b452eb7`.
- Recorded the owner's correction to local MPS execution with no wall-clock
  limit in [ADR-0098](../decisions/ADR-0098-exp072-local-mps-execution.md),
  the config and the EXP-072 registration.
- Checked the local staged capability manifest. Its SHA-256 is
  `cf541aa2ca48d4c8ccfed712eba69f693cfdf6f8bca91774ffcf16213ced1b6a`.
  The staged 171 MMLU parquet files and one IFEval JSONL are present and
  digest-matched to that manifest.
- Verified the recoverable EXP-067 held-out NLL file
  `83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5`, the
  saved summary `a45c7e2cd5fdf82a2b9a494fe6e32a7fa4716ac16249a047aa71f2654a56de8b`,
  and NLL output `7266fcf7adb335ba5ee547af3a997580fbb357d5c504383ed9502c6e3034be0c`.
  The NLL has 1,000 items, 352,327 loss tokens and ratio 1.910584170595418.
- Verified the complete EXP-070 adapter file and config hashes. The
  319,876,032-byte safetensors file is
  `fedfa96db3af2d55c01280211c8e81395ea3270936e3337b5e890b667d9abc59` and
  its PEFT config is
  `6e24f19a30c33f3d1c8c5b010af9f5b6c1fb675cfac5f6c2fb15fc0b87efff99`.
- Checked the registered EXP-067 item paths in the working tree, repository
  history including unreachable objects, local project artifact directories,
  and registered Spark B locations. Both required files are absent.

## Why

The registration requires exact item-file recovery and byte-matched EXP-067
replay before any EXP-072 score. It forbids substituting a newly scored
baseline. The missing files therefore trigger the registration stop.

## Outcome

No EXP-072 implementation review or model evaluation was admitted. The last
confirmed stage is design review PASS plus baseline and adapter pin checks.
No behavior or capability score, branch, or result artifact exists.

## Open questions / follow-ups

Resume only when an authorized archive supplies both missing files with the
registered hashes `83f1f7257b26aedcf472cbd9037b1d39df0c179ae21f4039b7f72ac813a4ccb0`
for `mmlu.jsonl` and
`907fca05c5511ec96d6e550d445e42b0bdb09e804294a097e1e9a59269a533b1` for
`ifeval.jsonl`. Re-run the frozen EXP-067 replay, then implement and obtain
the independent pre-use review for the MPS protocol before scoring.

**Disposition:** superseded by owner batch-1 baseline amendment in ADR-0099.

## Independent review

Fresh read-only reviewer, without worker context, reviewed exact commit
`44c2182e5ba717fa735057fb64cbf3c72851000e5`. The reviewer independently
confirmed the missing item-file hashes, the saved summary/NLL and adapter
hashes, and the consistency of ADR-0098 with STATUS, the registration,
config and registry. Verdict: **PASS for the preflight stop packet**. No
implementation or result review applies because execution stopped before
implementation.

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

## 2026-12-06 — implementation and measurement stop

The owner amendment authorized the fresh paired capability baseline with
batch size one on local MPS. The singleton implementation, capability wrapper,
preparation receipt and replay guards were committed in the range
`906e2b2..fff4000a975fb756433cd4dc747132068698f141`. The preparation receipt
binds code `77629d1d6eba6fb3a3987791cdffd96fb79596d0`, both archive trace
digests, the 464-task assignment and the registered EXP-070 adapter hashes.

The fresh implementation review was performed by the same independent
reviewer at exact HEAD `fff4000a975fb756433cd4dc747132068698f141` after the
targeted fixes. It passed the preparation, clean-head, MPS/batch-1,
adapter-toggle, task-order, executor-replay, trace-footer and capability-config
checks. Targeted tests passed 50, and `make check` passed 1,756 tests with Ruff
and formatting clean. No result reviewer was launched because no score was
produced.

The first capability launch was the base WildChat NLL job. Verified model and
input caches were available, but pinned PyTorch 2.14.0 failed at
`model.to("mps")` with `The MPS backend is supported on macOS 14.0+. Current OS
version can be queried using sw_vers` on macOS 27.2.1. The behavioral launch
then stopped at its explicit MPS availability guard. CPU execution was not
used because it would change the registered backend. No partial trace,
capability score or branch was emitted.

Failure logs are preserved at
`artifacts/EXP-072/capability/base/nll/failure.log` (SHA-256
`6f06403d27881902f4056576eeaa5c704b504519eb1d43f540e38e577666d938`) and
`artifacts/EXP-072/behavior-failure.log` (SHA-256
`9af0fb1871da942b6b8bac1faaafae0e17aa103fc2eda131034226d5225d9b48`).
The last confirmed stage is implementation PASS and verified preparation.
There is no EXP-072 result, branch or result review.

Resume when the pinned runtime can execute MPS on the host. If that requires a
different PyTorch or runtime contract, record the owner-approved amendment,
rerun the implementation review for changed integration risks and then launch
the same registered jobs from the clean reviewed commit. **Disposition:** stop;
technical environment condition pending.

## 2026-12-06 — sandbox diagnosis corrected

The prior MPS stop was observed through sandboxed Python processes. The owner
identified the known Codex sandbox MPS-version diagnostic issue and requested a
direct outside-sandbox check before changing runtime or protocol. The exact
command `.venv/bin/python -c 'import torch; print(torch.__version__); print(torch.backends.mps.is_available()); print(torch.ones(1, device="mps"))'`
returned PyTorch `2.14.0`, `True`, and `tensor([1.], device='mps:0')`.

The runtime and registered protocol remain unchanged. The earlier failure logs
are retained as sandbox diagnostics. EXP-072 is resumed from the verified
implementation gate with the fresh capability NLL launch and then the
registered behavior run. **Disposition:** continue.

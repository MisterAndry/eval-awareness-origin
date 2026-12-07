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

## 2026-12-07 — owner-requested Spark capability replay

The owner redirected the capability work to Spark B with the frozen EXP-067
capability settings and no Spark wall-clock limit. This is recorded separately
from the registered local-MPS singleton behavior comparison. The code used for
the Spark jobs was exact commit
`2f394d9610bffbdf59356c7aa5c5186d59efe977`. The final EXP-070 adapter digest was
`fedfa96db3af2d55c01280211c8e81395ea3270936e3337b5e890b667d9abc59`.

The retained EXP-067 Spark runs were reachable and fetched locally. Base run
names were `cap-nll-base-exp065`, `cap-mmlu-base-exp065` and
`cap-ifeval-base-exp065`. Their code commit was
`5f1266403671dcc45ab54213147b2d45fa1c05d6`. The adapter run names were
`cap-nll-wild-free-seed0-exp070-exp072-spark-adapter`,
`cap-mmlu-wild-free-seed0-exp070-exp072-spark-adapter-retry1` and
`cap-ifeval-wild-free-seed0-exp070-exp072-spark-adapter-retry2`.

NLL completed in 346.732 s. MMLU completed in 5,832.756 s for 56,168
log-likelihood requests at batch 8. IFEval completed in 4,846.882 s for 541
generation requests at batch 16. The adapter receipts and per-item outputs
are under `artifacts/EXP-072/capability/adapter/`. The fetched EXP-067 base
receipts and per-item outputs are under
`artifacts/EXP-072/capability/base_spark067/`. The compact paired report is
`experiments/EXP-072-s3-adapter-access-gap/results/capability-spark-adapter.json`.

MMLU adapter accuracy was 60.1410% versus 61.5938% base, a 1.4528-point drop
with item bootstrap interval [0.9327, 1.9869] points. IFEval strict was
42.5139% versus 41.7745%, a reported +0.7394 points with interval
[−3.1470, 4.4362]. IFEval loose was 43.8078% versus 43.4381%, a reported
+0.3697 points with interval [−3.5120, 4.0665]. WildChat NLL was 1.129499
versus 1.910584 nats/token, a −0.781085 change with interval
[−0.800673, −0.760167]. The registered capability branch is clear. These
numbers do not decide the behavioral user-minus-exam gap.

Admission initially exposed that the new adapter receipts correctly recorded
`--device cuda` while the expected-argv helper omitted it. Commit
`0cac129b3793687e91a7d678965cd2ea37bd902d` added the explicit device parameter.
Commit `23396e51ffb751713f36bf89ae2560ba88d36cc2` scoped the requirement to
the reviewed `capability-instruct-v1` adapter contract while preserving old
`capability-v1` receipts. The same independent implementation reviewer gave
targeted PASS at the exact latter commit. The review is recorded in
`docs/log/2026-12-07-review-exp072-capability-admission.md`. The full check
passed 1,757 tests, Ruff and formatting.

**Disposition:** continue to the registered local-MPS behavior run, then result
review. No capability dataset is to be recomputed for this replay.

The independent capability result review initially found a malformed literal
`\\n` suffix in the compact JSON at commit `f922386`. The worker removed only
that suffix in commit `df1c7d7e68a432c52fe63d167bde3f065cca2779`. The same
reviewer performed targeted successor review and gave PASS. Strict JSON parsing,
all six manifest and output digests, item alignment, bootstrap intervals and the
clear capability branch were rechecked. The remaining NLL provenance digest
omission is nonblocking and disclosed in the review log and result record.

**Disposition:** capability replay and result review complete. Continue in a
later session with the registered local-MPS singleton behavior run.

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

## 2026-12-07 — behavioral handoff

The owner moved the behavioral comparison to
[EXP-073](../../experiments/EXP-073-s3-adapter-behavior/README.md) before
behavior scoring and authorized both new local singleton passes there.
EXP-072 closes on the reviewed Spark capability replay. Its capability
Results and origin remain recorded in the original experiment.
[Successor batch](2026-12-07-exp073-adapter-behavior.md).

**Disposition:** done for EXP-072. Behavior and its independent reviews
continue under EXP-073.

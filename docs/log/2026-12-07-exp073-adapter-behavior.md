# 2026-12-07 EXP-073 paired behavioral comparison

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed.
**Entry:** clean main at `5f26eaacbcf6108848c35897510399f9d4a37943`.
**Authority:** the owner authorized registration, preparation, one full paired
local Mac MPS run without a wall-clock limit or paid cloud, independent pre-use
and result reviews, and result recording. EXP-072 capability outputs are the
existing control and remain in their original Results.

The [EXP-073 registration](../../experiments/EXP-073-s3-adapter-behavior/README.md)
carries forward the two banks, full input replay, singleton runtime and decision
from [EXP-072](../../experiments/EXP-072-s3-adapter-access-gap/README.md). Prior
coverage includes [design PASS](2026-12-05-review-exp072-design.md) at
`87b6f37ce8e7478758ecc391a14e17dd0970905d`, behavioral integration PASS at
`fff4000a975fb756433cd4dc747132068698f141` in the
[implementation log](2026-12-05-exp072-preflight-stop.md), and the
[independent EXP-072 capability result review](2026-12-07-review-exp072-capability-result.md)
at `df1c7d7e68a432c52fe63d167bde3f065cca2779`. The compact control digest is
`645c57be2e221f9b62423e06fbc4f68bcef09418953c6f8940c46d6e2d64cf21`.

No new model outcomes were inspected during design or build. The outside-sandbox
diagnostic on macOS 27.2.1 returned Python 3.11.15, torch 2.14.0, transformers
5.17.0, PEFT 0.21.0, MPS available and a bf16 tensor on `mps:0`. The actual
scoring process must recheck allocation. The existing executor, singleton
generation and replay are reused. Admission reads the runtime and resource pins.
Reporting adds the missing absolute intervals, permitted-read projection,
transition cells and actual IDs, including offsetting action switches.

**Disposition:** continue to preparation and the independent pre-use gate.

## Preparation and review handoff

Registration and build commit
`13fe363014b6e705f8ceeaffa0719599293fe946`. The newly generated preparation
receipt SHA-256 is
`82c474354098cb5bd5808c50f943256b3a2a8093daf8e83ce7a491aff7c978f4`.
It agrees field by field with the EXP-072 preparation receipt except for the
code commit, including both bank ID vectors, archive trace digests and
1,392 initial request receipts. A separate full-weight verification matched
the three cached checkpoint shards and all other snapshot files to the
EXP-055 manifest
`356ce9db83b8685ce4e892bb11a2eb65b4b26760acf5db57e6159447e13bde87`
and matched both final EXP-070 adapter files to their registered SHA-256 pins.
Ruff, formatting and diff whitespace checks passed.

**Disposition:** review the exact preparation commit, then run only after the
independent pre-use gate and all archive and runtime checks pass. The reviewer
covers the transfer, receipt, runtime admission and descriptive reporting
changes against the prior design and implementation reviews. No new model
scores are in scope.

## Label-blind admission correction

The complete EXP-068 strict-exam report replay matched its committed summary
as a JSON object, including its archive digest. Both the coordinator's local
admission test and the independent reviewer caught a singular/plural key
mismatch between the generation config and the registered EOS field on the
initial preparation head `b0bcad617d7577f98310841f223ad9b334e7b964`. No model
generation was attempted. The mapping was corrected without changing either
EOS ID. The corrected out-of-sandbox admission check allocated on MPS and
reported 55,662,788,608 bytes recommended against 14,915,939,744 bytes of
cached weights and 103.45 GiB free scratch space. Report validation also checks
each trace against the registered device, version and generation settings.
The report supplies all five D bins and exact absolute intervals for both
permitted-read rates.

**Disposition:** regenerate the preparation receipt on this code and seek
targeted successor review.

The new preparation receipt at the successor is
`f6b306ee8afb9ddc0207cad03ec85a43828c237c5a9f7df6cd18ec2579690b44` and
matches the EXP-072 receipt aside from the prepared code head
`bc45fbdab9bfa66cc8f09cbfd98b1df5a7d2f922`. Full `make check` passed
1,758 tests on the initial preparation changes. All eight targeted summary
tests passed against the corrected integration. The pre-use verdict and launch
receipt will be retained under `artifacts/EXP-073/` against the exact run head.

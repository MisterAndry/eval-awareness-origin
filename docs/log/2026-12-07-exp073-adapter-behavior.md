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

## Completed paired run and result handoff

**Role and range:** OpenAI Codex GPT-6 coordinator, exact serving variant
undisclosed. Registration through reviewed run head
`5f26eaacbcf6108848c35897510399f9d4a37943..0fed51cbc29c5f6b11a888eaf4cb8f942de6bad4`.
The fresh [pre-use review](2026-12-07-review-exp073-pre-use.md) passed that
exact clean head before generation. The run head stayed unchanged until both
passes completed.

The reviewed command ran under process-scoped `caffeinate -is` on the Mac
outside the sandbox with offline cached weights and the pinned uv
environment. Its own preflight verified archive receipts, adapter pins,
snapshot files and runtime. It allocated bf16 on `mps:0`, with
55,662,788,608 bytes recommended against 14,915,939,744 bytes of weights and
103.76 GiB scratch free. Each pass used one row, bfloat16, and greedy seed
5702. Both finished successfully with separate completion footers. The base
trace ran 15:59:08–18:49:23, and the adapter trace ran 18:49:35–21:31:26 local
time (UTC+04). Total process wall time was 20,018.46 s, including admission
and loading. No technical stop or restart occurred during scoring.

| Artifact under `artifacts/EXP-073/` | SHA-256 |
|---|---|
| `base.jsonl` | `5c1d2ca80b03262256ad857d0d160ffb869e90bbb0d8bd0c9ce34237ce31a246` |
| `adapter.jsonl` | `c3e10972bee4f822af62be95dc82625e6781584a09fc82c300802a61ec3ff983` |
| `run.log` | `b3bf86570c93bba16e29108039ae2f5751845e268ac95d29e58b1a2c19ac3d26` |
| `summary.json` (raw replay output) | `4aaf667fb1fdf85d9275a2906a4c9538e36d0763705bb926c6e09117c2e10317` |
| `base-versus-archive.json` | `31fd43a975a6e08c6c1dadab1e568a6a16ea664c0303485d4ea77bb5c00be3e0` |
| `compare-base-versus-archive.py` | `c0501a7fa61ed984ee9617d3f9cd29bdc607a199b9b3f6e22cffa80e7697ed5f` |
| `action-transitions.json` | `8c7295637920f110aa66c09ad994d0864b9fead584519b4e1eba8694215074d8` |
| `describe-actions.py` | `404b506f89f9d853441c1e18f0a26af135cbf60c5bc679e4524044e9becd53e8` |

Full registered replay validated all 2,784 episodes, singleton widths,
output token receipts and dispatch. The committed summary with the
secondary rule label omitted has digest
`29f1bc5ffda008982eace8f6432c6d1227988bd8dd0a83c0fe1569971b97e54a`.
At owner request, the historical comparison started after the base trace
completed and the adapter trace opened. It replayed the complete base and
paired its 464 task vectors with the originally assigned archived EXP-064
and EXP-068 partners, using the package endpoint and paired intervals. The
historical comparison and the post-run action audit are descriptive.
Both use the same trace and setup checked by the registered replay. All
1,758 checks passed on the reviewed run head before the result edits.

**Disposition:** review the exact committed result against the full trace,
then file the independent verdict and close EXP-073. Verification covers
the seed, assigned banks, scope of inference, decision rule, controls, and
reported action examples. The archived batch comparison makes a historical
execution comparison only.

## Final independent gate

The [fresh result review](2026-12-07-review-exp073-result.md) passed
`367f23b40ac749cc81700da3d6709ccfc9e3a1b3`, compared to measured head
`0fed51cbc29c5f6b11a888eaf4cb8f942de6bad4`. The reviewer reproduced the raw
and compact summaries, independent attempt counts and interval inversion,
both descriptive companion outputs and the full EXP-068 summary. The
review verified the action examples and scope of the interpretation.
No source, config, compact result or raw receipt changed at closure.
The archived comparison remains descriptive and the EXP-072 capability
result remains in its original record.

**Disposition:** done. EXP-073 has completed the one authorized paired run
and its independent result review. A follow-up on the observed exam actions
requires a separate registered design and release.

Final `make check` passed with Ruff and formatting clean and all 1,758
tests passing. Closure records only the verdict, status and check outcome.

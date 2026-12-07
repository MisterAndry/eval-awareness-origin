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

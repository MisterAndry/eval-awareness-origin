# STATUS

_Last updated 2026-12-07._

**Active batch:** [EXP-073 paired behavioral comparison](log/2026-12-07-exp073-adapter-behavior.md).
The owner moved both behavioral passes from EXP-072 to
[EXP-073](../experiments/EXP-073-s3-adapter-behavior/README.md) before scoring.
The authorized scope is one full paired local-MPS run, no paid cloud and no
wall-clock limit, followed by independent result review.

**Existing control:** [EXP-072 Results](../experiments/EXP-072-s3-adapter-access-gap/README.md#results)
retain the recovered EXP-067 Spark base and fresh EXP-070 adapter capability
replay. The [independent review](log/2026-12-07-review-exp072-capability-result.md)
passed successor `df1c7d7`. Use the existing clear capability control.

**Next gate:** finish archive preparation, commit the receipt and obtain
independent pre-use review before any new episodes. An outside-sandbox
diagnostic confirmed that the pinned runtime can allocate bf16 on MPS.
The scoring process must recheck runtime, MPS, archives and weight pins.
A partial run yields no decision.

**Prior:** [EXP-072 batch](log/2026-12-05-exp072-preflight-stop.md) and
[EXP-070 final adapter](log/2026-12-05-exp070-final.md).

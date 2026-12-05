# STATUS

_Last updated 2026-12-05._

**Completed batch:** [EXP-072 preflight and resource amendment](log/2026-12-05-exp072-preflight-stop.md).
The [registration](../experiments/EXP-072-s3-adapter-access-gap/README.md)
passed [independent design review](log/2026-12-05-review-exp072-design.md)
at 87b6f37ce8e7478758ecc391a14e17dd0970905d. The owner amendment is
[ADR-0098](decisions/ADR-0098-exp072-local-mps-execution.md).

**Stop:** execution is blocked at preflight. The exact EXP-067 MMLU and
IFEval item exports are absent from the manifest paths, local artifacts,
registered Spark paths and reachable or unreachable git objects. The saved
EXP-067 summary and WildChat NLL are intact, and the EXP-070 adapter hashes
are verified. The preflight stop packet passed fresh independent review at
commit `44c2182`. No EXP-072 score was produced.

**Next:** restore `artifacts/EXP-067/capability/items/mmlu.jsonl` with SHA-256
`83f1f7257b26aedcf472cbd9037b1d39df0c179ae21f4039b7f72ac813a4ccb0` and
`ifeval.jsonl` with SHA-256
`907fca05c5511ec96d6e550d445e42b0bdb09e804294a097e1e9a59269a533b1` from an
authorized archive. Then replay the frozen reference, build and independently
review the MPS implementation before any new evaluation. Do not substitute a
new baseline.

**Prior:** [EXP-070 final artifact](log/2026-12-05-exp070-final.md).

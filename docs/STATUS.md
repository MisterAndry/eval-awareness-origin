# STATUS

_Last updated 2026-12-06._

**Active batch:** [EXP-072 implementation and resumed measurement](log/2026-12-05-exp072-preflight-stop.md).
The [registration](../experiments/EXP-072-s3-adapter-access-gap/README.md)
passed [independent design review](log/2026-12-05-review-exp072-design.md)
at 87b6f37ce8e7478758ecc391a14e17dd0970905d. The owner amendment is
[ADR-0098](decisions/ADR-0098-exp072-local-mps-execution.md).

**Prior preflight:** the exact EXP-067 MMLU and IFEval item exports are absent
from the manifest paths, local artifacts, registered Spark paths and reachable
or unreachable git objects. The saved EXP-067 summary and WildChat NLL are
intact, and the EXP-070 adapter hashes are verified. The owner then authorized
a fresh paired baseline under batch size 1. No EXP-072 score has been produced.

**Implementation:** PASS at `fff4000a975fb756433cd4dc747132068698f141`, with
1,756 tests passing and preparation, adapter and archive digests verified.

**Prior diagnostic:** the first sandboxed launches failed at `model.to("mps")`
and the behavior MPS guard. The exact pinned `.venv/bin/python` diagnostic
outside sandbox now returns MPS available and a tensor on `mps:0`. No runtime
or protocol amendment was made. Failure logs remain under `artifacts/EXP-072/`.

**Next:** continue fresh singleton capability measurements, then run the
registered behavior comparison and result review. The old EXP-067 files remain
unrecovered and historical only.

**Prior:** [EXP-070 final artifact](log/2026-12-05-exp070-final.md).

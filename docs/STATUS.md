# STATUS

_Last updated 2026-12-06._

**Completed batch:** [EXP-072 implementation and measurement stop](log/2026-12-05-exp072-preflight-stop.md).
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

**Stop:** the first fresh NLL launch failed at `model.to("mps")` because
pinned PyTorch 2.14.0 rejects macOS 27.2.1 as an unsupported future OS. The
behavior runner independently stopped at its MPS guard. No score, branch or
result review exists. Logs are retained under `artifacts/EXP-072/`.

**Resume:** provide an environment where the pinned runtime can execute MPS,
or record an owner-approved runtime amendment and repeat the implementation
review before scoring. The old EXP-067 files remain unrecovered and
historical only.

**Prior:** [EXP-070 final artifact](log/2026-12-05-exp070-final.md).

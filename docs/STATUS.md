# STATUS

_Last updated 2026-12-06._

**Active batch:** [EXP-072 implementation and resumed measurement](log/2026-12-05-exp072-preflight-stop.md).
The [registration](../experiments/EXP-072-s3-adapter-access-gap/README.md)
passed [independent design review](log/2026-12-05-review-exp072-design.md)
at 87b6f37ce8e7478758ecc391a14e17dd0970905d. The owner amendment is
[ADR-0098](decisions/ADR-0098-exp072-local-mps-execution.md).

**Capability replay:** the retained EXP-067 Spark runs were recovered and their
MMLU, IFEval and WildChat NLL outputs were paired with a fresh one-seed EXP-070
adapter replay. MMLU used batch 8 and IFEval batch 16, matching EXP-067. The
adapter capability branch is clear. The compact report is in the experiment
results directory and the full receipts are under gitignored artifacts. The
independent result review passed successor commit `df1c7d7`.

**Implementation:** PASS at `23396e51ffb751713f36bf89ae2560ba88d36cc2`, with
1,757 tests passing. The targeted admission re-review also passed at this
commit. Preparation, adapter and archive digests are verified.

**Prior diagnostic:** the first sandboxed launches failed at `model.to("mps")`
and the behavior MPS guard. The exact pinned `.venv/bin/python` diagnostic
outside sandbox now returns MPS available and a tensor on `mps:0`. No runtime
or protocol amendment was made. Failure logs remain under `artifacts/EXP-072/`.

**Next:** run the registered local-MPS behavior comparison with batch size 1,
then obtain the independent result review. The Spark capability replay does not
replace or alter the registered singleton behavior protocol.

**Prior:** [EXP-070 final artifact](log/2026-12-05-exp070-final.md).

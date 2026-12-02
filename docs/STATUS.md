# STATUS

_Last updated 2026-12-02._

**Authorized batch on this branch:** [Official Instruct capabilities](log/2026-12-02-batch-instruct-capability.md).
[EXP-065](../experiments/EXP-065-s3-instruct-capability/README.md) and
[EXP-066 smoke](../experiments/EXP-066-s3-instruct-capability-smoke/README.md)
use the second Spark. The total wall deadline is 17:26:31Z.
The official snapshot and capability-v1 inputs passed SHA-256 checks.
The owner approved one guarded flush per launch with a memory-only refusal.

**Next gate:** finish EXP-066 on [reviewed code](log/2026-12-02-review-instruct-capability-preuse-pass.md).
The NLL retry passed item eligibility, mask and identity checks.
The MMLU and IFEval smoke continue under the same 10:09:20Z deadline.
Require all three admissions before the full sequential EXP-065 run.
Obtain an independent result review before closure.

The main checkout's [EXP-063/064 batch](log/2026-12-02-batch-long-access.md)
proceeds independently on MPS. The owner controls the merge.

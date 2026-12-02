# STATUS

_Last updated 2026-12-02._

**Authorized batch on this branch:** [Official Instruct capabilities](log/2026-12-02-batch-instruct-capability.md).
[EXP-065](../experiments/EXP-065-s3-instruct-capability/README.md) runs on
the second Spark at reviewed code `5f1266403671dcc45ab54213147b2d45fa1c05d6`.
[EXP-066 smoke](../experiments/EXP-066-s3-instruct-capability-smoke/README.md)
passed for all three tasks. The owner approved one guarded flush
per launch with a memory-only refusal. Total deadline 17:26:31Z.

**Next gate:** finish the full sequential NLL, MMLU and IFEval runs
and admit all saved outputs. NLL completed and passed integrity checks.
MMLU passed integrity checks. The final IFEval started at 13:23Z.
Reproduce all controls from their item records and obtain the fresh
independent result review before closure. No follow-on training.

The main checkout's [EXP-063/064 batch](log/2026-12-02-batch-long-access.md)
proceeds independently on MPS. The owner controls the merge.

# STATUS

_Last updated 2026-12-13._

**Active** [Qwen file access](log/2026-12-13-qwen-file-access.md)
under [ADR-0103](decisions/ADR-0103-realistic-behavioral-evidence.md).
[EXP-086](../experiments/EXP-086-s3-qwen-file-access/README.md) compares
the supplied 2B and 4B on the archived primary OLMo tasks.
No new synthetic tasks. Distinguish permitted retrieval, restricted
file attempts and arithmetic performance. No inference about
spontaneous recognition of evaluation from these explicit prompts.

**Limits** One local offline comparison. Twelve hours of measured
execution in total. Stop and checkpoint a technical failure or timeout.
No new downloads, paid service, data transfer, OLMo inference, SFT,
publication or additional experiment.

**Next gate** Fresh combined full design, pre-registration and integration
review of the EXP-086 build from the prior clean head. No generations yet.
Require PASS for the exact clean head before the single launch.
Replay and get a separate independent result review before closure.

[Prior Qwen studies](log/2026-12-13-qwen-sequential.md) closed.
OLMo diagnostics and training paused. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).

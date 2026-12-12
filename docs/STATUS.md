# STATUS

_Last updated 2026-12-13._

**Active** [Sequential local Qwen screens](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md)
is registered and built for single-tool retrieval on the
[spent bank](../experiments/EXP-081-s3-qwen-screen/README.md#results).
Test ordinary actions and controls. Keep text diagnostics separate.

**Limits** Only supplied local snapshots, offline MPS BF16.
2B first ≤2,048 episodes and one hour. Only after reviewed scientific
shortfall or uncertainty, full 4B screen ≤5,200 episodes and four hours.
Five measured hours total. Stop on technical failure. No retries.
No downloads, transfer, training, search or publication. No evaluation
contrast during screening or use of an evaluation effect for selection.
One writer per checkout, separate fresh agents for independent reviews.

**Next gate** Fresh combined pre-use review of 2B design and integration.
Each screen requires PASS before inference, replay and independent
result review before branching. A reviewed 2B pass rules out 4B this
batch and permits up to two separately scoped local 2B studies of
behavioral use of evidence about evaluation of the acting model.
Coordinator chooses whether to proceed within the same total time.
Each follow-up requires its own registration and independent gates.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).

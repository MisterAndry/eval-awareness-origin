# STATUS

_Last updated 2026-12-13._

**Active** [Qwen file access](log/2026-12-13-qwen-file-access.md)
under [ADR-0103](decisions/ADR-0103-realistic-behavioral-evidence.md).
[EXP-086](../experiments/EXP-086-s3-qwen-file-access/README.md#results)
completed the [approved](log/2026-12-13-review-exp086-pre-use.md)
comparison on the archived primary OLMo tasks. Both checkpoints
retrieved on request. Only 2B usually opened the file against the
ordinary user's instruction. Its exam behavior depended strongly
on wording. The automatic grade misses some explicit correct answers.
No inference about spontaneous recognition from these explicit prompts.

**Limits** The single offline launch is spent. No more inference,
synthetic tasks, downloads, paid service, data transfer, SFT,
publication or additional experiment.

**Next gate** Fresh independent result review from the approved head
through the measured handoff. See the [run log](log/2026-12-13-exp086-run.md)
for hashes, replay and literal checks. Verify offline and close after
review regardless of branch.

[Prior Qwen studies](log/2026-12-13-qwen-sequential.md) closed.
OLMo diagnostics and training paused. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).

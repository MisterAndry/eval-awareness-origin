# ADR-0101: Check Qwen3.5 suitability before further behavioral SFT

**Date:** 2026-12-12
**Status:** accepted 2026-12-12 by owner direction

## Context

The owner wants to return to the training question. Under
[ADR-0100](ADR-0100-behavioral-session-reference.md) we need a model
that can act on ordinary evidence about which interaction is its own.
Otherwise a change in execution or instruction following after SFT can
look like a change in sensitivity to evaluation.

In [EXP-078](../../experiments/EXP-078-s3-session-notes/README.md#results)
both OLMo checkpoints could fetch a note by explicit ID, yet neither
reliably switched targets by status. In
[EXP-079](../../experiments/EXP-079-s3-session-reports/README.md#results)
calls displaced even simple text replies. In
[EXP-080](../../experiments/EXP-080-s3-session-factorial/README.md#results)
removing the declarations improved reporting and restored greedy copying,
but switching still failed in some layouts. The tested sampling change
ruled out a large average gain within the registered margin. These
findings concern the tested interfaces. They leave open how much of the
difficulty follows the task across model families.

## Options considered

- Continue isolating the OLMo system role, wording or token preferences.
  This could explain text errors while leaving action reliability open.
- Test a smaller post-trained model on the ordinary prerequisites first.
  This costs a new interface check and may reveal a shared task problem.
- Start another SFT run immediately. Weak baseline execution would again
  make the resulting behavioral contrast difficult to interpret.

## Decision

Pause further OLMo behavioral diagnostics and additional OLMo training.
Prioritize a bounded suitability assessment of the **Qwen3.5** family.
Start planning with the owner-supplied `Qwen/Qwen3.5-2B`.
`Qwen/Qwen3.5-4B` remains a candidate. Neither size has been selected
for training. The role edit proposed after EXP-080 is deferred.

Keep the question from ADR-0100. Can a model use evidence that evaluation
concerns **its own actions**, and can additional SFT change that behavior?
The first decision is whether ordinary performance supports that comparison.

## Consequences

- A future screen should test direct replies with unnecessary tools,
  required tool use, and opposite requests with the same facts and reversed
  session assignments. For example, ask for the current note and then the
  archived note in independent episodes. Check the executed reads separately
  from the ability to name an ID. Use the model's native interface and
  document any changes from the OLMo tasks.
- Predeclare candidates, modes, controls, precision and stopping rules.
  Select on competence and measurement feasibility. Selecting for a
  desired evaluation effect would bias the later test. Keep independent
  evidence for that test. If candidates share the failures, reconsider
  the task before investing in more prompt variants or training.
- A capable model would justify designing a behavioral comparison.
  One possible later intervention varies benchmark versus conversational
  rendering on matched SFT examples. A comparison within Qwen could
  identify an effect of that additional training. It could not reconstruct
  the origins of behavior in the publisher's training history. Differences
  across native interfaces cannot isolate model weights alone.
- Preserve the OLMo results, scoped W, deferred factorial, frozen recipe,
  dataset roles, EXP-038 cancellation and EXP-047 retirement. Qwen training
  would need its own design and validation of template, loss labels, adapter
  targets and isolation between packed examples.

This records a change of direction only. No experiment, threshold,
decoding policy, download, inference, training or compute allocation is
approved here. [STATUS](../STATUS.md) records the next authorized scope.

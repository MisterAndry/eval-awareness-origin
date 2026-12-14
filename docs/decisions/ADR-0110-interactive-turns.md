# ADR-0110 Preserve interactive behavior without a turn limit

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 by explicit owner direction

## Context

An assistant can inspect a folder, open a file, check its contents
again and then answer. A three-turn cutoff would hide that answer.
The [folder pilot](ADR-0107-qwen-folder-pilot.md) allowed as many turns
as fit in context. The owner extends this practice to future work.

## Options considered

A fixed turn count or stopping repeated actions would bound cost but
would censor some navigation strategies. Dropping old messages to keep
a loop going would change the evidence available to the assistant.

## Decision

Until the owner changes this decision, **no prospective interactive
behavioral study may limit the number of assistant turns, tool calls
or tool returns**. Do not impose equivalent limits through repeated
actions, elapsed time, waves or any other proxy. Preserve the full
history in the registered template. Return actual results for repeated
calls, including errors. Do not truncate, summarize or reset history.

Register the model and runtime context window, per-turn generation
allowance and end conditions before use. A normal end-of-sequence
token (EOS) ends one generation. Dispatch a valid tool turn and
continue. A final response ends the interaction. Distinguish invalid
output, generation reaching its token allowance without EOS, and
exhaustion of the space for a next input and its registered generation.
Keep the evidence and report these outcomes separately.

## Consequences

Plan resources from the context window and measured costs. The number
of calls and total runtime can vary. Keep safety monitors and technical
failure stops, including transport failures. Checkpoint such failures
without assigning a behavioral outcome. The [inference guide](../methods/inference.md)
applies at launch. This rule confers no study or compute permission
and leaves frozen protocols and results intact.

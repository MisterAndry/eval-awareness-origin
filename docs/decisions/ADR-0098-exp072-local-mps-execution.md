# ADR-0098: Run EXP-072 on local MPS without a wall-clock cap

**Date:** 2026-12-05
**Status:** accepted 2026-12-05

## Context

The EXP-072 design registration reserved Spark B for capability controls and
local MPS for behavior. The owner corrected the execution resource after the
design review. All capability and behavioral measurements will use the local
Mac MPS runtime, with no experiment wall-clock deadline. The registered
metric, input banks, generation settings, decision rule, and stop conditions
remain fixed.

## Options considered

1. Keep the registered Spark B capability path. This preserves the original
   resource plan but conflicts with the owner's execution instruction.
2. Move the complete run to the pinned local MPS path and remove the time
   budget. This follows the owner instruction and uses the validated EXP-069
   singleton runtime, while making platform transfer a stated limit.

## Decision

Use local MPS for the official Instruct checkpoint and the unmerged EXP-070
adapter. Remove the prospective wall-hour limits from the EXP-072 resource
contract. Keep all scientific rules and technical stop conditions unchanged.

## Consequences

The config and registration identify MPS as the sole execution backend and
record that no wall-clock limit applies. Results describe one adapter, one
training seed, one MPS runtime and the fixed task banks. ADR-0099 supersedes
the earlier preflight condition that exact EXP-067 MMLU and IFEval exports
must be recovered before capability scoring. Those missing historical
exports remain recorded, while fresh paired base and adapter capability
scores use the pinned inputs with batch size one and are decision-bearing.

# ADR-0043: defer whole-future-cache headroom until local extraction

**Date:** 2026-11-06
**Status:** accepted 2026-11-06 (explicit owner reply); implementation requires exact targeted review before use

## Context

At the status check the Mac has150.2GBfree while the previously reserved remaining full-cache
allocation plus20GBfloor needs151.7GB. The owner explicitly answers: "I will delete later;
so this is not a blocker." This changes the timing of future-allocation confirmation. It does
not establish measured future free space or grant general cleanup permission.

## Options considered

1. Keep blocking remote/native work on the full future cache allocation until cleanup.
2. Admit bounded current writes plus the unchanged20GBfloor now, and recheck the full remaining
   allocation immediately before local extraction. Owner selects this timing change.

## Decision

Opt in through `configs/compute/durable-recovery.yaml`'s versioned operational flag. Native
metadata and remote training/capability admission reserve their bounded next local writes
plus20GB, and preserve the133GBtotal new-artifact ceiling. Before the local extraction/analysis
process starts, freshly measure the full remaining allocation plus20GB and stop if insufficient.
Keep all layers/both positions/full caches, W/C/readout/recipe/seed/rules and immutable Results.
No fake df value, unmeasured cleanup, lowered20GBfloor, enlarged133GB/compute/remote envelope,
automatic old-artifact deletion, or inferred future capacity. Historical/default nonopted
admission retains the original full-allocation guard.

## Consequences

Remote work can proceed before the owner's later cleanup. Receipts distinguish current-write
admission from unconfirmed future cache headroom. Insufficient current/late headroom remains
a finite resource stop. Tests cover both timing policies, immediate-write/floor/ceiling failures
and the pre-extraction stop. Rebind the exact source/config/operator review before native use;
no fresh scientific design/full review or extra native numerical check is introduced.

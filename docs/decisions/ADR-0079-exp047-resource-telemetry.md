# ADR-0079: Collect the original EXP-047 resource fields without process starts

**Date:** 2026-11-19
**Status:** accepted (owner's autonomous technical repair direction; exact pre-use required)

Two failed combined dry attempts used the exact original monitor. The
[second stop](../log/2026-11-19-exp047-resource-telemetry-second-stop.md)
confirms latency from three sequential command executions during the
transport phase. Preserve both failed receipts. A complete monitored dry
receipt remains required before releasing development or final.

Read the same four host telemetry quantities using the Darwin interfaces
invoked by the installed commands. The owner removed the per-sample
acquisition deadline before review. The 100 ms polling setting governs
the interval between checks. Successful acquisition requires a valid
current sample. Enforce the memory floor, pressure, swapout and compressor
checks, enclosing process watchdog, and IO and publication bounds.
Keep the original sealed bank.

Charge 1,016 seconds from the two failed resource attempts and run the
combined original admission under the remaining 6,184 seconds. This is
a resource repair, with no new authoring, reader, audit or scoring scope.
Bind its independent pre-use to the exact stopped attempts, original seal
and changed implementation. Preserve the original material review in all
seal bindings and use the new approved commit only for the measured
implementation check. No final access or outcome is presumed.

# EXP-047 process memory telemetry confirmation

**PASS** for exact implementation `b36eec3fd3b2f83fa63c2d4e0ed8d4f5cb945da9` in the same independent Sol 6.2/high context. The available preview matched and the verifier exited 0 with 45 selected tests. Local release verification passed with the seal, all three stopped resource attempts and the carried debit.

Journal SHA-256 `0679f5c2101eb1fc51e84beda15cea4e6400b8784b5a4fe5f7d91115d0e4a59c`.

```json
{
  "verdict": "PASS",
  "review_head": "b36eec3fd3b2f83fa63c2d4e0ed8d4f5cb945da9",
  "findings": [],
  "evidence": {
    "process_counters": "Inert sampling found 12 snapshots where current footprint exceeded the reported peak, by up to 16,384 bytes. The fix charges the larger value, requires positive RSS and footprint, and reports incomplete telemetry through the existing OSError path.",
    "bindings": "The repair binds all three unaccepted stops and the original seal and material terminal. The 1,051-second prior charge leaves 6,149 seconds under the original watchdog.",
    "verifier": "Exited 0 with 45 tests passed. The specified implementation paths matched the checked-out head ade3e53b136b8b1210d6c79bced665e8bde81e3a."
  },
  "limits": "Review covered the supplied diff, inert evidence, and exact verifier. A complete monitored dry remains required before release."
}
```

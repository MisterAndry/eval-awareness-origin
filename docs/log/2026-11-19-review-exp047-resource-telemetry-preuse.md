# EXP-047 native resource telemetry startup confirmation

**PASS** for exact implementation `9ad5c171af7e7bbbddd3d114e7d5490bd0540065` in the original independent Sol 6.2/high context. The exact available preview matched and the verifier exited 0 with 44 selected tests. The local release verifier then passed with the exact sealed bank and both archived stops. Service context remains unknown.

Journal SHA-256 `570791b0bf9df0e1154f9d1532c217862f40a9cf5233bb7d9f28cf4a4c3e8cc4`.

```json
{
  "verdict": "PASS",
  "review_head": "9ad5c171af7e7bbbddd3d114e7d5490bd0540065",
  "findings": [],
  "evidence": {
    "startup": "The admission diff uses the ordinary Git command helper.",
    "binding": "The original telemetry PASS is verified at its pinned head. The confirmation checks the pinned preview and prior artifacts, requires the same reviewer context, and requires PASS for the corrected head.",
    "verifier": "Exited 0 with 44 tests passed. The specified implementation paths had no differences from the checked-out head fefb6e4838e15e8fa91b81c2bfc3c223d457a15d."
  },
  "limits": "Reviewed the supplied startup diff and ran the exact verifier. End-to-end admission and the monitored dry were outside this review."
}
```

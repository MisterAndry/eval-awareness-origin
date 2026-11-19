# EXP-047 initial resource telemetry pre-use

**PASS** for exact implementation `e3e823c254447a75985690440034d3f91685baac`. One independent fresh Sol 6.2/high context. The authorized verifier exited 0 with 44 tests. Available client preview matched.

Journal SHA-256 `58ee99028cd4acf643fa43d4a58d4b35e088ca35cbd11a6f766f4906790d5ac2`.

```json
{
  "verdict": "PASS",
  "review_head": "e3e823c254447a75985690440034d3f91685baac",
  "findings": [],
  "evidence": {
    "verifier": "Exited 0 with 44 tests passed. The specified implementation paths matched the checked-out pin head 60169f7094b6127c7fc0958c464701a85940c474.",
    "bindings": "The repair requires both exact stop hashes, absence of accepted.json in each archive, and the original committed seal pointer. The repair review also binds the material terminal hash. The original material review still binds the seal.",
    "telemetry": "Fresh native Darwin reads supply the original four fields and reject failed or malformed samples. The owner removed the 100 ms acquisition cutoff and retained the polling interval. The packet reports 96 matching field observations across 24 comparisons.",
    "budget_and_gates": "The enclosing watchdog deducts 1,016 charged seconds from 7,200, leaving 6,184 seconds. The memory and process checks, output bounds, and scientific gates remain binding."
  },
  "limits": "Scoped resource pre-use review based on the supplied packet and verifier. The archived receipts were not independently rehashed, and a complete monitored dry receipt remains required before release."
}
```

A later model-free invocation of the resource admission verifier uncovered an incorrect call to the `git show` helper. No dry process had started. Use the common Git command helper and confirm the small exact change in this context.

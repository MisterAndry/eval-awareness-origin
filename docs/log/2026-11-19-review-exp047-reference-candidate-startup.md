# EXP-047 reference candidate startup correction

**PASS** for the corrected ADR-0074 material startup at reviewed HEAD `59b4ffbb849d5c13644bfa1d6327a090084ddfcc`. Same Sol 6.2/high context as the original FIX; its actual available client preview matched. The verification completed
with exit 0. Reported usage 360193 input and 6953 output tokens.

Verification stdout:

```text
f008b963c85ae1ad96d10015480c0c02fc4a029f
59b4ffbb849d5c13644bfa1d6327a090084ddfcc
........................................                                 [100%]
40 passed in 1.38s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "59b4ffbb849d5c13644bfa1d6327a090084ddfcc",
  "findings": [
    {
      "scope": "Startup accounting",
      "detail": "The reference route now uses its own sibling, material-reference-candidate-cpu.json. Other routes retain material-cpu.json. The change preserves the CPU and elapsed limits and the release, boot, and resume checks."
    },
    {
      "scope": "Regression",
      "detail": "The regression prepopulates the historical accounting file, reaches the reference route's accounting constructor, and verifies that the reference path is distinct and absent, the historical bytes are intact, and the release digest, boot identifier, and fresh-start flag reach the constructor."
    },
    {
      "scope": "Same-context confirmation",
      "detail": "The verifier selects the dedicated startup confirmation and review-startup.json pin. It continues to require the preserved original FIX-BEFORE-USE journal, the same reviewer context, the exact verification command, and a PASS for this implementation head. The earlier verdicts stand."
    }
  ],
  "evidence": [
    "The supplied startup trace exited 1 at CPU accounting with the error 'existing material accounting requires resume'.",
    "The exact verification command ran once. The original process exited 0 with 40 tests passed in 1.38 seconds.",
    "Checkout HEAD was f008b963c85ae1ad96d10015480c0c02fc4a029f. The scoped diff against the requested implementation head was empty."
  ],
  "limits": [
    "The regression stops at accounting initialization. Live startup, material and scientific execution, and the eventual confirmation journal are outside this targeted check.",
    "Service-side context and routing remain unknown."
  ]
}
```

Journal SHA-256 `000e94c081aa089819b38cf874e663872ebfcf6fcc5266f1476c63e6588d77be`. The initial and first correction review records preserve the earlier verdicts.

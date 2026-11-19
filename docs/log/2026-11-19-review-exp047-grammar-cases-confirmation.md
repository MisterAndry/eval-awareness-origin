# EXP-047 reference-case same-context pre-use confirmation

**PASS** at exact head `5ff90e2fd7702f424b2f96e351dc60612c07dd9a` in the original independent Sol 6.2/high context.
The three initial findings are resolved. The focused 32 tests passed with exit 0.
The command printed the live and reviewed heads and verified an empty implementation diff.

Reported 96169 input and 3722 output tokens.
Journal SHA-256 `1615dd677c1be3f4cc39fe57c5cb5358e0aa7dfa4c4c10cad18ce0c55236f6f8`.

```json
{
  "verdict": "PASS",
  "review_head": "5ff90e2fd7702f424b2f96e351dc60612c07dd9a",
  "findings": [
    "Resolved. The confirmation command printed both commit IDs, found no differences in the specified implementation paths and exited 0 with 32 passing tests. The earlier count of 37 included five tests outside this selection.",
    "Resolved. The material profile now specifies the authorized offline pytest invocation. All four supplied preview records have refreshed receipt hashes and preserve their packet and context hashes.",
    "Resolved. The verifier rejects an ambiguous outcome carrying any nonempty quote. The updated regression test exercises that rejection."
  ],
  "evidence": {
    "live_head": "a639215f6d54e96a7ecc46c163ded59e8bd77538",
    "implementation_diff": "empty for src, scripts, tests, configs, pyproject.toml and uv.lock",
    "exit_code": 0,
    "pytest_stdout": "32 passed in 1.05s",
    "command_runs": 1
  },
  "limits": [
    "This confirmation covers only the three prior findings. Preview recapture was assessed from the supplied records.",
    "The commit comparison covers the listed paths. Final material assembly and scientific execution remain outside scope."
  ]
}
```

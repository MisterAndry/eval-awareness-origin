# EXP-047 ADR-0064 exact pre-use confirmation

**PASS** for the four changed risks at reviewed HEAD `d0fbf5436c1e4fad94dabb81ee3e92b68ae4f358`. One fresh Sol 6.2/high context in the existing host profile. Its actual available client preview matched. The verification completed
with exit 0. Reported usage 30129 input and 1217 output tokens, 4.844912 local CPU seconds.

Verification stdout:

```text
..................                                                       [100%]
18 passed in 0.67s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "d0fbf5436c1e4fad94dabb81ee3e92b68ae4f358",
  "findings": [
    "The measured consumer’s seal verifier loads the reviewed preflight and compares the eight sealed fallback packet digests in slot order. It also checks fallback and custodian slot coverage.",
    "Material admission verifies the stopped Sol and diagnostic context digests against the plan. Fresh role results are checked against both digests at runtime, and the seal verifier repeats the exclusion for all eight fallback roles and 16 custodians.",
    "Diagnostic accounting reconciles one call, 28,837 input tokens, 2,921 output tokens, and 1,868,424 retained bytes against the pinned evidence. The tokens stay in the diagnostic allocation, and the retained bytes count toward combined material client storage. CPU accounting rejects missing or invalid core counts.",
    "Material execution writes a release-bound spent marker before staging. The marker sits outside both movable directories, so archiving both leaves the replay check in place. The seal verifier also requires the marker."
  ],
  "evidence": [
    "The authorized inert pytest command completed with exit code 0. All 18 tests passed.",
    "The supplied source shows that context_procedural_v5.verify_evidence invokes continuation.verify_seal_evidence on the audit continuation admission path.",
    "The supplied corrected preflight aggregate reports verification of all 464 frozen assignments, eight exact packet hashes, and the same first actual clean preview."
  ],
  "limits": [
    "This technical confirmation covers the four specified risks using the supplied source excerpt, supplied aggregates, and authorized inert tests. The review head is taken from the evidence packet.",
    "OpenAI is the shared provider. The backend remains unattested."
  ]
}
```

Journal SHA-256 `ce11a5aaa383c877d8e3eee3597946477f3a5e2731b57c7f7e8ac36bc12096fe`. The earlier unadmitted attempt remains in its own record. Full review: not due (targeted changes to existing custody and admission).

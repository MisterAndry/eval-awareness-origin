# EXP-047 independent review of the Terra route stop

**PASS** for classification and bounded interpretation at
`746a0e43e61cb72f8f0a8a03228a1e261f42c5b0`, launch `6941a80`.
Different fresh Sol 6.2/high context. Its actual normalized preview matched.
The required command returned14 passing tests and exit0 before the verdict.
Reported usage24969 input,1249 output and9.612701 local CPU seconds.
All three review contexts report113489/6357 tokens and30.279176 local CPU
seconds together. Safe packet and diagnostic counts only. PASS does not
admit a dataset, semantic assertion about missing references, or experiment.

## Original admitted actual-outcome response

```json
{
  "context": "session-dfe7ca6e0647a6f0",
  "input_tokens": 24969,
  "output_tokens": 1249,
  "process": "43346/1795003402958124000",
  "started_ns": 1795003402958124000,
  "ended_ns": 1795003464060272000,
  "input_sha256": "c96ab67ba948d670d13cc286dca7159758cfac0f81858b70134cb70ac7cf4fcf",
  "output_sha256": "bcec2a2be6fd7c4eccee4357a65bda126e54e60a938cab69bdfdf884690e8798",
  "journal_sha256": "da93136fde6e82faee7f65c5676437baac0e0cdf3c14b1a799cf37188eff1cea",
  "answer": {
    "verdict": "PASS",
    "review_head": "746a0e43e61cb72f8f0a8a03228a1e261f42c5b0",
    "findings": [
      "The Sol 6.2/medium fallback passed transport, closed JSON, and exact order and coverage for the first 59-item packet. The registered evidence and semantic guard stopped the run before any subsequent fallback packet.",
      "All 59 entries passed shape, label, exact quote, and evidence sufficiency checks in the read-only diagnostic projection. Unresolved flags or issues made 32 entries rejectable. The first rejected entry carried missing-reference, which appeared on 20 of the 32 rejectable entries. Flag types can overlap.",
      "The supervisor exited with code 0 and recorded a material technical stop. The stop fell outside the format replacement policy."
    ],
    "evidence": [
      "The outcome packet identifies 287a56d as the exact pre-use correction that passed and e14223c7e99d0a441dd8228d6a8a1614b5e9cdc8 as the live release.",
      "The supplied guard raises the reported evidence and semantic error when unresolved flags or issues are present and the intentional-conflict exception does not apply, even when the other checks pass.",
      "The required model-free test process was polled through successful completion. Its output corroborates the tested mechanics."
    ],
    "received_test": {
      "exit_code": 0,
      "stdout": "..............                                                           [100%]\n14 passed, 9 deselected in 2.03s\n"
    },
    "limits": [
      "This review used a fresh, independent context with the shared requested provider and model family.",
      "The observed outcome is supported by the supplied packet. The model-free tests did not observe the live fallback response.",
      "Counts beyond the first trigger describe the post-stop projection of the first packet. They do not establish the external semantic correctness of the flags.",
      "PASS applies only to corroboration of the observed stop and the bounded diagnostic counts. It authorizes no dataset or scientific release."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 9.612701000000001
}

```

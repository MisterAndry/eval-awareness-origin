# EXP-047 numeric author pre-use repair confirmation

**PASS** for the exact repaired boundary at
`fad9560c2ed807ccd9abbcef8668953e84de8384`. Actual execution
`54439bc52c85d3fac7013c6dfc5f105bcf354d3d`. Original
[pre-use FIX](2026-11-18-review-exp047-budget-initial-preuse.md) stands for the
earlier source. This scoped confirmation and that verified unaffected evidence
cover the new gate. Fresh requested Sol 6.2/high, same requested model as the
blind authors with separate context and effort. Worker writes paused.

The reviewer received 8 passed and exit 0 after polling its original command.
Reported 31940 input (15744 cached),1272 output (525 reasoning separately
reported),5.541776 local CPU seconds. Full research review not due (unchanged
scientific design and rule). No live inference was used for verification.

## Original repair confirmation receipt

```json
{
  "context": "session-032e1633b6187a08",
  "input_tokens": 31940,
  "output_tokens": 1272,
  "process": "94067/1794953012074625000",
  "started_ns": 1794953012074625000,
  "ended_ns": 1794953049366992000,
  "input_sha256": "b26e889da1a4e982b16daec88a2be276113e384c1994c5cb29a78867b52612d3",
  "output_sha256": "52c63b3391705e6a7b09dd748c530f546ca40b623ab0be386798472ddafafba5",
  "journal_sha256": "4698c42326d4ae3a0672bcaf9573a18868659a93d02cf2ce8215c5e8c0f2081d",
  "answer": {
    "verdict": "PASS",
    "review_head": "fad9560c2ed807ccd9abbcef8668953e84de8384",
    "findings": [
      {
        "status": "resolved",
        "finding": "Each trial records its index and packet hash before invocation. An invocation failure records a terminal disposition with each available usage counter or null, then re-raises and stops author selection. Raw responses remain in separate custody files.",
        "evidence": "The terminal handler covers the invocation wrapper, including the aggregate-token and resource-guard failures identified in the original review. The second-trial test checks that intent exists at invocation, covers both recorded and unavailable counters, and verifies that no third call occurs or candidate enters main custody."
      },
      {
        "status": "resolved",
        "finding": "The legend fixture isolates the word limit.",
        "evidence": "The fixture uses 39 words under a one-token-per-word stub. It exceeds the 38-word limit and stays within the third variant's 56-token limit."
      }
    ],
    "evidence": {
      "prior_gate": "The FIX-BEFORE-USE verdict for f0461e1983644b194eb46ced664e9e18161403a8 stands. This confirmation relies on the previously verified unaffected evidence. Exact packet pins, first-eligible selection, conditional audit, resource admission and the final one-shot remain applicable.",
      "review_allocation": "The review-only follow-up profile validates the requested gpt-6.2-sol/high allocation of 38000 input tokens, 4000 output tokens, 150 CPU seconds and 16000000 bytes per review. With the recorded initial review, the two planned review allocations total 126633 input tokens and 11247 output tokens, with at most 310 local CPU seconds and under 40 MB as recorded in the packet."
    },
    "verification": {
      "initial_session": 30021,
      "exit_code": 0,
      "stdout": "........                                                                 [100%]\n8 passed in 0.89s\n"
    },
    "limits": "Review covered the supplied changed-range evidence and one execution of the specified offline test command. The tests use inert fixtures. Post-call budget and resource failures were assessed from the supplied control flow. No author call or scientific evaluation occurred. Actual backend, hidden service context and service-reported token usage were unavailable."
  },
  "backend": "unattested",
  "local_cpu_seconds": 5.5417760000000005
}
```

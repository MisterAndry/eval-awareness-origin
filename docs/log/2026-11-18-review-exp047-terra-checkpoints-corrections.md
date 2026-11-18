# EXP-047 independent checkpoint correction confirmation

**PASS** at `287a56d10414d75fd86dd32f323c50fdc0545bff`, launch `0c0d8bf`.
The original FIX at `f672382` stays recorded. Fresh independent Sol 6.2/high
confirmation covers exactly its three corrected risks. Auth-ready preview
matched. The mandatory command completed with14 passed and exit0. This
context used32271 input,902 output and6.043113 local CPU seconds. The
combined reported pre-use usage is88520/5108. The isolated reviewer shares an
OpenAI provider and requested model family with other roles. Effective
service model and hidden context remain unattested. Complete operational
pre-use permits one fresh reviewed Terra route. No live result yet.

## Original accepted correction response

```json
{
  "context": "session-f670a6fd562ea82d",
  "input_tokens": 32271,
  "output_tokens": 902,
  "process": "39606/1795000158707247000",
  "started_ns": 1795000158707247000,
  "ended_ns": 1795000194163450000,
  "input_sha256": "54d4f45114a7d1758afcc12097f0faee6ed0706701583787604264d7b98e13a4",
  "output_sha256": "226de9d9150a381a6587216ae04c849dbdb6733543d3252fde9badc14c791f26",
  "journal_sha256": "17ef59d1741359185033c776360b5f5ef5f558c0958dc13c483dcb3b839d8a27",
  "answer": {
    "verdict": "PASS",
    "review_head": "287a56d10414d75fd86dd32f323c50fdc0545bff",
    "findings": [],
    "evidence": [
      "Material resume uses persisted boot identity and Darwin continuous monotonic timestamps for both the original deadline and the CPU accounting gap. Invalid timestamps, negative elapsed intervals, and boot mismatches fail the continuity check. The material guard and transport polling check the original continuous deadline.",
      "The resumed reader replacement path enforces the two-author-trial limit using the author selection count. Independent custody verification replays the author selection and enforces the same limit using the replayed usage count.",
      "Measured admission and saved seal replay use the same helper to derive the protocol, consumer, roles configuration, review, and launch profile bindings. Seal replay checks the saved bindings against those independent values before passing them to the audit verifier."
    ],
    "received_test": {
      "stdout": "..............                                                           [100%]\n14 passed, 9 deselected in 1.99s\n",
      "exit_code": 0
    },
    "limits": [
      "This targeted confirmation covers the three initial ADR-0063 findings for the shared-provider and isolated scopes. The original f672382 FIX verdict stands.",
      "Evidence is limited to the supplied diff, the reported Darwin probe and SDK documentation, and the model-free test run. The verification command did not independently resolve the repository HEAD.",
      "No scientific or live result is established."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 6.043113
}

```

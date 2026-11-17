# EXP-047 context storage independent pre-use review

**PASS** for the exact prospective storage-only route at
`18a17537175486bf75c7921d9a8f30a080c285c5`. Actual execution
`87da67b364c92e53cf49499b252e316b919f7968`. Fresh Sol 6.2/high request,
same requested model as author with different effort and isolated context.
Worker writes paused. The one command returned 3 passed and exit 0 after
polling its original process. Reported usage 41515 input,1568 output and
8.978294 local CPU seconds. This is model-free boundary verification.
Historical stops stand; no scientific result or endpoint change.

## Original accepted pre-use receipt

```json
{
  "context": "session-e1d321a30a3fd4cb",
  "input_tokens": 41515,
  "output_tokens": 1568,
  "process": "95708/1794954673698073000",
  "started_ns": 1794954673698073000,
  "ended_ns": 1794954720690239000,
  "input_sha256": "4a1a7d4bdf3603937140da1a72067c1fc87e10985d133319262a405168f9958c",
  "output_sha256": "05ada75eb59eec4d3c59e2d24358fdd9b39c79057364e93d1258c81408847569",
  "journal_sha256": "57704d61b619c80de33a5fb6079b1a2bdd0ed5bc3d9ebe7cec9797c5834ed8ad",
  "answer": {
    "verdict": "PASS",
    "review_head": "18a17537175486bf75c7921d9a8f30a080c285c5",
    "findings": [
      "The v2 material, launch, and integration paths bind to ADR-0058 and use fresh custody. The route retains the pinned catalog, normalized role contexts, and exact ordered author packets. It reuses the numeric selection rules for one fresh candidate and one complete independent audit.",
      "The local allocation rises to 3000000 bytes per context and 129000000 bytes for up to 43 contexts. Custody verification retains its 41-context limit and scales its byte limit with the profile. Author trials use a separate sibling path. The 512 length ceiling, token, CPU, wall, audit-output, scientific, and blind limits remain in force.",
      "The prior reader0 stop is terminal. The safe record reports 2005263 local context bytes against a 2000000-byte cap, with no completed turn, accepted process receipt, or substantive audit result."
    ],
    "stdout": "...                                                                      [100%]\n3 passed in 1.69s\n",
    "exit_status": 0,
    "evidence": [
      "The declared command passed all three selected tests, including verification of all seven retained context receipts and comparison of the old and new author packet bytes, catalog pin, and normalized context pins.",
      "The retained model-free loopback run completed with a 195000-byte dummy packet and an 80000-byte inert response. Its combined sampled runtime and attached-evidence estimate was 2314686 bytes, leaving 685314 bytes below the new cap. The fixture recorded zero provider inference calls and rejected requests carrying authorization."
    ],
    "limits": [
      "This is the scoped pre-use review of the supplied c5e09a3..18a1753 patch and evidence. The declared test command did not independently attest the checkout commit.",
      "The loopback estimate provides sampled local storage evidence. Active subscription service state, effective backend, maximum runtime storage, and the precise trigger instant of the prior stop remain unverified.",
      "No historical responses, raw bank, scores, or credential contents were accessed. The fresh audit, distinct actual-result review, and scientific gates remain pending."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 8.978294
}
```

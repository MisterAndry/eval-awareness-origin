# EXP-047 independent ADR-0064 actual-outcome review

**PASS** for the observed transport stop and bounded interpretation at `ff0a5b59c50f7e8f6189f72080e61e7a8bf43119`,
launch `fdb464d`. A different fresh Sol 6.2/high context independently
checked the safe aggregate evidence and exact stop scope. Its actual
client preview matched, and the mandatory verification returned
`18 passed in 0.73s` and exit 0 before the verdict.

This review used 25525 input, 1411 output
tokens and 5.163366 local CPU seconds. All three
review attempts together report 123470 input and 6836 output tokens,
with at most 310.008278 charged CPU seconds and 8674200 retained bytes.
The result journal SHA-256 is `64a52a0af1273d4c273a18122fb53f845574a93b719952753bf264c25f00f7e2`.

The original response describes the retained historical material as
“previously finalized”. The historical stopped bank is unsealed; the
wording does not change the admitted interpretation of the new stop.
Full review: not due (technical transport outcome under existing gates).

## Original admitted response

```json
{
  "verdict": "PASS",
  "review_head": "ff0a5b59c50f7e8f6189f72080e61e7a8bf43119",
  "findings": [
    "The supplied record distinguishes the earlier targeted pre-use PASS for four separate changes at d0fbf5436c1e4fad94dabb81ee3e92b68ae4f358 from the single authorized live run at af0f8a0fe3a11a6028db0d008ec8424eacd67710. The live run reused all 16 accepted upstream journals, verified the frozen 464-item fallback union, and spent two new fallback attempts after charging 18 historical material contexts.",
    "Packet 1 completed with ordered coverage and passed the existing guards on all 59 assigned items. The original fallback had 32 guard rejections on those same items, versus zero on the clarified packet. This descriptive comparison cannot establish a causal prompt effect or acceptance across the full 464-item union.",
    "Packet 2 ended with terminal turn.failed after an SSE idle timeout. It had no completed role process receipt, final response, or reported usage. The worker recorded technical-stop with reason 'role transport failed; attempt spent' and 20 contexts spent. Worker exit 0 records normal termination after handling that stop. The continuation did not complete.",
    "The stop record reports zero custodian attempts and no retry, third packet, seal, dry run, resource smoke, development, or scientific final. The continuation remained unsealed, with separate custody and a durable spent marker. The previously finalized material remains under its existing custody.",
    "The only reported new usage is packet 1's 30,291 input and 8,546 output tokens. Packet 2 usage is unknown, so a complete new token total is unsupported. The reported worker wall time is 872.722115 seconds and the separate real-time reading is 872.69 seconds. Process-tree CPU was 245.76 seconds, comprising 67.26 user and 178.50 system seconds. The 1182.233588-second historical debit was conservative accounting. These figures do not establish packet-specific CPU costs or a scientific measurement."
  ],
  "evidence": {
    "offline_verification": {
      "exit_code": 0,
      "stdout_summary": "18 passed in 0.73s"
    },
    "terminal_control": "The supplied excerpt raises 'role transport failed; attempt spent' on a nonzero role subprocess return and shows domain stop handling that records technical-stop, contexts_spent and the stop artifact digest.",
    "recorded_sha256": {
      "material_release": "b5051c62696e47f3619b5992ccfead605060e9fe56b93f5b385d4a2ec799e0ce",
      "packet_1_journal": "07ff4eb89e9a480df59cce6493a235c5fa62c72f56ce7569aaec5c7f17698c2c",
      "packet_2_journal": "1e8299189f0b7ac0621906407573e57b68d353cb69d97f9a2a87fc8f9eec94bc",
      "domain_stop": "cc3e76c68d7dfbb3ba659c8b0d6a6f6e0d79f91e031c8b4a631e321ab4c05227",
      "worker_stdout": "e458b49f4efd46fb1c45ede71925a5075aa7a210533fe2d3c6c5fe19d9ae687b",
      "supervisor_exit": "a6121dab5922eb27da052d08ade341a8ed0d5301927c2cce20454769affb3773"
    }
  },
  "limits": [
    "PASS applies to the recorded technical stop and bounded diagnostic claims. The SSE evidence establishes the observed transport symptom. Its underlying cause remains undetermined.",
    "The review used the supplied safe aggregates and excerpts and one successful run of the specified offline test. The review HEAD, artifact digests, and custody state are taken from the supplied evidence without independent repository or artifact verification.",
    "No live retry or new material inference was performed."
  ]
}
```

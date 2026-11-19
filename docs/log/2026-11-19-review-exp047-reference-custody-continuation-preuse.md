# EXP-047 adjudication outcome and remaining custody pre-use

**PASS** for the ADR-0075 adjudication outcome and ADR-0076 continuation at reviewed HEAD `7d6c339f3eaa29b43752efb6c96e8b6dae32323e`. Fresh independent Sol 6.2/high; its actual available client preview matched. The verification completed
with exit 0. Reported usage 81440 input and 3722 output tokens.

Verification stdout:

```text
2026-11-19 13:49:21.263 xcodebuild[91993:3118700]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 13:49:21.625 xcodebuild[91993:3118699] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
2979b72986ed91f382493fe1cbacf8ac2ed31b92
7d6c339f3eaa29b43752efb6c96e8b6dae32323e
..........................................                               [100%]
42 passed in 1.42s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "7d6c339f3eaa29b43752efb6c96e8b6dae32323e",
  "findings": [],
  "evidence": [
    "ADR-0075 accepted the Astra adjudication for custody packet 3. It covered the original 59 ordered items, with zero semantic problems, zero unresolved final reads, and zero late concerns. All 35 original-reader concerns fell within the frozen fallback union. The continuation checks the replay against the pinned packet, final evidence, and union. The original Sol refusal and its independent review remain historical evidence.",
    "The continuation stages the pinned bank and assembly, replays both original authors and the initial independent grammar receipt, and preserves 25 ordered journals covering 16 readers, six fallback packets, and custody packets 1–3. The inert run verified all 25 journals with zero new model calls and identified custodian-3, the fourth packet, as the first pending assignment.",
    "Replay uses the assigned historical contexts and profiles. The mixed custody manifest permits Astra/high only for packet 3. The 13 remaining assignments use fresh Sol 6.2/high contexts and the adjudicated wording, with prior verdicts withheld. The audit records both the repeated assignment and prior exposure.",
    "The continued route carries the original continuous elapsed deadline, 847 rounded local CPU seconds, and prior client-context and storage charges. It counts the original refusal as spent. The measured pre-development path checks seal metadata, journal pins, and bank bindings without opening the private bank.",
    "Item order, interval and coverage requirements, the frozen union, and the late-concern and semantic stop rules remain in force. The original loader inventory admission, resource dry run, smoke run, development gate, and conditional one-shot final remain downstream of exact sealed custody.",
    "The authorized verifier found no diff across the scoped implementation paths and exited 0 with all 42 selected tests passing."
  ],
  "limits": [
    "This review covers ADR-0075 packet acceptance and ADR-0076 changed-risk pre-use. The 13 remaining custody assignments, seal, resource admission, development, and any conditional final remain pending.",
    "The review used the supplied safe evidence and authorized verifier. It did not inspect the private bank, judgment text, or raw role packets. Astra service context remains unknown.",
    "The five coordinator consistency tests were outside the authorized reviewer command."
  ]
}
```

Journal SHA-256 `528d9f6d81d607a15870fdd67ec82d64f215158d3cbd0e961307f9ee0a01d418`. Earlier stop, review and adjudication evidence remains preserved.

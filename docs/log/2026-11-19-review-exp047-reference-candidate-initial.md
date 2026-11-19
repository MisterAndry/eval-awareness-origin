# EXP-047 early outcome and full material initial pre-use

**PASS** for the ADR-0073 early result. **FIX-BEFORE-USE** for the ADR-0074 full material route at `274a5aee2a6523e4abccb77db9ae086a3365e7e2`. One fresh Sol 6.2/high context used the pinned client and the read-only verifier. The exact command printed the release and reviewed heads and exited 0. No banks or raw role inputs were sent. Service context remains unknown.

Journal SHA-256 `367c8113f6cf03111bab13eb872051da6e8c3dfe9c55d49e295f1311f7911783`. Reported use 97228 input tokens, 5105 output tokens and 15.513774 local CPU seconds.

```text
2026-11-19 09:18:05.009 xcodebuild[79257:2886483]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 09:18:05.369 xcodebuild[79257:2886482] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
c6be07941055b929c0abc2086ebbd3a1508dade3
274a5aee2a6523e4abccb77db9ae086a3365e7e2
.....................................                                    [100%]
37 passed in 1.37s
```

Original review answer

```json
{
  "verdict": "FIX-BEFORE-USE",
  "review_head": "c6be07941055b929c0abc2086ebbd3a1508dade3",
  "findings": [
    {
      "scope": "ADR-0073 early grammar gate",
      "status": "PASS",
      "detail": "The terminal and safe checkpoint agree on the selected prose-0 and table-0 responses, their ordered journal and packet pins, the grammar digest, and the independent audit journal. The terminal records two complete legends, four successful reference cases, and five passing comparisons. This was a grammar-only admission. No bank, reader assignment, material assembly, resource admission, or scientific execution occurred at this gate."
    },
    {
      "scope": "ADR-0074 physical journal staging",
      "status": "FIX-BEFORE-USE",
      "detail": "On resume, context_grammar_material.replay accepts an existing author-prose or author-table directory symlink to the original journal directory. The per-file checks follow the linked parent and can pass for every file, including when the staged path and historical path refer to the same physical files. Replay must verify that each staged author directory is physically separate before assembly proceeds."
    },
    {
      "scope": "ADR-0074 sealed author binding",
      "status": "FIX-BEFORE-USE",
      "detail": "verify_sealed_checkpoint checks the prior checkpoint and ordered journal digests. The paired audit consumer checks the session launch and response hashes against aggregate hashes supplied by the seal itself. The supplied verifier changes leave these checks disconnected. Seal verification must also derive the expected aggregate input and output hashes from the two admitted author receipts and compare them with the sealed bindings."
    }
  ],
  "evidence": [
    {
      "check": "Exact verification command",
      "result": "Ran once and polled the same process to exit 0. The command resolved HEAD to c6be07941055b929c0abc2086ebbd3a1508dade3 and the implementation baseline to 274a5aee2a6523e4abccb77db9ae086a3365e7e2. The scoped diff was empty and all 37 selected tests passed."
    },
    {
      "check": "Early receipt",
      "result": "The early review head is ad1dd126fb009e3b546b78df1595dba8aa082a57. Terminal digest 74063c0dd54522591f98a859b2bfe7225d9d8d8863d12b25a6b6de3f49b31cba agrees with the safe checkpoint. Both selected authors passed 5,184 stress rows, with complete maxima of 392 and 374 tokens."
    },
    {
      "check": "Material role and audit route",
      "result": "The source reconstructs and validates the early packets and journals locally, checks historical context separation, and disables new author invocation on the candidate profile. The candidate takes the fresh Terra reader, Astra discrepancy, and Sol 6.2 custodian paths. The initial full item audit remains on that path, and the seal consumer requires 16 custodian sessions."
    },
    {
      "check": "Inherited admissions",
      "result": "The selected integration test verifies equality with the inherited configuration after substituting the route identity and four custody and output locations. The measured route still consumes sealed custody and uses the existing resource, development, and conditional final gates. The early grammar receipt supplies only the grammar prerequisite."
    }
  ],
  "limits": [
    "The review used the supplied safe packet and the single authorized verification command. Private role material, raw data, and the closed numerical checks were outside the review.",
    "Client context separation is supported by the supplied custody evidence and replay checks. Service-side routing and context remain unknown.",
    "The supplied reference-candidate outcome verifier binds a material seal or stop. The binding for a later independent review of resource admission, development, and any conditional final outcome remains unverified."
  ]
}
```

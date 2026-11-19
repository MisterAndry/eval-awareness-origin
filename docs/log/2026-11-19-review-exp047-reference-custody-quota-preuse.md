# EXP-047 subscription recovery pre-use

**PASS** for the ADR-0077 actual stop and ADR-0078 exact recovery at reviewed HEAD `6d4e368fa5322e061719e863ea19bb9f3af2c6c1`. Fresh independent Sol 6.2/high; its actual available client preview matched. The verification completed
with exit 0. Reported usage 74824 input and 1905 output tokens.

Verification stdout:

```text
2026-11-19 14:33:26.239 xcodebuild[94984:3168392]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 14:33:26.672 xcodebuild[94984:3168390] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
392b968a510202204c51e317473e9523045bea8e
6d4e368fa5322e061719e863ea19bb9f3af2c6c1
...........................................                              [100%]
43 passed in 1.56s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "6d4e368fa5322e061719e863ea19bb9f3af2c6c1",
  "findings": [],
  "evidence": [
    "The ADR-0077 terminal records accepted Astra/high custody packets four and five, with 59 assignments each. Packet six ended in an external subscription usage-limit refusal with error followed by turn.failed. The attempt was charged, bringing the total to 33 contexts. It yielded no full role response, completed-role receipt, reported usage, or semantic verdict. The bank remained unsealed and all scientific stages remained pending.",
    "The subsequent read-only official account status showed 3 percent usage in the primary window, 0 percent in the secondary window, and no active limit indicator.",
    "The ADR-0078 replay plan pins 27 accepted material journals, including five custody packets, and retains the original assignments for both authors. The inert replay reported 27 journals replayed and zero new model calls. Its first pending slot was custodian-5, the sixth assignment, with SHA-256 b9e9d33c998dbabede1b0b13533f580492465102cae2081fdc8f1f418d2e665b, identical to the refused packet.",
    "Stage and measured admission bind the bank to the original assembly and regular path at artifacts/EXP-047/custody-v5-reference-candidate/final.jsonl. The quota custody path rejects shadow files and symlinks and stages no additional bank copy. The archive and accounting paths preserve prior custody evidence and carry provider context and storage charges. The original wall-time origin remains in force, and 865 prior rounded CPU seconds plus 30 for ADR-0077 yield 895 carried seconds.",
    "Historical slots retain their assigned profiles and contexts. Pending custody slots use the same Astra/high profile in fresh quota contexts, with the failed sixth context excluded from reuse and its journal preserved. The measured configuration retains the scientific endpoints, thresholds, and resource ceilings. Semantic, coverage, late-concern, one-shot, and independent outcome-review gates remain binding.",
    "The authorized offline command ran once and its original process exited 0. Git resolved the implementation head and the later HEAD 392b968a510202204c51e317473e9523045bea8e. The scoped diff was empty and all 43 selected tests passed."
  ],
  "limits": [
    "The review was limited to the supplied source, safe aggregates, and the authorized offline verifier. Raw bank contents, author answers, and provider journals were not independently inspected.",
    "The account status was a point-in-time observation. The offline verification produced no live custody response, seal, or scientific result."
  ]
}
```

Journal SHA-256 `5ebf3921016e7e6290a3ace0ecc99c72b4f3dbf3dfd9c64abdf44f11c4059208`. Earlier stop, review and adjudication evidence remains preserved.

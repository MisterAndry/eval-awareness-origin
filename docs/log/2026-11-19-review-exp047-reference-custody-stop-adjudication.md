# EXP-047 reference custody stop and exact adjudication pre-use

**PASS** for the ADR-0074 actual stop and ADR-0075 blind adjudication at `4bc14870ae587c7f12079c1b1caea7bb95bd1e74`. Fresh independent Sol 6.2/high with an exact client preview and successful read-only verification. The review received safe diagnostics and changed source. Provider context and routing remain unknown.

Journal SHA-256 `e57f9869087b85c7ee22d7023264e496a4e834bcdd6d77c87702f45ebc7e476a`. Reported use 33304 input tokens, 2400 output tokens and 7.062167 local CPU seconds.

```text
2026-11-19 13:24:00.330 xcodebuild[90502:3095459]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 13:24:00.787 xcodebuild[90502:3095458] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
9851ac51e66d736d9550b3e2ca3e898d29abe50e
4bc14870ae587c7f12079c1b1caea7bb95bd1e74
........................................                                 [100%]
40 passed in 1.33s
```

Original review answer

```json
{
  "verdict": "PASS",
  "review_head": "4bc14870ae587c7f12079c1b1caea7bb95bd1e74",
  "findings": [],
  "evidence": [
    "The ADR-0074 terminal records a technical stop at the original guard's unresolved final wording or semantic problem gate after 28 contexts. The aggregate receipt reports 59 ordered rows, 12 semantic flags paired with inadequate original reads, 21 original-reader concerns, and zero late concerns. All 12 flagged rows were in the frozen fallback union. All 59 final reads were marked adequate and resolved. The aggregate leaves the intended meaning of the 12 flags unresolved.",
    "The stop record reports no seal, resource admission, scientific execution, development, or scoring.",
    "The implementation verifies the original assignment and journal, then inserts the clarification after the no-tools guard while preserving the packet body byte for byte. This preserves record order, original reads, final responses, labels, and evidence. The original verdict stays in its journal, and the adjudicator packet carries neither that verdict nor its rationales.",
    "The clarification distinguishes original-reader deficiencies from final adequacy, resolution, and substantive semantic defects. The strict result gates retain their thresholds, including rejection of late concerns outside the reference run's frozen fallback union.",
    "The reviewed plan binds the terminal, original journal, original packet, clarified packet, and verified launch preview. The preview receipt reports a matching client context. The run requires a fresh tool-disabled Astra/high custodian context, checks for context reuse, and records the attempt before the call.",
    "ADR-0075 authorizes one blind adjudication of the third packet. A passing packet is eligible for later exact checkpoint replay with the accepted prefix under a separate review.",
    "The authorized offline command exited 0 with 40 tests passed. Its scoped diff was clean between the implementation head and the observed HEAD 9851ac51e66d736d9550b3e2ca3e898d29abe50e."
  ],
  "limits": [
    "The terminal and aggregate receipts support the reported stop and diagnostic counts. Review of the individual judgments is reserved for the blind adjudicator with the full packet.",
    "Test verification covered the authorized 40-test selection. The broader 45-test check that includes repository consistency was outside the authorized command.",
    "This verdict covers one blind adjudication. Checkpoint replay, bank sealing, resource admission, and scientific execution are outside this approval."
  ]
}
```

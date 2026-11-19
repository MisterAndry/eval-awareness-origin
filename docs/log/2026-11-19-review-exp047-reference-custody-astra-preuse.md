# EXP-047 Sol stop and Astra custody pre-use

**PASS** for the ADR-0076 actual stop and ADR-0077 Astra continuation at reviewed HEAD `0497fbae5f99c5fceeaf3d9949c0166430253414`. Fresh independent Sol 6.2/high; its actual available client preview matched. The verification completed
with exit 0. Reported usage 71446 input and 2399 output tokens.

Verification stdout:

```text
2026-11-19 14:03:55.138 xcodebuild[93000:3131905]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 14:03:55.523 xcodebuild[93000:3131904] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
362f2eeb0829a39ade138b910c54666ef981b197
0497fbae5f99c5fceeaf3d9949c0166430253414
..........................................                               [100%]
42 passed in 1.51s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "0497fbae5f99c5fceeaf3d9949c0166430253414",
  "findings": [
    "ADR-0076 closed at the first new assignment, the fourth custody packet, after replaying 25 accepted journals. The Sol 6.2/high response covered 59 rows and triggered the unresolved final wording/semantic problem guard. Its 20 semantic flags remain binding to that historical attempt. All 20 were in the frozen fallback union and paired with final reads marked adequate and resolved. The packet reported 29 original-reader concerns, zero unresolved final reads and zero late concerns. The aggregate establishes that the flags and accepted final reads coexisted and cannot establish which assessment was correct. The supervisor exited 0 after 327.39 wall seconds and 17.61 local CPU seconds. The terminal records a technical stop at 30 contexts spent, with no seal or scientific result.",
    "ADR-0077 retains the bank, both authors, both Terra reader tracks, all Astra fallback results and the full ordered 25-journal prefix, including the first two Sol custody journals and the accepted third Astra journal. The inert replay reached custodian-3 with the pinned fourth-packet digest and zero new model calls. Only that historical assignment is repeated. It and the remaining assignments use the existing tool-disabled Astra/high custodian profile in blind contexts. The supplied range introduces no launch profile and leaves packet construction, the original-versus-final read distinction and the semantic, evidence and late-concern stop gates intact.",
    "The material and measured paths both enforce custody identities by slot. Transport verifies the assigned context and profile. Sealed measured consumption binds the committed route plan, both parent terminals, the accepted adjudication, assembly, fallback, bank and ordered prefix. The Astra route has distinct release, custody, measured-attempt, resource, scratch-context and terminal paths. Staging rejects symlink aliases and an existing file that aliases the original evidence file.",
    "Both prior refusals remain spent. The Astra route carries forward prior input and storage accounting, includes the stopped Sol continuation's scratch and custody storage, and registers its fourth context as prior exposure. The CPU debit is 865 rounded seconds, the previous 847 plus 18 for the 17.61-second stop. The deadline remains anchored to the pinned original intent's continuous_ns. The measured configuration test confirms the same scientific and resource envelope after substituting the route paths and ID. Thresholds, candidates, scientific recipe and one-shot rules are unchanged."
  ],
  "evidence": {
    "adr_0076_review_head": "7d6c339f3eaa29b43752efb6c96e8b6dae32323e",
    "adr_0076_release_sha256": "339a0df5cfe5fa0b6f2987eba54138106f91aa7e19d2436b41aad42eaba5324b",
    "adr_0076_terminal_sha256": "99ca97962c15e2c9501a9a3ed81f4ba66d4cdfd74bfed377d860b676ca361dc3",
    "adr_0076_stop_sha256": "60066173e2c68f8603a7a72acc97cf39eb59585e6d49a2a712f61b02c26ee0fe",
    "refused_third_journal_sha256": "83aca292969720b3a1d3e25dbaabf5e4cfb9b6f90da6b50863c85a84dc7c2889",
    "refused_fourth_journal_sha256": "63c0c68743bccc1734840263c48e3aa64af4d47aa5dac95bbe94ce4aad40defa",
    "bank_sha256": "3cbf74e32e0e7ec1cc8f3bbe6253a73571ccc80650a05c7885b65926d52847f7",
    "source_intent_sha256": "280cbcd874d7d2a2af94c3b86178ef87cc31382fc598f3271f2138b722ced2bf",
    "inert_replay": {
      "actual_status": "inert-verified",
      "first_pending": "custodian-3",
      "packet_sha256": "7ab9dd28cb3b8d4f76043099b1c3f4ed718c384247284d7e72512d0846304159",
      "accepted_replayed": 25,
      "new_model_calls": 0
    },
    "offline_verification": {
      "runs": 1,
      "reported_head": "362f2eeb0829a39ade138b910c54666ef981b197",
      "scoped_git_diff": "empty",
      "tests_selected": 42,
      "tests_passed": 42,
      "exit_code": 0
    }
  },
  "limits": [
    "The review used the supplied aggregate, digest bindings, inert replay and scoped diff, plus the authorized offline verifier. The raw bank, role text, judgment text and numeric original timestamp were outside the evidence available for inspection. Bank and packet continuity were assessed through the supplied bindings and replay.",
    "PASS applies to the historical outcome record and the ADR-0077 pre-use gate at the stated implementation head. The inert replay does not establish the outcome of the pending Astra custody calls, a seal or a scientific result."
  ]
}
```

Journal SHA-256 `4f6b16d50f70edc5d4239eb51b6502db62dee2ed90be8ebc3fa116153d796896`. Earlier stop, review and adjudication evidence remains preserved.

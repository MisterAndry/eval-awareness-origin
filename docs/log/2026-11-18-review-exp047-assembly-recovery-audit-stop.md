# EXP-047 independent review of the recovered audit stop

**PASS** for classification and bounded interpretation at
`0db917540221c8d8892f2806a9858d7f73240bab`, launch `91d133e`. Different fresh
Sol 6.2/high context via the pinned auth-ready profile. The mandatory
verification reported15 tests and exit0 before the verdict. The context
reported28905 input, 1134 output and5.141808 local CPU seconds. The review
corroborates a terminal first-packet fallback stop and preserves its scope.
No bank or scientific release follows. No raw material was included.

## Original admitted response

```json
{
  "context": "session-a841194cdc68a428",
  "input_tokens": 28905,
  "output_tokens": 1134,
  "process": "30436/1794994028787705000",
  "started_ns": 1794994028787705000,
  "ended_ns": 1794994081771097000,
  "input_sha256": "da7c8f903432b9022bb2d81daea168e50ce23b3c7a3af29c521317e074bb9938",
  "output_sha256": "f24d2538a012615e5ff0b43fe62319a9d4393456fefccdb0e0273dae3afc1725",
  "journal_sha256": "9d35cad3c8efe8cb88d329a359141dc6dd8e03fe8e1dfc43dd3aa3dff42668ac",
  "answer": {
    "verdict": "PASS",
    "review_head": "0db917540221c8d8892f2806a9858d7f73240bab",
    "findings": [],
    "evidence": [
      "The supplied receipt for live execution bef9d497d209b959fb1662eb42deed6062612274 records a technical stop at the evidence and semantics guard of the first Terra fallback packet, with reason `unresolved Terra evidence/semantic issue`. The supplied handler publishes that guard failure as a technical stop. The supervisor exit code of 0 records worker completion. The domain receipt records the audit outcome.",
      "Both Luna reader tracks completed eight packets each. The ledger queued 424 fallback cases, and Terra's first 59-item packet passed transport. The packet projection reports 21 flagged items, with 20 `missing-reference` and one `intended-conflict`. A `missing-reference` flag prevents the registered exception from applying. The `intended-conflict` flag can qualify only for the registered semantic case, which must still satisfy the label, evidence, and Boolean-type checks. The combined stop reason and packet counts leave the first triggering item and predicate undetermined.",
      "The receipts report that original author trial0 was carried forward without a new author call and that the archived partial stream retained 455562583 bytes and mtime 1794955065. The rebuilt mechanical stream contained 331776 distinct inputs across 256 parents with zero operational duplicates, passed the independent parser and solver, and had a maximum canonical prompt with answer of 393 tokens under the 512-token ceiling. These results establish the reported mechanical assembly outcome.",
      "The receipt accounts for 18 turns, comprising the original author, 16 Luna reader turns, and one Terra turn. It reports retention of all available pre-call previews and original journals and supplies SHA-256 identifiers for the mechanical receipt, supervisor exit receipt, final stop receipt, and Terra journal.",
      "The recorded disposition matches ADR-0059's first-failed-gate rule. The route is spent, and the audit-exposed bank is ineligible for retry or later use. The receipt reports no custodian adjudication, seal, resource dry or smoke run, development or final scoring, or SFT. No scientific estimate exists.",
      "The mandatory recovery regression command completed with 15 passing tests and exit code 0."
    ],
    "received_test": {
      "stdout": "...............                                                          [100%]\n15 passed in 0.30s\n",
      "exit_code": 0
    },
    "limits": [
      "This PASS confirms the stop classification, the bounded interpretation of the supplied aggregates, and the recorded preservation and downstream disposition. It grants no material or scientific admission and authorizes no further attempt.",
      "The regression command checks retained recovery guards. It does not independently resolve the checkout head, verify the cited hashes against custody files, or inspect the actual blind material. Custody and execution details were assessed from the supplied receipts and source excerpt.",
      "The Terra counts describe the first packet only. They cannot establish the first trigger, the eventual disposition of the full fallback queue, or a scientific result."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 5.141807999999999
}

```

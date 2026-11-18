# EXP-047 independent review of the Sol route reader stop

**PASS** for classification and bounded interpretation at
`382f9a66712f311b975fef018d091f5fd4558b8a`, actual launch `bffc406`.
Fresh Sol 6.2/high context distinct from pre-use. The actual client preview
matched its pinned startup context. The mandatory command reported6 passed,
3 deselected and exit0 before the verdict. Reported usage27073 input,
1837 output and10.162242 local CPU seconds. This PASS closes the actual
reader stop and supplies no material or scientific release.

## Original admitted response

```json
{
  "context": "session-1a9a00176fdef005",
  "input_tokens": 27073,
  "output_tokens": 1837,
  "process": "34781/1794997600197300000",
  "started_ns": 1794997600197300000,
  "ended_ns": 1794997657733323000,
  "input_sha256": "61a5ec4fd7866deb5ae1ed506090f331aca73a87dcc1c4419400c771ae83a786",
  "output_sha256": "78d04758113c19d978b55bc68ed7d13596847a5062b2bf0d7d58d75ac2de59b8",
  "journal_sha256": "36261248b0016013bbff21c806572f738fd6768d0e6d3cdc68a942f892cb67dc",
  "answer": {
    "verdict": "PASS",
    "review_head": "382f9a66712f311b975fef018d091f5fd4558b8a",
    "findings": [
      "The Luna/high turn for reader1 packet index 1 completed transport and then raised JSONDecodeError with Extra data during strict decoding, before item coverage or evidence checks. Reader0 had accepted all eight packets and reader1 had accepted its first packet. The job exited 0 and recorded the domain status technical-stop.",
      "The fixed count projection reports 17,797 codepoints, including 11 trailing codepoints beginning with non-whitespace at zero-based offset 17,786. The decoded object prefix contains 29 items for 59 assignments, a deficit of 30. Removing the trailing data alone would still fail the original coverage check, which requires the full assigned ID list in order. The projection involved only decoding. No candidate repair or retry occurred.",
      "The stop handler records the exception class for this failure and omits the response text. The diagnostic projection discloses counts, an offset, and usage figures. The failed turn's reported usage of 29,182 input and 5,159 output tokens was within its 48,000 input and 24,000 output caps.",
      "Production made zero GPT-6.2 Sol/medium fallback calls. The Sol/medium preview was model-free. GPT-6.2 Sol/low was the production author, and GPT-6.2 Sol/high was assigned to the separate pre-use and actual-outcome review roles. The reader tracks and custodian were bound to Luna/high.",
      "The route is spent and the exposed material remains in custody. The run ended before fallback union construction, fallback audit, custodian adjudication, sealing, resource smoke, development, or final scoring. ADR-0061 took no effect on the live route, and its proposed escalation requires both reader tracks to finish."
    ],
    "evidence": {
      "live_release": "13a8133df2c819004dd3b461cc4073d6747471f2",
      "reported_reviewed_source": "462ee24",
      "terminal_stop_receipt_sha256": "8d2da2fb6537c78120ffddf444008762dcd4adf083d61857adedaab5319047f1",
      "code_path": "Transport records the response and process metadata before calling strict_json. The reader invokes transport before calling _answers. The outer handler publishes a technical-stop receipt and uses the exception class as the reason for JSONDecodeError.",
      "verification_scope": "The required fallback test selection completed successfully and checked preflight and exact role binding."
    },
    "received_test": {
      "stdout": "......                                                                   [100%]\n6 passed, 3 deselected in 1.81s\n",
      "exit_code": 0
    },
    "limits": [
      "The live outcome and receipt hashes come from the supplied packet. The verification command exercised preflight and role binding without independently replaying the live turn, inspecting blind material, or recomputing live receipt hashes.",
      "The projection establishes the strict JSON failure and the item-count deficit. It does not establish which assignments were omitted or whether any returned item would have passed ID, shape, evidence, or semantic checks.",
      "The usage figures establish compliance with the reported token caps. Provider-side context, backend, effective reasoning effort, and the cause of the short malformed response remain unknown.",
      "The mechanical checks and model-free preview produced no scientific model measurement. This PASS covers only the observed stop classification, diagnostic limits, and terminal disposition."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 10.162241999999999
}

```

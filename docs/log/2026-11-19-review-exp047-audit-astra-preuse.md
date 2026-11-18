# EXP-047 Astra fallback exact pre-use

**PASS** for the Astra fallback escalation at reviewed HEAD `44e2004fdc56eb1197836c6511d55cc33adef1cc`. One fresh independent Sol 6.2/high context in the existing host profile. Its actual available client preview matched. The verification completed
with exit 0. Reported usage 59171 input and 1690 output tokens, 7.100820 local CPU seconds.

Verification stdout:

```text
............................                                             [100%]
28 passed in 0.96s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "44e2004fdc56eb1197836c6511d55cc33adef1cc",
  "findings": {
    "fourth_packet_actual_stop": {
      "verdict": "PASS",
      "outcome": "The evidence gate correctly rejected the entire fourth Sol 6.2/medium packet. The supplied replay checked all 59 items. All 31 semantic entries passed, while all 28 task entries omitted required exact support. The worker retained 177 accepted items from packets 1–3 and recorded a technical stop with 24 charged contexts. No custodian call, seal or scientific access occurred."
    },
    "astra_preuse": {
      "verdict": "PASS",
      "outcome": "Admit the exact Astra/high continuation for fallback packets 4–8, subject to the existing stop gates. Replay packets 1–3 from their original Sol journals without new calls.",
      "checks": [
        "The continuation pins the fourth Sol completion and its custody records, excludes its context from the new route, and carries its debit of one context, 23251 input tokens, 7754 output tokens and 15.19 local CPU seconds.",
        "The route binds the original reviewed bank digest and rejects a replacement bank in the new custody directory. The five fresh assignments preserve the ordered item sets, clarify task and semantic quotation coverage, and use the existing local evidence parser.",
        "The mixed fallback manifest records model and effort per slot. Validation enforces three Sol slots followed by five Astra slots and checks the corresponding packet, context receipt and requested identity. The manifest records the prior retry and exposure.",
        "The cumulative material-context cap is 45, including spent attempts. The scientific integration and resource limits remain in force, along with the existing custodian role and downstream gates."
      ]
    }
  },
  "evidence": {
    "inert_verification": {
      "runs": 1,
      "exit_code": 0,
      "terminal_stdout": "28 passed in 0.96s"
    },
    "supplied_stop_bindings": {
      "terminal_sha256": "ce15d01aaffa2e52f2716010cf12a0db3c5b091cd01c370aa8ea1c493c65f543",
      "stop_sha256": "34367029a66897aff64bc930d6bc26da92bafacc47280f34ceaaa1e021062474",
      "fourth_journal_sha256": "89239149310076e5f0fbda1dc2e75ec479e56187629f8c82768599bb6a25a4a8"
    },
    "supplied_preflight": {
      "model_calls": 0,
      "verified_prefix_items": 177,
      "remaining_fallback_items": 287,
      "prior_charged_contexts": 24,
      "prior_input_tokens": 571503,
      "prior_output_tokens": 174822,
      "prior_local_cpu_seconds": 1493,
      "matching_astra_previews": 5
    }
  },
  "limits": [
    "Review used the supplied exact-HEAD package and the authorized inert command. The command did not independently report the checkout SHA. Stop details rely on the supplied replay summary and receipt bindings.",
    "Client previews and available custody evidence bind the requested model and effort. The service backend and full service-side context remain unverified.",
    "This is pre-use admission. The Astra route has no measured outcome in this review and requires a separate actual-outcome review. Closed numeric reviews remain outside scope."
  ]
}
```

Journal SHA-256 `0ab3affe5fa82c67014db3c274a64be1e89dfbb9bc5135dd5d65035ff64bdfba`. All earlier review attempts remain in their own records. Full review: not due (targeted changes to existing custody and admission).

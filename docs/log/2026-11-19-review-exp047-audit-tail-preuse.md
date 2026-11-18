# EXP-047 overnight tail exact pre-use

**PASS** for the three-checkpoint overnight continuation at reviewed HEAD `1fd838c50e58ee3da20badc0f1cb970e4837408a`. One fresh independent Sol 6.2/high context in the existing host profile. Its actual available client preview matched. The verification completed
with exit 0. Reported usage 42765 input and 2196 output tokens, 5.464152 local CPU seconds.

Verification stdout:

```text
..........................                                               [100%]
26 passed in 0.84s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "1fd838c50e58ee3da20badc0f1cb970e4837408a",
  "findings": {
    "preceding_transport_stop": {
      "outcome": "technical-stop",
      "assessment": "The supplied record shows that the worker exited 0 after recording a spent attempt. It replayed the first two accepted packets locally and completed all 59 items in packet three, bringing the accepted prefix to 177 items. Packet four ended in a provider quota refusal without a completed role receipt, final answer or reported token usage. Custody remained unsealed and measurement did not begin. The subsequent official status probe reported ordinary service availability."
    },
    "tail_preuse": {
      "ready": true,
      "assessment": "The tail authenticates and replays packet three locally. All three accepted packets retain their original role structure and context sources. The code excludes the refused thread from accepted evidence, charges exactly one additional context with a token telemetry reserve, and starts live work at packet four using the reviewed packet digest. Role and model selection remain unchanged.",
      "release_binding": "The tail spent marker and staged packet-three proof bind to the tail material release. Terminal verification checks that release against the spent marker, terminal receipt and custody evidence. The result-review packet must identify the verified tail terminal receipt by digest and include its exact header."
    }
  },
  "evidence": {
    "inert_tests": {
      "exit_code": 0,
      "passed": 26
    },
    "prior_launch": "ee67d13bf7a4fcb9b9e5bc866a433ce5191c66f8",
    "prior_stop_sha256": "0ebb50d7ac0bbdf31304708f2437b1cf570a44e842c0da62989a8553f01c43a5",
    "packet_three_journal_sha256": "de29f099d0ebfcb6066a60de6366948fd18d7cbd581761e5f64d1687cc01391a",
    "verified_prefix_items": 177,
    "remaining_fallback_items": 287,
    "packet_four_sha256": "40fae9c10094ddf6f77446c0a8e411eff35710dee140b48cda3452d15f452ded",
    "charged_usage_before_live_packet_four": {
      "contexts": 23,
      "input_tokens": 548252,
      "output_tokens": 167068
    },
    "refusal_reserve": {
      "contexts": 1,
      "input_tokens": 48000,
      "output_tokens": 24000
    }
  },
  "limits": [
    "The review used the supplied diff and safe aggregates plus one execution of the specified inert tests. The checkout identity and historical artifact digests were taken from the supplied evidence.",
    "PASS applies to tail pre-use readiness. No live tail attempt or terminal result review was performed."
  ]
}
```

Journal SHA-256 `aed1f73ba0b9142206c8457a09a9db04412c41419e7bcc141f11eb6b81e7c4ad`. All earlier review attempts remain in their own records. Full review: not due (targeted changes to existing custody and admission).

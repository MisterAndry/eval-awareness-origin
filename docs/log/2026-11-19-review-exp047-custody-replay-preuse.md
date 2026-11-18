# EXP-047 first custodian adjudication prior-outcome and pre-use review

**PASS** at exact head `e094b6a626f02e884c000a1eaa47ac798c233551` in one fresh independent Sol 6.2/high context. The reviewer confirmed the actual complete fallback and first custodian stop, then admitted the one-packet adjudication. The exact client preview matched.

Reported usage 57851 input and 3085 output tokens, 10.432477 local CPU seconds. Journal SHA-256 `8e6cadc2aa5d3fd95efd06b82226b2425cd9644708890c506d43cd7c86a1e447`.

The command exited 0 with the following stdout.

```text
.............................                                            [100%]
29 passed in 1.04s
```

Original admitted answer.

```json
{
  "verdict": "PASS",
  "review_head": "e094b6a626f02e884c000a1eaa47ac798c233551",
  "findings": [
    {
      "area": "Actual fallback and stop",
      "finding": "The supplied outcome records all 464 frozen fallback items passing. Three accepted Sol packets supplied 177 items through local replay, and five fresh Astra/high packets passed the remaining 287. The first Luna/high custodian completed all 59 ordered reads, marked seven original reads inadequate, accepted the final evidence, and marked every concern resolved. It also flagged possible prohibited grammar paraphrase on all 59 rows. That global flag triggered the registered technical stop at 30 charged contexts. The worker's exit 0 records successful termination of the stopped run. Execution ended before later custody, bank sealing, resource admission, or scientific scoring."
    },
    {
      "area": "Provider, profile, and provenance",
      "finding": "The dedicated profile selects gpt-6-astra/high for the custodian role through the ChatGPT subscription route and disables tools, history, memory, integrations, and delegation. The supplied client preview reports a context match. The launch path requires an exact pre-use review and binds the original terminal, Luna journal, original packet, clarified packet, profile, and client receipt to the reviewed plan. It records the one-shot spend before calling the model and rejects a returned context that matches an earlier recorded custody context."
    },
    {
      "area": "Assignment, clarity, and blinding",
      "finding": "The clarified packet preserves the original body, the 59 ordered assignments, and both grammar comparisons. It adds section-placement information in packet order and explains that scope, reference, revision, and label rules are deliberately shared. It directs the adjudicator to assess concrete forms, field order, placement, and vocabulary for recognizable derivation and to flag violations. The launcher uses Luna's verdict locally to verify provenance. The adjudicator receives the original assignment and clarification without the verdict or unrelated inputs."
    },
    {
      "area": "Result semantics and reuse",
      "finding": "A packet pass requires exact ordered coverage, valid row evidence, zero semantic flags, adequate and resolved final evidence, and zero new concerns outside the frozen fallback union. A well-formed response that fails a substantive gate produces packet-evidence-stop. Caught validation errors and timeouts produce technical-stop. A future packet-pass receipt can support reuse of this first custody checkpoint after a subsequent exact pre-use verifies the bound plan, client context, journal and output, and reapplies the first-packet gates. That permits continuation without recalling this custodian or earlier roles."
    }
  ],
  "evidence": {
    "verification": {
      "execution_count": 1,
      "terminal_exit": 0,
      "terminal_stdout": "29 passed in 1.04s"
    },
    "fallback_release": "46489173dcef7f0216647e0164900b99fb68b2fb",
    "terminal_sha256": "7dca09dfac7c9d2652760044777c5d1167ddec60f372ae1a3904739a974548e1",
    "stop_sha256": "d72fe76ea20728625d9ad72440f48142b4c39c790fc23ae3485b90105ce51b9d",
    "original_custodian_journal_sha256": "c9de5c98df5179e7b7f670f682f65945e9643ca32108abacf693b1c2008335c3",
    "original_packet_sha256": "6e59262333efb23953d7d8592c6096ba16089a9900013ab065131e4b421280eb",
    "clarified_packet_sha256": "23e26d821cdd499063fbf631cf060584680842faea380ac9f1ca1d96484bfe8e",
    "client_preview_receipt_sha256": "0860a21ae705aeb6943666532f01cd2f76106318b859e166e0098fd619aab8b4",
    "profile_sha256": "87aab64e1367163a855464eb642921038fb95912004098102766328902de3223",
    "normalized_context_sha256": "c19d8aa91109d212902f67f6cbab082d572e27069d2b6e6e390f22b358a80edd"
  },
  "limits": [
    "The review used the supplied safe evidence and the listed offline tests. Private custody contents, secrets, live provider execution, and the eventual adjudication were outside the evidence reviewed.",
    "The supplied same-profile host probe was separate and exited 7. The requested offline verification command reached terminal exit 0.",
    "The replay path records token usage with token-cap enforcement disabled. This PASS covers one fresh first-packet adjudication. Bank sealing and scientific stages require separate authorization."
  ]
}
```

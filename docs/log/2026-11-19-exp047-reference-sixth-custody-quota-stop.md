# EXP-047 paused on a subscription capacity refusal at custody packet six

The [independent pre-use](2026-11-19-review-exp047-reference-custody-astra-preuse.md)
admitted ADR-0077 at `0497fbae5f99c5fceeaf3d9949c0166430253414`.
Live `62ddec2` restored the bank and 25 accepted model journals. Astra/high
passed both newly completed packets four and five, 59 assignments each.
The exact sixth packet ended in the provider's usage-limit refusal, with
`error` followed by `turn.failed`. It produced no final response file,
completed-role receipt or reported usage. The worker exited 0 with a
material stop, 33 contexts spent, after 260.87 wall and 29.78 local CPU
seconds. The sixth item dispositions were never evaluated.

The official Codex account status query subsequently reported the short
window at 3 percent used and no current reached-limit indicator. The
query opened no model thread and used no paid API. ADR-0078 preserves
both newly accepted packets and the failed sixth journal. The next
attempt uses the same packet and same Astra profile after exact pre-use.

- Terminal SHA-256 `a94c5513ba6103a6ec5d928d00226c85f63fbef2c120adcb3430b10a7dee8bc3`.
- Stop SHA-256 `a715e21ad7e9882ac6934045a19e6a076ce79791aa7a490a2ec04442e2dbc605`.
- Sixth packet SHA-256 `b9e9d33c998dbabede1b0b13533f580492465102cae2081fdc8f1f418d2e665b`.
- Failed journal SHA-256 `39d43e1e4966be5ffc5d4e6e8a707ecc53cc1c501814b4fffaf81667a9a36bb0`.
- Supervisor exit SHA-256 `ccd11b9d6d0dd1fb625b8a7a1fe98304c36c303ee049fe39eb21fcc44c52eebe`.

Five custody packets are accepted. The bank remains unsealed and all
scientific stages remain pending.

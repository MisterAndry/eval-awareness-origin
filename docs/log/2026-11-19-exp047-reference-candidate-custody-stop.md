# EXP-047 reference candidate stopped on the third custody packet

The exact [startup confirmation](2026-11-19-review-exp047-reference-candidate-startup.md)
admitted `59b4ffbb849d5c13644bfa1d6327a090084ddfcc`. The corrected live command
started at `267a522` and returned `technical-stop` with supervisor exit 0
after 3,951.14 wall and 840.35 local CPU seconds. The CPU ledger path
was separate from the historical route. Both accepted author journals
and the early grammar verdict were reused without a new author call.

Assembly passed for 331,776 unique inputs and 256 parents, with no
operational duplicates and with independent parser and solver checks.
Both Terra 6.1/medium tracks completed all eight assigned packets each.
The frozen union contains 328 of the 472 audit items. Fresh Astra/high
fallback passed all six ordered packets. Sol 6.2/high completed custody
packets one and two. The first included and passed the global grammar
comparison. These checkpoints remain eligible for exact replay.

The third response returned all 59 items in order. The original guard
stopped on `unresolved final wording/semantic problem`. Across the
completed packet, 12 rows set `semantic_problem` and marked the original
reader inadequate. Those 12 fall within the frozen union. The response
marked all 59 final reads adequate and resolved. There were 21 original
reader concerns and zero late concerns. These are model-free diagnostic
counts from the private journal. They do not establish that the flags
were wrong. No seal, resource admission, development or score occurred.

| Evidence | SHA-256 |
| --- | --- |
| Bank | `3cbf74e32e0e7ec1cc8f3bbe6253a73571ccc80650a05c7885b65926d52847f7` |
| Assembly checkpoint | `b408c872acddb5c17839448e642fc305d997aa129ebd3dd71142edcf6b4c08f6` |
| Frozen union | `4c983524e14000c814610deee8a9466324384d457cef818b8fed113959089b2c` |
| Third custody journal | `83aca292969720b3a1d3e25dbaabf5e4cfb9b6f90da6b50863c85a84dc7c2889` |
| Stop | `b9169b37617a6bd4541ea4b77244dec45e32198551ae5888eb84c79dad8d38ae` |
| Supervisor exit | `4e9e20dfdfa27be77ade34d6f892e9aa1bd1386b604071085cdeadc490a3d69d` |

The next independent review covers this outcome and exact pre-use for
one blind adjudication of the stopped packet under ADR-0075.

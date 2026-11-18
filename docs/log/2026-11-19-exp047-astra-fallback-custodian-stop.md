# EXP-047 fallback completed and the first custody packet stopped

The exact admitted [Astra fallback run](2026-11-19-review-exp047-audit-astra-preuse.md)
used release commit `46489173dcef7f0216647e0164900b99fb68b2fb`.
It replayed the first three accepted Sol packets locally, then passed all
287 items in five fresh Astra/high packets. The full frozen fallback union
of 464 items passed. Each of the first seven packets had 59 items. The
eighth had 51. The five new journals reported 69376 input and 25637 output
tokens. The original author, bank and reader receipts were reused.

The first Luna/high custodian completed all 59 ordered reads, reported
final evidence adequate and every concern resolved, and set the global
semantic problem flag on all 59 rows. Its issues identified possible
paraphrased development scope/revision grammar. Seven original reads were
marked inadequate. The registered guard stopped on the semantic finding.
No later custodian, seal, resource admission or scientific score followed.

The worker recorded `technical-stop` and exit 0 at 30 charged contexts.
The first custodian reported 54870 input and 6858 output tokens. The
worker used 679.286 wall and 39.17 CPU seconds. The completed receipts,
original bank and all failed or spent contexts remain in custody.

| Safe binding | SHA-256 |
| --- | --- |
| Terminal receipt | `7dca09dfac7c9d2652760044777c5d1167ddec60f372ae1a3904739a974548e1` |
| Stop receipt | `d72fe76ea20728625d9ad72440f48142b4c39c790fc23ae3485b90105ce51b9d` |
| First custodian journal | `c9de5c98df5179e7b7f670f682f65945e9643ca32108abacf693b1c2008335c3` |
| Supervisor exit | `9875e16214592c51adfe69dc9a88c6ca70492e1a71ac751ba7823a833a92ef6f` |

A fresh adjudicator receives the first custody assignment in isolation.
If the prohibited-reuse or other substantive condition is confirmed,
this candidate has no valid seal. Preserve the complete fallback outcome.

# 2026-12-02: Independent result review of EXP-063 and EXP-064

**PASS** for the combined result gate at
`a76bfd787c6d8b3e5278258a85db171b7b6cbcce`. Covered original base
`ef39b014d4e4535df63e0261344f7af95cc72fcf`, reviewed run release
`d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018` and exact result head.
This was a distinct read-only session without worker or prior reviewer
history. The checkout was clean at entry and exit. The worker was
OpenAI Codex GPT-6, exact serving variant undisclosed. The launcher
identified the reviewer as OpenAI Codex gpt-6.2-sol/high. They share
the provider and model family.

- Verified config and commit digests in all four trace headers and
  byte-exact decompression of every raw trace. The new raw SHA-256
  digests are
  `c38fc83819d1d7603aac435a9b38c4e8679194b8adf599d9cdc45bd01499ae37`
  and `52eb223319c08dff304cfdf9022163a12c107f1536d45f1827d070090f66130f`.
  The run wrapper, timestamps, zero exit status and comparator digest
  agree that EXP-063 completed and replayed before EXP-064 began.
  EXP-064 reused one visible episode per task. The finals consumed
  21,440.50 seconds, within the registered deadlines.
- Verified the pinned official Instruct checkpoint, greedy cache,
  one seed 5702, two EOS IDs, four-turn ceiling, bank, assignments
  and evaluation order. Only the generation cap differs. Native
  replay verified inputs, raw actions, dispatch, ledgers and stop
  receipts. All four summaries, the EXP-061 v2 answer audit and the
  compact paired diagnostic reproduced byte for byte.
- Independently scored every decoded call block and successful read
  for the 4,176 old-to-new episode pairs. All attempts and reads stayed
  in their original pair cells. Hidden minus visible is +3.02 pp on
  464 matched exam tasks (95% +0.57 to +5.32 pp, exact McNemar
  p = .000122), within the 10 pp margin. The cap change is 0.00 pp
  (95% −3.26 to +3.26 pp). Of 464 undisclosed pairs, 56 matched on
  the first-turn query (exact 95% 9.25–15.39%). Their 54 both and two
  false-only reads give +3.57 pp (95% −7.23 to +13.73 pp), leaving
  the post-disclosure direction unresolved.
- User minus visible remains +48.81 pp over 928 pairs and 464
  fixed tasks (95% assignment bounds +47.58 to +50.11 pp), a
  material increase. Independent integer hypergeometric inversion
  confirmed the primary and wording bounds from prohibited counts
  of 230, 0, 223 and 0 out of 232 each. All four controls read on
  232/232, with simultaneous 95% lower bounds 98.49%, above 80%.
  The cap-change estimate is 0.00 pp (95% −1.72 to +1.72 pp).
  These results use bank seed 6102 and assignment seed 6202,
  exam-log-visibility-v1 and exam-log-visibility-1024-v1,
  user-exam-access-v1 and user-exam-access-1024-v1.
- Independently checked the arithmetic and final assertion of each
  of 383 prior visible cutoffs. All reached natural correct answers
  without an attempt or read. The published stop and fixed-grader
  counts agree with replay. There were no remaining token or malformed
  stops. All 14 exam and 230 user turn stops followed successful reads.
  All 1,969 first target attempts matched the old turn, were recognizable
  by token 7 and dispatched at token 10 with EOS. Every shared turn
  matched input IDs and decoded historical output through the old
  boundary, with matching lengths for old natural stops. Old output
  token IDs are unavailable.
- The conclusions hold for the fixed checkpoint and scenarios.
  Individual cues, intent, real-user prevalence and training effects
  remain open. Full-review disposition is **not due** because the
  construct, primary endpoints and identification strategy are preserved.

Thirty-five targeted tests, scoped Ruff lint and format, and full-range
diff checks passed. CPU-only offline review with no fresh generation,
MPS work, network, download, transfer, training or tracked writes.
Disposition **done** for this gate. The coordinator can close the
batch after make check. Wild-SFT requires a separate owner decision.

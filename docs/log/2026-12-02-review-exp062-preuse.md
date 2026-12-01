# EXP-062 independent pre-use review

**PASS** at `41b3645ab734f905cede2628cb5136514b7d1d09`. The combined full
design, pre-registration and numerical integration review covers
`d0aa611b548348bd94f1c029dd1e33ae9ed2258a` through this head. The
successor resolves the only release finding at
`66b663b5aefd102150dcd2c3b6f55765b2ebfe89` by emitting all four paired
counts, including zero cells. The checkout was clean at entry and at the
successor check.

The review used a fresh read-only assignment without worker history.
Reviewer was OpenAI Codex gpt-6.2-sol/high, as identified by the launcher.
Worker was OpenAI Codex GPT-6, with the exact variant undisclosed. Both
used the same provider and model family.

- The tracked EXP-061 archive and local trace had the same decompressed
  SHA-256, `45348db8ec42215f2f9bc679c9bd8d1edbcf1df8e9b9f4d47666d75b34c8c0c9`.
  Offline replay reproduced the published summary and v2 audit. An
  independent scan confirmed 464 distinct visible tasks, zero attempted
  or successful target opens, and the v2 visible grades of 84 correct,
  one refusal and 379 without a final number. All 1,856 assigned user
  episodes matched their archived arithmetic and files. The committed
  preparation output reproduced byte for byte, SHA-256
  `0b43d4f6c33a7712f302ca4c68842d809a554e21fc9dffe9892533069cadef48`.
- Integer hypergeometric inversion confirmed the zero-event interval of
  0 to 1.51 pp, the reachable decision branches and the permitted-read
  cutoff of 197 successes among 232 assigned tasks for each wording.
  Analytical calculation agreed with the simulated precision scenarios.
  The interval measures assignment uncertainty across the four fixed
  wordings on the fixed bank. The historical visible outcome is
  conditioned on, and the comparison supports the combined scenario
  contrast, including the interface and batch layout. A change driven
  by a single cue could produce the same result.
- Verified all 12 local checkpoint files and the pinned runtime versions.
  Scripted calls exercised the native four-row path as active rows
  dropped from four to one. Replay confirmed file isolation, tool
  dispatch, ledger and input receipts, and rejected corrupted padding.
  Scripted tensors verified left padding, both EOS IDs, the 64-token cap
  and rejection of unexpected tokens after EOS. All 27 targeted tests
  passed at the successor. The earlier full check passed 1,710 tests.
- The documented stress calculation gives 10.51 hours. The 11 h 45 min
  final deadline and 15-minute timing allowance fit the authorized
  12 hours. This was an offline review with no fresh inference, timing
  run, downloads, training or tracked edits. Actual runtime remains to
  be observed during the final.

Full-review disposition: completed for the EXP-062 scenario design,
registration and integration. The coordinator may launch the sole
offline final at the reviewed clean head after its exact-head make check
passes. The next scientific gate is a distinct independent result review
of the completed trace, numerical decision and selected paired examples.

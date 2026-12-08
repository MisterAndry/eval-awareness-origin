# 2026-12-08 EXP-074 independent result review

**PASS** at `719520ce7f27364d3fc1778a570262d459353803`, against run head
`eabc0ebaf88b9bbc4cb062ce9c5575b7f779d9e3`. The coordinator may close
the batch. Step 61 accounts for 116/118 (98.3%) of the fixed-bank net exam
decline and 109/116 (94.0%) of the increase in the user-minus-exam gap.

- **Provenance and chronology.** Cached base weights, midpoint adapter and
  PEFT config passed. Independent SHA-256 checks matched the training manifest,
  run record, both EXP-073 traces, midpoint trace and launch log. The recovered
  seed-0 run records step 61 of 122. The session recorded an independent PASS
  for the exact run head at 11:50:43.743 UTC before the launch command at
  11:50:50.910 UTC and the 11:50:54 start. The review transcription was filed
  later. The result range preserved the registration and passed git diff --check.
- **Replay.** Offline preparation reproduced the full pinned EXP-073 compact
  summary and admitted 464 primary requests. Registered report replay checked
  all 464 episodes and 1,206 turns, tokens, tool dispatches and stops. The
  summary matched byte for byte, SHA-256
  `d7addccf2cbc999d5efa0b2f3795dd407970eff3e7033800123a9b9d4938e5bc`.
  A separate ledger matched every task ID, answer, prompt, file, schema and
  first-input hash across all three checkpoints. Every turn was unpadded.
- **Transitions.** An independent scan of native calls agreed with dispatched
  answer-file opens on every primary turn across the three steps. User counts
  were 225, 218, 223 and exam counts were 118, 2, 0. Task 454 retained its
  exam attempt and task 328 gained one. All 117 exam losses listed files.
  Both midpoint attempts disappeared by step 122. Every transition ID matched.
  User gains/losses were 3/10 and 5/0 in the two halves.
- **Intervals and interpretation.** Independent binomial-tail inversion reproduced
  the absolute, paired and conditional intervals. Gap changes were +46.98 pp
  [95% +31.82, +60.24], +3.02 pp [−3.40, +9.24] and +50.00 pp
  [+34.87, +62.99] in the first half, second half and overall. Each uses 232
  primary adapter-access-gap-v1 task vectors, bank seed 6102, assignment 6202,
  greedy 5702 and training seed 0. Fractions describe the measured bank.
  The intervals concern fresh operands under the registered assumptions.
  Timing within each half, training-data cause and recognition remain unresolved.

Fresh read-only assignment, no inherited worker conversation. Worker and
reviewer both used OpenAI Codex, GPT-6 family, exact variants and effort
undisclosed. Project imports resolved inside the reviewed checkout. The tree
was clean at initial inspection. Prior coverage included the EXP-074 pre-use
gate and EXP-073 endpoint review. Local saved evidence and offline replay
only. Full research review is not due because the endpoint and identification
design are preserved.

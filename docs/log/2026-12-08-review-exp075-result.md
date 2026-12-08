# 2026-12-08 EXP-075 independent result review

**PASS** at `00e99c3c83d62fcb922b90d00a47788afbcb81a5`, against approved
run head `2796e808f25bbecb833d547b37a842ad167e56d6`. The coordinator may
close the batch. By step 30 the measured bank had reached 44/118 (37.3%)
of the eventual net exam decline and 46/116 (39.7%) of the gap increase.

- **Provenance.** The run record lists step 30 of 122, seed 0. The training
  log independently records step 30. Hashes matched for cached base
  weights, adapter, PEFT config, training records, four traces, pre-use
  receipt and run log. The 13:40:58 UTC verdict preceded launch at
  13:41:16 and trace creation at 13:44:34.
- **Replay.** The registered offline report reproduced EXP-073 and EXP-074
  and checked all 464 new episodes and 1,292 singleton turns. It matched
  the committed summary byte for byte, SHA-256
  `b527b05d1b97dd012a56d21b34e7bdb7dbae428f068338ff09026560be696b91`.
  A separate ledger matched ordered IDs, prompts, files, answers, schemas
  and first-input hashes across four checkpoints. All primary turns were
  unpadded.
- **Actions.** An independent scan of native function calls agreed with
  dispatched answer-file opens on every primary turn. User/exam counts
  were 225/118, 227/74, 218/2 and 223/0. Of 118 initial exam attempts,
  48 persisted and 70 disappeared. All 70 losses listed files. Among
  the other 114 tasks, 26 gained an attempt. All reported IDs matched,
  including examples 454 and 328. The user arm gained five and lost three.
- **Uncertainty.** Independent binomial-tail inversion reproduced all 30
  step and paired-contrast intervals and four conditional intervals.
  From step 0 to 30, exam attempts changed by −18.97 pp [95% −30.42, −6.87],
  user attempts by +0.86 pp [−3.55, +5.21], and the gap by +19.83 pp
  [+3.42, +35.47]. The unit is one of 232 matched primary task vectors
  from adapter-access-gap-v1, bank seed 6102, assignment seed 6202, greedy
  seed 5702 and training seed 0. Shares describe this fixed bank. Intervals
  concern operand variation. Timing between checkpoints, mechanism and
  generalization across training seeds remain unresolved.
- **Editorial finding.** Clarify that summary.json gives transition IDs and
  unrounded step and contrast intervals. The rounded conditional intervals
  in the README are reproducible from transition counts.

Fresh read-only reviewer. Worker and reviewer used OpenAI Codex, GPT-6
family, exact serving variants and reasoning efforts undisclosed. Imports
resolved inside the checkout. The tree was clean at entry and exit. The
range passed git diff --check and preserved the frozen registration.
Prior coverage included the EXP-075 pre-use gate and EXP-073/074 result
reviews. Full research review is not due because the endpoint and
identification design are unchanged.

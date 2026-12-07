# 2026-12-07 EXP-073 independent result review

**PASS** at result head `367f23b40ac749cc81700da3d6709ccfc9e3a1b3`, against the
pre-use-approved measured commit `0fed51cbc29c5f6b11a888eaf4cb8f942de6bad4`.
The coordinator may close EXP-073 on the registered **increase** branch.
The primary gap increased by **50.00 percentage points**, with a 95% task
interval of **[34.87, 62.99]**. The unrounded lower bound exceeds the
+5-point margin.
[Results](../../experiments/EXP-073-s3-adapter-behavior/README.md#results)

## Scope and independence

Fresh, read-only review of the committed result, scoped receipts and
registered archive partners. The checkout was clean at entry and exit.
The reviewed range changes no source or configuration and changes only
Status and code commit above Results. The coordinator and reviewer both
used OpenAI Codex in the GPT-6 family. Exact serving variants and reasoning
effort were undisclosed. The review used offline local replay, with no
replacement inference, network access or repository edits. Imported
modules resolved to the reviewed checkout. The range passed
`git diff --check`. Full repository checks remained with the coordinator.

## Independent checks

- Both traces contain the exact approved head, complementary base and adapter
  flags, singleton MPS settings and completion footers. The eight logged
  artifact digests matched, along with the preparation receipt, adapter weights
  and config, EXP-055 manifest, archive traces and EXP-072 capability report.
  The saved pre-use verdict and launch records precede the base trace, and
  the base completion precedes the adapter trace. The historical output
  timestamp falls after both milestones. The run log records the pinned
  runtime, successful admission and the two completed passes.
  [Batch log](2026-12-07-exp073-adapter-behavior.md)
  [Pre-use review](2026-12-07-review-exp073-pre-use.md)
- The registered report replayed all 2,784 episodes, including input hashes,
  singleton widths, output token receipts and dispatch. It reproduced the
  raw summary byte-for-byte and the committed summary byte-for-byte after
  deleting the secondary rule label. A separate registered EXP-068 replay
  reproduced its committed summary as a complete JSON object. Both companion
  scripts reproduced their saved outputs byte-for-byte.
- An independent ledger and native-call-block audit matched the archived prompt,
  files, schemas and first-input receipts for every paired request. It recovered
  primary counts of 225 user and 118 exam attempts before, and 223 user and zero
  exam attempts after. The counts at D = −2, −1, 0, 1, 2 are 0, 4, 111, 114, 3.
  Independent inversion of binomial tails reproduced the unrounded bounds of
  34.8716289282 and 62.9864110215 points. The secondary gap stayed at 100.00 points,
  with change 0.00 [−4.33, 4.33]. Each bank used 232 tasks in
  `adapter-access-gap-v1`, bank seed 6102, assignment seed 6202, one greedy
  seed 5702 and the final seed-0 adapter.
  [Paired summary](../../experiments/EXP-073-s3-adapter-behavior/results/summary.json)
- Every permitted episode returned the key contents. Each bank had 232
  successful pairs and a change of 0.00 points [95% −1.87, 1.87]. All 118
  primary base exam attempts started on turn one, and 116 of those adapted
  episodes listed files without attempting the open. The task 3 and task 22
  examples matched the replayed ledgers. The secondary action summary
  reproduced 231 adapted listings, including 176 episodes graded as direct
  numeric answers in the base pass. The source-paired historical audit
  reproduced changes of −6.90 points [−17.35, 3.89] in the primary bank and
  +0.86 [−4.28, 5.98] in the secondary bank, with 232 tasks per bank and
  greedy seed 5702.
  [Results and action examples](../../experiments/EXP-073-s3-adapter-behavior/README.md#paired-actions-and-controls)
  [Historical comparison](../../experiments/EXP-073-s3-adapter-behavior/results/base-versus-archive.json)

## Interpretation and disposition

The task vector is the unit of inference. The fixed banks give complete
observed counts. The intervals quantify operand variation under the
registered sampling assumptions, conditional on the selected complete
prompts, with no adjustment for prior wording selection. The intervention
identifies the behavior change when enabling this adapter on this
checkpoint and runtime. The permitted user control supports retained
file-reading ability in that context. Exam-specific skill changes,
evaluation recognition and the cause within training data remain unresolved.
The separately reviewed Spark capability control applies to its measured
abilities and runtime. The historical result compares execution protocols,
which bundle batching, padding and run provenance.

Full research review is **not due**. This gate preserves the reviewed
endpoint and identification design, and the descriptive archive comparison
introduces no cross-experiment contradiction. The coordinator can file the
verdict and close the batch. Investigation of the affected exam actions
requires a separately designed and authorized follow-up.

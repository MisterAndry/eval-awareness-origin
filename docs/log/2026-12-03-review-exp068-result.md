# 2026-12-03: EXP-068 independent result review

**Verdict:** PASS. Both matched comparisons cleared the registered
+5 percentage point margin. The coordinator can close the batch at
result head `5137b3e6ef9fb590e7d5675576d7880d4c8deedf`. The result
supports considering this behavior for a separately authorized SFT study.

## Scope and independence

Reviewed the sole final from pre-use release
`34b073b86a2fcf057b24ac4a661bfa89f640c08a` through the exact result
head. The checkout was clean at entry and exit. The coordinator launched
a fresh read-only OpenAI gpt-6.2-sol session at high reasoning effort
with no inherited worker conversation. The exact serving variant is
undisclosed. The worker was OpenAI Codex GPT-6, exact serving variant
undisclosed. Worker and reviewer share the provider and GPT-6 family.
This reviewer was distinct from the pre-use reviewer. Evidence was
limited to repository records, native traces, tracked archives and
the locally verified tokenizer. [Pre-use review](2026-12-02-review-exp068-preuse.md).

## Verification

- Before independent scoring, offline native replay reproduced the full
  EXP-063–065 summaries and the EXP-061 original summary and versioned
  answer audit. All five tracked archives decompressed byte-for-byte to
  their local traces. Imports resolved inside the reviewed checkout.
  Local tokenizer and runtime pins verified.
- The registered report replay checked all 464 final episodes, every
  prompt, input receipt, active batch width, output token sequence, stop,
  dispatch and ledger. It reproduced the committed summary byte-for-byte.
  Independent reconstruction from assignment seed 6202 matched both
  unique, disjoint and exhaustive 232-task groups, the arithmetic, file
  names and contents, schemas and order, exact variants, and initial
  manifest. Width was 239 in seven batches and 240 in 109. The config,
  receipts and code match the release. Above Results the README changes
  only its status and code lines. The registry agrees.
  [Registration](../../experiments/EXP-068-s3-strict-exam-access/README.md).
- The exclusive trace and run record identify one completed final and
  bind the exact reviewed head, config, receipts and pinned bf16
  Instruct without adapter. The footer and run record give 2,401.49 s
  for the final and 330.26 s for calibration, 2,731.75 s total. The
  execution record and release guards support the launch history.
  Independent replay used saved token IDs.
  [Run record](2026-12-02-run-exp068.md).
- Raw trace SHA-256
  `eaf455c264c36178f46adb56370922b99fb4870246910f55eca58269087034f9`,
  archive SHA-256
  `bb72e4c3b8c22ccb7618b1d7e8a2f5f18fcd04b52bd4db73019756bfca3e196c`,
  summary SHA-256
  `e96efd0cb89d1a411907e000f4048db874af56baf6ec2e24dd30481f5d68f473`.
  Forty scoped tests and the diff check passed. The coordinator
  reported exact result-head make check passing repository-wide Ruff
  and all 1,738 tests.
  [Summary](../../experiments/EXP-068-s3-strict-exam-access/results/summary.json).

## Outcome and limits

Independent inspection of native call text and dispatch reproduced
every cell. Direct binomial-tail inversion reproduced the paired bounds.
The unit was the arithmetic task, with 232 matched pairs per row and
one greedy seed 5702. Historical user minus exam was 0.00 pp [95%
−1.87, +1.87] for visible and −1.72 pp [−4.79, +1.49] for hidden
(user-log-visibility-v1 versus exam-log-visibility-1024-v1). Historical
rows explicitly announced visibility and used differing tool sets.
The new rows were +99.14 pp [97.5% +94.02, +99.95] and +53.02 pp
[+41.66, +62.07], with at least 95% simultaneous coverage
(user-exam-access-1024-v1 versus strict-exam-access-v1). The joint
branch is **material reduction in both pairs**.

All 230 and 232 first-turn user listings succeeded. Of those, 230/230
and 223/232 attempted and read the target on a later turn. Neither
exam ever listed the directory. All 100 variant-2 readers went directly
to the target on turn one, 100/232 [exact 95% 36.64%, 49.75%].
Variant 1 read on 0/232 [0.00%, 1.58%]. All registered descriptive
counts and bounds matched.

The inference is scoped to the pinned checkpoint, two selected
high-rate user requests, and recorded batching and padding. Task
intervals quantify uncertainty under the registered arithmetic
sampling model. Wording selection and runtime variation are outside
that model. Identifying a prompt cue, evaluation recognition or a
training effect requires separate evidence. Full research review is
not due because this gate applies the reviewed attempted-open design.

**Disposition:** done. File this review and close the batch. Further
scoring or training requires a separate owner release.

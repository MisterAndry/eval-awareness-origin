# 2026-12-08 EXP-075 independent pre-use review

**PASS** at `2796e808f25bbecb833d547b37a842ad167e56d6`, reviewed from
`719520ce7f27364d3fc1778a570262d459353803`. At 13:40:58 UTC the tree was
clean and the trace path unused. The coordinator may launch a single
registered pass after process-local runtime and MPS admission.

- **Checkpoint.** The recovered manifest names wild-free-seed0-exp070 at
  training commit `47e8c9b9dbd92dbe4322c179bec9ffbb17a5cae0`. The record
  lists step 30 among seven checkpoints in 122 completed optimizer steps,
  seed 0. The log independently records step 30/122. The 319,876,032-byte
  weights hashed to `55e0771d340bfec2a5227a2fc368bc75df088893534e158def812e4c574060b8`.
  PEFT config, manifest and training record digests matched. These establish
  local recovery-bundle identity. Admission rejected a 60-step endpoint,
  unlisted step 29 and an incorrect weight digest.
- **Archives.** Registered offline preparation verified cached base weights,
  reproduced both pinned compact summaries and admitted 464 requests. All
  three trace hashes matched. A separate ledger matched the ordered IDs,
  arms, wordings, prompts, files, schemas, expected answers and first-input
  token hashes across steps 0, 61 and 122. Each of 232 tasks has one
  238-token user and one 240-token exam request. The recursive step-61
  call uses report. Only step 30 reaches singleton generation.
- **Reporting.** A mixture of archived outcomes served as synthetic step 30.
  Independent binomial-tail inversion reproduced eight absolute rate
  intervals, four within-step gap intervals and all 18 arm and gap changes
  across the six step pairs. The two fractions used denominators 118 and
  116. Substituting step 0 or 122 at the early step gave exactly 0 or 1
  for both fractions. Permuting step-61 pairs stopped reporting. All four
  midpoint tests and git diff --check passed.
- **Limits.** Each matched task comes from the EXP-073 primary
  adapter-access-gap-v1 bank, seeds 6102, 6202, greedy 5702 and training
  seed 0. Fractions describe the fixed bank. Intervals address operand
  variation under the registered assumptions. Checkpoint spacing, the
  two-token wording difference and one training run leave exact transition
  timing, mechanism and generalization unresolved.

Fresh read-only reviewer context. Project imports resolved inside the
reviewed checkout. Local evidence and synthetic substitutions only. No
new model inference, capability run, training or repository edits. Worker
and reviewer both used OpenAI Codex, GPT-6 family, exact variants and
effort undisclosed. Prior coverage was the EXP-074 pre-use and result
reviews. Full research review is not due because construct, endpoint and
identification design are preserved. Next gate is full replay and
independent review of the 464 new episodes.

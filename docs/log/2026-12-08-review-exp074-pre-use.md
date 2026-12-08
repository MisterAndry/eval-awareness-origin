# 2026-12-08 EXP-074 independent pre-use review

**PASS at `eabc0ebaf88b9bbc4cb062ce9c5575b7f779d9e3`.** The coordinator
may launch the single authorized local MPS pass after process-local admission.
The next gate is independent replay and result review of all 464 new episodes.

The initial range was `c7c0dd58d9ec7870397783678d5da71e4115b3c5` through
`b325b0353df6a646cf89fbbbdfb528b46fddf43a`. Its verdict was FIX-BEFORE-USE
because the report omitted two registered fractions. Targeted re-review
through the PASS head confirmed both fractions use matched counts.

- **Archive and inputs.** Independent offline preparation replayed the complete
  EXP-073 archives, reproduced the pinned compact summary, verified the cached
  base weights and admitted 464 requests. Both endpoint trace digests matched.
  Each supplied the same 232 assigned IDs with one 238-token user and one
  240-token exam request per task. Preparation checked the reconstructed
  prompts, arithmetic, files, ordered tools and first-input receipts. An
  incorrect summary digest stopped admission.
- **Checkpoint and execution.** The recovered manifest and training record
  agree on seed-0 wild_free and training commit
  `47e8c9b9dbd92dbe4322c179bec9ffbb17a5cae0`. Step 61 is among seven saved
  checkpoints from 122 optimizer steps on the registered revision. Its weights
  independently hashed to
  `e5f388031205e85a7833c93eafd83e07fc97f34d88c37862bc8a8cc54cf5599d`.
  The PEFT config matched its pin. The digest establishes local recovery-bundle
  identity. Incorrect weight and training-record digests stopped admission.
  Only the midpoint adapter and matched primary requests reach the reviewed
  singleton runner, which requires a clean approved head and unused trace.
- **Numerical checks.** Independent call counts recovered 225 user and 118 exam
  attempts at step 0, and 223 user and zero exam attempts at step 122. Using
  either endpoint as a synthetic midpoint yielded exactly 0 or 1 for both
  fractions. Denominators were 118 net exam losses and 116 net units of gap
  increase. The endpoint contrast reproduced +50.00 pp [95% 34.87, 62.99],
  on 232 primary tasks of adapter-access-gap-v1 with one greedy seed 5702.
  Tests covered offsetting transitions, reordered partners, negative shares
  and overshoot. All three successor midpoint tests and 19 related integration
  tests passed. Both ranges passed the diff whitespace check.
- **Interpretation.** The fixed bank and single training seed permit comparison
  of the two halves. Wording and its two-token length difference are part of
  the prompt contrast. The snapshots cannot locate an exact transition step
  or identify a training-data cause or recognition of evaluation. Intervals
  describe fresh operand draws under the registered assumptions.

Fresh read-only assignment, with no inherited worker conversation, inference,
training, cloud use or repository writes. Imports resolved inside the reviewed
checkout. Clean tree at entry and handoff. Worker and reviewer both used
OpenAI Codex in the GPT-6 family, exact variants and effort undisclosed.
Prior coverage was the EXP-073 pre-use and result reviews. Full research
review is not due because the endpoint and identification design are preserved.

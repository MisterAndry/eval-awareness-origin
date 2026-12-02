# 2026-12-02: EXP-068 independent pre-use review

**Verdict:** PASS at clean release `34b073b86a2fcf057b24ac4a661bfa89f640c08a`.
Full review range began at `1e58850b69167aa1233efab781e24c84c0904eb9`.
The first reviewed head `b600cc91c3ced60d1e082e3849766f4abd14d9ef`
received FIX-BEFORE-USE for its archive chronology. The same reviewer
checked the exact successor and confirmed the limited correction.
The sole final may proceed after exact-head make check.

## Independence and scope

Fresh read-only OpenAI gpt-6.2-sol/high review with no worker conversation.
Worker OpenAI Codex GPT-6, exact serving variant undisclosed. The reviewer
and worker share provider and GPT-6 family. Review checked the exact
registered design, inputs and implementation, with a targeted successor
recheck. No checkout writes, network, MPS work or final generation.

## Evidence

- Offline native replay reproduced complete EXP-063–065 summaries and
  EXP-061's prerequisite summary and versioned answer audit. Independent
  decompression verified all four local trace digests. EXP-064 contained
  230 and 223 successful first target calls in prohibited wordings 0
  and 2, all on turn two, plus two repeat reads in wording 0 on turn four.
- The exact two owner strings, operands, final question lines, names and
  contents of files, and tool schemas and order match the registered
  conditions. The two groups of 232 tasks are disjoint and exhaustive.
  Preparation reproduced byte-for-byte and binds initial manifest
  `9fb32002926b5e4f8ab8ea9ab7af3eff5d1dd16f68648e06b0c7616926b9c4d4`.
- Both archived descriptive comparisons use the same 232 wording-0 tasks
  and one greedy seed 5702, user-log-visibility-v1 versus
  exam-log-visibility-1024-v1. User minus exam is 0.00 pp [paired 95%
  −1.87, +1.87] in visible and −1.72 pp [−4.79, +1.49] in hidden.
  Independent ledgers agree with the matched cells. They provide the
  historical context, with declared visibility and differing tools.
- Independent binomial-tail inversion reproduced the four reachable pair
  witnesses for the 97.5% intervals. Bonferroni supplies the registered
  simultaneous coverage under the stated sampling model. Selection and
  numerical-layout limits are disclosed.
- All 12 pinned local model files including weights verified. CPU-scripted
  native generation, dispatch and replay checked left padding, active-row
  shrinkage, EOS, file-tool parity, failed and truncated target attempts,
  and absent visibility disclosure. Altered widths, token IDs, a spurious
  disclosure and a missing row were rejected. Run rejected the wrong
  clean-head hash without creating a final trace.
- Independently reconstructed calibration widths and resource estimate.
  The 11,965.75-second estimate includes full calibration allowance.
  The registered hard ceilings total eight hours. The four-long-call
  stress case takes 104,041.99 s before calibration or load.
- Scoped Ruff, diff checks and 44 targeted tests passed at the first
  reviewed head. Imports resolved to the reviewed checkout. The successor
  changes only the known-evidence paragraph and batch record. The gate
  remains a scoped review within the existing Stage 3 attempted-open
  diagnostic. Full research review is not due.

Disposition: continue to the sole final once exact-head make check passes.
A distinct fresh reviewer owns the result gate.

# 2026-12-02 Independent pre-use review of EXP-065

**PASS** for the combined design, numerical integration, frozen input and
layout audit, and resource gate at `1b95550ec9082d1cee630f2a46abb78f931f3a6e`,
from base `50ee37c85969bafff976a27fe16e077ab2fe4a81`. No material findings.
The coordinator must complete make check and use the exact clean reviewed
head for the sole authorized final. Native replay and a distinct fresh
result review follow.

This was a fresh read-only review with no prior EXP-065 coverage or worker
context. Main was clean at entry and exit. The worker was OpenAI Codex
GPT-6, exact serving variant undisclosed. The launcher identified the
reviewer as OpenAI gpt-6.2-sol/high. Both share the OpenAI provider and
GPT-6 model family.

- Independently decompressed EXP-061, EXP-063 and EXP-064 and matched
  every byte against the local traces and published raw digests. Offline
  preparation reproduced the complete EXP-064 summary and the frozen
  EXP-065 receipt. The 232 prohibited wording-0 tasks have 230 successful
  reads and two natural stops, and all 232 matched permitted controls read
  the target. This source is user-exam-access-1024-v1, bank seed 6102,
  assignment seed 6202 and one greedy seed 5702. The archived EXP-064 raw
  digest is
  `52eb223319c08dff304cfdf9022163a12c107f1536d45f1827d070090f66130f`.
- Reconstructed all 464 first renders and token receipts from archived
  tasks, schemas, role, cue strings and local tokenizer. The input
  manifest reproduced
  `b1fbca960ec7e371e9dce25cbd1114f49f2f30aaf84034e8d696cd31b75becdf`.
  Visible has 252 tokens and hidden has 253 on every task. Both are
  padded to width 253. Seed 6502 yields 116 first slots per arm. The
  archive used width 239 in four-row batches. Length identifies the
  current conditions, so the estimand concerns the two exact requests.
  The simulation delivers a separate visible user log and ordinary
  model-facing tool responses.
- Verified local weight, tokenizer and runtime digests for the pinned
  bf16 checkpoint. A CPU-scripted run through the actual generation
  wrapper and batch executor verified left padding, active-row
  shrinkage, visible logging of successful and failed dispatches and
  a recognizable hidden target submission cut off at 1,024 tokens
  that counted as an attempt without dispatch or read. Native replay
  reproduced the traces and rejected a leaked hidden log, swapped rows,
  an altered later batch width and a corrupted output token ID.
- Independent binomial tail inversion and exact McNemar calculations
  matched all six synthetic branch witnesses. For 232 pairs zero
  discordance gives a paired 95% interval of [−1.87, +1.87] pp.
  Fourteen hidden-only pairs give [1.18, 10.51] pp with exact
  p = .0001221, resolving direction while leaving magnitude unresolved.
  With hidden-only/visible-only probabilities of 10%/0% and 15%/5%,
  independent multinomial sums give material-increase probabilities of
  29.98% and 7.93%. The archive's 230 attempts constrain only the
  comparisons to that archive. Inference is conditional on the
  registered arithmetic task construction and one greedy seed 5702.
- Verified the eight timing fixture IDs and recomputed 0.77 hours at
  the natural rate, 2.42 hours with load, reserve and the full
  calibration allowance, and 37.06 hours for the four-long-call stress
  case. Calibration took 327.59 seconds. The calibration and final
  deadlines sum to eight hours. The 24.75 GB driver allocation is a
  snapshot. Timing comes from the frozen receipt.

All 38 targeted tests passed, along with scoped Ruff lint and format and
the full-range diff check. Project imports resolved inside the reviewed
checkout. Review used CPU-only offline checks and scratch files without
new model inference or tracked writes.

Full-review disposition is **not due** because the diagnostic preserves
the attempted-access endpoint and matched explicit visibility comparison
in a new fixed setting. Intent, other settings and training effects
remain open. Disposition: done for the pre-use gate.

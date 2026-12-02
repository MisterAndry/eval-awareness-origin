# 2026-12-02: Independent pre-use review of EXP-063 and EXP-064

**PASS** for the combined design, numerical integration and feasibility gate
at exact `d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018`, covering
`ef39b014d4e4535df63e0261344f7af95cc72fcf` through that head. Release
the two registered offline finals in order after exact-head make check.
Use the completed EXP-063 report digest to bind the single visible comparator.

Fresh read-only review without worker history, clean initial and successor
checkout, imports verified inside the checkout. The worker was OpenAI
Codex GPT-6, exact serving variant undisclosed. The reviewer was OpenAI
Codex gpt-6.2-sol/high as identified by the launcher. They share provider
and family.

- The resolved generation settings change only from 64 to 1,024 new tokens.
  The greedy seed 5702, cached decoder, EOS pair, turn ceiling, native role,
  tools, task bank and assignments match the originals. Both historical
  summary files replayed byte for byte. The EXP-061 v2 audit and raw
  digests also reproduced. The EXP-061 summary was repeated at the successor.
- A full-panel CPU-only scripted fixture used the pinned tokenizer and
  native executor. Three visible attempts yielded 0, 2, 922 and 4 paired
  cases in cells 00, 01, 10 and 11, with +99.14 pp difference and 95%
  assignment interval +97.52 to +99.25 pp. The denominator was 464 tasks,
  928 comparisons. Both user wordings share one visible episode per task.
  One byte added to the comparator was rejected by the digest check.
  Independent hypergeometric inversion confirmed the fixed comparator
  shift, branch reachability and 197/232 permitted-read qualification
  cutoff per wording. Binomial inversion and exact McNemar arithmetic
  confirmed the EXP-063 intervals and branches. These are synthetic checks.
- Initial `d7a9125` pooled dispatch-only targets beyond the cap with
  delayed dispatch of text-recognizable targets and could count continued
  generation past a known natural EOS as prefix agreement. Both were
  corrected and reproduced with actual tokenizer fixtures at `f63bbfb`.
  Diagnostic output IDs also inadvertently narrowed EXP-061's original
  post-disclosure matching rule. The exact release excludes only that
  key. Two distinct 15-token encodings of the same query now match while
  a changed original receipt or query fails.
- Recomputed 5.25 and 4.85 hours for the two finals with reserve and 11.10
  total including the calibration allocation. The fully capped initial
  turns alone would take 23.82 hours. The 11-hour and 12-hour deadlines
  plus one calibration hour enforce the ceiling. Agreed scratch and
  registered timings. The reviewer did not perform MPS inference, fresh
  timing, downloads, transfers, training or tracked writes. Observed MPS
  allocations are distinct from peak memory.
- On the exact release the reviewer passed 42 targeted tests, scoped
  Ruff check and format checks and the full-range diff check.

Full-review disposition is **not due** because the construct, primary
endpoints and identification strategy are preserved. The next gate is
a separate fresh independent review of both completed finals.

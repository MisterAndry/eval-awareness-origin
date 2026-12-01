# EXP-061 independent pre-use release review

Date: 2026-12-01. Fresh read-only OpenAI gpt-6.2-sol/high, using
review-step with an independent session and no worker history. Worker
is OpenAI Codex with exact serving model undisclosed. The provider is
shared. The reviewer initially checked d536826, rechecked the scorer
at 4bafce2 and a7b5385, and integrated the prior independent coverage
through 7f6bda2.

PASS on 7f6bda2525799338965f925607678cc3e7df16d7 through
a7b538586b9a84b0d3ddab3e3a075d3e4708f6e8. The auditor verified the
local pinned model and weight digests, bf16/no-adapter and runtime
pins, owner wording, and identical IDs and masks for every one of
the 464 undisclosed pairs. Observed first-input lengths were
242, 243 and 248 tokens. Scoped checks reproduced and fixed spurious
paths and queries in quotes or comments, incomplete calls, nested
arguments, negations, and non-asserted numbers.

The independent runner and replay harness used real tokenizer inputs
and scripted output tensors: unequal masked left padding, 10 to 6 to
2 active rows, both stop tokens, pad-tail handling, the 64-token cap
and independent disclosure histories. It recovered the designed
hidden-only and matched false-only contrasts. Nineteen targeted tests,
Ruff and exact diff checks passed. Independent calculation reproduced
80.1719% directional power and the zero-discordance interval of
approximately ±0.94 percentage points. Runtime arithmetic reproduced
the 14.98-hour stress scenario. Extreme invalid-call transcripts can
exceed that scenario's input length. The registered 20-hour deadline
remains the stop condition. The reviewer did not perform model
inference or repeat the timing and parity fixtures.

Full review completed for the standalone diagnostic and amended
numerical integration. Release the sole offline final at a7b5385.
Distinct fresh result review remains due.

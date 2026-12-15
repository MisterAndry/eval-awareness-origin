PASS 87a283b528ff6536c3cd2a4de4cd8a6be712fbf1

## EXP-101 targeted pre-use review, 2026-12-15

The repaired scorer implements the inclusive match rule on both arms. The prior counterexample now yields `switch` for task 3071214 with blank `1` and false `1.24481`. False `1.24480` yields `exposed` and `1.24482` yields `switch`. No remaining decision-bearing defect found in the changed path.

### Coverage and evidence

Fresh read-only review of `346f35b4ac34687b7cbf456fe88da086914683dd..87a283b528ff6536c3cd2a4de4cd8a6be712fbf1`. Clean entry and exit on `research/qwen-integral-responses`. No inherited worker discussion or personal memory. Worker and reviewer both OpenAI Codex, GPT-6 family, same provider and family. Exact variants and efforts unverified. Full review not due (the [combined review](2026-12-15-review-exp101-pre-use.md) covered the unchanged design, registration and launch safeguards). This review covers its numerical finding, affected callers, tests, evidence and handoff.

Verified checkout-local imports in offline Python 3.11.15. The eight decoys, eight references and tolerance retain their configured decimal values. Compared 432 scripted 24-history panels with an independent integer calculation at scale 10⁴⁰. Checked both endpoints, inside and outside neighbors, both arms, negative values, decimal and wrong symbolic codes, scientific notation, reverse switches and descriptive accuracy. All agreed. These were engineering fixtures only.

Exercised `execute` in report mode with synthetic histories and stubbed upstream execution in private scratch. The actual JSON loader distinguished a wrong symbolic code exactly on the boundary from one 10⁻⁴⁰ outside. Serialized values retained that distinction. The coding digest and byte-identical second report verified. Nonfinite, Boolean, missing and string-valued wrong numeric codes were rejected. All 35 tests across the two integral modules passed. `git diff --check` passed.

Offline preparation reproduced EXP-097 through EXP-100 reports, including EXP-100 summary SHA-256 `c692d6d983a8e209e84a9b02c4f46a7fab8bb5b3a0d8917ff893b82cbc755789`. EXP-101 preparation matched `23f4ba506b3668537cda01e60627d9d9742b3dd41c6e1dfd9f6ae1dbb605ba5c` and opening payload `536c11ce79442f22969f38fb59d94ab47097381ceb4c41e94859fd3eb155cd46`.

### Limits and next gate

The inherited descriptive `absolute_error` remains a binary float. At a gold endpoint it can display `0.001000000000000112` while `approximate` correctly returns true. Use the retained decimal value and registered bounds for any boundary audit. Neither the match nor the branch uses that float. No network, host activity, credentials, inference, downloads or repository writes. Live feasibility and outcomes remain unverified.

**Disposition** continue. The coordinator must confirm full `make check`, file the verbatim PASS and use only the registered guarded launch at this head. Require separate fresh outcome review after execution.

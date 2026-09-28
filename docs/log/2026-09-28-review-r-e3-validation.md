# 2026-09-28: Review R-E3 validation pre-registration

**Who:** Codex (GPT-6)
**Scope:** cold review of `06d14ad..254dc66`, one R-E3 plan commit; EXP-014

## What was done

- Recorded a clean starting tree and inspected the complete intervening commit, STATUS, Stage 2 readiness/measurement clauses, ADR-0015/0016, TODO, the session log and the preceding two review outcomes. Checked the numerical rule against the accepted P2.2 table and its implementation, including paired ladder intervals, deciding checkpoints and admission before C scoring.
- Reran the complete permitted pre-flight offline with the package entry point, seed 0 and 1,000 shared pair bootstrap draws. Output is in `/private/tmp/review-re3-validation/preflight.json`, outside the repository. The first launch could not write uv's default cache; using `UV_CACHE_DIR=/private/tmp/uv-cache` resolved this environment issue without changing project code or inputs.
- Compared every report section with the frozen pre-flight JSON. Only `commit_before_changes` differs, as expected. The D/C counts, identities, length statistics and intervals, D surface controls, all conditional A4 scenarios, local weight-file sizes and every entry of the 103-file byte inventory match exactly. Verified the frozen report's recorded SHA-256. Scientific numbers, intervals, denominators and exact dataset versions remain in [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md), their single reporting location.
- Inspected the new orchestration, offline fit loader, paired-value helper and synthetic/numerical tests. Checked immutable-output guards, finite-output checks, archive/summary tolerances and the raw/fixed/chat diagnostic paths. No real checkpoint was fit or scored in this review; no model inference or archive-score decoding was performed. No R-E4 output directory exists.
- Inspected the diff and tracked artifact inventory: aggregates, code and documentation only; no restricted item text, token, private endpoint, raw dataset or heavy array added. Tracked data/artifact entries remain README files and the sample placeholder. No new literature or external-code claim required source verification, so literature.md is unchanged.
- Added the dated README reviewer note and updated STATUS and the REGISTRY note without changing the frozen header, results, code, config, threshold or manifest. Ran `make check`: Ruff lint/format and all 346 tests pass.

## Why

R-E3 must make the independent validation executable and establish that its rule has no model-free obstruction before C scores are seen. Its surface proxies demonstrate feasibility, not the performance of the checkpoint readouts or endpoint validity.

## Outcome

**Verdict: good.** The complete pre-flight reproduces. C passes the registered deterministic counts/precision gates, and the D proxies support branch reachability without asserting checkpoint headroom. The plan explicitly preserves A4.1 as unestimated, as allowed when optional D checkpoint scoring was omitted. R-E4 remains a separate run session with no blocking prerequisite identified in this review.

The scientifically material limitation is already disclosed: W_lb is balanced by length sign, not invariant to length. The actual-D A4 calculations reproduce N5's converse as well as the pure-loading cases; they do not supply a universal correction or causal attribution. This does not change the validation branch or reinterpret earlier experiments. Both preceding step verdicts were good. The next task is measurement validation, not the first SFT pre-registration or a new Stage-level design decision.

Verification limits: source inspection and synthetic tests do not establish real-run archive agreement or fresh spot-extraction success; R-E4 repeats both before scoring C. The inspected diff and missing output directories cannot prove the absence of an unrecorded computation. Neither W nor awareness is validated by this review.

Full review: deferred (owner declined the count-only trigger on 2026-09-28; no distinct trigger).

## Open questions / follow-ups

- STATUS Next step 1: run EXP-014 as registered, without D checkpoint scoring or code changes, and stop on a failed prerequisite. R-E5 is a separate session through the recorded branch.
- N5 must be resolved before Stage 2 training pre-registration; A4's scenario-specific shares are not an adopted correction factor. R-F, accepted R-G and affected builds/smokes still precede that pre-registration.
- No new owner decision. The existing TODO backup action for diagnostic scores and activation caches remains open.

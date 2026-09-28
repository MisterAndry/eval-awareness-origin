# 2026-09-28: Review R-E4 format validation

**Who:** Codex (GPT-6)
**Scope:** cold review of `58c4d2a..df58ff6`; one EXP-014 run commit

## What was done

- Recorded a clean starting tree and reviewed the intervening commit, Stage 2 plan, ADR-0015/0016, TODO, run log and the preceding two review outcomes. The frozen README header differs only in its two permitted lines; no code, configuration, threshold or manifest changed.
- Recomputed statistics from saved C rendering scores in `/private/tmp/review-re4/`, using package estimators, seed 0 and 1,000 shared pair bootstrap draws. Compared all 72 raw readout reports and every saved draw array, all four fixed/chat reports, both registered contrasts and all 16 deciding intervals exactly. Recomputed the branch and C census; checked the exact dataset identity and all three output-artifact SHA-256 digests. Results and their denominators/intervals/version remain in [EXP-014](../../experiments/EXP-014-s2-tformat-validation/README.md).
- Inspected the admission report for all three checkpoints and all 66 layer/position entries per checkpoint, and the runner's admission-before-scoring ordering. No fitting, inference or archive admission was rerun. An initial scratch comparison used the three-field interval serializer against a five-field dataclass record; correcting that review-only comparison resolved the schema mismatch without changing project files or numerical values.
- Reviewed the added aggregate schemas and documentation for restricted content; no raw user text, benchmark item, secret or private endpoint was added. Tracked data/artifact entries remain README files and a sample placeholder; every new aggregate file is below 500 KB. No new literature or external-code claim required source verification.
- Added an after-run reviewer note and REGISTRY pointer, updated STATUS, and extended the owner's backup scope to EXP-014 scores/readouts/draws. Added a distinct full-review gate item to TODO. No Results or scientific rules were edited. `make check` passes: Ruff lint/format and 346 tests.

## Why

R-E4 supplies the independent confirmation needed before R-E5 can close the measurement design. The review checks the run against its pre-registration and the saved evidence, without beginning the next design session.

## Outcome

**Verdict: good.** The deciding intervals and branch reproduce exactly; no protocol discrepancy was found in the recorded work. This is validation of the registered raw format-response controls, not evaluation awareness, a dose scorer or a causal SFT effect. The existing raw/chat difference, source omissions and length-attribution limitation remain relevant to endpoint adoption.

Verification limits: all statistics are conditional on saved scores. The review did not independently regenerate readouts, inference or admission. Separate label-AUROC, new-source aggregation, rank/count summaries and fit-selection metadata were inspected in the reports/code but not independently recomputed. Stored admission results support the reported tolerances; code ordering and the diff support, but cannot prove, the reported chronology or absence of unrecorded D scoring. The uv sandbox retry described in the run log cannot be independently reconstructed from committed evidence.

Full review: due (Stage gate: R-E5 closes the Stage-level R-E endpoint design and maps downstream decisions; last full review `7327a0c` predates ADR-0016 and EXP-014).

There are 14 intervening step-review commits before this review, but the count-only trigger remains deferred. The new trigger is the endpoint-adoption gate, interpreted from ADR-0015's R-E5 deliverable and review-step §6. Both preceding step verdicts were good; no quality or cross-experiment reinterpretation trigger was found. The owner decides whether to run the full review; R-E5 waits for that disposition. The recommendation follows the skill's model policy; much of the intervening design/build work was Claude-written, while the recent implementation/run sessions were Codex-written, so no reviewer family is independent of every author.

## Open questions / follow-ups

- Owner: decide the full-review gate item and back up the diagnostic archive, now including EXP-014's saved scores, readouts and draws.
- Next: full research review of changes since `7327a0c` and their dependencies, before R-E5 endpoint adoption. Use the scope of the earlier full reviews; preserve frozen results and rules.
- R-E5 then records endpoint scope/version, maps downstream rules/calibration, recomputes P2.5's item-variance input and resolves N5 through the design process. It must not choose scientific margins from confirmation outcomes. R-F, accepted R-G and affected builds/smokes still precede Stage 2 pre-registration.

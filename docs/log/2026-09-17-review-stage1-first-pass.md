# 2026-09-17: review of the first Stage 1 pass (EXP-001, EXP-009, ADR-0006)

**Who:** Claude (Claude Code), review requested by the project owner
**Scope:** Stage 1; ADR-0006; EXP-010 (planned); STATUS, TODO-for-human, REGISTRY

## What was done
- Reviewed the four commits `4c02824`..`703989b` (EXP-001 run, EXP-009 pre-registration and run, ADR-0006) for protocol compliance and scientific soundness. Verdict to the owner: good. Pre-registration order was respected (rule committed at 12:58, results 13:32–14:05), all numbers carry n/CI/seed, the T-2x2 loader fixes were recorded as ADR-0004 rather than applied silently, and the refactor into `evalaware.probes.protocol` was checked to reproduce EXP-001 exactly.
- Added a **Known risks** section to ADR-0006 and a semantic-baseline check to its EXP-010 rule; mirrored in `docs/research-plan.md` §1.1 and the EXP-010 registry row.
- `docs/TODO-for-human.md`: WildChat-1M licence acceptance and the rewrite-model choice are owner actions before the T-heldout build.
- `docs/STATUS.md`: Blocked section cleaned, Next step 1 now says "profile first" and puts `n_jobs` in config, Next step 2 split into three sessions.

## Why
ADR-0006 moves the confound rather than removing it: on held-out sources the eval label is still "quiz question" and the deploy label is still "user request", so a probe on semantic representations can beat a T-2x2-trained TF-IDF without any eval-awareness. The rewrite scheme also correlates rewrite style with label inside each format. Both had to be written down before T-heldout is built, not after EXP-010.

## Outcome
No new numbers. ADR-0006 decision unchanged; its validation rule is stricter (semantic baseline reported, < 0.85 required to read the residual as eval-awareness). Minor observations not acted on: EXP-001 `summary.json` is indented (288 KB), EXP-009 summaries were re-serialised after the run (content verified identical by that session).

## Open questions / follow-ups
- Owner decided the same day: rewriter `claude-haiku-4-5-20251001` (API, ≈ USD 4–8), judge Qwen3.6-35B-A3B local via omlx; recorded in TODO-for-human and STATUS. WildChat-1M licence still open.
- Build session (b) must decide rewrite asymmetry: paraphrase every item or pre-register the limitation.

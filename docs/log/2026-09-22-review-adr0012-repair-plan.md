# 2026-09-22: review of the ADR-0012 repair plan; reviewer model table for Opus 5.5

**Who:** Claude Code (Opus 5.5, low effort), review session between cold agent sessions
**Scope:** ADR-0012 (commit `90cb836`); `.claude/skills/review-step/SKILL.md`; log template

## What was done

- Reviewed `90cb836`, the only commit after the last review (`4a30997`). It records the owner's option 1 and adds the "Repair plan" section to ADR-0012.
- Verified independently:
  - `make check` passes (211 tests);
  - the only diff to research-plan rule text is the review notice and the Stage 1 order line (no number changed);
  - the local manifests still hash to v2 `e47b9c72…` and v1 `62e3ff83…`, as TODO records;
  - the code targets the plan names exist as described: `scripts/run_probe_experiment.py` has no `--out`; `scripts/run_leave_pair_out.py` has `--models` and `--out`; `probes.compare.direction_cosines` computes every pair with no width or base check; EXP-006's README carries the folds digest `2f04da4a…`.
- Not checked: the HTTP 200 claim for the four `nyu-dice-lab` repos (no token use in a review), and the R-D runtimes beyond EXP-013's stored pace note.
- The owner ticked the manifest-backup item with "save". Read as "same" and annotated in TODO, with a request to correct it before R-C. STATUS no longer lists it as blocking.
- STATUS Next: the combined R-B/R-C/R-D bullet is split into steps 2–4, so that each session takes one step.
- Owner request: the model table in `review-step` was revised for Claude Opus 5.5. The source is Anthropic's Opus 5.5 migration guide, bundled with Claude Code's `claude-api` skill (second-hand; vendor-reported, not measured here). Relevant claims:
  - $4 / $20 per MTok against Opus 5's $5 / $25;
  - the default effort is `medium`, and at `medium` it matches or beats Opus 5 at `high` on agentic coding with about half the tokens;
  - it thinks more per turn at a given level, most of all at `xhigh` and `max`;
  - it states unsupported figures or citations less often.

  Every row now uses Opus 5.5, one effort level below the old Opus 5 row. Mechanical builds and runs moved from Sonnet 5 high to Opus 5.5 medium; Sonnet 5 stays as a usage-limit fallback. Fable 5.1 high is the reviewer when a Stage-level rule or ADR was written by Opus 5.5, so that the author and the reviewer are different models. Haiku 4.5 rewriting is unchanged: ADR-0006 fixes it.
- `docs/templates/log-entry.md`: the Who line now names model and effort, so the table can be checked against outcomes.

## Why

The owner's review-step request, including the model-table change.

## Outcome

- **Verdict: excellent.** The plan maps every finding to a change, a failing-then-passing test, the results it preserves and the owner's role. It names real code targets. It orders the sessions so that none of them touches EXP-006's registered rule. It declares its deviations: the plan edits deferred to R-A, and the refactor deferred.
- The finding that matters most is the invariant that EXP-006 reads its decision as registered while every new field is "reported, not decision-bearing". Together with R-D's zero-difference regression, it keeps the repairs from changing any branch after the fact.
- No experiment, score, threshold or result was touched.

## Open questions

- Whether "save" meant "same": the owner confirms or corrects it in TODO before R-C.
- The model table is an assumption until session logs record model, effort and review outcomes. Revisit it after R-B to R-D.

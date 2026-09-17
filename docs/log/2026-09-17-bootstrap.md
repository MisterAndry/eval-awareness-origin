# 2026-09-17: repository bootstrap

**Who:** Claude (Claude Code), with the project owner answering scoping questions
**Scope:** Stage 0

## What was done
- Studied the owner's initial research report (now `docs/archive/2026-09-initial-research-ru.md`) and verified every citation against primary sources with three research sub-agents (literature verification, resources/tooling survey, methodology deep-dive).
- Wrote `docs/literature.md` (verified claims, corrections to the report, newly found 2026 work), `docs/research-plan.md` (stages, steps, decision rules, budgets), `docs/methods/*` (datasets, probes, black-box, SFT recipe, statistics, compute).
- Fixed pre-registration (ADR-0002) and the base-model choice (ADR-0003); described conventions (ADR-0001, `AGENTS.md`).
- Created the `evalaware` package skeleton: implemented and unit-tested the statistics (AUROC, bootstrap, DeLong, BH-FDR, seed summaries), length histogram matching, probes (logistic regression, mass-mean), controls, surface-feature baselines, token-budget subsampling, config loading. Wrote activation extraction and the Devbunova loader without running them (marked untested).
- Added configs for all Stage 1 models and datasets, the frozen SFT recipe, and the three pilot conditions.
- Reserved experiment IDs for Stage 1 in `experiments/REGISTRY.md`; created `EXP-001` (smoke test) with its README.

## Why
Stage 0 of the plan: give every future session a single place to learn the state, the plan and the rules, so the repository does not decay.

## Outcome
Repository builds (`make check` passes). A fresh read-only agent onboarded from AGENTS.md + STATUS.md and identified the next step correctly; it flagged inconsistencies (non-stratified `--limit`, single-split vs CV protocol, artifact-path rule, experiment order, undefined reference classifier), all fixed before the initial commit. A second dry run on the implementing model (Opus) judged EXP-001 executable from the files alone and found further defects (bf16 pooling arithmetic, missing `use_cache=False`, no dataset revision field, no per-cell false-positive rates, controls on unstandardised activations, dead config knobs, wrong cache note, optimistic timing); those were fixed in a follow-up commit and the remainder recorded in STATUS "Known gaps". No model runs yet.

## Open questions / follow-ups
- Owner must accept gated datasets and decrypt SAD (`docs/TODO-for-human.md`).
- `extract_residual` and `load_devbunova_2x2` need their first real run (EXP-001).
- Devbunova's HF dataset field names were not inspected; the loader resolves `text`/`prompt`/`question` heuristically and must be checked.

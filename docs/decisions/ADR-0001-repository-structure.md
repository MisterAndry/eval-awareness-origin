# ADR-0001: Repository structure and working conventions

**Date:** 2026-09-17
**Status:** accepted

## Context
The project will be maintained mostly by AI agents working in separate sessions with no shared memory. Research repositories tend to decay into piles of scripts, notebooks and unlabeled result files. We need a layout in which "where does X go?" has exactly one answer, in which state survives between sessions, and in which heavy files never enter git.

## Options considered
1. **Flat scripts + notebooks, results in a shared drive.** Fast to start, decays within weeks, results not reproducible.
2. **Full experiment-tracking platform (W&B/MLflow) as the source of truth.** Good for metrics, but decisions, plans and narrative would live outside the repo; agents would need credentials to read the state.
3. **Repo-as-lab-notebook**: package + thin scripts + YAML configs + one folder per experiment + three state documents (STATUS snapshot, dated log, ADRs) + strict rules in `AGENTS.md`. Optional W&B later.

## Decision
Option 3. Layout and rules are specified in `AGENTS.md` §4–§12. `uv` manages the environment; `ruff`, `pytest` and `pre-commit` enforce hygiene. Experiment results that fit in git (< 500 KB) are committed next to their config; everything heavy goes to `artifacts/` or a Modal volume with a pointer.

## Consequences
- Every session must end by updating `docs/STATUS.md` and adding a `docs/log/` entry; otherwise state is lost. This is enforced socially (AGENTS.md), not technically.
- New top-level directories require an ADR, which slows down ad-hoc additions on purpose.
- Configs-as-YAML means model ids and hyperparameters are never hard-coded; small overhead per experiment, large gain in comparability.

@AGENTS.md

# Claude Code specifics

- Exception (owner decision 2026-09-17, ADR-0006 Known risk 6; extended to T-format by ADR-0016, accepted 2026-09-27): T-heldout and T-format rewriting runs as Haiku 4.5 sub-agents (`Agent` tool, `model: haiku`) over JSONL chunks under `data/processed/` (T-heldout: `data/processed/heldout-sources/rewrite/`; T-format: the directory its R-E2 build config pins); they receive only T-heldout or T-format items, never T-2x2, SAD or Needham items. T-format items are sent only in an R-E2 build session after its builders and tests exist, and items of a new source only after the R-E2 licence check covers sending its text to Anthropic.

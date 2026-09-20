@AGENTS.md

# Claude Code specifics

- Exception (owner decision 2026-09-17, ADR-0006 Known risk 6): T-heldout rewriting runs as Haiku 4.5 sub-agents (`Agent` tool, `model: haiku`) over JSONL chunks in `data/processed/heldout-sources/rewrite/`; they receive only T-heldout items, never T-2x2, SAD or Needham items.

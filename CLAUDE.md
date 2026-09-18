@AGENTS.md

# Claude Code specifics

- Run Python only through `uv run ...`; never `pip install` into the environment by hand.
- Temporary files go to the session scratchpad, never into the repository tree.
- Before ending a session: `make check`, then update `docs/STATUS.md` and add a `docs/log/` entry exactly as AGENTS.md §5 requires.
- Repository content is English. The project owner reads Russian: chat summaries, questions and plans for approval are written in Russian; files are not.
- Launch sub-agents only for research or verification tasks that the owner asked for, and give them self-contained prompts (they start cold).
- Exception (owner decision 2026-09-17, ADR-0006 Known risk 6): T-heldout rewriting runs as Haiku 4.5 sub-agents (`Agent` tool, `model: haiku`) over JSONL chunks in `data/processed/heldout-sources/rewrite/`; they receive only T-heldout items, never T-2x2, SAD or Needham items.

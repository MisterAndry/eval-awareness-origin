# 2026-09-20: Keep the Codex skill local

**Who:** Codex
**Scope:** Local skill tracking and correction of the preceding commit

## What was done
- Added `.agents/` to `.gitignore` and kept its installed files on disk.
- Corrected AGENTS.md, the ADR-0009 portability addendum and the workflow log to describe a local, untracked Codex skill.
- Replaced the preceding local commit to exclude the skill files from repository history, preserving its other changes and the owner's earlier STATUS edits.

## Why
The owner explicitly requested that `.agents/` remain ignored and never appear in repository history.

## Outcome
The local skill remains usable. Repository history contains no tracked `.agents/` files. Validation: `make check`, clean working tree, ignore-rule check, and an all-refs history check for `.agents/`.

## Open questions / follow-ups
The ignored skill must be installed separately on another machine.

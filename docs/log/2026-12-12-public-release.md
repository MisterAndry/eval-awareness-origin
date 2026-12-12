# 2026-12-12: Prepare the first public research release

**Who:** OpenAI Codex GPT-6 coordinator. Effort undisclosed.
**Scope:** Isolated publication work from clean main
6fd45462905cbcf531d99dd6574d56a04369a905. See [ADR-0102](../decisions/ADR-0102-public-research-releases.md).

## What was done

Verified a restricted local Git backup and restored the branch history
before taking an independent main-only clone. No remote configured for
publishing. The three extra branch tips remain in the private backup and
original. The instruction proposal outside main was adopted in 4841ddc.
Local inventories and recovery checks stay private. The backup is on the
same disk and excludes the heavy data. No models, downloads, data builds
or scientific runs. No changes to historical private registrations or results.

## Next

Prepare the release tools, reader's guide and verifiable export. Review the
exact candidate in a fresh session. No upload or disk cleanup. Disposition: continue.

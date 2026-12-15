# Release workflow in the research checkout

## 2026-12-12 — owner adoption

GPT-6 (OpenAI, Codex coordinator, effort undisclosed) started on clean
research main at `6fd4546`. This documentation commit adopts the contributor
and reviewer rules from preparation `91915be` under
[ADR-0102](../decisions/ADR-0102-public-research-releases.md).
The [operator guide](../methods/NEXT-RELEASE.md) starts here. Release
commands stay in preparation. No scientific decision or frozen record
changed. The reviewed copies, private backups and research data were left
untouched. No upload or source branch removal.

## Local checks and limits

The existing reviewed public candidate `a22f43a078e09d2f131d59b63914a981d9658547`
passed Git integrity and the trusted history audit. An additional local
check covered 1,145 commits, 7,734 trees and 6,683 blobs including compressed
traces. No confirmed credential or private Spark destination surfaced.
Hardware, software and environment variable names remain visible. Checks
against available local configuration cannot exclude unknown historical
credentials. The original Spark password and connection command were
unavailable for direct comparison. This supplementary inspection grants
no publication authority.

The prior packet checksums passed. In a disposable clone, merging a draft
of these changes into `91915be` required reconciling AGENTS, review-step
and ADR-0102. The guide records the resolution. A trial export preserved
all 1,145 previous mapping pairs and the previous public tip as an ancestor.
Only six documentation files differed at the tip. The trial used synthetic
integration commits and was removed after checking local links. It was
never a release candidate.

Research checkout checks passed. Ruff verified lint and formatting,
and all 1,782 tests passed under `make check`. The six changed documents
passed the local link and release content checks.

## Handoff

For a GitHub update, follow the guide, verify the prior packet and inspect
the full pending range. Require fresh review of each new export. Scientific
work remains at the [direction handoff](2026-12-12-qwen-direction.md).

Disposition **done** for workflow adoption. No scientific review trigger.

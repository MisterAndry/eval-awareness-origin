# 2026-12-01: Portable agent workflow

**Who:** Codex coordinator, OpenAI, exact model, family and effort undisclosed.
**Scope:** Clean entry at `a0ec96397de5d8981a3825bb03bfccdfa9ff4086`.
The owner authorised workflow maintenance, an independent review and
targeted re-review of material repairs. Use local static checks and offline
repository tests. No experimental model calls, scientific runs, new external
data transfers or credential access. The owner clarified that Google
configuration should stay out of the repository.

## Audit and implementation

- Active rules lived in `AGENTS.md`, the shared skill and its Codex metadata,
  ADR-0027, the ongoing rule in ADR-0031, ADR-0009's delegated-review addendum
  and STATUS. ADR-0096 supersedes workflow eligibility and links the shared
  instructions and launch guide. The prior entry-point batch and EXP-061
  are closed.
- The Claude Code copy was still discoverable. It moved verbatim to the
  archive. Codex retains explicit invocation. Other harnesses can use the same
  skill by path. No new root instruction files, manifests or launchers.
- The consistency suite has no provider eligibility assertion. The
  repository has no general-purpose review launcher. The historical
  proposal in ADR-0023 documents client launch options. Client-specific
  `blind_reader` and `role_launch` code is part of registered scientific
  procedures. Their methods, experiment files, configs, results, past
  batch/review logs and checked-off owner releases are preserved.

## Review handoff

Use a fresh read-only Codex reviewer with the shared skill. Review workflow
compatibility, instruction consistency and scientific preservation at the
implementation commit from the entry base. Check native discovery against
official docs, the standalone path, and the unchanged scientific paths.
Use only committed workflow evidence and local checks. No experimental runs,
model calls beyond the review itself, or access to restricted data or credentials.
Return an English verdict for the exact head. Disposition: review.

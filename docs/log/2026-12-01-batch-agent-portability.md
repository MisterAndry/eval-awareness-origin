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

## 2026-12-01, precedence repair

The independent reviewer found that ADR-0029 names an OpenAI-only reviewer for
future use without citing ADR-0027. The initial implementation at
`fc37a3c2fe2602ebdafa80bfd2fd626396cb9ec7` did not explicitly cover that case.
The repair gives ADR-0096 precedence over all earlier workflow eligibility
requirements and links to it from ADR-0029 while retaining the release,
gate and scientific assignment. The reviewer also identified that the normal
coordinator handoff had moved behind a link. AGENTS.md now states that
delegation rule directly, and the guide describes the local Codex sandbox
and memory controls. Next: the same worker-independent reviewer checks
the changes and affected coverage. Disposition: review.

## 2026-12-01, closure

OpenAI Codex coordinator, exact model, family and effort undisclosed.
The [independent review](2026-12-01-review-agent-portability.md) returned
PASS after targeted re-review at `24ebb1e0c1fc9003d886348bd1aee90e029e8c41`.
Initial coverage starts at the clean entry base above. Both verdicts
returned through Codex native delegation. The reviewer read the shared
skill by path. Standalone routing and Google discovery were checked
against official documentation. Codex CLI 0.172.0 and Antigravity CLI
1.5.20 were checked locally with version/help. No live standalone or
Google review session, experimental call, or experiment.

Full offline `make check` passed at the implementation head with 1,707 tests.
Repository-wide Ruff and five consistency tests passed after the Markdown
repair. Git checks found no scientific changes and a byte-identical
archived skill. Combined word count in the canonical instructions and
shared skill fell from 3,525 to 3,451. There is no second auto-loaded copy.
Skill SHA-256: `31115b7de010dafb95aed18965bd946e33fe624396c20f6289454a889d13e2eb`.
Codex metadata SHA-256: `218e13d2fac6f61220b953910a22bb8b4d5925a275450f85248fbc45e3c9c69e`.
Next: use ADR-0096 and the handoff guide for authorised work. This batch
releases no further task. Disposition: done.

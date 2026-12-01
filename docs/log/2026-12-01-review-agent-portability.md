# 2026-12-01: Independent agent workflow review

**Gate:** Workflow compatibility, instruction consistency and scientific
preservation. Full research review: not due (workflow-only change).
**Roles:** OpenAI Codex for both coordinator and reviewer. The reviewer is
GPT-6-based Codex. Exact models, model lines and efforts were not disclosed,
and the coordinator's model family was not attested.
**Context:** Fresh Codex delegation with no inherited worker turns. The reviewer
read the shared skill from the checkout, used no personal memory and returned
the record to the coordinator. The assignment was read-only and excluded
credentials, restricted data and experiments.

## Initial verdict: FIX-BEFORE-USE

Reviewed `a0ec96397de5d8981a3825bb03bfccdfa9ff4086` through
`fc37a3c2fe2602ebdafa80bfd2fd626396cb9ec7`. No prior coverage.

1. ADR-0029 required OpenAI reviewers for future uses without citing ADR-0027.
   Superseding only inherited restrictions and advisory defaults left the
   precedence unclear. Apply the new eligibility rule to all future workflow
   reviews, preserving the old release and scientific requirements.
2. The direct delegation instruction moved from the old skill to linked
   guidance. Put coordinator routing for authorised reviews in `AGENTS.md`
   and keep explicit skill invocation for the assigned reviewer. The guide
   should account for launchers with inherited permissions.

The reviewer checked official Codex, Antigravity and Gemini CLI documentation
linked in the [handoff guide](../methods/agent-workflow.md) and the standalone
assignment. Git confirmed unchanged scientific files and the archived Claude
skill's identical blob `8adeab69350cbbf0230672cae48a56b0d2ff38ea`.
`git diff --check` and four offline consistency tests passed. The reviewer
verified the local import path and excluded the `.env` scan. The checkout was
clean at entry. Coordinator repairs appeared during review and were excluded
from the verdict. The reviewer made no repository edits or experimental calls.

## Targeted re-review: PASS

The same reviewer checked
`fc37a3c2fe2602ebdafa80bfd2fd626396cb9ec7..24ebb1e0c1fc9003d886348bd1aee90e029e8c41`
with the initial coverage above. ADR-0096 now explicitly takes precedence over
earlier workflow eligibility requirements, with a pointer in ADR-0029. Evidence,
release and resource conditions and scientific assignments remain binding.
`AGENTS.md` directly assigns coordinator delegation and the guide retains
explicit skill invocation, explains sandbox inheritance and describes a separate
read-only launch without local memory injection. The standalone route remains
available using the same assignment. The repair diff passed `git diff --check`
and changed only workflow prose and the batch log. Checkout clean at entry and
exit. The reviewer reused earlier independent coverage for unchanged risks.

Both findings are resolved. The Codex coordinator received both verdicts
through the native delegation channel. Discovery and launch guidance for other
clients was verified against official documentation. No live standalone or
Google-client review session was run. Coordinator to file and close the
maintenance gate. No scientific gate is released.

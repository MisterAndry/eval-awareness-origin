# 2026-11-16: Independent final AI v2 design/integration review

**Who:** Fresh OpenAI reviewer, requested GPT-6.1 Sol/high, Standard workflow.
Actual backend, effort and speed are not independently attested. No worker
conversation or personal memory supplied. Worker and reviewer share OpenAI and
possibly a model family; this is independent-context, not cross-family validation.
**Scope:** Pre-material procedure/design and aggregate receipt integration under
ADR-0052; not the already closed development audit or a scientific release.

## Coverage and authorization

Initial clean main and HEAD: 2276767874c21021b872861d055be13d53f920d7.
Exact review range: bc0275185137a8b3a239c81541f997c9c3ec9e6f..
2276767874c21021b872861d055be13d53f920d7 (scope a6a5ba3 and implementation
2276767). Read STATUS first, AGENTS, local review-step skill, rollout scope and
authorization, relevant research-plan/REGISTRY, ADR-0052, both AI methods, prior
review coverage, resource-admission packet, changed code/tests and the production
signature verifier. Worker paused all writes; reviewer owns records only.

The earlier development audit/high-level substitution PASS and earlier design,
build and caller reviews remain unchanged. No development bank or old audit
packet was reopened. Old pinned code/config/protocol/Results are unchanged by
the reviewed range. No final or historical bank, model/reader call, prepare/seal,
full dry-run, network/API/download, provisioning/key work, SFT or EXP-038 occurred.
Authorization: final sections of the [rollout batch](2026-11-16-batch-ai-reader-rollout.md),
600 local CPU seconds and 40,000,000 cumulative new bytes maximum.

## Findings requiring repair before use

1. **Material coverage defect: accepted schedule violates the procedure.**
   `ai-context-audit-v2.md:104` requires 108/108 representative family balance
   and deterministic genre/map cycling. The consumer checks only the parent
   grammar for pattern representatives (`context_judgment_ai_audit.py:255`),
   then hashes `[id, key, parent, text]` at line311. No representative-family
   count or genre/map is checked or present in that schema. The successful
   fixture at `test_context_judgment_ai_audit.py:29` selects parent0 or64;
   both are spatial-composition. Thus the passing positive test demonstrably
   admits 216 spatial representatives and zero event representatives, while
   its complete 256-parent task inventory conceals the semantic coverage gap.
   An externally pinned schedule hash authenticates this wrong schedule; it
   does not establish the declared balance or unspecified cycling rule.
   Freeze an exact deterministic representative/genre/map rule, expose the
   nontext allocation fields in the aggregate schedule, verify them against
   parent strata and the rule, and add refusals with internally recomputed
   schedule hashes so rejection tests constraints rather than hash drift alone.
   Preserve the separate full task-parent coverage.

2. **Material provenance/integration defect: sessions are detached from reads.**
   The method at lines109-113 requires eight fresh consecutive 59-entry packets
   per reader track, and lines129-140 bound Terra and custodian batches. The
   session schema at `context_judgment_ai_audit.py:194` has only an ID and two
   token counts. The later role manifests at lines314-325 bind per-item hashes
   directly to a role, without associating any item/packet with any session.
   Consequently the same receipt represents both the prescribed eight packets
   and one 472-entry packet accompanied by eight unconnected session records.
   Token counts cannot be tied to the packets they allegedly bound. The fixture
   supplies precisely such detached records. This is a missing attested linkage,
   distinct from the acknowledged inability to prove genuine model isolation.
   Bind each session to its exact ordered assignments and full launch/input/raw
   output packet identities; validate partition, order, batch sizes, uniqueness,
   role manifests and Terra's frozen union. Define and bind the custodian's
   complete coverage likewise, reconciling its documented at-most16 sessions
   with the current exact16 check. Author packet hashes should also connect to
   its one session. Add adversarial wrong-partition/omission/reuse/reordering and
   detached-packet cases with otherwise self-consistent hashes.

Neither repair requires changing a scientific endpoint, threshold, old pin or
the owner-adopted AI-role choice. Return implementation work to the original
worker; this same reviewer will inspect changed risks, without a new reviewer.

## Verified strengths and evidential limits

The new consumer returns identities only and never reads final plaintext or
releases scoring. The public entry fixes the existing external administrator
signature verifier and the distinct v2 custodian principal. Strict top-level
keys, duplicate JSON-key rejection, expected-binding equality, integer time
ordering, parent strata, pattern/parent counts, parser-versus-gold comparisons,
shared-error fallback and resolution checks are implemented and exercised.
Wrong label agreement does not suffice for admission. Exactness and sufficiency
are separate signed fields; their semantic truth is not established by hashes.

The contract correctly treats OS rights/canaries, backend/session isolation,
semantic adequacy, disjointness and no prior exposure as protected evidence or
custodian attestations, not demonstrated facts. It explicitly reserves actual
host isolation, generator/parser, transport and token counters, two-phase seal
integration, one-shot ledger, caller amendment, measured resources and material/
scientific release. This review neither verifies nor relaxes those absent gates.
Signed timestamp order alone does not establish the underlying events. A trusted
custodian can misstate facts; repairs above must improve claim consistency without
claiming cryptographic semantic proof. The retrospective complete receipt must
not be substituted for the future pre-development seal prerequisite.

## Checks

Pre-read all of tests/test_context_judgment_ai_audit.py, tests/test_config.py,
tests/test_repo_consistency.py and tests/conftest.py, plus Makefile/pyproject.
Only those three explicit test files were executed through PYTEST_ADDOPTS:

`uv run --offline --no-sync pytest` with `-p no:cacheprovider`, external UV/XDG
caches and PYTHONDONTWRITEBYTECODE. **47 passed in 1.15 seconds.** No broad
collection or bare make check. Targeted Ruff lint and format checks passed for
the new consumer and test file. The passing positive fixture is direct evidence
for finding1; finding2 is independently established from the closed schemas and
the sole transcript-validation path. No new test files or model fixtures added.

External scratch/cache: /private/tmp/exp047-ai-v2-review. Conservative local
review/check use <60 CPU seconds and <2MB new material, below the finite caps.
Record-only consistency/whitespace and commit handoff follow in the batch log.

## Outcome and next actual gate

**FIX-BEFORE-USE** for exact head2276767874c21021b872861d055be13d53f920d7.
The pre-material final AI v2 design/integration gate is not closed. No scientific
branch or owner scientific decision follows. **Full review: not due** (the prior
owner-requested high-level substitution/development full review remains closed;
this is its expressly reserved concrete pre-use design/integration gate).

Next: original worker makes the two bounded repairs and negative tests, commits
them and returns only changed risks to this reviewer. After their PASS, separately
bounded protected integration/admission and actual custody/isolation evidence
still precede any explicit finite material release. No human recruitment request.

## Same-reviewer changed-risk closure

Resumed this same independent reviewer after the original worker's bounded
repair. Initial clean main/HEAD a55937c415732d597cf32554804910b8e41ee91c.
Exact changed-risk range: 1cf43bd2e0dc1fa955573d69e8950bf93a99d023..
a55937c415732d597cf32554804910b8e41ee91c. The cumulative implementation review
now covers bc0275185137a8b3a239c81541f997c9c3ec9e6f..
a55937c415732d597cf32554804910b8e41ee91c. No new reviewer/context or owner
scientific choice; original 600 CPU seconds/40MB review envelope retained.
Worker again paused all writes. Read STATUS and full changed code/method/test
diffs before verification. No previously closed development audit was repeated.

**Finding1 closed.** The method freezes exact family/parent/genre/map selection
from each lexicographic pattern ordinal. The consumer checks those fields against
the pattern and parent inventory, then includes them in the pinned schedule hash.
Task-only items have an explicit separate genre/map convention and retain exact
parent0..255 coverage. Independent enumeration of the 216 symbolic keys, without
calling the consumer or fixture helper, confirms 108/108 family, 108/108 grammar,
108/108 genre, 36 representatives per each of six maps and correct map/order
parity throughout. This is finite schedule arithmetic, not a scientific estimate.
The all-spatial and wrong-genre/map adversarial cases recompute the expected
schedule hash before consumption; their rejection therefore tests the actual
constraints rather than merely detecting hash drift.

**Finding2 closed.** Sessions now carry exact ordered membership, per-item
input/output submanifest hashes and full launch/response transport hashes. The
consumer reconstructs memberships and submanifests from the checked inventory;
role manifests bind each session ID, its submanifest and full transport identity.
Reader tracks partition all472 entries into eight consecutive59-entry sessions.
Custodian coverage is expressly allocated as16x59=944 read audits, item-major
reader0/reader1 order, binding each raw reader response to its item's proof.
This reconciles the earlier at-most16 language with exact complete coverage.
Terra partitions the sorted selected union, with the final short packet allowed;
the zero-fallback case has no Terra role. Independent boundary arithmetic for
fallback sizes0,1,58,59,60,471,472 gives0,1,1,1,2,8,8 sessions. Author's single
session launch/response must equal the externally pinned author packet identities.
Wrong partitions, omissions, reused/reordered members, detached submanifests,
author packet and custodian omissions are rejected even after role rehashing.

This proves consistency of the signed allocation and transcript identities,
not that raw packet bytes truly contain the attested extracts or that sessions
were independent. The repaired method explicitly retains protected exact packets
and extraction manifests as evidence for that attestation. Custodian proof hashes
must cover the actual text and applicable responses. Neither a self-consistent
receipt nor this review establishes semantic adequacy, actual token measurements,
OS access rights, backend independence or absence of exposure. These limits are
consistent with the public consumer's aggregate-only responsibility.

Re-read the changed selected test file before execution; the unchanged safe
config/repository tests and conftest had already been read in this reviewer
context. Same explicit PYTEST_ADDOPTS, offline/no-sync uv and external caches:
**58 passed in1.51s.** Targeted Ruff lint/format passed. Receipt
/private/tmp/exp047-ai-v2-review/repair-check.txt SHA-256
0ed234aa2af22c78265535f9f6e9937dfdc704506b8458f8dd0a4f32fcf1588f.
No broad collection, model/reader call, final/historical content, prepare/seal,
network/API/download or host/key provisioning occurred. Conservative cumulative
review use <120 CPU seconds/<4MB new material, within the original envelope.

**Final verdict: PASS** for the concrete prospective procedure and aggregate
receipt design/integration at a55937c415732d597cf32554804910b8e41ee91c. This
supersedes the initial fix-before-use verdict only after the two changed-risk
repairs above. **Full review: not due** for the same reason previously recorded.
No unresolved material finding remains in this scoped deliverable. Review records
only are updated; no old pins/config/Results or scientific rules change.

The next actual gate is separately bounded protected integration/admission:
implement and verify actual custody/OS separation and protected evidence transport,
generator/parser/solution/disjointness checks, two-phase seal/one-shot ledger and
the reviewed caller amendment, with required changed-risk review and measured
resource admission. Explicit finite material release and actual successful
isolation must still precede authoring/construction; subsequent model/scoring
releases remain separate. No final material exists or is authorized by this PASS.
No human recruitment or owner scientific decision is needed to close this review.

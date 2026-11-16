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

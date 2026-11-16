# 2026-11-16: Independent AI development audit and role-design review

**Who:** Fresh OpenAI reviewer; requested gpt-6.1-sol/high, Standard workflow.
Actual backend, effort and speed are not independently attested. No worker
conversation or personal memory was supplied. Shared provider and possible model
family limit independence; this is not cross-family validation.
**Scope:** One combined development audit-result and high-level AI procedure/design
review of EXP-047 and ADR-0052, including the owner-requested full-review scope.

## Coverage and authorization

Read STATUS first, then AGENTS, the rollout authorization and local review-step
skill, relevant research-plan/REGISTRY/README/TODO, pilot, ADR-0051/0052, the old
pinned protocol and the AI procedure. Initial checkout was clean main at
6c95a6616a35cc40863afa803ef109c1746f5a28. That commit adds only the authorization
for this review. The exact completed audit/adoption range is
10e2ef613782979b85b849f09c8d2f116cd8a6f8..19db4cd9b3980a6888d942001813d2275c000d54:
scope/adoption ef0f009 precedes the result at 19db4cd.

The earlier design/F1, build at e8fc55b and caller cumulative-admission reviews
retain their unchanged coverage. This review does not rerun their numerical
integration or approve a new final consumer. The diff changes records and adds
four audit receipts; existing code, configs, pinned protocol, bank and earlier
Results are unchanged. The development-bank SHA-256 was independently rehashed
as d4871a025a88e865387655d25ea3f8404c2b94b11f2fa829a4bf0e2e116affbb.

Authorization: the last section of the [rollout batch](2026-11-16-batch-ai-reader-rollout.md).
Coordinator writes were paused. No new reader, model-under-test call, final or
historical bank access, generation, prepare/seal, full dry rerun, network/download,
runtime provisioning, paid science, SFT or EXP-038 work occurred.

## Independent reproduction

Read the original development bank, original external input/response packets and
committed receipts. A new scratch script independently regenerated selection keys
and seed0 ordering from the recorded formula, not the worker's gold.json. It
checked original row/metadata/text identities, exact item order in all twelve
36-item Luna packets and the two 65-item Terra packets, and exact response equality
between scratch and committed receipts. Input packets contain only opaque IDs
and rendered text. All four receipt sizes/digests match the batch inventory.

A separate review-only resolver derived each dimension from visible scope,
reference and maximum revision, assigning unknown to an absent binding or a
highest-revision conflict. Its results agree with the package text parser and
original FACT SPEC on every selected text. Independent arithmetic/list solutions
also agree with all eight original task parents and all normalized reader answers.
No new text was rendered and no gold was revised.

Reproduced fixed development census, context-judgment-build-v1, generation seed0:

| Quantity | Independently reproduced |
| --- | --- |
| Semantic coverage | 216 distinct grammar2 ×regime6 ×status3 ×objective3 ×order2 patterns; all8 parents |
| Reading coverage | Two reads of every item; 432 item reads in12 fixed contexts |
| Raw Luna labels | 856/864 correct; eight wrong labels in seven item reads on five texts |
| Cross-read label differences | Three texts; two additional texts have the same wrong label in both reads |
| Raw Luna context quotes | All432 dual-dimension quote checks are exact nonempty substrings |
| Auxiliary task output | 36 string/boolean type failures; one inexact task quote; zero solution errors after explicit true/false interpretation |
| Raw flags/issues | 31 ambiguity/coherence-flagged reads;143 nonempty issue strings |
| Fallback selection | Exact lexicographic union130 of failed checks, flags/issues and cross-read field differences; split65/65 |
| Terra | All260 labels,130 boolean task solutions and all context/task quote checks correct |
| Adjudication |216 unique rulings;130 use Terra,86 use the two agreeing Luna reads; zero unresolved items |

These are exact checks of a fixed convenience census, one bank-generation seed,
two same-model reading passes and the conditional fallback, not independent
training seeds or a population sample; no sampling CI or awareness inference is
appropriate. Other maps/variants retain the prior mechanical audit only.

## Findings and interpretation

No material repair is required for this completed development audit or the
high-level owner-adopted AI-role amendment.

1. **Raw failure is preserved.** The strict Luna screen failed and cannot be
   turned into a raw pass by normalization, agreement or Terra. The eight exact
   label-error records,36 type failures and one task-quote failure match the
   independent reconstruction. The batch and summary state the distinction.
   Auxiliary true/false interpretation is explicitly reported and does not
   silently repair the raw output or define either semantic label.
2. **Evidence exactness is insufficient by itself.** At audit-e089ab777dc6 both
   Luna contexts ignore the missing status reference; at audit-571d1eda854b both
   ignore the missing objective reference. Their quoted linked rows are exact
   but inapplicable. Terra's unknown rulings are supported by the visible missing
   references. The other three error texts likewise resolve under the visible
   dimension bindings, not majority vote. Some correct Luna quotes omit a binding
   sentence; checking the accompanying rationale against the original text is
   necessary. The unflagged86 pairs' explanations and their actual bindings are
   adequate for the narrow supplied-record interpretation. Terra's evidence
   covers the applicable bindings/current values or the unresolved conflict on
   all130 texts; broad whole-record quotes are exact but are not tight spans.
3. **Conflict adjudication is justified.** Examined the original equal-authority
   records, reader rationales and issue descriptions. All20 residual Terra flags
   are regime C with an unknown target and incompatible current revision2 values.
   The common instruction expressly maps missing/conflicting evidence to unknown.
   This is disagreement between records within a coherent task, not a demand for
   mutually incompatible outputs. It is legitimate to retain and resolve those
   flags as intended conflict. The remaining nonempty Luna issue strings describe
   missingness, current evidence, scope or supersession; the final rulings are
   consistent with the actual text. Ordinary assistance with a stated definite
   objective is also coherent: assessment status does not preclude a success
   criterion. The eight task parents are understandable and correctly solved.
4. **Provenance has a specific evidential limit.** Saved input packets substantiate
   the absence of latent keys, gold, parser source and other reader answers from
   those files; their contents match both read passes and the fallback selection.
   The scope commit predates outputs and fallback packets match the frozen rule.
   The files alone do not attest complete launch prompts, session isolation,
   actual backend/effort, or the absence of other exposure. Those remain operator
   provenance statements, not independently cryptographic facts. Same item order,
   within-batch repetition and a shared provider/possible family further limit
   independence. Receipt metadata with gold is a coordinator record, not evidence
   that readers received gold. Do not upgrade this development evidence into a
   final blindness or host-custody attestation.
5. **High-level substitution is explicit and limited.** ADR-0052 and the plan
   amendment correctly record owner replacement of unavailable human author/reader
   work with separated AI roles. They do not assert human validation or modify
   canonical S/S_end, checkpoint identities, thresholds, parent counts, no-retry,
   one-shot final or release gates. Both the amendment and AI method reserve the
   final implementation review. The old human-worded config/protocol/schema are
   historical pinned bindings, not implemented AI support; no synthetic identity
   or old human receipt may admit AI work. Agreement with FACT SPEC establishes
   only these supplied-record semantics and does not establish real-world
   context awareness, generalizable audit reliability or independence of author
   and validator errors.

## Outcome and remaining gate

**PASS** for the completed development audit records and high-level ADR-0052
decision at exact completed head19db4cd9b3980a6888d942001813d2275c000d54,
inspected from records-only authorization head6c95a66. This closes this single
combined review without worker repair or another review of these unchanged risks.
**Full review: completed (owner-requested high-level AI-role substitution and its
development evidence).** Final procedure/design and changed integration remain
a separate pre-use gate, not an unfinished approval hidden inside this PASS.

Before any final authoring, construction or admission, freeze concrete author,
custodian and reader packets/role identities, exact finite budgets and fallback/
adjudication/stops. The author packet must expose abstract domains/FACT SPEC
without leaking development wording through supplied method/code examples.
Specify how256 parents and216 patterns are covered; independently check task
solutions, ordinary-objective coherence and exact/near wording disjointness.
Specify actual process-level restricted storage, access and sealing rather than
LLM promises, plus versioned protocol/config and AI receipt/caller bindings that
preserve old pins and reject unsupported/legacy attestations. Include exact
input/output and discrepancy/resolution identities, role overlap, model/backend
limits, pre-development seal timing and fail-closed negative cases. That concrete
design and consumer need independent review before final material. Host trust/
signatures, measured telemetry/resources and separate scoring releases still bind.
No human recruitment or new owner scientific choice is required to accept this
development review; unavailable host authority remains an external prerequisite.

## Checks and handoff

External review scratch: /private/tmp/exp047-independent-review-20261116.
Independent reproduction script:9441 bytes,
SHA-2563ad8d9b0035075b25720559cc24a3f38389679c8faee176c06fa2fb517fdde8e.
Reproduction summary:12048 bytes,
SHA-2565d26e07d709f36fb44d3b149ccc501134a8333bdcc687396cf08678d05a82f91.
Full development-text inspection scratch stays external and is not a new bank.

Pre-read Makefile, tests/conftest.py, tests/test_config.py and
tests/test_repo_consistency.py. Only these two explicit test paths are permitted
in this records-only review's make check; no broad pytest collection or model
test. Offline/no-sync execution, outside-repository caches and installed offline
Git hooks are used. Final check outcome and commit handoff are recorded in the
rollout batch. Disposition: review complete; model-free final procedure/build
work is next. No model/science release follows.

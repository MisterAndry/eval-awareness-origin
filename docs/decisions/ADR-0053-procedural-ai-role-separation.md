# ADR-0053: Procedural separation for EXP-047 AI roles

**Date:** 2026-11-17
**Status:** accepted (explicit owner instruction to continue under the simpler assumption, 2026-11-17)

## Context

The administrator-controlled OS/user/key requirement stopped EXP-047 before any
final material or model call. The owner explicitly asks why prompt instructions
cannot separate roles, then accepts the proposed simpler procedure and instructs
continuation. Historical stop/reviews remain truthful for their old requirements.

## Options considered

1. Retain separate OS users, protected root runtime and external signers: stronger
   resistance to deliberate bypass, but unavailable and not required by the owner.
2. Fresh scoped contexts, explicit no-access/no-tool instructions, exact packets,
   complete tool/transport journals and content-addressed event records: accepted.
   Supports procedural blindness, not technical impossibility of access.

## Decision

For the versioned EXP-047 v4 continuation, replace mandatory OS isolation,
administrator signing and root-owned execution with procedural separation and
audited local provenance. Author/readers receive only assigned prompt bytes in
fresh contexts without repository/history; no tools are permitted. The custodian
program alone assembles/reads final material; the development worker must not read
it. Unexpected tool use, unlogged transport, exposure or missing journal stops.
Readonly role instructions apply even though all processes share the user's UID.

Use exact committed review/owner-release records, implementation/runtime/input
digests, fail-closed parsing and durable single-use event logs. These are ordinary
worker-verifiable records, not external administrator attestations. Do not produce
fake SSH signatures or reinterpret old v1/v2 receipts as having satisfied v4.

## Consequences

The old host stop is lifted for this new route, not retrospectively erased.
Preserve old configs, consumers, Results and reviews. Add separate v4 methods,
interfaces and receipts, with a combined fresh full/design/integration pre-use
review before final authoring or scientific use. This change weakens custody
assurance; disclose instruction compliance, journal completeness and shared
provider/family limitations in final interpretation. It is not awareness validity.

All scientific constructs, checkpoints, candidate text/code contract, families,
parents, seeds, thresholds, uncertainty, finite AI-role/token/resource budgets,
no-retry and one-shot rules stay fixed. No SFT, EXP-038, paid API, remote science,
downloads or external datasets. Conditional owner authority covers the complete
remaining dependent batch; there is no new owner prompt per engineering task.

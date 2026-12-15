# ADR-0102: Publish reviewed copies of the research history

**Date:** 2026-12-12
**Status:** accepted 2026-12-12 by owner instruction for isolated release preparation

## Context

The sole private checkout contains irreplaceable local evidence. Readers need
the chronology, including failed checks, and a way to trace a reported result
to the code that produced it. Old logs and frozen records include local paths.

## Options considered

A snapshot loses the sequence of pre-registration and results. Publishing the
working repository would expose its original identities and machine details.
An independent export preserves the sequence while allowing explicit redaction.

## Decision

Keep the private checkout and local artifacts intact. Prepare releases in an
independent clone from main only. Back up Git and verify recovery first.
Preserve parent order and both timestamps, including offsets. Use the owner's
public GitHub handle and assigned noreply address for their commits. Retain
agent attribution. Only approved operational metadata may change in historical
files. Keep the original SHA references as archival identifiers, provide a
mapping to public Git objects and check the transformed content. Historical
digests still describe the original bytes. Never substitute a public object
for an authenticated private input in a registered scientific procedure.

Add CITATION.cff and .github/ for citation, reporting and automated checks.
Keep existing MIT permissions and apply CC BY 4.0 to the new research report
and its original figure. Respect upstream terms. Keep data, secrets, recovery
copies and the detailed local storage inventory outside the publication.

## Consequences

The [update guide](../methods/NEXT-RELEASE.md),
[release procedure](../methods/public-release.md) and AGENTS §§9 and 11 govern
new releases. Require fresh review of each candidate before explicit owner
authorization to upload it. Never force-push a rewritten release. Stop if
a prior public mapping changes. No data deletion, remote publication, new
experiment, or access to a protected task bank follows from this decision.
The original checkout receives changes only by separate adoption.

## Addendum 2026-12-12 — adoption in the research checkout

The owner adopted the contributor and reviewer rules and requested a local
entry point for future releases. Keep the operator guide in docs/methods.
Apply privacy precautions to everyday work here. The release tools, reader
materials and release-specific checks stay on the private preparation line.
A request to prepare an update permits no upload or storage cleanup.

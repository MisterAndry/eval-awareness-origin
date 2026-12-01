# ADR-0095: Permanently discontinue EXP-047

**Date:** 2026-12-01
**Status:** accepted 2026-12-01 (explicit owner decision)

## Context

EXP-047 sealed a bank and completed engineering diagnostics. Scientific
scoring never began. The owner has ended this research branch permanently.

## Decision

Abandon EXP-047 and end its experiment-specific test maintenance. Preserve
the registered procedures, frozen outputs, supporting evidence and
implementation for historical interpretation. No successor, release or
client qualification follows from this decision.

## Consequences

Remove dedicated EXP-047 continuation modules from default pytest
collection with explicit filenames. Keep their source in place. Git commit
`d66441c7815d22a23c7843a58d6ba768a9b79a10` also retains the historical
checks removed from mixed test modules. Keep offline checks of shared
journal, provenance, resource and numerical behavior. The EXP-039
source-binding test continues to exercise the exact archived operator
against its pinned Git snapshot and verifies rejection of changed bytes.

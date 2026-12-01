# 2026-12-01: Retire EXP-047

OpenAI Codex coordinator, exact serving model undisclosed. Clean entry at
`d66441c7815d22a23c7843a58d6ba768a9b79a10`. The owner permanently discontinued
EXP-047 and authorized maintenance of the test boundary and historical
EXP-039 fixture. [ADR-0095](../decisions/ADR-0095-retire-exp047.md) records
the decision. Scope is the entry commit through the retirement batch commit.

Retain the source for seven dedicated EXP-047 recovery, audit, material,
and role-route test modules outside default pytest collection (97
cases). Remove the exact continuation-profile case, v4/v5 derivation
equality check, Sol-only material parametrization, and retained local
preview replay from mixed test modules. The entry commit retains these
four historical cases. The retired cases cover versioned EXP-047
author, reader, review, custody, and resource continuations. Live role
gates, experiment procedures, and recorded evidence are preserved.

Retain the offline review verification controls and inert provenance
and material-path checks in the mixed suites. The shared causal-scoring,
native-tool, and Spark recovery tests stay in default collection. The
EXP-039 fixture exercises the historical source gate against its own
source and rejects a changed archive member.

Record abandonment in the plan, experiment README and registry. Close
the sole pending EXP-047 proposal, ADR-0061, without adopting it.
The 24 EXP-047 failures from the original baseline fall within the 101
retired cases. The remaining failure was the EXP-039 fixture.

No training, inference, model or dataset fetch, client change, or new
scientific gate. Owner-choice recording and retirement do not trigger a
separate review.

Final offline `make check` passed. Ruff lint and format passed, and
pytest reported 1,707 passed with no failures or skips. Collection on
the first maintenance pass confirmed that only the corrected EXP-039
test remained active from the 25 original failing IDs. No production
code, experiment configuration, frozen output or data changed.
Historical EXP-047 preview checks remain dependent on the original
environment if run explicitly. No further work is released.
Disposition is done.

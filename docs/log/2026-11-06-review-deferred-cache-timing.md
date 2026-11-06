# 2026-11-06: deferred-cache timing review requires fresh direct-consumer guard

**Who:** original independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** minimal ADR-0043 timing/source/operator rebind, clean
`5d3e325..750eaf8`; core `58840d509702fe20f59cdec28197e9f85bf97c83`.

## What was checked

Read STATUS, owner timing adoption/ADR-0043, exact new diff and operator comparison.
Owner explicitly defers future full allocation until local extraction; no new answer is
pending. This does not lower the20GBfloor/133GBceiling, drop full caches, presume cleanup or
change numerical/scientific rules. Original actual failure/zero-exposure/numerical projection
and9000second scope from the prior review were not repeated. Parent paused isolated writes.
Same requested model/family/provider limits remain; no main/remote/model/native/data action.

The opt-in operational boolean defaults False and rejects non-bools. Historical capacity
retains its full-allocation policy. New remote admission preserves current next-write bounds,
floor and projected artifact ceiling. The separate native operator binds the new source and
deferred-policy permission, reserves configured100MBmetadata plus20GB, and explicitly reports
future full allocation unconfirmed. The coordinator checks full remaining allocation before
its local-phase intent. Independent18selected tests PASS in11.77seconds, including current
write/floor/ceiling/historical mode, new operator actual resource functions and absent-token
direct-consumer refusal. These checks do not establish current native resource admission.

## T1: persistent local-phase token is not fresh full-cache admission (high)

`src/evalaware/probes/prompt_path.py:65` checks only the truthiness of
`local_phase_started` under deferral, then may create `results/primary/started.json` without
fresh disk/full-allocation measurement. A coordinator can admit/set that persistent token,
then its child fail before analysis intent. Later direct CLI invocation with the old token
and changed disk pressure bypasses the intended late full-allocation boundary. Existing new
direct-consumer test covers no token; it does not cover this plausible stale-token path.

Independently invoked the actual `run_analysis` with a stale token and fake40GBfree versus
152GBrequired full remaining allocation. It created a scratch analysis intent; a sentinel
stopped immediately at the next admission call, before model/data/extraction. This is a
control-flow/resource fixture, not actual current free-space or scientific evidence.

Before use, share a real fresh full-cache headroom check between coordinator local_phase and
the deferred direct consumer, and invoke it immediately before either local intent. Retain
the coordinator admission token as needed, but never treat it as current disk evidence.
Test stale token/low df on the actual consumer with the real helper, plus sufficient-space
and unchanged historical controls. Do not weaken the adopted floor/ceiling/full-cache policy.

## Outcome and handoff

**FIX-BEFORE-USE for the exact new timing source/operator; no deferred-policy gate issued.**
The owner timing decision itself is accepted. Parent may repair only T1 and request minimal
changed-risk recheck/rebind; no owner question, full/Astra repeat, raw9-artifact/Torch-panel
repeat or review of this review. Prior old-source gate remains exact and does not release
this new timing code. No native v2 was executed by reviewer.

**Full review: not due (implementation of explicit resource-timing decision; scientific
construct/endpoint/identification design and Stage unchanged).**

Parent receives sole isolated write ownership after records-only checks/commit. Retain the
known v1STOP/zero-exposure disposition, original remaining resources, no-third/no-rerun and
post-native actual result/resource/retention/concrete bridge gates. Reviewer changed no code.

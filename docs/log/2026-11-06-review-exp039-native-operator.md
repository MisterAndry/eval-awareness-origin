# 2026-11-06: native operational wrapper requires two corrections

**Who:** original independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** new operational glue only, on clean isolated `00e9ebe27b72d3e15199b8f6d36b399948e5f4d4`;
`/private/tmp/exp039-rollout-20261106/native_operator.py`, SHA256
`7e89e07e8f1b93a31535ddf0c709b23b76cb22b19d0fa86233758cfe6e8c6ddc`.

## What was checked

Read isolated STATUS and the existing native-only gate/batch records, then the complete new
operator and its existing source/transport/flush consumers. Root paused operator/isolated
writes; reviewer changes only review/status/log records. Same original requested model,
family/provider independence limits as prior reviews. No full scientific/design repeat,
personal context, main write, remote/network/model/native/deletion action or new score.

The reviewed science/runtime remains exact `1ccc527`; native-only receipt `00e9ebe` remains
unchanged. The wrapper composes existing normal launch/commands/checker with a locked held
legacy boundary, immutable launch intent, full native metadata list and shared fetch/check
deadline. It does not authorize a future-source bridge. The new glue still needs the two
fixes below before it is used; no actual prepare/flush/native launch was performed by reviewer.

## O1: launch does not refresh complete resource admission (high)

At operator259–292, `launch` reads `prepared.json` only to compare the legacy admission digest,
then calls ordinary S3 and writes/submits intent. It does not recompute the35GBpeak plus
free-disk reserve, cumulative/local full-cache headroom, whole remaining-family compute/storage,
or remote platform/staged-source checks from `prepare`. Those earlier observations can be stale
when this separate command runs. Ordinary S3's disk guard reserves zero new bytes, so it does
not substitute for the peak guard. Missing fresh evidence must stop before launch intent/spend.

Independent actual-`main()` fake-transport probe loaded an old prepared record and configured
the complete resource/peak consumers to reject or record calls. `launch` called only
`ordinary-S3`, then `SUBMITTED`; no peak/family/cumulative consumer ran. This is a scratch
control-flow counterexample, not an observation of current actual resources.

Factor complete fresh admission into a shared helper and call it immediately before launch
intent while holding the same lock. Recheck exact staged source/platform, cumulative actual
charges/inventories,35GBpeak/free reserve, future-family conditional retention and local full-
cache headroom. Preserve the exact existing hold and once-only unknown-intent rule. Add
actual-operator negative controls with a valid old preparation but changed current resources.

## O2: unknown flush outcome is not sticky across preparation (high)

`prepare` writes only `EXP-039/flush-intent.json` before its guarded flush. It does not set
the shared ledger's `flush_pending`, record/verify a resolution pair as a gate, or reject an
unresolved old native flush marker on entry. If the first invocation stops after intent and
a later invocation observes healthy RAM, the memory-only branch is skipped and the unresolved
operation is bypassed. Normal Runner intentionally persists `flush_pending` before invoking
the same guarded driver and blocks subsequent launches until it is resolved.

Independent actual-`main()` fake-transport probe started with an unresolved
`flush-intent.json`, no resolution and newly healthy RAM. The operator made two fake staging
uploads and created a new `prepared.json` while the unknown marker remained. All evidence
stayed in a temporary directory; no real transport/mutation occurred.

Persist pending intent in the shared ledger before the flush, require an exact successful
resolution receipt pair before clearing it, and check native pending/resolution consistency
on every entry. A missing/unknown/failed outcome blocks preparation and launch even if later
RAM is healthy; it must not trigger another flush or a silent reset. Test interruption after
intent, missing/changed resolution and the resolved healthy positive path.

## Additional bounded correction

The exact inspected file accepts flush return codes `(0,4)`, while the imported consumer's
`FLUSH_NOTHING_DONE` constant is10. Use the named constant with0. This mismatch currently
rejects a harmless no-op; it is not a reason to loosen unknown-outcome handling. Root confirmed
its earlier intended replacement had not applied to this exact file. No code was edited by
the reviewer.

## Outcome and handoff

**FIX-BEFORE-USE for this operator SHA.** Existing exact source/config/native-only pre-use
PASS is retained, but this new wrapper is not approved. Parent may make the bounded new-glue
corrections, freeze the new actual SHA and request targeted operational recheck. No owner
permission, full/Astra scientific repeat or review of this review is required.

**Full review: not due (new operational glue, unchanged scientific gate/source/config).**

Native remains unrun; old endpoint admission/free boundary, fresh S3/resources, finite
9000second native/cleanup/admission and21proof-path requirements remain. Post-native actual
result/resource/retention and concrete bridge review is still required; no future-source
release is inferred. Return sole isolated/operator write ownership after the records-only
commit. Scoped record checks and clean state are recorded in the active batch log.

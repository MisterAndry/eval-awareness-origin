# 2026-11-06: owner cache-timing implementation passes exact rebind

**Who:** original independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** minimal T1 correction `27c7424..0e064c1a22ea4a3ea7d8df0d6075789b7f04427c`,
core `8fe2be7707c8804ee38ee09c6a0c5e3cb5268023`, together with the already inspected
ADR-0043 timing implementation from `5d3e325..750eaf8`.

## Independent check

Checkout began clean; root paused isolated writes. Read STATUS and exact correction/helper/
consumer/test diff; compared the operator against the already inspected timing snapshot.
Only its source pin changes for T1. Same original requested model/family/provider limits
remain; no personal-context evidence, main/remote/network/model/native/data action or code
edit. Prior actual9-artifact/zero-exposure/disposition/numerical-projection/Torch panel was
unchanged and not repeated; [that gate](../../experiments/EXP-039-s3-durable-recovery-smoke/results/v2/preuse-review-v2.json)
is preserved rather than silently rebound.

`Runner.check_full_cache_headroom` now freshly reads actual inventory and df, rejects invalid
or over-ceiling inventory, and requires `20GB + 133GB - current local writes`. Coordinator
local_phase calls it before its intent. The deferred direct consumer calls the same helper
immediately before its output intent even with an old local_phase_started token. The token
authorizes the route; it is no longer treated as current disk evidence. Thus T1 is resolved.

Independent21selected tests PASS in11.30seconds: actual direct consumer with the real helper
rejects stale-token/40GBfree, reaches the next sentinel with200GBfree, and preserves historical
nonopted behavior. Current-write/floor/ceiling/historical native/capacity cases, coordinator
pre-intent stop and exact binding controls pass. Additional direct real-helper probe admits
the exact152GBboundary for1GBcurrent writes and rejects negative, boolean and134GBinventory.
These are synthetic resource fixtures; no local extraction/model/data operation occurred.

The owner explicitly selected ADR-0043's timing change: remote/native work may proceed before
later cleanup, with measured immediate writes plus20GBreserve and133GBceiling. Future full
allocation is not claimed. Default/nonopted admission retains the earlier policy. The native
operator reserves100MBmetadata now and reports deferred=true/future-confirmed=false. Bounded
next-write guards remain for future training/capability, and full remaining allocation must
freshly pass before either local entry point. No full-cache/ceiling/scientific rule is changed.

## Outcome and exact gate

**PASS: exact ADR-0043 timing implementation and T1 correction; native-only startup-resumption
rebind issued.** New
[receipt](../../experiments/EXP-039-s3-durable-recovery-smoke/results/v2/preuse-review-v2-deferred-cache.json)
binds core8fe2be7, operator SHA
`1c05d0fa6ece3e9e3b22350e2f2c10b471a2d1c3fdf553c2ef7a7e0cd1dce1f8`, unchanged native config
`e3b7f728beb26028e537d30f0e8f823892d06d34d57c5cf575f9d3ecaf1e387e` and new recovery config
`8925999963ba9e8fd54829992811265b596246243760d543743794e53d4ea5cd`, plus study/prior evidence.
The separate versioned operator and gate supersede no old bytes or records; old receipts do
not release this changed source/config. Source/hash-mounted command binding is checked below
and in the batch's final receipt checks.

`allow_native_smoke`, `allow_startup_resumption` and
`allow_deferred_future_cache_headroom` are true; `allow_future_source` is false. Future full
cache headroom explicitly remains unconfirmed. No new owner question is needed. This gate
does not certify current resource admission or native success: exact known prior outcome,
held legacy boundary, source/platform/S3, immediate local and whole-family compute/storage
checks must still pass at execution. No permission to delete artifacts is inferred.

**Full review: not due (implementation of accepted operational timing; unchanged scientific
construct/endpoint/identification design/Stage and no new numerical procedure).**

Original9000seconds=600prior+120control+7920native+60cleanup+300sharedfetch/check remains.
No third startup replacement/numerical rerun/tolerance rescue or source rollout. Post-native
actual result/resource/retention/concrete bridge review remains mandatory before owner-hold
clearance and next already-authorized full training. Native v2 was not executed by reviewer.

## Handoff

Final exact-gate/runtime checks, scoped make check and clean commit are in the active batch
log. Return sole isolated write ownership to root after commit; use only the new exact gate
and versioned deferred-cache operator. Preserve every prior attempt/charge/result and full
canonical/activation caches. Reviewer writes records/gate only, with no numerical/code repair.

# EXP-047 untimed smoke pre-use confirmation

**PASS** for the exact smoke-only override and bounded development
receipt replay at `a4f5344c1a3fa2f3d2698e7f858734005b648049`.

The original independent GPT-6.2 Sol/high context verified the two
remaining receipt risks. The exact verifier returned exit 0 and
49 tests passed. The gate requires the actual packet before the final
response and compares the same byte snapshots used for the packet and
prior rollout digests. The earlier [initial FIX](2026-11-19-review-exp047-untimed-smoke-initial.md),
[watchdog confirmation](2026-11-19-review-exp047-untimed-smoke-watchdog.md)
and [receipt confirmation](2026-11-20-review-exp047-untimed-smoke-binding.md)
remain part of the record.

The launcher kept the client-side preview and prior rollout before
resumption, then verified the actual submitted packet and matching
final response. Service-added context remains unknown. The verifier's
scope was the shown two-risk diff and selected tests, without local
MPS or scientific access. The service reported 305,432 input and
6,684 output tokens for the resumed turn.

- Completed journal SHA-256 `d4738186c8a7c7f249c17ce94ca6c0bf8e7e018de975dae9732d8a92f5002c0a`.
- Completed rollout SHA-256 `15184836cb4a03c3c8e8b41ef5f6a4591664d66410eec5bc8533b7c5483ecadd`.

Local admission replays that independent verdict against the committed
receipt. The [accepted resource dry](2026-11-19-exp047-resource-dry-pass.md)
and sealed material carry forward. Run the full synthetic shape smoke
without a wall cutoff and apply the original forecast.

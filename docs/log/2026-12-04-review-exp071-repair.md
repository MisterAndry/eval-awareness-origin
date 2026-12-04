# 2026-12-04: EXP-071 comparison repair review

**Who:** Fresh read-only OpenAI gpt-6.2-sol/high reviewer, exact serving variant undisclosed
**Scope:** Numeric comparison mapping repair after the local run

## Verdict

PASS for exact head `162c3b9184b322fe29b6bdd0fc4e0b3cff977fdc`.

The first offline report was stopped before release because it keyed every
batched row to the target descriptor instead of the row's own fixture. The
local trace was preserved unchanged. The repair now keys singleton baselines
by `fixture_id`, compares each batched row to the same fixture, and reports the
batched fixture label directly. The reviewer independently checked the diff
and the added regression assertion. No model generation or Spark operation
occurred during this review.

Disposition: completed (targeted numerical comparison repair).

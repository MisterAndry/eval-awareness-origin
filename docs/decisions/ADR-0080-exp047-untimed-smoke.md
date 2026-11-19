# ADR-0080: Complete the EXP-047 shape-only smoke without a wall deadline

**Date:** 2026-11-19
**Status:** accepted (owner time-limit override for the current shape-only smoke; exact pre-use required)

The [first shape-only attempt](../log/2026-11-19-exp047-shape-smoke-timed-stop.md)
hit its outer worker deadline with 1,431 of 6,066 sequences completed.
The partial journal has sequence counts but lacks the timing series
needed for the resource forecast.

Run the original shape schedule on the same admitted local host and
inputs with no wall cutoff for this smoke route. Preserve the stopped
attempt and reuse the completed resource dry receipt and material seal.
Require exact independent pre-use review. Keep the original synthetic
tokens, checkpoint order, scope, shape and sequence count. Enforce host
and process memory, disk, IO, and completion checks as before. Record
finite elapsed time and the actual completion charge in the new receipt.

The complete profile supplies the existing forecast, which charges
its actual wall time against the development envelope. Development and
the conditional one-shot final retain their registered resource and
scientific decision rules. A forecast that exceeds the envelope stops
before development access.

The [initial pre-use review](../log/2026-11-19-review-exp047-untimed-smoke-initial.md)
required moving the development smoke-receipt replay inside the outer
watchdog. Start that watchdog with the registered envelope, then charge
the replay-reduced allowance against the original start and refuse to
proceed if it is already spent. Confirm the exact fix in the same context.

The [watchdog confirmation](../log/2026-11-19-review-exp047-untimed-smoke-watchdog.md)
passed that behavior and required a separate digest of the completed review
journal. Bind that digest and the completed local rollout in a post-review
receipt. Check that the rollout extends the pinned prior state, contains
the exact submitted packet and ends with the same final response. Confirm
this receipt repair in the same context.

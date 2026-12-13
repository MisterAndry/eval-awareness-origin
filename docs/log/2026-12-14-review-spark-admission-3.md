# 2026-12-14 Exclusive Spark-B admission second re-review

**PASS.** The stage 1 worker may use the reviewed initial memory procedure once, conditional on its live checks. Any failed or unconfirmed outcome blocks launches and retry.

**Scope.** EXP-090 exclusive memory admission only, `0b73fbaf5000692b9feb3dc7e25bc1d18728133d..95c5da4fc4feca8eb920123f1f9c6089ede531f9` and affected dependencies. [Initial review](2026-12-14-review-spark-admission.md) and [first re-review](2026-12-14-review-spark-admission-2.md) cover the earlier ranges. Fresh read-only reviewer without worker discussion. Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. GPT-6.3 Astra xhigh requested, exact variants and efforts unverified. Clean at entry and exit.

## Independent checks

Read ADR-0021, ADR-0105, the batch, EXP-090 and the compute procedure. Traced the CLI through `SparkAccess.run`, the shell guard, pinned action, durable publication and `admit`. Verified the shared helper and host configuration unchanged from H1, checkout-local imports, clean range diff and 35 focused tests offline.

- Captured the second command with the actual access prologue and substituted an inert marker for the action. A quoted work root succeeded. A conflicting read-only `HOME` and either failed `cd` stopped before workspace creation. Malformed GPU, disk, OOM, clock or activity output, failed queries, a full busy core, insufficient disk, recovered memory and workspace creation or sync failures all stopped before the marker.
- Both valid memory branches passed at 50,331,648 KiB and 133,143,986,176 free bytes. A fresh low reading blocked admission. A stale or damaged digest and every individually omitted outcome field, even with a recomputed digest, blocked replay.
- Injected directory sync failures after linking either intent or outcome. Neither produced a confirmation digest. Fresh admission and repeat preparation both stopped before transport.

**Limits.** Synthetic local checks only. No SSH, real Docker, cache operation, private inventory, credentials, models, archived data, numerical assessment or project writes. The live host state and eventual memory recovery remain unverified.

**Disposition.** Continue. The stage 1 worker should file this record, use the [one-shot procedure](../methods/compute.md#exclusive-spark-b-inference) and checkpoint the result. Numerical integration and smoke remain separate gates. Full research review **not due (engineering admission only, no scientific change)**.

# 2026-12-14 Exclusive Spark-B admission re-review

**FIX-BEFORE-USE.** Hold the cache operation and launches. The stage 1 worker can repair these failures within the existing batch.

**Scope.** EXP-090 exclusive memory admission, `0eaa5f715e907f7256b766621040c2e5f55e2393..0b73fbaf5000692b9feb3dc7e25bc1d18728133d` and affected dependencies. [Prior review](2026-12-14-review-spark-admission.md) covered `bddad1fb0798e37f35152c76c611c18d85408587..0eaa5f715e907f7256b766621040c2e5f55e2393`. Fresh read-only reviewer without worker discussion. Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. GPT-6.3 Astra xhigh requested, exact variants and efforts unverified. Clean at entry and exit.

## Findings in priority order

1. **Failed root assignment still allows the action in the wrong directory.** I captured the second command through `SparkAccess.run`, including the actual `anchor_prologue`, and substituted an inert action marker. With `readonly HOME` pointing elsewhere, `export HOME` failed. Both `cd` commands then succeeded in the original home. `spark_exclusive.py` lines 65–66 compare against that same wrong value. Workspace creation and the marker ran there before the caller could reject stderr. Require successful assignment or verify entry against the independently quoted designated directory before any workspace operation. Test the full prologue on command two.
2. **Malformed device and disk readings still pass.** At lines 89–97, independent stubs returning the expected GPU row plus a blank line, or the expected disk output plus a blank line, reached the marker with exit zero and empty stderr. Shell substitution strips the evidence before validation. Preserve exact line boundaries for structured queries and test malformed output before the action.
3. **A failed outcome publication can still admit a load.** With a valid simulated flush and postcheck, an injected `_sync_directory` failure after `spark.publish_record` linked `memory.json` raised `OSError` from `prepare_memory`. A fresh `admit` accepted the visible file and a passing synthetic idle reading. Require confirmed durability before admission and test a publication failure after linking, including the restart path. Never retry the cache operation.

## Independent checks and limits

Read ADR-0021, ADR-0105, the batch, EXP-090 and the compute procedure. Verified checkout-local imports, unchanged shared helper and host config, clean range diff and all 31 focused tests offline. Both `cd` failures, NUL output in either activity query, a failed PID query and a failed workspace sync stopped before the marker. Both identity and operation timeout traces withheld the synthetic alias. Both valid memory branches passed at 50,331,648 KiB and 133,143,986,176 free bytes. Removing each outcome field individually blocked replay. Local synthetic tests only. No SSH, real Docker, cache operation, private inventory, credentials, model, archive, numerical assessment or project writes.

**Disposition.** Review. The stage 1 worker should commit repairs and regressions, then obtain fresh targeted re-review of the successor and affected dependencies before use. Numerical integration and smoke remain separate gates. Full research review **not due (engineering admission only, no scientific change)**.

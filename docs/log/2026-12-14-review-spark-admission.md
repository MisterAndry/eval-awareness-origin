# 2026-12-14 Exclusive Spark-B admission review

**FIX-BEFORE-USE.** Hold the cache operation and launches. The stage 1 worker can repair all findings within the batch.

**Scope.** EXP-090 exclusive memory admission only, `bddad1fb0798e37f35152c76c611c18d85408587..0eaa5f715e907f7256b766621040c2e5f55e2393`. Clean at entry and exit. Fresh read-only reviewer, no inherited worker discussion or prior exclusive-path coverage. Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. GPT-6.3 Astra xhigh requested, exact variants and efforts unverified.

## Findings in priority order

1. **Failed work-root entry can precede the privileged action.** `spark.anchor_prologue` ends in an unchecked `cd` before `spark_exclusive.idle_script` enables shell failure handling. On the second command, a simulated failing `cd` reached both the workspace creation stub and the inert action marker. `checked` rejects stderr only after execution. Require successful entry into the designated root before any exclusive probe or action, and test failure on the second command.
2. **Malformed activity reads can pass.** `spark_exclusive.py` lines 93–96 use shell substitutions that discard trailing newlines. A Docker stub returning a single blank line reached the action marker. The GPU PID query has the same pattern. Distinguish zero bytes from malformed output before proceeding and test both queries.
3. **Timeouts can disclose the private alias.** An injected `TimeoutExpired` carrying a synthetic identifier in the command reached the CLI error path through `SparkAccess.run` and `checked`. The chained traceback contained the identifier. Suppress private exception details at the exclusive command boundary and test the rendered error.
4. **Conflicting receipts can authorize a load.** With a fresh passing idle reading, `admit` accepted a flush outcome missing both flush readings and separately accepted `before_kib` at the admission threshold with `flush=true`. Enforce complete typed intent and outcome records and replay the branch and range checks before load.

## Independent checks and limits

Read ADR-0021, ADR-0105, the batch, EXP-090 and the compute procedure. Traced the CLI through the access prologue, shell checks, pinned procedure, write-once publication and `admit`. Verified unchanged shared helper and host config, checkout-local imports, clean range diff and all 20 focused tests offline. Synthetic receipts passed at exactly 50,331,648 KiB available and 133,143,986,176 bytes free. A failed workspace creation stopped before the marker. All action tests used stubs with the privileged procedure replaced. No SSH, Docker, cache operation, private inventory, credentials, model, archive or numerical assessment. No project writes.

**Disposition.** Review. Worker to commit repairs and regression tests, then obtain fresh targeted re-review of the successor head and affected dependencies before use. Numerical integration and smoke remain separate gates. Full research review **not due (engineering admission only, no scientific change)**.

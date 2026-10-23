**Who.**

Codex, GPT-6 family; fresh independent reviewer, cross-family from author Claude Code Opus 5.5.

**Gate.**

Fourth targeted review under AGENTS.md §5 before resuming EXP-020 in B-2026-10-14. **One material poll-stop bypass remains.**

**Coverage.**

Exact range: `95439a6bed1ccb9ae0c85dba9ff90f8f7a2a41b9..a57cd2da7565d434c0bc7441c134b72fea85074c`.

One commit: `a57cd2d`, whitelist repair, regressions and records.

Read the complete seven-file diff and relevant implementation/test context:

- `docs/log/2026-10-14-batch-exp020-run.md`
- `docs/log/2026-10-23-review-exp020-redaction-reread-3.md`
- `scripts/coordinate_exp019.py`
- `src/evalaware/compute/spark.py`
- `src/evalaware/sft/coordinator.py`
- `src/evalaware/sft/spark_run.py`
- `tests/test_sft_coordinator.py`

Also read AGENTS.md, STATUS, all three prior reviews, the repository’s review-step procedure, owner authorization, relevant Stage 2 plan/REGISTRY/EXP-020 instructions, ADR-0021, `run_spark_sft.py`, Spark/Spark-run tests, path handling and repository-consistency tests.

Executed the prescribed offline tests, independent SCRATCH characterizations, a generated poll locally with fake commands, ledger/resume simulation and git checks. Confirmed `evalaware.__file__` points into REPO. Disabled dotenv loading; REPO remained clean.

**Verification.**

- **Repository tests:** **267 passed** across coordinator, Spark and Spark-run; **4 consistency tests passed, 1 deselected**, excluding the `.env` reader.
- **Independent checks:** **121 passed**, including **five reproductions** of finding 1, four single-read controls, 22 kept-reply integration cases, 12 nonzero-command cases and eight explicit S3 query failures.
- The **20 kept-reply cases**, incident recovery, both stalled-finalisation regressions and earlier query-failure/flush regressions faithfully exercise their stated behavior. They omit recovery from stale monitoring during replacement.
- Duplicate, extra, missing and redacted keys are refused. Tested malformed values, embedded spaces and inappropriate empty/`none` values are refused. Non-whitelisted redacted integration replies retain the previous **exit 3 / status unreadable** behavior without consuming the later healthy reply.
- Low monitor minima remain recorded; OOM rises remain observable through cumulative counters and start/end snapshots. Zero samples are refused. The whitelist enforces health beyond the grace-period requirements. An ordinary numeric `oom_end` while running is correctly ignored until publication. **Staleness differs: a new sample can erase the earlier stale condition.**
- Defaults retain their values: grace **900 s**, stale **600 s**, memory floor **8.0 GiB**, finalisation **600 s**.
- S3 replacement remains acceptable for current-state eligibility; all eight tested literal `!unreadable` failures were kept. `progress` remains display-only. Flush state checks and every mutating script retain single `run` calls. Replacement queries remain bounded at **three**, with **75 seconds** total added sleep.
- Ledger: **4,786 bytes**, SHA-256 `37014e6c5c4019e5caef2a68192174de9755746dff0b8debc94201111df4c762`; **23 jobs, seven admitted, one open, fifteen unstarted, zero failures**, no pending termination, pending flush or S3 wait. Used time at 09:43:42Z reproduces **87.0401 h**. Local resume changes only `stopped` and `resumes`; next is polling `cap-ifeval-base-exp020`, then, assuming successful admission, `cap-nll-wild-free-seed0-exp020`.
- The range changes no training/evaluation definition, registered rule, threshold value, metric, C, frozen recipe, redaction terms or repository `.env` check. The 12:15Z implementation/test description is accurate, but its stop-preservation assurance is incomplete.

**Findings, ranked.**

1. **High — engineering stop policy — timestamp redaction permits stale monitoring to recover without the required closed handling.**

   Evidence: `src/evalaware/sft/coordinator.py:897` checks freshness only when **both** timestamps are intact; the required stale classification is at `src/evalaware/sft/coordinator.py:830–833`. Replacement occurs at `src/evalaware/compute/spark.py:505–508`, through both `scripts/coordinate_exp019.py:311` and `:324`. Monitor samples continue being appended at `src/evalaware/sft/spark_run.py:410–415`.

   Reproduction uses synthetic term `4242`. The first otherwise healthy running reply contains:

   - `now 1792742427`
   - `last_sample 1792741727`
   - `samples 5`

   After grace, this is **700 seconds stale**, classified as `lost: monitoring stale`. Redaction corrupts `now`, and the whitelist accepts the reply because it cannot compare the timestamps.

   During the **15-second** pause, monitoring resumes. The replacement reports `now 1792742442`, `last_sample 1792742432`, `samples 6`. The coordinator returns **0**, waits and records no stop. The same first redacted reply under single-read handling returns **3** and persists `status unreadable`.

   Reproduced with either timestamp redacted at **both poll sites**, plus the actual generated poll executed locally with fake commands. Unlike the historical memory minimum and OOM counters, freshness is transient: checking the replacement’s current sample does not preserve the first observation’s stale condition.

   **Required fix:** retain the redacted reply whenever freshness of the first observation cannot be established safely, or preserve enough original monitoring evidence that a later sample cannot erase its stale condition. Add both-site regressions for each timestamp collision followed by recovery, and qualify the assurance at `docs/log/2026-10-14-batch-exp020-run.md:656`. Re-review before resumption.

**Limits.**

No `.env` file, network, SSH, live-machine command, model service, weights or WildChat text were read. Generated files stayed in SCRATCH; the actual ledger was unchanged.

Actual IFEval completion/admission, the full suite, crash durability and the excluded `.env` check remain unverified. Historical review-invocation hashes were not independently checked.

Universal parser compatibility also fails for an artificial 400-digit integer: the whitelist accepts it, while `parse_poll` rejects its nonfinite float conversion. No realistic generated-output consequence was established for that robustness edge.

**Outcome.**

The earlier flush, explicit-query-failure and stalled-finalisation defects remain repaired, and the recorded resumption sequence is consistent. **Preserve the stopped state until the stale-monitor replacement bypass is repaired and reviewed.**

**Disposition: fix-before-use for `a57cd2da7565d434c0bc7441c134b72fea85074c`**
Full review: not due (unchanged scientific construct, endpoint, identification design and stage gate; fourth targeted operational re-review completed).

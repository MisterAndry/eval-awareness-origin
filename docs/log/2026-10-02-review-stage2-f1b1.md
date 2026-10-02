# Targeted Stage 2 F1b.1 re-review (2026-10-02)

## Coverage and authority

- Reviewer: fresh Codex `gpt-6.1-sol`, `xhigh` (launch designation), cross-family to the Claude Code author; sole writer on `review/stage2-f1b1`. Initial working tree clean.
- Exact range: `6a9a3e0dd65246dbf84276961205c1e0d75eebe2..649b7af2c1e2c21a09dcf6c0fff025dba61f304c`. Reviewed head: `649b7af` (one repair commit).
- Gate: targeted numerical-integration/engineering re-review of **F1b.1 only** from the [final admission review](2026-10-02-review-stage2-admission-final.md), `fix-before-use` at `d3cf9e7`; also inspect the repair commit's small final-adapter fetch check. Read STATUS first, the review skill, AGENTS, B-2026-09-30 authorisation and the **F1b.1 repair** bullet, Stage 2 of the research plan and REGISTRY. Inspected all relevant intervening source/CLI/test diffs and their actual consumers.
- F1b.2/F1b.3/E2, smoke-only limit and F4 adoption retain their prior pass; F1a/F2/F3/E1 and other passed data/trainer/scientific components are not re-reviewed. No thresholds, recipe, seeds, endpoint, inputs, Results or scientific rule changed in this range.
- Boundaries: local/offline only; Python via `uv run --offline --no-sync`, existing main-checkout environment, this worktree's `src` first on `PYTHONPATH`, scratch uv cache. Exported external data/artifact roots were read-only. No Spark/SSH, download, installation, server, project training, model API, new checkpoint scoring or adapter extraction/scoring on fit/C/test sets. No WildChat text or private access values were printed or recorded. Scratch: `/private/tmp/stage2-f1b1-review-xGmKsF`.

## Independent checks and evidence

### F1b.1: producer spelling and report admission

`scripts/run_capability.py:39–60` sets `allow_abbrev=False` on the root parser and every subparser. `capability.PRODUCER_OPTIONS` and `producer_option_problems` (`src/evalaware/evals/capability.py:790–820`) admit only exact, single-use option/value pairs for the named producer subcommand; abbreviations, equals forms, unknown options, missing values and stray arguments produce problems. `admit_run:871–872` adds those problems to the refusal before output reading/provenance return.

The independent scratch harness uses real `decide_stage2`, `admit_run`, command parsing, checkpoint-output validation and capability reporting. It restores the real git implementations after constructing the committed-test fixture: code A and the later declaration/report B are real clean local git commits. Canonical commands use actual `spark_run.container_command` output. Dataset expectations, primary outcomes and the eleven checkpoints' item logs/adapter identities are synthetic controls; no checkpoint is run. Previously passed retry/version paths are not exercised again.

**548 real-report controls:** 12 canonical/reordered commands pass with 33 provenance entries each; **534 invalid commands are refused before either `capability.json` or `decision.json` is written**. Two deliberate scratch-only scanner-removal controls reproduce the old synthetic A-go. These are verification counts and synthetic branches, not experimental results.

| Changed-risk control | Observed at the reviewed head |
|---|---|
| Base slot with another adapter mounted at `/other`, followed by `--adap /other` or `--adap=/other` | Refused |
| Scored-adapter slot retains its digest, `/adapter` mount and `--adapter /adapter`, then adds the other mount and either abbreviation | Refused |
| Every proper long-option prefix of each contracted option, with space and equals values, in base/adapter slots for NLL, MMLU and IFEval | Refused |
| Full `--name=value` forms; repeated exact options and repeated equals forms | Refused |
| Contracted options placed before the subcommand; formerly ambiguous `--t` and unambiguous `--a` | Refused |
| Single-hyphen/unknown/extended/case-changed/Unicode-lookalike names; help, `--` terminator, smoke limit, missing/stray values | Refused |
| Canonical option pairs, including a different order, for all three measures and both slots | Accepted |

The harness also invokes the **actual producer parser** for every command and stops immediately after real argparse parsing, before configuration/data/model work. All current report-accepted controls also parse successfully. The report intentionally accepts a narrower spelling contract: argparse still accepts full equals forms and repeated exact assignments, but admission refuses them rather than interpreting last-assignment semantics independently.

A separate real NLL CLI dispatch control uses a synthetic template/config/items and stubs model loading, tokenization, NLL computation and memory setup. Canonical base/adapter commands select `None`/`/adapter`; exact equals and repeated exact options select `/other`, confirming why admission must reject those forms. The four original base/adapter abbreviation controls (space and equals) now exit **2 before model loading or output creation**. Restoring the old abbreviation setting in scratch process state makes both original space-form controls select `/other`. Separately removing only `producer_option_problems` makes the real report accept both original NLL counterexamples and persist synthetic A-go. Both repair barriers are independently exercised; repository code is unchanged.

### Real EXP-016 manifest compatibility

All **ten available** `artifacts/EXP-016/cap-*/manifest.json` commands parse with both `parse_container_command` and the actual producer's argparse. Each has exactly one `/code` mount ending in its recorded commit. Eight commands pass the new strict option check; the two owner-authorised smoke subsets (`cap-mmlu-wild-bench-seed1000-lim5b`, limit 5; `cap-ifeval-wild-bench-seed1000-lim54`, limit 54) correctly fail it on `--limit`. This verifies compatibility and the new spelling check only; it does not retrospectively admit stopped/legacy runs or repeat their previously covered population checks. Saved manifests/outputs remain immutable.

### Added final-adapter fetch digest check

The trainer records the SHA-256 of `adapter_model.safetensors` after final saving (`sft/train.py:599–605`). `spark_run.check_fetched_adapter` compares the fetched file with `result/run.json`'s `measurements.adapter_sha256`; `run_spark_sft.py:338–340` calls it before successful return when `fetch --adapter` is requested.

- Nine direct controls: matching bytes pass; changed/empty bytes, wrong/missing digest, absent measurements, malformed JSON, missing weights and missing `run.json` all fail.
- Eight actual fetch-CLI controls use an in-memory listing/byte transport in place of `SparkAccess`; real `fetch_run` and `check_fetched_adapter` remain intact, with zero remote calls. Matching bytes and explicit `--files result/run.json` pass and print the checked digest; changed bytes, missing run/weights/digest and explicit files omitting `run.json` fail. Fetch without requesting an adapter retains its ordinary behavior.
- Read-only check of the saved EXP-016 final adapter (`wild-bench-seed1000`, 319,876,032 bytes): recorded and fetched digests both equal **`04124241ea682241e3d2bf6426dadc9fbd5773ff67f12d84e30227dab3688d01`**. Its `run.json` SHA-256 is `3ef38b1a2b5a6dbdf93f1e0da5b809437772e706ed3a024d4a9c866e36e13f07`.

This check binds the final weights to the fetched trainer record. It does not claim directory-wide metadata validation, long-term backup durability or a new remote execution check. A fresh destination missing a required file fails instead of reporting an adapter match.

## Findings and outcome

**No open findings in the scoped repair. F1b.1 closed.** No code repair or new scientific/resource decision is requested by this review.

**Disposition: pass for `649b7af`.** The abbreviation/base-slot/scored-slot mismatch is closed; the strict admission contract rejects all exercised noncanonical argument forms. The small added final-adapter fetch check passes its direct, CLI and saved-file controls.

**Full review: not due (targeted changed-risk re-review; the combined first Stage 2 full/pre-registration review completed at `bea2c96`, with no new scientific transition/design trigger).** Previously passed parts retain their coverage; no routine review of this record.

**Owner release / next gate:** after merging this record, the coordinator **may now ask the owner for EXP-017's training release with the complete packet**. It must include both data gates/composite identities, trainer parity/smoke and the documented capability-subset deviation, measured/extrapolated cost and its limits, explicit seeds, reviewed pre-registration and admission coverage. F4 was already closed in the prior record and is not recalculated here. This pass is not the owner's release: measured EXP-017 training still requires the explicit answer and `--released`. EXP-007/008, Strengthen and Stage 3 remain outside this gate.

Scratch scripts: `verify_f1b1.py`, `verify_producer_dispatch.py`, `verify_fetch.py`. Aggregate evidence SHA-256:

| Evidence JSON | SHA-256 |
|---|---|
| `consumer-evidence.json` | `6985df039472a0671f4d39bc43feeb16b2f7e484f34ffe92b04a945e168b3f98` |
| `producer-dispatch-evidence.json` | `a7efbdf12cc2552502d51946aa5fbc9254871a84dd76be4f5a5b92efb8787d11` |
| `fetch-evidence.json` | `e065e6d9f81ea3a8bd0c2a7c8465d9fd305e52521cf9d8a68b91b44783c70654` |

**Checks:** focused capability/Stage 2/Spark suite: 90 passed, no skips. Final offline/no-sync `make check`: 604 passed, no skips; ruff lint/format clean (170 files). A scratch `uv` wrapper adds `--offline --no-sync` to each Makefile invocation. `git diff --check` passes; STATUS is 39 lines. Commit: `docs: review Stage 2 F1b.1 producer and fetch repairs` (this record, dated batch handoff and STATUS's changed next action only); clean final working tree. Code/config/tests/experiment/REGISTRY/Results unchanged by this reviewer.

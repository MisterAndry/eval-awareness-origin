# 2026-10-08: EXP-017 control timeout repair — targeted mechanical review

**Who:** Codex, gpt-6.1-sol xhigh; fresh read-only reviewer. This is a same-family mechanical review of a Codex-authored repair, not cross-family scientific evidence. The coordinator remains the sole checkout writer.
**Scope:** B-2026-10-03 / EXP-017; exact repository range `e2608215ec23e4c5a4609e5b96842d8e16bcf029..d2e411f3b6e9b80cb277c48a8fde83d6d5bd14bf`, plus the hash-bound scratch bridge, recovery packet and mechanical fixtures named below. No scientific result review is claimed.

## Why and coverage

The authorised batch requires a code failure to stop and return to build/review before resumption. STATUS and the batch authorisation identify this control interruption and the two unstarted IFEval evaluations as the next gate. I read STATUS first, AGENTS, the Stage 2 plan, the batch authorisation/handoff and the local `$review-step` procedure. Personal background was not used as evidence.

Initial HEAD was `d2e411f3b6e9b80cb277c48a8fde83d6d5bd14bf`, with a clean working tree. The range changes STATUS, the batch log, the control-repair receipt and the completed bench-seed3 fetch receipt. It changes no numerical source, configuration, recipe, data definition or decision rule. `git diff` against both training P `e5cda1d383b45a26b49084d99bfa66b88642ed88` and declared evaluation C `03d3833a785ae334310308f4d6dfd2824ce18cb4` is empty for `src`, `scripts`, `configs`, `pyproject.toml` and `uv.lock`. Prior Stage 2 scientific/integration coverage remains as recorded by the combined preregistration review and the closed F1b.1 gate; those unchanged components were not re-reviewed.

I inspected the original/fixed bridge diff, the actual failure trace in its redacted copy, the unchanged controller, helper guard/commit functions, the receipt transport implementation, recovery plan, task scripts/manifests, code checksum manifest and fixture assertions. No live SSH, container operation, model call, scientific scoring or repository write was performed. Raw bridge.log, .env, capability scores, W outputs and dataset/sample content were not inspected.

## Artifact binding

All SHA-256 values below were independently checked. Scratch root: `/private/tmp/exp017-recovery-20261008-DLw4rQ`; original root: `/private/tmp/exp017-offline-20261006-Fapkxm`.

| Artifact | SHA-256 |
|---|---|
| Original `local_bridge.py` | `2a58955f22a0586353b9fc8e651e541e8c583805875450aa49a1327f8f68a365` |
| Fixed `local_bridge.py` | `368f91674a2044b8ec63a58c7dc077819bf27b5d677a4297c19134864faf2c09` |
| Original, recovery and packet `remote_queue.sh` (identical) | `55663d4ed94fc4483636317e6b00a5a6e83459c7e217523a152911b2ad7a832d` |
| Imported original `continue_registered.py` helper | `a7aa254a00ec3f79875de1b4056d82ffe9e01e11ad524b5e9ee9247cc58ddb0d` |
| Recovery `packet/plan.json` | `ca4ab12ff0b51c986ce69ae6f52fe3b67279c4c6da6808a0e65b8911c1875ebf` |
| Recovery `packet/code.sha256` | `c62593920a3a89ed147ae19bc5a542b40bdb50ea1e0004c90765809722af00b5` |
| Committed `control-repair-2026-10-08.json` | `317018cfe3e3d4f4d7df3a6b8eac79c76cedfd93e6b3f375efdd3ed9577d76f9` |

The full 22-file packet is bound by aggregate SHA-256 `7c74d0d13fd889e491e3df405f53e724145ed259722ea59079643f58e4c349ce`: SHA-256 of the UTF-8 JSON mapping relative filenames to file SHA-256 values, with sorted keys and separators `(',', ':')`. The individual mapping is saved in scratch `independent-packet-review.json` (file SHA-256 `15292a0f65e7be86cdf0328033fb4d6a5f9f1ca39da925f73e377b0c75b48399`). All 181 code-manifest entries match the checkout. For all three recovery tasks, `task.json`, launch, progress, reservation and staged-check scripts are byte-identical to their original packet counterparts. The recovery's adopted receipt/manifest are byte-identical to the committed originals, and the fetched adopted output has exit 0 and that same manifest.

## Reproduction and findings

I independently ran, using `uv run --no-sync python`, `verify_transport.py --bridge <original>/local_bridge.py --baseline`, fixed `verify_transport.py`, `verify_bridge.py` and `verify_control.py`. The default uv cache was sandbox-inaccessible; setting `UV_CACHE_DIR` to a scratch directory resolved this without installation or escalation. All four checks passed.

- **Actual regression reproduced.** The redacted trace locates `subprocess.TimeoutExpired` in immutable manifest receipt import. The original bridge's exception-string classifier rejects that SSH timeout and stops. The fixed bridge recognises the typed exception only when its executable is SSH, retains already verified receipts and resumes import. Metadata and canonical-fetch transport recovery also pass. Fetch recovery uses the unchanged checksum-checking CLI and does not launch an evaluation.
- **Integrity stays fail closed.** Immutable receipt checksum failure, manifest identity mismatch and malformed JSON metadata stop immediately, attempt the remote STOP, and produce no experiment import/fetch commit. Existing receipts are compared and never overwritten. The mutable-state checksum race exception is scoped to the exact state.json path; it does not relax immutable receipt checks.
- **Fatal diagnostics and final readiness pass.** Failed-fetch logs are redacted before inspection; fatal exit suppresses the raw traceback after redacted diagnostics. With all fetch receipts present but a stale pre-fetch remote phase, the bridge waits for a fresh `capability-complete` snapshot before invoking the primary/report stubs. The test requires primary before decision, rather than accepting immediate readiness from a count alone.
- **Controller protections remain effective.** Eight S3/S4 parity cases and seven behavioural cases pass: success, low host memory, failed S3, used canonical name, nonzero exit, duplicate lock and one-shot restart. The unchanged controller verifies code and adapter hashes, persists fresh launch receipts, reserves absent run directories and refuses existing receipts/runs. It keeps sequential execution, the 48-GiB process ceiling and the 20-second/20-GiB host watchdog.
- **Recovery is bounded.** The plan adopts completed `cap-ifeval-wild-bench-seed3-exp017`, then contains only `cap-ifeval-wild-free-seed4-exp017` followed by `cap-ifeval-wild-bench-seed4-exp017`, at unchanged C. The 30 prior names plus these three are 33 unique canonical names. There are 31 local canonical fetch receipts and no fetch receipt for either remainder. The recovery control directory differs from the original stopped directory. The bridge has no launch command; its exclusive scratch lock and the recorded sole-writer handoff must be preserved operationally.

I also authored and ran eight additional scratch checks: typed SSH recognition, typed non-SSH rejection, immutable-checksum rejection, invalid-JSON rejection, a private-identifier fatal timeout, invalid state shape, the exact mutable-state checksum race and conflicting existing receipt preservation. They pass with all access/CLI/writer calls stubbed. The fatal private-timeout check requires SystemExit(1), STOP attempt, lock release, redacted saved diagnostics and no experiment commit. The receipt-conflict check requires the original bytes to survive unchanged. These controls complement the provided fixtures' actual-failure baseline and negative controls.

Additional executable: `independent_review_checks.py`, SHA-256 `8eff6b54547e4c41806dff2430eea17922cd98bf2319f8ace8e8d37dbd8ef547`; result: `independent-additional-review.json`, SHA-256 `2324049a813a46c1bfe85d2b005f60f74fd47d28ec417f38c570288c810b54c7`.

**Findings requiring repair or an owner decision: none within this gate.** The tests reproduce a plausible real failure, distinguish transport recovery from integrity failure and exercise the actual controller under fake operations; they are not only assertions of the desired output.

## Limits

Live Spark absence, retirement of old processes and remote state were not re-probed; the review relies on the worker's recorded inventory for those operational facts. Activation must use the fresh reviewed control directory, leave the original stopped controller/packet preserved, and transfer checkout writing to exactly one corrected bridge. Remote code/adapter hashes, absent canonical directories and fresh S3 checks remain launch-time prerequisites enforced by the reviewed controller. No completed evaluation is authorised for relaunch.

The 31st fetch receipt and its exit/manifest identity were checked, but scientific outputs and benchmark items were not parsed and the complete output-byte checks were not independently repeated. Numerical/provenance admission, exact base reproduction, decision quantities and scientific interpretation remain the unchanged consumers' and fresh result review's work. The worker's `make check` result (604 tests, clean lint/format) is recorded evidence, not independently rerun here; no checkout deliverable was changed by this reviewer. The coordinator will copy this record verbatim, perform the required checks and commit it.

## Outcome and next gate

**Disposition: pass for mechanical resumption at `d2e411f3b6e9b80cb277c48a8fde83d6d5bd14bf`, bound to the fixed bridge and packet hashes above.** Adopt the already completed bench-seed3 output; launch only the two absent seed4 IFEval evaluations in the reviewed order, with unchanged C and resource guards. Resume canonical sync, exact base reproduction, primary commit, unchanged `decide_stage2`, write-up and the originally required fresh scientific result review. Any changed control artifact or new code/integrity failure returns to diagnosis/build/review. No new branch experiment or cleanup is released by this review.

**Full review: not due (bounded transport/control repair; no Stage transition, construct, endpoint, identification design or scientific rule changed).** Scientific result review remains pending, and the batch remains unfinished.

Final checkout state after verification: clean at `d2e411f3b6e9b80cb277c48a8fde83d6d5bd14bf`. Only scratch fixtures/check records and this review were written; no checkout edit or commit was made by the reviewer.

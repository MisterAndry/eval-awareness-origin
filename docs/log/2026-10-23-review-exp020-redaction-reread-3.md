# Review: EXP-020 redaction reread repair, third targeted review

## Who

Codex, GPT-6 family; fresh independent reviewer, cross-family from author Claude Code Opus 5.5.

## Gate

Third targeted review under AGENTS.md §5, before resuming EXP-020’s stopped coordinator in B-2026-10-14. **The reported query-failure cases are repaired, but one material stop bypass remains.**

## Coverage

Exact range: `43b3220f208e1000787792f141bfa7835ae82f7b..95439a6bed1ccb9ae0c85dba9ff90f8f7a2a41b9`.

One commit: `95439a6`, repair, regressions and records.

Read all seven changed files:

- `docs/log/2026-10-14-batch-exp020-run.md`
- `docs/log/2026-10-23-review-exp020-redaction-reread-2.md`
- `scripts/coordinate_exp019.py`
- `src/evalaware/compute/spark.py`
- `src/evalaware/sft/spark_run.py`
- `tests/test_sft_coordinator.py`
- `tests/test_spark.py`

Also read the first review, AGENTS.md, STATUS, the owner’s resume decision, relevant Stage 2 plan and REGISTRY entries, EXP-020 instructions, ADR-0021, second-Spark configuration, coordinator decisions and ledger handling, `run_spark_sft.py`’s relevant paths, supporting tests and path overrides.

Executed the prescribed offline pytest suites, independent SCRATCH characterizations, a local resume simulation, Ruff and git checks. Confirmed `evalaware.__file__` points into REPO. Disabled dotenv loading and directed temporary output into SCRATCH.

## Verification

- **Tests:** coordinator, Spark and Spark-run: **265 passed**. Repository consistency: **4 passed, 1 deselected**, excluding the `.env` reader. Independent characterizations: **72 passed**, including **two reproductions of the remaining bypass**. Ruff and whitespace checks passed; REPO remained clean.
- **Original reproductions are repaired.** The new regressions faithfully exercise real `SparkAccess`, redaction and both poll sites. Independent checks covered **28 cases** comprising seven failure keys, empty/`none` values and two sites. Four further cases preserved an ended run’s missing `oom_end`. Each stopped without consuming the later healthy reply.
- **Command failures remain preserved.** Exits **1, 2, 75, 137, 255 and −9**, initially and after a replacement reading, were returned without another replacement. Exit 255 retains its transport-error handling.
- **The predicate is not exhaustive.** It misses stalled finalisation, intact nonnumeric/nonfinite values and missing required fields. A locally executed generated poll with a failed monitor `awk` returned exit **0** without its sample fields; `parse_poll` refused it, while `poll_failure_shown` returned false. The material consequence established here is the stalled-finalisation bypass below.
- **Other replacement cases:** a complete fresh probe is acceptable for current-state S3 eligibility; ordinary memory/process failures already permit waiting. Eight explicit `!unreadable` probe failures were kept. A malformed probe without such evidence recovered to a complete reading. The digit-only term cannot match word-only poll failure markers; five synthetic marker/key collision cases remained persistently unreadable. Actual secret terms were not inspected.
- **Numeric evidence:** persistent low `min_mem`, increased OOM counters, published exits **0/137**, `present 0` and `wrapper 0` survived replacement fixtures. Stalled finalisation also survives while it persists, but **can disappear on successful completion**. Flush state checks remain single reads; progress remains display-only.
- **Ledger:** **4,786 bytes**, SHA-256 `37014e6c5c4019e5caef2a68192174de9755746dff0b8debc94201111df4c762`; **23 jobs, seven admitted, one open, fifteen unstarted, zero failures**, with no pending termination, pending flush or S3 wait. Used time at 09:43:42Z reproduces **87.0401 h**. Local resume changed only `stopped` and `resumes`. The next action polls `cap-ifeval-base-exp020`; assuming successful admission, the next launch is `cap-nll-wild-free-seed0-exp020`.
- The 11:40Z entry accurately describes the implemented predicate and regressions, but does not establish complete stop preservation. Its historical invocation hashes were not independently checked. The range changes no training/evaluation definition, pre-registered rule, threshold, metric, C, frozen recipe, redaction terms or repository `.env` check.

## Findings

1. **High — engineering stop policy — a replacement poll can erase observed stalled finalisation.**

   Evidence: `src/evalaware/sft/spark_run.py:521`, `:543–545`; `src/evalaware/compute/spark.py:502–507`; `scripts/coordinate_exp019.py:304`, `:317`, `:328–337`; required classification at `src/evalaware/sft/coordinator.py:810–813`.

   An otherwise valid poll containing intact `finalising 700`, `exit none` and `up 0` is classified as `unknown`: finalisation exceeded the **600-second** bound and requires inspection. `poll_failure_shown` nevertheless returns false.

   With an unrelated timestamp redaction, `read` discards that reply. If the delayed end snapshot completes during the **15-second** pause, the next reply contains a published exit and valid end OOM counter. The coordinator reaches `finish`, returns **0**, and records no stop.

   Reproduced through **both poll sites** using real `SparkAccess` and fake subprocess replies, with the replacement timestamp exactly 15 seconds later. Collision-free controls returned **3** and persisted “finalisation stalled”. This is a plausible wrapper transition: finalisation age increases until publication, then disappears; it is not permanently retained evidence.

   **Required fix:** preserve intact stalled-finalisation evidence before replacement, using the existing decision boundary. Audit retention against parser refusals and every coordinator stop branch rather than only empty/`none` markers. Add regressions at both sites where an already stalled reply is followed by successful completion, and re-review before resumption.

## Limits

No `.env` file, network, SSH, live-machine command, model service or weights were used. No WildChat text was read or printed. Generated files stayed in SCRATCH; the actual ledger was unchanged.

Actual IFEval completion/admission, the full test suite, physical crash durability and the excluded `.env` check remain unverified. The reproduction demonstrates a possible bypass, not an observed incident in EXP-020.

## Outcome

The eight previously reported query-failure cases are resolved, and the saved resumption sequence remains consistent. **Complete stop preservation is not established: repair the stalled-finalisation bypass before resuming the unattended chain.**

**Disposition: fix-before-use for `95439a6bed1ccb9ae0c85dba9ff90f8f7a2a41b9`**
Full review: not due (unchanged scientific construct, endpoint, identification design and stage gate; third targeted operational re-review completed).

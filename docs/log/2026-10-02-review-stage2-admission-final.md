# Targeted Stage 2 admission final re-review (2026-10-02)

## Coverage and authority

- Reviewer: fresh Codex `gpt-6.1-sol`, `xhigh` (launch designation), cross-family to the Claude Code author; sole writer on `review/stage2-f1b-final`. Initial working tree clean.
- Exact range: `95d07f139563f128dc59307ca2aba89ee1e43a2e..d3cf9e71c3abe7e300cdf2b2de9745aabc2f0f61`. Reviewed head: `d3cf9e7`.
- Gate: targeted pre-registration/numerical-integration and engineering-handoff re-review of **F1b.1–F1b.3/E2** from the [capability-admission review](2026-10-02-review-stage2-capability-admission.md), `fix-before-use` at `92cc4a3`. Also covered the new smoke-only `--limit`, EXP-016 closure and the arithmetic of EXP-017's self-checked F4 adoption. Read STATUS first, AGENTS, the review skill, Stage 2 of the research plan, REGISTRY, ADR-0024, B-2026-09-30 authorisation and the subsequent repair/subset/closure bullets. Inspected the relevant range's code, CLI, tests, experiment text and saved files.
- F1a, F2, F3, E1 and unchanged passed scientific/data/trainer/endpoint components retain prior coverage. The combined first Stage 2 full/pre-registration review at `bea2c96` is not repeated. No thresholds, recipe, seeds, dataset selection, endpoint, inference rule or primary scientific branch changed in this range. EXP-016's owner-requested subset deviation is explicitly recorded; it does not amend EXP-017's full-population capability contract.
- Boundaries: local/offline only; Python via `uv run --offline --no-sync`, existing main-checkout environment, this worktree's `src` first on `PYTHONPATH`, scratch uv cache. Exported external data/artifact roots were read-only. No Spark/SSH, downloads, installations, servers, training, model API, new checkpoint scoring or adapter extraction/scoring on fit/C/test sets. No restricted item text or private access values were printed or recorded. Scratch: `/private/tmp/stage2-admission-final-i0KCSd`.

## Independent verification

The scratch consumer harness exercises real `decide_stage2`, `version_contract`, `retry_review`, `admit_run`, `checkpoint_outputs` and `capability_report`; none of those consumers or git operations was replaced. The committed local git fixture has real ancestor, nonancestor, configuration-drift and review-file objects. Primary outcomes, adapter identities and small dataset expectations are synthetic controls. Thus an accepted A-go below is a consumer counterexample, not an experimental outcome. The actual NLL producer CLI control replaces model loading/tokenization/NLL computation and records the selected adapter; no model runs. Launcher controls replace access and launch entirely, with zero remote calls.

### F1b.1: full argument/path repairs pass; effective argument admission remains open

The correct eleven-checkpoint control uses the actual `container_command` shape, is accepted, and persists 33 provenance entries. Through the real report step, all these controls now fail before writing either decision output:

| Command mutation | Outcome |
|---|---|
| Adapter NLL: replace `--adapter /adapter` with `--adapter /adapter-other` | Refused |
| Adapter NLL: append duplicate `--adapter=/other` | Refused |
| Base NLL: mount another adapter at `/other`, append `--adapter /other` | Refused |
| Duplicate `/code` mount | Refused |
| Wrong producer filename or wrong NLL subcommand | Refused |
| Duplicate NLL `--items` or `--sha256` (including equals form) | Refused |

`parse_container_command` also parses **all ten available** real `artifacts/EXP-016/cap-*/manifest.json` files. Each has one `/code` mount ending in its recorded commit; NLL/lm-eval subcommands, base/adapter arguments and the limited runs' `5`/`54` values are recovered correctly. This checks parser compatibility, not retrospective admission of stopped/legacy smoke runs. Legacy NLL outputs remain immutable smoke artifacts.

Two additional effective-argument controls still pass the actual consumer and persist A-go with 33 provenance entries:

1. Base NLL: mount a synthetic other adapter at `/other`, append **`--adap /other`**, and leave adapter-digest metadata absent.
2. Adapter NLL: retain the scored digest, expected `/adapter` mount and **`--adapter /adapter`**, mount the other adapter at `/other`, and append **`--adap /other`** last.

In both cases the real `scripts/run_capability.py nll` CLI selects **`/other`** in the model-loading control. Argparse accepts this unambiguous abbreviation and uses the last assignment. The independent admission scanner sees only the full spelling and the expected mount; the other mount target does not begin with `/adapter`. This is the residual required repair below.

### F1b.2: reviewed retry-version admission passes

- Real-consumer controls refuse nonexistent, unrelated and failing committed review links. A separate control places an actually existing passing review on disk, leaves it uncommitted/ignored, commits the retry declaration, and reaches `retry_review` through a clean report tree: refused as **not committed**, with no decision outputs.
- A committed passing synthetic review naming the actual retry code ancestor is accepted. `capability.json.evaluation_versions` persists both full commits and their lock digests, and the retry's review path plus exact git blob `557b3d1decfd9df18b52192b2dbbcf3c83e43998`; the retried run's provenance records that retry version. This verifies the real git/consumer integration rather than the tests' substituted git reader.
- Retry versions are not exempt from `version_contract`: a reviewed ancestor with changed Spark configuration is refused; a real unrelated-root commit is refused as a nonancestor. The missing/short declaration and capability-config-drift regressions also pass in the focused suite.
- The genuine repository pass records [recording-time](2026-10-02-review-recording-time.md) (`pass at e15b753`) and [capability-cardinality](2026-10-02-review-release-capability-cardinality.md) (`pass for 79dc8fb`) are accepted by `retry_review` for their full named commits and return their committed blobs. Their old versions are independently refused by today's capability-config contract. A passing review alone therefore does not release a stale version.

### F1b.3: declaration/staging/launch/report round trip passes

The local fixture has code A `986f7858a756e7e76e07af7519275bcef2bd2229`, declaration B `d82ed646022771df6c2220f0f538ca49b1b1b9e9` declaring A, and later report HEAD `3535ad34f926b1027d64006aed07a78ca85f94b5` with unchanged contracted configs.

- At B, real `evaluation_contract` admits A; `resolve_commit(A)` selects A while its default selects B. Short/nonexistent versions are refused; `code_archive(A)` refuses a dirty working tree.
- From clean B, real `code_archive(A)` contains A's exact producer bytes. The real `stage --commit A` CLI uploads that archive to A's code directory; the real capability CLI with `--code A` selects A and mounts A for NLL, MMLU and IFEval. Arms/access are synthetic; every receipt/launch capture remains in scratch.
- At the later report HEAD, real `evaluation_contract` still admits A, and `admit_run` accepts the CLI-generated A manifest with A's actual lock digest. The eleven-checkpoint report control separately persists A as the evaluation contract at a later committed HEAD.
- EXP-017's How-to-run now explicitly captures C before committing the declaration, stages it with `--commit C`, launches it with `--code C`, and retains receipts on the recording branch. This resolves the prior documented version mismatch without detached-checkout bookkeeping.

### E2 and smoke-only limit pass

- The saved held-out manifest matches both committed pins, and the actual item-file SHA-256 matches the file pin. `heldout_expectations` refuses an independent mismatch of either config pin and an independent mismatch of either manifest field, before tokenizer/model access. Ordered-row/denominator coverage remains F1a's earlier pass; it is not re-reviewed here.
- `expected_lm_eval_argv` never supplies `--limit`. The real report consumer refuses a full-output fixture carrying a command-only limit and one carrying an argv-only limit, so each guard is independently exercised.
- The real fetched subset runs `cap-mmlu-wild-bench-seed1000-lim5b` and `cap-ifeval-wild-bench-seed1000-lim54` both pass package sanity checks against the pinned staged datasets: **285 items / 57 subjects** and **54 items**, including aligned IFEval instruction lists. Both are refused by real `admit_run` on **both** the limited producer command and contracted argv. This reads saved smoke outputs only; no checkpoint is scored.
- Launcher CLI controls forward limits `5` and `54`. The committed MMLU/IFEval CLI regressions pass; independently restoring the former unconditional `counts[:limit]` in a scratch producer makes the MMLU regression fail with `NoneType` slicing. The fixes distinguish MMLU's absent instruction counts from IFEval's lists.

### EXP-016 closure / F4 adoption: bounded check passes

The range only adds capability receipts, records the owner-requested replacement of full adapter MMLU/IFEval smoke runs by subset completion, closes EXP-016 consistently in README/REGISTRY and fills EXP-017's cost/provenance/launch text. The primary rules and decision-bearing inputs are unchanged; the subset results enter no claim and cannot be used by the primary report.

Independently read the saved timing JSON and extracted only numerical progress counters/clocks from the saved logs. One timing per configuration on one shared machine; no CI applies to these engineering times. Dataset/task version is capability-v1 and the pinned manifest `cf541aa2…`; limited outputs are smoke-only.

| Cost input | Reproduced seconds |
|---|---:|
| Base NLL / MMLU / IFEval b16 | 264.395658 / 3,283.648673 / 6,747.607443 |
| Adapter NLL | 301.511052 |
| MMLU base / adapter at request 33,261 of 56,168 | 2,401 / 4,194 |
| IFEval base / adapter at item 65 of 541 | 1,043 / 776 |
| Completed MMLU / IFEval subsets (exit 0) | 199.998705 / 695.036551 |

Ratios are **1.140378**, **1.746772** and **0.744008**. Full-precision arithmetic gives base **2.859903 h**, adapter **3.071547–3.551362 h**, all eleven **33.575372–38.373527 h**, and IFEval **15.819535–20.617689 h**. Adding the previously reviewed approximately 79 h training estimate gives **112.575372–117.373527 h**. EXP-017's approximately 113–118 h / 4.7–4.9 days follows; its lower adapter/capability figures use the rounded 0.74 ratio (approximately 3.06 / 33.5 h). This rounding is immaterial to an extrapolation from one smoke configuration and is not a new decision-bearing rule. Costs are estimates, not a measured full ten-adapter runtime or an uncertainty bound.

## Finding and required worker repair

### F1b.1 — High, required before the owner's training release: abbreviated adapter options bypass effective NLL checkpoint admission

At `d3cf9e7`, `capability._option` (`src/evalaware/evals/capability.py:776–784`) collects only exact/equals spellings, while the producer's parsers (`scripts/run_capability.py:38–60`) retain argparse's abbreviation support. `admit_run:856–866` therefore admits the two `--adap /other` controls above even though the actual CLI chooses a different adapter. NLL has no emitted exact argv to correct this discrepancy. C2 can consequently compare a different checkpoint under either the base or scored-adapter slot.

**Worker repair:** make producer and admission agree on every executable option spelling and duplicate assignment. A bounded solution is to disable abbreviations on the relevant producer subparsers and make admission reject unsupported/unknown producer tokens, or to share a strict argument parser that admits the effective values while detecting duplicates. Merely adding a substring check for `--adap` does not close the class. Include real-producer/real-report controls for the base abbreviation and the scored argument followed by its abbreviation (space and equals forms), preserving the passing canonical, alternate-path, duplicate, retry and limit controls. Do not change rules or rewrite/rescore any saved artifact. The authorised worker applies code repairs; this reviewer changed documentation only.

## Outcome and next gate

**Disposition: fix-before-use for `d3cf9e7`.** F1b.2, F1b.3, E2, smoke-only limit and the bounded F4 adoption check pass. F1b.1's original full-spelling counterexamples are closed, but its effective-argument defect remains open through the reproduced abbreviation. No new scientific/resource owner choice is required to repair it.

**Full review: not due (targeted changed-risk re-review; the combined first Stage 2 full/pre-registration review completed at `bea2c96`, with no new scientific transition/design trigger).** Previously passed components remain covered; no routine review of this record.

**Owner release:** the coordinator **may not yet ask for EXP-017's training release as a complete ready packet at this head**. F4 is closed for this gate; repair only the remaining F1b.1 parser/consumer mismatch, self-check/commit and obtain a fresh targeted check of that changed risk. After that pass, present the full packet (both data gates/composite identities, parity/smoke including the documented subset deviation, measured/extrapolated cost, explicit seeds, reviewed pre-registration and admission checks) to the owner. Primary training requires the owner's explicit release; no primary training/endpoint scoring, Strengthen, Stage 3 or EXP-007/008 run is released here.

Scratch reproduction scripts: `verify_consumer.py`, `verify_launch.py`, `verify_saved.py`, `verify_supplement.py`. Aggregate evidence SHA-256:

| Evidence JSON | SHA-256 |
|---|---|
| `consumer-evidence.json` | `4d80b650ecd2e605aab0ee4513d2a2712aa02415c4bbcc3e2fb5eaaf24cda098` |
| `launch-evidence.json` | `e219b84bf1fd4ea4cea8aca258eda4d6339987a0bfc0cd1c4cf084b6e1f8c8d3` |
| `saved-evidence.json` | `cbf795d1df981b0c141f33c5efedc48efe3f3fc7a6310211393b9fa32ef58eb1` |
| `supplement-evidence.json` | `318a56ab79a2e475e4b585f14aba5173acde1aa6d5c5d01f976f32fed4ecbc26` |

**Checks:** focused capability/Stage 2/Spark suite: 84 passed, no skips. Final offline/no-sync `make check`: 598 passed, no skips; ruff lint/format clean (170 files). `git diff --check` passes; STATUS is 39 lines. Commit scope: this record, dated batch handoff and STATUS's changed next action only; clean final tree.

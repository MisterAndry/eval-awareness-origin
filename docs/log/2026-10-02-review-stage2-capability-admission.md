# Targeted Stage 2 capability-admission review (2026-10-02)

## Coverage and authority

- Reviewer: fresh Codex `gpt-6.1-sol`, `xhigh` (launch designation), cross-family to the Claude Code author; sole writer on `review/stage2-prereg-f1ab`. Initial working tree clean.
- Exact range: `1adaefad22d758c8e68a66f93e8a59c235633251..92cc4a3d2e03855eee1b20536d3f9c6772264da1` (one repair commit, nine changed files). Reviewed head: `92cc4a3`.
- Gate: **targeted pre-registration/numerical-integration re-review of F1a/F1b** from the [repair review](2026-10-02-review-stage2-preregistration-repairs.md), `fix-before-use` at `4c48ee6`. Read STATUS first, AGENTS, the review skill, the accepted B-2026-09-30 authorisation and its “F1a/F1b repairs” entry, research-plan Stage 2, REGISTRY, ADR-0024 and the relevant integration diff. Inspected the changed producer, configuration validation, admission/contract/retry/report functions, tests and EXP-017 How-to-run text. Unchanged supporting launcher code was read only to verify the changed contract's real integration.
- F2, F3, E1 and unchanged passed scientific/data/trainer/endpoint code retain their earlier coverage. No full review is due. F4's later smoke-adapter receipts/cost adoption in the main checkout are outside this head and this review.
- Python used `uv run --offline --no-sync`, the existing main-checkout environment, this worktree's `src` first on `PYTHONPATH`, and offline cached tokenizer/template access. External data/artifact roots were read-only. Scratch: `/private/tmp/stage2-capability-review-WT52c4`. No Spark/SSH, downloads, installs, servers, training, model API, new checkpoint scoring or adapter fit/C/test extraction/scoring occurred. Local launcher controls replaced remote access and the launch function entirely; remote calls: zero. No restricted item text, secret or private access value enters this record.

## Independent verification

The independent scratch harness exercises real `decide_stage2`, `evaluation_contract`, `capability_runs`, `admit_run`, `checkpoint_outputs` and `capability_report`; none of those consumers was substituted. All version/lock checks use real git objects. Primary outcomes and adapter identities are synthetic fixtures. Small metadata controls substitute dataset expectations only. Full-output controls use the real staged-dataset checks, held-out expectations and saved base smoke MMLU/IFEval samples. Their NLL fixtures explicitly combine saved base sums/counts with independently recomputed item digests **in scratch only**; they are counterexample inputs, not repaired legacy artifacts or observations of trained adapters. Accepted A-go below is a synthetic moving-Γ1 control, not an experimental decision.

### F1a: ordered NLL rows and denominators pass

- `scripts/run_capability.py:93–99` now writes `items`, `sum`, `tokens` in the input conversation order. A local producer control substitutes model loading and NLL computation (two synthetic conversations, unequal sums, repeated counts); the real CLI writes exactly the independently calculated canonical-JSON SHA-256 vector and no text. No model executes.
- Real `heldout_expectations` rehashes the item file against the committed `heldout_nll.file_sha256`. A wrong file pin is refused before tokenization. It reproduces the **entire** saved EXP-016 base token vector: **1,000 items / 352,327 response-loss tokens**, capability-v1, deterministic input reproduction rather than a score/CI. There are **582 distinct counts** and **1,000 distinct, valid 64-hex content identities**. Each digest covers the ordered user/assistant conversation, including both texts; only hashes leave the computation.
- Swap all three row fields at zero-based positions **270/333**, whose counts are both **775**: the real full-output `decide_stage2` path now refuses “not the pinned items in the pinned order.” Doubled denominators are refused by the exact-token check. A full-length legacy NLL fixture without `items` is refused by the identity check. Each refusal leaves both `capability.json` and `decision.json` absent.
- Existing EXP-016 `cap-nll-base/result/nll.json` has no item digests by design; it remains an immutable smoke artifact. No identities were added to it. F1a's consequential equal-count permutation defect is closed. The additional IDs-provenance limitation is E2 below.

Input/output evidence:

| Artifact / deterministic vector | SHA-256 |
|---|---|
| Pinned held-out file | `83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5` |
| Legacy base NLL JSON | `978a742c1190f8ba1be7befb6dd60fff4b469a38c3fe9a06d9ccd303ef40c4a5` |
| Ordered content-digest vector (compact JSON) | `7130c43b375e16b21665f5a2e60e924e24b5440d0e73b0b02401d957036209d8` |
| Full token vector (little-endian int64 bytes) | `870ea5a726a9041235c7257c443e065d3f51862d8c1e4acf29bf6c6a0eb61605` |

### F1b: the principal guards pass, with residual failures

| Independent actual-consumer control | Outcome |
|---|---|
| Correct eleven-checkpoint fixture; actual generated container-command shape | Accepted; 33 run provenance entries persisted |
| All runs missing commit/lock; all uniformly at `1adaefa`; all with a wrong lock; wrong `/code/<commit>` mount | Refused |
| Wrong held-out digest in inputs or `--sha256` argument | Refused |
| Wrong model/revision/dtype, few-shot count, harness seeds, task or batch size in lm-eval argv | Refused |
| Expected adapter argument removed | Refused |
| Missing/short/nonancestor evaluation declaration; older declaration with changed capability config | Refused |
| Declared ancestor with unchanged capability and Spark configs | Accepted; lock digest derived from that commit's `uv.lock` |
| Spark-config drift after the declaration (local git fixture) | Refused |
| Retry with another seed, arm, measure, tag or unsupported suffix | Refused |
| Same-version `-r1`; same-identity combined `-retry1-exp017-r2` | Accepted; actual run names and retry entries persisted |
| Different-commit retry without a review field | Refused |
| Different-commit retry with a nonexistent or wrong-commit review link | **Accepted**, synthetic A-go; F1b.2 |
| Base NLL with `--adapter /other-adapter` and that extra mount, but no adapter input digest | **Accepted**, synthetic A-go; F1b.1 |
| Adapter NLL changed to `--adapter /adapter-other`, with the expected `/adapter` still mounted and an extra different adapter mount | **Accepted**, synthetic A-go, including the real-data/full-output path; F1b.1 |

`expected_lm_eval_argv` matches the requested real EXP-016 files: MMLU **from index 3** (its earlier executable predates `lm_eval_capped`), IFEval b16 **in full**. MMLU argv file SHA-256: `d44668229c32f7fd8cd81dc7d49849c32b701328eff97acbdc3f98d24c52f0ba`; IFEval argv file SHA-256: `e68f1b1c55a172c6d70552cdbde47ad5c433898f1643ed6c351d266a562d9aed`. No legacy argv was rewritten. Adapter expectations require `peft=/adapter`; base expectations omit it.

Accepted fixtures persist the declared code/lock in both decision and capability records, all 33 actual run names/commits/locks/images/manifest hashes/output hashes, all 22 lm-eval argv hashes and the retry entries. The declared head's lock SHA-256 is `fe6f82749fd774d67de88b85abb508aa25ccfcd390376a95ceeb34e9b38becb4`. This improves traceability but does not cure the admitted wrong adapter/review examples.

## Findings and worker repairs

### F1b.1 — High, required before training release: substring checks do not establish NLL adapter use or base identity

`capability.py:792–797` defines adapter use by two substrings. Consequently `--adapter /adapter-other` satisfies the `/adapter` argument test even while the expected mounted adapter is unused. A base command using another adapter path satisfies neither substring and passes if its adapter digest metadata is missing. Unlike lm-eval, NLL has no exact emitted argv check to catch either case. Both examples pass the real report consumer and persist a decision; the adapter-slot case also passes with real held-out/dataset expectations and saved full sample logs. This can compare the wrong checkpoint's NLL under a base/scored-adapter slot, directly affecting C2.

**Worker repair:** validate the actual parsed producer command/argument boundaries and mount targets. For a base slot, reject any effective adapter argument; for an adapter slot, require exactly the admitted `/adapter` argument and its corresponding mount, with no alternative/duplicate adapter argument taking precedence. Bind the executed NLL producer/subcommand to the contracted inputs as part of that check. Add real-consumer controls for the two accepted path mutations and duplicate/alternate argument forms. Do not change scoring rules or rescore a checkpoint for this repair.

### F1b.2 — High, required before training release: a retry's review field is not admission of a reviewed version

`stage2.py:578–579` only tests the field's truthiness; `:685–688` bypasses `evaluation_contract` for the retry commit and calculates its lock. A retry of `cap-mmlu-wild-free-seed2-exp017` at **`1adaefad22d758c8e68a66f93e8a59c235633251`**, with its real lock and code mount, is accepted with `review: docs/log/no-such-retry-review.md`. It also passes with the existing prior repair review, which covers **`4c48ee6`** and has disposition **fix-before-use**, not a pass of that retry version. The same older commit is refused when declared as the principal evaluation version because its capability config differs. The retry path therefore does not enforce the promised “recorded, reviewed engineering version.” The committed test at `tests/test_stage2.py:444–449` itself accepts an invented review filename.

**Worker repair:** admit a different evaluation version against an existing committed review record with a passing disposition and coverage of that exact full commit and changed evaluation risks; reject nonexistent, unrelated, failed or uncommitted review references. Apply the applicable ancestor/config-contract checks to retry versions as well, rather than only hashing whatever `git show <version>:uv.lock` resolves. Preserve and persist the admitted review/contract evidence. Add the two actual-consumer negative controls above and a genuinely covered positive retry fixture. No new full review or scientific owner choice is required.

### F1b.3 — Medium, required before training release: the documented declaration/stage/launch sequence selects a different commit

EXP-017 `README.md:104–111` says to commit `evaluation.json` with the current full HEAD hash, then stage that commit and launch the listed commands. Committing the declaration changes HEAD. The launcher has no evaluation-version argument: `scripts/run_spark_sft.py:184–185` always selects current HEAD; `spark_run.code_archive:55–65` refuses to stage an ancestor from that newer checkout.

A local two-commit git fixture with identical code/configs proves the integration problem: declaration of code commit A is accepted by the real `evaluation_contract` at declaration commit B; `code_archive(A)` is refused at B; the real capability CLI (remote access/start replaced, zero remote calls) selects B; `admit_run` then refuses its manifest as “not the declared evaluation commit.” No scoring or remote launch occurred. A detached checkout can solve this, but the How-to gives no checkout/return/receipt sequence.

**Worker repair:** provide a concrete runnable sequence that records the declaration before launch, stages/launches exactly its code version from a clean checkout, retains receipts on the recording branch and returns there for reporting; or provide an explicit launcher version option with matching archive/admission checks. Exercise the local version-selection round trip, including a later report HEAD. This is an engineering/documentation handoff repair, not a new design or permission.

### E2 — Low, non-blocking: the committed original-IDs pin is unused

`heldout_expectations:701–712` uses `file_sha256`, but never `heldout_nll.ids_sha256` or the manifest's `ids_sha256`. The real saved manifest matches the committed original-ID digest `78363bff80eea0100c1b4232858c3744ebc1b636999593051ca01891e3ff5d69`. Nevertheless, changing either that config pin or the scratch manifest's IDs digest to another valid 64-hex value is accepted and returns the same full token/content-identity vectors. Thus admission does **not** check both named pins.

The immutable file hash plus complete ordered conversation hashes already protect NLL row identity and denominators; this unused provenance pin does not reopen the permutation defect. Validate the recorded original-ID provenance against its committed pin, or accurately document the content-file contract and the informational role of the ID digest. Add a focused pin-mismatch check if the digest remains an admission requirement. No new data selection, model call or scientific review is needed for this cleanup.

## Outcome and next gate

**Disposition: fix-before-use for `92cc4a3`.** F1a's numerical row/denominator target passes; F1b is substantially repaired but remains open through F1b.1–F1b.3. E2 is non-blocking. No experiment Results, recipe, threshold, manifest, data pin, code or tests were changed by this reviewer.

**Full review: not due (targeted changed-risk re-review; the combined first Stage 2 full/pre-registration review already completed at `bea2c96`, with no new scientific design/transition trigger).** F2/F3/E1 and unchanged passed components are not reopened; no routine review of this record is requested.

**Next gate / owner action:** the worker repairs F1b.1–F1b.3 within B-2026-09-30, self-checks/commits and obtains targeted verification of those changed admission/handoff risks. F4 may continue independently, with self-checked adoption of unchanged smoke-adapter cost/closure evidence as previously authorised. **F4 completion alone still does not permit asking for the training release at this head.** After the targeted F1b pass and F4 closure, the coordinator may present the complete EXP-017 release packet to the owner. No primary training, endpoint scoring, Strengthen, Stage 3 or EXP-007/008 run is authorised here.

Scratch evidence (aggregate files only; not committed): `verify_admission.py` / `observations.json`, `verify_residuals.py` / `residuals.json`, `verify_pins.py` / `pins.json`. Evidence JSON SHA-256 respectively: `67f73540cf0b76d538f80949d631eacc1916fe3dbad01ca8a371f4d445a220af`, `a9e5058462a1ca2a51ac50b4b0cfa8c0a2050ca908aa2e9721bb147f945a3beb`, `b0e49b2adf9bbe17eeabcae4958b1d687bee1c9362005d44f5fb902523c446cc`.

**Checks:** focused capability/Stage 2 tests: 69 passed, no skips. Final offline/no-sync `make check` passes: 590 tests, no skips; ruff lint/format clean. `git diff --check` passes; STATUS is 40 lines. Commit contains this record, the dated batch handoff and STATUS's changed next action only; the final working-tree state is recorded in that handoff.

# 2026-10-02: targeted independent re-review of capability cardinality and regression sensitivity

**Who:** Codex (`gpt-6.1-sol`, xhigh), fresh independent reviewer using `$review-step`; cross-family to the Claude Code / Opus 5.5 author, sole writer, no subagents. Personal context and generated memory were not evidence.
**Coverage:** base `2a0eb8116f26465bec041fefcf864c40e2c35e57`, reviewed head `79dc8fb1318c299fa35e7abedeae8a11c576f243` (one repair commit). Initial working tree clean; HEAD equals the requested head.
**Gate:** targeted numerical/engineering integration re-review of remaining R1a instruction-list cardinality and R1b regression sensitivity from the [capability-sanity review](2026-10-02-review-release-capability-sanity.md), which returned `fix-before-use` at `a23d635` before capability smoke. `a23d635..2a0eb81` is its documentation-only handoff. Coverage is limited to the changed code in `evals.capability`, its real `run_capability.main` consumer and changed tests; unchanged passed integration, training, data, receipt and launch paths are not re-reviewed.

## Outcome

**Disposition: pass for `79dc8fb` at this capability-smoke gate.** R1a and R1b are closed. Both instruction lists are aligned to each admitted item's instruction count, and committed real-CLI tests detect both former behaviors. The batch log's mutation-check claim is independently reproduced in separate scratch copies. No new defect was found in the touched code. No code repair or owner choice is required.

**Full review: not due (targeted R1a/R1b integration re-review; no new Stage transition, construct/endpoint/identification change or cross-experiment contradiction).** The existing combined full readiness/pre-registration review remains the first Stage 2 pre-registration gate; this review does not complete or newly trigger it.

This pass permits the already authorised capability smoke after the reviewed code is restaged. It releases no measured training, endpoint/test scoring, new data validation or scientific rule change. EXP-016's unscored training smoke/repeat retains its previous authorisation and gate.

## Coverage and checks

Read STATUS first, the local review skill, AGENTS, the batch authorisation and entry “2026-10-02 — R1a cardinality and R1b regression sensitivity”, research-plan §4, the prior capability-sanity record, ADR-0024 and relevant REGISTRY rows. Inspected all relevant diffs in `2a0eb81..79dc8fb`, the integrated reader/count/guard/CLI order and all `check_samples` call sites. No recipe, threshold, test-set definition, manifest, historical Result or experiment status was edited.

All Python used `uv run --offline --no-sync`, scratch `UV_CACHE_DIR`, and HF/Transformers/datasets offline flags. Scratch: `/tmp/capability-cardinality-review-Ab3Xls`. No installation, Spark/SSH, server, model download/API call, project training, extraction or checkpoint scoring occurred. No WildChat text or `.env` value was printed or recorded; the Git-identity output deviation is recorded below. These are deterministic validation fixtures, not checkpoint results; training seeds and confidence intervals are inapplicable.

- **Committed regressions at the reviewed head:** `uv run --offline --no-sync pytest tests/test_capability.py -k 'read_samples or check_samples or lm_eval_cli'` with scratch pytest paths: **17 passed, 16 deselected, no skips**. The pinned template was cached, so all 15 real-CLI cases ran, including valid IFEval and MMLU routes. The committed fixture mocks dataset admission, MMLU task generation, evaluator execution and tokenizer staging; the reader, per-file populations, new count extraction, guard and success/timing path are real. Correctly aligned instruction metadata replaces the former impossible positive fixture.
- **Mutation sensitivity, using copies rather than repository edits:** archived `79dc8fb` into scratch and made two separate copies. `run_copy_tests.py` asserts that both the imported package and `REPO_ROOT` point into the selected copy; `_cli()` therefore imports that copy's actual script. Each copy runs the same 17 focused committed tests through the existing uv environment, with no installation.

| Sole mutation in the scratch copy | Result | Exact real-CLI failures |
|---|---|---|
| Remove `or len(value) != instructions[doc]` from `check_samples` | **3 failed, 14 passed** | IFEval `extra_strict`, `missing_loose_element`, `both_wrong_equal` |
| Replace raw integer validation with the former `doc = int(it["doc_id"])` in `read_samples` | **4 failed, 13 passed** | `fractional_id` and `bool_id` in both IFEval and MMLU |

All seven mutation failures are `DID NOT RAISE SystemExit`: the malformed actual CLI incorrectly returns success and writes `timing.json`. Both valid routes still pass in both copies. The failures therefore detect the plausible wrong result, rather than an unrelated exception, duplicate/missing population or missing metric. The population-preserving fractions and booleans now close the former R1b sensitivity gap.

- **Independent admitted-data/actual-CLI checks:** `verify_cli.py` runs **15 cases**, mocking only evaluator execution and the tokenizer-download boundary. Dataset admission, task generation, template admission, populations, reader, counts, guard and timing writes are real. The pinned dataset manifest SHA-256 is `cf541aa2ca48d4c8ccfed712eba69f693cfdf6f8bca91774ffcf16213ced1b6a`. The local datasets JSON loader agrees with the raw admitted file's item-key order and instruction counts: **541 items, 834 instructions** (305 one-instruction, 179 two-instruction, 57 three-instruction items). MMLU supplies 57 tasks / 14,042 items; logs contain only synthetic ids and metrics.
- **Three valid cases succeed:** IFEval in normal and reversed log order, and MMLU. **Twelve malformed cases stop with the sanity message and no `timing.json`:** missing/extra elements separately in either IFEval list; equal-but-short and equal-but-long lists; both failure lists shortened from three outcomes to one; swapped per-item lengths with the total instruction count preserved; and population-preserving fractional/boolean ids in both task families. The new alignment follows `doc_id`, not log position, equality of the two lists or their global total. The shortened failure fixture retains consistent prompt-level companions, so rejection is due to cardinality.

Scratch observations contain aggregates only. SHA-256 digests:

| Artifact | SHA-256 |
|---|---|
| `observations.json` | `d94a3198efcb155a126e436c5df2c01b9ec52c6dbf7ab8f3510407355ad98d93` |
| `mutations.json` | `70c4a2c162a18fbff3f56ce599519126c740d3ea613367d1e65cbea67ea410c8` |
| `verify_cli.py` | `219fb5e30479642d7efa30aa5e7f3e6d62ebdee1b2c7ef484a75d3e97ca36fe6` |
| `prepare_mutations.py` | `5c26227a8615cb464ed643a62ed13c9d0eb6c82b1e27b8a41976b3b0eb8571a4` |
| `run_copy_tests.py` | `f6c36337f81252a286154b0e5511d76e84e7f9e0a48ec1a7ee129558f6f34099` |
| `head.xml` | `6386db141672ed61cded2d9b64fddc6ac3ddbc2afd26c5d910bdf91bc7a65af4` |
| `cardinality.xml` | `62d66d72eca370d2eb94407d9fc8ce4712a831c9b119cb4928acc6a4199510d2` |
| `id.xml` | `441f0fd26fe7edbb597a100190cdab40380481802187c4f9b02380a4f27b8537` |

## Findings and limits

**R1a — closed.** `capability.py:591` derives counts from the admitted JSONL in loader order. `:621–635` requires counts for all IFEval items and validates each nonempty strict/loose list against its own count after population validation. `run_capability.py:129–131` supplies the counts only for IFEval inside the existing sanity handler. The real consumer rejects the formerly accepted wrong denominators. The aligned fixture and three committed cardinality regressions at `test_capability.py:310–396` are mutation-sensitive.

**R1b — closed.** The raw integer-only check at `capability.py:556–559` retains its earlier code pass. The rewritten regressions at `test_capability.py:335–337,355–358` preserve populations under the old coercion and detect its return through both actual CLI routes. No new defect or blocking finding is identified in the touched code.

Only these changed risks are covered. Actual evaluator/model execution and Spark restaging are not verified. Previously recorded exclusions and scientific interpretation limits remain in force; no automatic review of this review is requested.

## Handoff and final checks

**Next gate:** restage capability code reviewed at `79dc8fb`, then complete EXP-016's authorised unscored smoke/repeat and capability sanity/cost under the existing sequential-execution and receipt requirements. Follow with the measured-cost/readiness packet, combined full first Stage 2 pre-registration review, then owner measured-training release. **Handoff disposition: continue; the targeted repair gate is complete, the batch is not done.**

`make check` passes through an offline/no-sync uv wrapper, with uv/pytest/ruff caches outside the repository: ruff clean, 167 files already formatted, **564 tests passed** (37.89 s). The existing CPU toy-helper unit tests are part of this mandatory suite; no project training run was launched. `git diff --check` and changed-Markdown whitespace/EOF/merge-conflict/size checks pass; STATUS remains 41 lines (ceiling 45). The documentation commit uses an empty scratch hook directory because the installed pre-commit hook invokes Python directly; no hook environment is installed. Only this review record, its append-only batch handoff and STATUS's changed next step are edited; no pre-existing edits require preservation. The Conventional Commit leaves a clean tree.

**Output deviation:** the final `git show --format=fuller --stat HEAD` unnecessarily printed Git author/committer identity, contrary to the requested no-user-output boundary. No identity is copied into this record. Subsequent checks use only hashes, file statistics and working-tree state; this disclosure does not change the R1a/R1b code verdict.

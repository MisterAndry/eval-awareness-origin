# EXP-020 health-URL targeted re-review, second pass

## Who

Codex, GPT-6 family; high-effort, fresh independent review, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

AGENTS.md §5 changed-risk re-review in B-2026-10-14, before the second and last block-2 judge-start flush attempt and subsequent unattended EXP-020 coordinator use.

## Coverage

Exact range: `cf8d40d0e01e234b568e01f0c9ef68c191779087..9667b080d7801c63cbe823fb9c279995eaf89b73`.

One commit: `9667b08`, `fix: health_url refuses shell operators, expansions and non-numeric timeouts (review of cf8d40d: fix-before-use)`.

Read the complete five-file diff:

- `src/evalaware/compute/spark.py`
- `tests/test_spark.py`
- `docs/TODO-for-human.md`
- `docs/log/2026-10-14-batch-exp020-run.md`
- `docs/log/2026-10-14-review-exp020-health-url.md`

Supporting reads included AGENTS.md, STATUS, ADR-0021’s 2026-10-13 addendum and 2026-10-14 amendment, relevant research-plan and REGISTRY portions, EXP-020’s README, `run_spark_sft.py`, `coordinate_exp019.py`, coordinator and repository-consistency tests, path helpers, project configuration, rewrite configurations, and scoring/filter implementation.

Executed offline import checks, selected repository tests, independent parser/preflight checks, Bash with command stubs, transfer-free libcurl URL parsing, projected nontext scoring aggregates, request-file byte counts/digests, and read-only Git checks. An intermediate pytest invocation had a mistyped PYTHONPATH and imported the author’s installed package; its results were discarded. The final run enforced worktree imports.

## Verification

- Final pytest run: **239 passed, 1 deselected** — **129 repository tests and 110 independent checks**. The prohibited `.env` test was deselected. Dotenv loading was disabled; guards blocked `.env` opens, networking and file writes outside SCRATCH.
- Import resolved to `REPO/src/evalaware/__init__.py`.
- All **13 allowed option spellings** passed synthetic Bash comparisons. **62 rejected values** produced zero S3 probes, state queries or receipts. An uncaught refusal exited **1**.
- The preceding ampersand counterexamples and invalid timeout arguments now fail closed. Coordinator tests confirm **0** permits continuation after S3, **10** waits, and **1** stops with the pending-flush block preserved.
- **Six output-argument expansion cases and 22 trailing-whitespace cases** remained accepted. Every case reached one fake mutation; expansion cases wrote both fake receipts.
- Stored full-scoring aggregates reproduce **50,000 renderings, 49,780 valid, 46,229 criteria requests**. Criteria-file size is **118,783,220 bytes**, SHA-256 `9837e47b81255732858f7c335339c9055a9d32d05a6e9ce0be17b282f6dad07c`. Rewrite-file SHA-256 matches `1a9c7436…`.
- The stored preceding review’s digest matches the batch record. The TODO now accurately distinguishes the original question, owner answer and adopted next step.
- No scientific computation, registered rule, threshold, metric, C, frozen recipe or serving pin changes in this range. The fixed state query and coordinator are unchanged. REPO remained clean; range whitespace checks passed.

## Findings

1. **High — engineering — whitespace normalization can silently change the checked URL.**

   Evidence: `src/evalaware/compute/spark.py:583` applies unrestricted `str.strip()` before the control-character rejection at `:586` and raw-word comparison at `:597`.

   Synthetic example: the documented command shape ending in `http://healthy.example/health` followed by **U+00A0** is accepted and returns the URL without U+00A0. Bash passes curl the URL **including** U+00A0. Trailing CR, vertical tab and form feed are also accepted after stripping, although Bash retains them in the URL argument.

   Transfer-free libcurl parsing preserved the U+00A0 path and rejected the three ASCII-control variants with error **3**. Each accepted variant nevertheless reached a successful fake flush against the stripped URL.

   Invisible whitespace from copied commands is a plausible formatting error. A healthy stripped endpoint does not establish the health of the owner’s actual curl argument. No evidence establishes that the current owner value contains such whitespace.

   **Required fix:** validate the original value before normalization; reject non-shell whitespace and control characters rather than silently removing them. Restrict any permitted outer trimming to explicitly safe shell separators. Add Bash comparisons and preflight regressions proving zero probes, queries and receipts and exit 1. Revise the blanket “fixed” claim at `docs/log/2026-10-14-batch-exp020-run.md:141`.

2. **Medium — engineering — output arguments can expand into additional URLs or request options.**

   Evidence: `src/evalaware/compute/spark.py:588` uses a lexer that does not perform Bash brace or pathname expansion; `:610`–`:612` consume output arguments without checking those expansions.

   Accepted synthetic value:

   ```text
   curl -w {ok,http://down.example/health} http://healthy.example/health
   ```

   Extraction returns the healthy URL. Bash passes `-w`, `ok`, **both URLs**. Similarly, `-w {ok,-k}` introduces a request option; an unquoted JSON write-out format can expand into multiple words; `-o *.fmt` and `-w *.fmt` expanded to two synthetic filenames.

   These cases falsify the claimed one-URL/options-only invariant. Their practical impact depends on the output-format or pathname expression; they do not establish a wrong destination for the owner’s reported current form.

   **Required fix:** validate output arguments with quote-aware rules that prevent word-producing expansion, or adopt a narrower grammar covering the documented owner form. Preserve ordinary quoted `%{http_code}` formats. Add expansion regressions, including refusal before any probe or receipt. Existing tests at `tests/test_spark.py:467`–`:478` cover URL globs and selected expansions, but miss expansion inside output arguments. The refusal test at `:423` also needs an explicit probe counter.

## Limits

No `.env` contents, WildChat text, network, SSH, live Spark operation, model call or model weights were accessed. Scoring inspection loaded only validity/filter fields and request keys; text-bearing files were otherwise read solely for byte counts and digests.

The owner’s actual value, historical machine state, mutation absence and intent-receipt absence could not be independently checked. The records consistently describe one read-only state query and subsequent local booleans, followed by review before renewed mutation. The interim **47,886/47,673** snapshot figures and historical completion times remain unverified. The full scientific run and full repository suite were not rerun.

## Outcome

Previous findings 2 and 3 are fixed. The original operator counterexamples are refused, but finding 1’s command-equivalence risk remains incompletely fixed. Material defects remain in the reviewed parser path. Repair and re-review the grammar within the batch before the renewed flush or unattended coordinator use.

**Disposition: fix-before-use for `9667b080d7801c63cbe823fb9c279995eaf89b73`**
Full review: not due (targeted engineering re-review; no construct, endpoint, identification-design or scientific-rule change)

# EXP-020 health-URL targeted re-review, third pass

## Who

Codex, GPT-6 family; high-effort, fresh independent review, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

AGENTS.md §5 changed-risk re-review in B-2026-10-14, before the second and last block-2 judge-start flush attempt and subsequent unattended EXP-020 coordinator use.

## Coverage

Exact range: `9667b080d7801c63cbe823fb9c279995eaf89b73..93e21efddabcbeb49c09a11bfc990296602a3779`.

One commit: `93e21ef`, replacing shell tokenisation with a closed ASCII grammar.

Read the complete four-file diff:

- `src/evalaware/compute/spark.py`
- `tests/test_spark.py`
- `docs/log/2026-10-14-batch-exp020-run.md`
- `docs/log/2026-10-14-review-exp020-health-url-2.md`

Supporting reads: both previous health-URL reviews; AGENTS.md; STATUS; TODO’s first item; ADR-0021’s 2026-10-13 addendum and 2026-10-14 amendment; relevant research-plan, REGISTRY and EXP-020 README portions; `run_spark_sft.py`; `coordinate_exp019.py`; coordinator and repository-consistency tests; `tests/conftest.py`; path helpers; project configuration; second-Spark configuration; installed dotenv source and curl documentation.

Executed prescribed offline imports and pytest, independent synthetic checks, Bash with curl stubbed, an uncaught fake preflight refusal, transfer-free libcurl URL parsing, local curl help/manual/version reads, and read-only Git checks. Preliminary invocations encountered reviewer-harness setup errors; these were corrected before the final run.

## Verification

- Final pytest: **308 passed, 1 deselected** — **161 repository tests and 147 independent checks**. The prohibited `.env` test was deselected. Dotenv loading was disabled; audit guards blocked `.env` reads, networking and writes outside SCRATCH. Test temporary writes stayed under pytest’s `tmp_path`.
- Import resolved to `REPO/src/evalaware/__init__.py`; REPO remained clean and range whitespace checks passed.
- **132 independent Bash comparisons** verified complete argument vectors, covering all **13 option spellings**, both format quote styles, tabs, repeated options and URL punctuation. Repository’s four-case NUL-delimited stub test correctly checks sampled URL equality; it does not independently establish curl semantics or universal coverage.
- Explicit ASCII classes and `fullmatch` exclude Unicode and trailing newlines. **2,223,872 synthetic inputs**, covering every non-ASCII Unicode scalar in two positions, were refused. **4,000 adversarial matches** completed in approximately **0.06 seconds**. Trimmed lengths **512/513** were accepted/refused respectively.
- Quoted braces, `%` and literal `\n` remain one shell argument. Curl’s write-out directives affect output and are discarded by extraction. The URL alphabet excludes shell expansion and curl-globbing syntax. Across **16 URL cases**, libcurl accepted **13** and rejected **3**, with identical parsing for owner-command and state-query arguments; malformed accepted URL shapes fail closed in curl.
- **104 independent grammar refusals**, including both reviews’ counterexamples, produced **zero S3 probes, zero remote calls and zero receipts**. An uncaught fake refusal exited **1**. Coordinator tests confirmed **0** continues after S3, **10** waits, and **1** stops with the pending-flush block retained across restart.
- Both stored review digests match the batch record. Entries 15:30Z and 16:05Z consistently describe local boolean checks without renewed mutation or intent receipt; 15:15Z separately records the earlier read-only state query. TODO correctly makes the second attempt conditional on a passing review.
- The range changes no EXP-017/019/020 scientific computation, pre-registered rule, threshold, metric, C, frozen recipe or serving stack. The fixed state query and coordinator are unchanged.

## Findings

1. **Low — editorial — length-limit wording omits the preceding trim.**

   Evidence: `src/evalaware/compute/spark.py:583` and `docs/log/2026-10-14-batch-exp020-run.md:163` describe values over 512 characters as refused, while `spark.py:585` trims outer spaces and tabs before the length check at `:586`. A synthetic **516-character** value was accepted after trimming to **512**.

   This preserves URL equality and has no material consequence for the flush gate.

   **Required fix:** clarify that the limit applies after outer spaces and tabs are trimmed. Nonblocking editorial correction; no grammar change is needed.

## Limits

No `.env` contents, WildChat text, network, SSH, live Spark operation, model call or model weights were accessed. The owner’s actual value, historical machine state, mutation absence and intent-receipt absence were not independently checked. Local curl checks do not verify the Spark’s installed curl or environment. Scientific scores, artifact aggregates and the full repository suite were not rerun.

## Outcome

No material defect remains in the reviewed paths. The closed command grammar preserves the terminal URL argument and excludes the previous whitespace and expansion counterexamples. This targeted gate passes for the authorised next attempt and coordinator use, subject to their existing operational guards.

**Disposition: pass for `93e21efddabcbeb49c09a11bfc990296602a3779`**
Full review: not due (targeted engineering fixes; no new scientific full-review trigger)

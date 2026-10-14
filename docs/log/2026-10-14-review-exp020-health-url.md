# EXP-020 health-URL targeted re-review

## Who

Codex, GPT-6 family; high-effort, fresh independent review, cross-family from author Claude Code Opus 5.5. Date: 2026-10-14.

## Gate

AGENTS.md §5 changed-risk re-review in B-2026-10-14, before the second and last judge-start flush attempt and subsequent EXP-020 coordinator use. The preceding flush-parser gate passed at `996e658`.

## Coverage

Exact range: `5773464081c56097d831cbe378ab08d6f5c49b82..cf8d40d0e01e234b568e01f0c9ef68c191779087`.

One commit: `cf8d40d`, health-URL extraction and owner-answer recording.

Read the complete seven-file diff and relevant surrounding code:

- `src/evalaware/compute/spark.py`
- `scripts/run_spark_sft.py`
- `tests/test_spark.py`
- `configs/compute/dgx-spark-b.yaml`
- `docs/STATUS.md`
- `docs/TODO-for-human.md`
- `docs/log/2026-10-14-batch-exp020-run.md`, including 13:05Z, 13:20Z and 15:15Z.

Supporting reads: AGENTS.md; ADR-0021’s 2026-10-13 addendum and 2026-10-14 amendment; the preceding review; relevant portions of `coordinate_exp019.py`, coordinator tests, path helpers, repository-consistency tests, project configuration, research plan, REGISTRY, ADR-0025 and EXP-020’s README.

Executed the prescribed offline import check, selected pytest tests, independent synthetic checks, Bash with command stubs, libcurl’s transfer-free URL parser, local curl help/version reads, and read-only Git checks.

## Verification

- Final pytest run: **132 passed, 116 deselected**: **67 repository tests and 65 independent checks**. The prohibited `.env` test was deselected; dotenv loading was disabled and `.env` opens and network connections were guarded.
- Import resolved to `REPO/src/evalaware/__init__.py`.
- Checked all **13 allowed option spellings**, **22 rejected option forms**, **7 missing-argument cases**, and **9 excluded URL-character cases**.
- Four recognised invalid preflight values produced **zero S3 probes, zero state queries and zero receipts**. An uncaught fake preflight reproduced process **exit 1**.
- The owner’s documented command shape extracts its terminal URL. Stub execution confirmed the fixed state query receives **one intact, quoted URL**, including quoted query ampersands. URL-looking `-o`/`-w` arguments were neither queried nor interpreted.
- Existing coordinator checks confirmed exit **0** continues through S3, **10** waits, and **1** stops with `flush_pending` retained across restart.
- The counterexamples below remain accepted; fake flushes reached the mutation path.
- The range changes no EXP-017/019/020 scientific computation, registered rule, threshold, metric, C, frozen recipe or serving pin. REPO remained clean; range whitespace checks passed.

## Findings

1. **High — engineering — accepted command syntax can change the server being checked.**

   Evidence: `src/evalaware/compute/spark.py:560` admits `&`; `:580` uses `shlex.split`, which does not separate shell operators; `:583` then accepts the resulting terminal token.

   Reproduced with this synthetic value:

   ```text
   curl -sS -o /dev/null -w '%{http_code}' http://first.example&tag@second.example/health
   ```

   Bash with a curl stub passed **`http://first.example`** to the owner’s curl. Extraction instead returned the entire terminal token; libcurl’s URL parser confirmed its host is **`second.example`**. The fixed state script safely quotes that extracted URL, but therefore checks a different server. With synthetic healthy state, the fake flush returned **0** and reached **one mutation call**.

   This can falsely permit a flush when the extracted destination is healthy but the owner’s command destination is not. An unquoted ampersand in a URL is a command-formatting error; the defect requires no coordinator-file tampering or storage failure. No evidence establishes that the owner’s current value contains it.

   **Required fix:** reject unquoted shell operators in command-form input while preserving correctly quoted URL characters. Add host-mismatch and ordinary unquoted-query-ampersand regressions, including refusal before any query or receipt. Correct the “no shell … characters” comment. Existing tests at `tests/test_spark.py:427` cover semicolons but miss this case.

2. **Low — engineering — timeout argument presence is validated, but validity is not.**

   Evidence: `src/evalaware/compute/spark.py:587` consumes any following token for an argument-taking option. Reproduced acceptance of `--max-time 15s`, `--connect-timeout http://decoy/`, and `-m -H`. The local curl manual specifies numeric seconds for these options. Two such values also reached successful fake flushes.

   This does not independently demonstrate a wrong destination, but contradicts treating accepted input as a usable curl check.

   **Required fix:** accept a conservative valid numeric subset for timeout arguments and test rejection before queries. Continue treating `-o`/`-w` arguments as uninterpreted values.

3. **Low — editorial — the closed TODO retains a superseded required action.**

   Evidence: `docs/TODO-for-human.md:5` records that `.env` stays and option 2 was chosen, while `:7` still says conversion to a bare URL is required “in any case”; `:10` still conditions the attempt on that conversion.

   **Required fix:** mark those instructions as historical or rewrite them around the adopted URL-extraction path.

## Limits

No `.env` contents, WildChat text, network, SSH, live Spark operation, model call or model weights were accessed. Historical state readings and receipt absence were not independently verified on the machine.

The batch records consistently report one read-only state query, no renewed flush mutation and no new intent receipt before this review. The owner’s actual command was not inspected; its reported simple shape passes. Scientific scores and the full test suite were not rerun.

## Outcome

A material command-parsing defect remains. Fix it within the batch and re-review the changed grammar before either renewed flush use or unattended coordinator use. The owner answer and next-attempt limits are recorded consistently apart from the stale TODO instructions.

**Disposition: fix-before-use for `cf8d40d0e01e234b568e01f0c9ef68c191779087`**
Full review: not due (targeted engineering change; no construct, endpoint, identification-design or scientific-rule change)

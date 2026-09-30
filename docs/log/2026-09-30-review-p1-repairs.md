# 2026-09-30: targeted re-review of P1 final-plan repairs

**Who:** Codex (gpt-6-astra), independent reviewer from a different model family than the Claude Code / Opus 5.5 author; `$review-step`, fresh coordinator launch under ADR-0023 W1. No subagents or personal project memory used as evidence.
**Scope:** targeted design/pre-registration and numerical-integration re-review, base `42b081b0958a9a7b1f20bf3c71e84ebb4c4d34db`, reviewed head `a21e81bc5b7449a5f35debb3b74439ee26c4c299`; repair code `fc338b6140f8ef1fa93345df2c2431b7ff93830c`. Initial working tree clean. The [earlier review](2026-09-30-review-p1-final-plan.md) covers `db3b256..673a331`; this record rechecks only its changed F1–F5 risks, not unchanged coverage or every intervening artifact.

## What was done

- Read STATUS first, AGENTS, the local review skill, every batch handoff, the earlier findings, datasets §5.2.2 and its rubric reference, the relevant research-plan stage and ADR-0023. Inspected the two repair commits, their stage consumers and the new tests.
- Reproduced the bulk-frame count and sizing pre-flight with package functions; reproduced the saved v1 report with only its output redirected to scratch. Independently exercised frame/config boundaries, changed-chunk refusal, interrupted-attempt limits and an invalid-reply disclosure case on invented inputs. The mandatory test suite exercises the new synthetic final integration.
- Verified `claude --help` and `claude --version` locally, without a model call, and the official CLI flag documentation. The worker's empirical canary/debug-log check is recorded evidence, not an experiment rerun by this reviewer.
- No Spark request, reader-script execution, Claude/Codex model call, final-directory stage/write, final-rank item access, item relabelling or private item-text display. No code, config, threshold, Result or manifest was edited. Python used `uv run --offline`; scratch is `/tmp/p1-repairs-review-ruzOZr`. Actual order reads were predicate-limited to ranks below 100 for v1 reproduction, or to ranks 500–85,999 with only `id` and `pilot_rank` columns for the bulk count. The eligibility table contains tags/ids, not prompt/response text.
- Exclusions remain: trainer/EXP-015, A1 implementation, `sft_selection`, detached client, `seed_mean_contrast`, adapter extraction and ADR-0024. Running their tests confers no scientific review coverage.

## Why

The final consumes fresh data once. Its reader must retain the first valid read without exposing item text through retry diagnostics. The owner must separately decide whether to proceed with the frozen candidate after its development heuristic failed.

## Outcome

**Disposition: fix-before-use for `a21e81b`, repairs only.** F1 and F5 are closed; F2 follows the required owner route; F3 is supported for the checked installation with the explicit coverage limit below. F4's durable attempt/freeze repair works on the checked paths, but R1 remains required before the final. The documentation clarifications R2 below are fixed in this review commit. No scientific rule or owner choice changed.

**Full review: not due (targeted repair re-review at the same P1 data-validation gate; no new endpoint, identification design or Stage transition).** The combined full readiness/design review remains due at the first Stage 2 pre-registration.

### Findings, ranked by consequence

**R1 — Medium, F4 incomplete: invalid-reader diagnostics can print item text. Required before final.**

At the reviewed head, `blind_reader.read_chunk` (`src/evalaware/data/blind_reader.py:191–198`) copies the validator exception string into the result's `reason`, saves it to the result ledger and returns it. `scripts/run_blind_reader.py:48` prints that entire result. `sft_rewrite.reader_labels:636–638` includes the model-supplied duplicate `item` value in its exception before checking membership in the allowed ids. The schema permits any string in `item`, so schema-constrained output does not prevent this path.

Reproduction: a fake reader returned two otherwise schema-valid labels whose repeated `item` string was copied from a synthetic item's text. `read_chunk` returned `outcome=invalid`, but that text occurred in both `reason` and the `.result.json` record; the exact `json.dumps(result)` printed by the CLI contains it. No real item or model was involved, and the forbidden CLI was not executed. This can expose text to the coordinator before labels are frozen, contrary to the aggregate-only diagnostic promise. It is not evidence that any final data has already leaked.

Worker repair: emit fixed, non-content-bearing reason codes/messages on this path; keep untrusted diagnostics in the local raw-attempt evidence. Do not interpolate unchecked model-returned ids or exception values into printable results. Add a fake-reader regression using copied synthetic text (including a duplicate foreign id) and assert that the returned/printed aggregate and result metadata contain none of it while the raw evidence remains and the retry cap still holds. Commit and re-review this changed risk; no model call is needed.

**R2 — Low, numerical wording clarified in this review; no remaining action before final.**

The new sizing prose rounded the share boundary to .41/.78 without showing the actual attainable boundary on A=100. Production functions give continuous minima .4112321299/.7824663906, so .41/.78 still fail and the first passing shares are **42/100 and 79/100**. The underlying rule/code was correct. Datasets §5.2.2 now gives these discrete cutoffs and identifies the numbers as deterministic pre-flight calculations.

The owner item's .997/.937/.593 were labelled probabilities that the final passes. They are the precision component's probabilities conditional on A=100; they do not combine acceptance, swaps, sizing and D8. `operating_characteristics` reproduces .9967839649/.9369104094/.5926282257 at assumed true error rates .03/.05/.08. The TODO now states this conditional scope. These are model-based planning quantities, not empirical final success estimates; the recommendation and options are unchanged.

### F1 — bulk-frame sizing and historical reproduction

`stop.sizing.available={start:500, stop:86000}` and `sizing_population` use the half-open rank window of the bulk plan, applying the same pinned response-language eligibility as rewriting. On saved metadata, 85,500 unique frame rows yield **81,015 eligible originals**. The table digest is verified inside `eligibility`. No ranks 100–499 were loaded for this recount. The production consumer now records `sizing_population` and `bulk_first_block`; it no longer compares final yield with the whole pool. This reviews the declared bulk population and sizing contract, not the excluded future bulk/selection implementation.

The 19,198 target, one-sided 95% CP lower-bound formula, precision/swap levels and length rule (including 39 template tokens) are unchanged by these repairs. Config validation rejects overlapping/out-of-frame/empty availability windows and absent or nonpositive block multiples. Synthetic boundary checks include/exclude the two frame endpoints correctly and apply eligibility within that window.

| Assumed accepted / sent | Length share | CP acceptance lower | Originals needed | Fits 81,015? |
|---|---|---|---|---|
| 179 / 286 | 1 | .5762401462 | 33,316 | yes |
| 100 / 286 | 1 | .3028481037 | 63,392 | yes |
| 100 / 286 | .5 | .3028481037 | 126,784 | no |
| 80 / 286 | 1 | .2361714143 | 81,289 | no |
| 81 / 286 | 1 | .2394762392 | 80,167 | yes |

These are deterministic pre-flight inputs under the final config, not observed final outcomes; there are no training seeds. At 100/286 and share .5 the old whole-pool bound still passes, which confirms the repair catches the original counterexample. `bulk_first_block` maps 33,316→34,000; 80,500→81,000; 81,010 and 81,015→81,015; 81,016→None. Thus rounding cannot enlarge the available population, and a too-large requirement is not hidden by capping. The textual extension rule stops at the same frame end.

Without `available`, v1 keeps the historical whole-pool calculation. Re-running production `report()` on v1 reproduces **every saved field**, adding only the already documented `set_a=47`. The saved file SHA-256 remains `f982b004a59bce6a98d1fe82b8417636f30a11f69bbc052d43aed3370dd6ba41`; the decision remains precision failure. The read-only path override redirects only `report.json` to scratch. The unchanged development reports and other pre-flight components were not repeated.

### F2 — adjudication and owner packet

The worker now makes Boolean rubric decisions: the borderline case fails `details_kept` while `response_fits` remains true; the other case fails `nothing_changed_or_added` and `response_fits`. The aggregate rationales explain the essential constraint and context change, and explicitly classify one as a v1 class and the other as new. This satisfies the requested record under the unchanged conjunction of criteria; it does not substitute response fit for detail retention. This reviewer assessed that record, without reopening or relabelling either item.

The resulting two wrong accepted pairs of 57 fail both the at-most-one target and the no-v1-class target. The record follows the pre-set stop and asks the owner; it does not retroactively make the heuristic clear-errors-only. The TODO offers (1) one unchanged final, (2) another candidate explicitly beyond the request envelope, and (3) return to design, with effects and a recommendation. Its development interval reproduces with `cp_interval(2,57)`: two-sided 95% [.0042778949, .1210706632], no training seeds, spent `sft-rewrite-v4`/`response-language-v1` data. This interval is descriptive after selection, not an independent error-rate guarantee. With R2's precision-only clarification and the updated review dependency, the packet is sufficiently neutral and complete. The reviewer does not choose an option.

### F3 — reader context, authentication and coverage limit

Local CLI **2.1.285** help confirms that `--safe-mode` disables user/project customisations while retaining ordinary authentication; `--tools ""`, `--strict-mcp-config` with no supplied servers, `--disable-slash-commands` and `--no-session-persistence` provide the documented additional restrictions. `reader_env` removes parent-session, model/provider override and other non-allowlisted variables, retaining HOME and the ordinary local-login context. Each model invocation receives an empty temporary working directory, the pinned schema and the stdin rubric/items; no resume option is supplied. Synthetic construction checks confirm these inputs and the empty directory. No authentication/billing change was made.

The official [CLI reference](https://code.claude.com/docs/en/cli-reference) (verified 2026-09-30) confirms the flag meanings but explicitly retains managed policy, including policy hooks; built-in runtime components are also outside the customisation exclusion. Datasets now states this qualification. Coverage therefore rests on source/flag inspection plus the worker's recorded same-version canary/debug check: zero custom hooks, MCP disabled, memory disabled, project canary ignored, built-in telemetry retained. User-level memory exclusion rests on the flag specification, not a reviewer canary. No private user instructions, credential values or worker debug contents were inspected; no model call, auth-route experiment or new host-policy audit was performed. This supports the intended reader context on the checked installation, not an unconditional isolation claim for arbitrary future managed installations.

### F4 — retained attempts, chunks and freeze, apart from R1

The new ledger uses exclusive creation and read-only permissions for starts, raw replies and results. Invalid/error attempts retain local evidence and consume attempts; interrupted launches retain a start record and also consume the three-attempt cap. The first valid chunk labels are created exclusively and read-only; a later invocation refuses before another reader call. No retry is authorised merely because a valid label is undesirable.

`reader_chunks` accepts an identical split and refuses changed counts or contents. The additional synthetic check changed chunk size while preserving the number of chunks; it was rejected without mutation. `freeze_labels` rejects missing/foreign/duplicate coverage, refuses replacing an existing unfrozen merged file, writes the merge and hash once, accepts an identical re-merge and refuses a changed one. `check_frozen` detects a changed merged file. The final report requires a matching freeze before label scoring; the legacy v1 path deliberately does not. Existing tests exercise invalid→valid, no reread after success, the attempt cap, changed merge and changed merged-file detection. These are application-level protections under the one-writer protocol, not protection against an operator deliberately deleting or chmod-editing all provenance. R1 is the remaining failure-output gap.

### F5 and test quality

The report partitions renderings using the same sent-role table as the actual stage consumers. The main funnel excludes panel non-calls; `panel_counts` reports validation and constructed swaps separately. The new integrated test fixes 286 main originals with 179 accepted/107 judge rejections per direction, 97 panel originals, 80 swaps, A=100 and D8 n=179. Its tiny bulk frame makes sizing fail while the other gates pass. A separate panel test includes one invalid free rendering and verifies two-valid-original rather than per-rendering denominators.

These tests check known counts, a real consumer path and independent boundary examples; they do not merely recalculate the implementation's formula. The reader tests assert observable side effects and refusal before another call. The flags test verifies command construction only, so it must not be described as empirical isolation evidence. The substantive missing regression is R1's content-bearing invalid reply. No unchanged test/scope is reapproved here.

## Checks and next handoff

Scratch evidence: `verify.py`, `summary.json`, `extra_checks.py`, `extra-summary.json`, `pilot-reproduced.json` and `claude-help.txt`; synthetic reader records stay in scratch. The numerical counterexamples and decisive source locations above are durable evidence independent of scratch retention.

Validation: **`make check` passed: ruff clean, 154 files formatted, 489 tests passed in 31.45 s.** A scratch PATH wrapper forced every Makefile `uv run` offline; test/cache outputs stayed in scratch. `git diff --check` passed and STATUS remains 45 lines. Review changes are this record, the batch handoff, STATUS and the documented clarifications in datasets/TODO; no other work was present to preserve.

Worker next: repair R1 within the batch, preserve every frozen input/rule and the candidate, add its regression test, commit and request targeted re-review of that output path. F1/F2/F3/F5 need no repetition without a new change. Independently await the owner's P1-candidate answer. A passing repair review plus answer **1** permits exactly one final; answer 2 or 3 changes the plan first. A final result still requires independent reproduction before bulk. No routine review of this review.

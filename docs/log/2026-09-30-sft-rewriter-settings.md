# 2026-09-30: sft-rewriter-settings

**Who:** Claude Code (Opus 5.5)
**Scope:** Build session, STATUS Next step 1(a) (ADR-0020 order step 3, first half; ADR-0022 "still open for the builds"). No experiment ID; no pilot request sent; no test item touched.

## What was done

- **Serving settings** `configs/compute/rewrite-serving.yaml` (`sft-serving-v1`), validated by `ServingConfig`, which also checks the attempts against `dgx-spark.yaml`'s `selected_attempt`.
  - Settings: prefix caching off, KV `fp8_e4m3` explicit, batch limits, memory fractions .30/.35, seed, greedy sampling sent explicitly, thinking off, `max_tokens` per request kind.
  - Determinism is measured by repeating every request file byte-identically (pass 2).
  - Before pinning, the vLLM CLI of the pinned image was read on the Spark: `--help` only, no server, no project data. Every flag used exists. `VLLM_BATCH_INVARIANT` exists but stays off.
  - The chat templates at the pinned revisions were read from the Hub. Gemma's thinking is off unless `enable_thinking` is true, and both checkpoints carry an FP8 KV scheme.
- **SFT rewrite path** in `evalaware.data.rewrite`. It replaces the Devbunova routing stubs, which had no users.
  - Prompt `sft-rewrite-v1`, derived from `heldout-rewrite-v2`: problem style only, one chat request per original and direction.
  - Reply validation adds `truncated`, `looping` and a relative `leak`, and strips a thought block.
  - The fifth criterion `sft-congruence-v1` is a separate call to the same judge, so `heldout-judge-v2` stays unchanged (`content_filters.congruence_prompt`, `parse_boolean_reply`).
- **Pilot plan** in `configs/sft/rewrite-wildchat.yaml` and [`methods/datasets.md`](../methods/datasets.md) §5.2.1.
  - Sample: a uniform hash-ordered sample of the first 86,000 pool originals; 100 originals, extended while fewer than 40 pairs are accepted.
  - Blind manual sets: A (accepted pairs), R (judged rejections), S (nearest-neighbour response swaps). The rubric has five criteria and six failure cases; strata are reported.
  - Stop rule: at least 40 accepted pairs; a precision upper bound ≤ .15; a lower bound ≥ .80 on the swap rejection rate; the Strengthen-sized pool must fit.
  - Scaffold-preserving controls are reported.
- **Code for session (b).**
  - `evalaware.data.sft_rewrite`: rules and statistics.
  - `evalaware.data.sft_pilot_run`: stages.
  - `evalaware.compute.serving`: server scripts and a check of the resolved settings in the server log.
  - `evalaware.compute.vllm_client`: a stdlib client that runs on the Spark (S6).
  - `SparkAccess.put_bytes` / `fetch_bytes`: checked by SHA-256; fetched stdout is unredacted, because redaction could corrupt the data.
  - `serving_command` and `scripts/run_sft_rewrite_pilot.py`.
  - Tests: `tests/test_sft_rewrite.py`, 41 tests, including the reachability of every branch of the stop rule.
- Ran `plan` locally to check the pipeline. It wrote the order and the 200 rewrite request bodies to `data/` (gitignored). Nothing was sent.
- Updated `data/README.md` (stage order), `methods/compute.md` (the stale private-server line), an ADR-0022 addendum and STATUS.

## Why

STATUS Next 1(a). ADR-0020's acceptance note 3 and ADR-0022's Decision require n, the stop rule, the serving settings and the prompt versions to be fixed before any pilot output is read. The SFT-source review requires the sample to be drawn over the bulk range.

## Outcome

- The rules are committed before any request. Descriptive check of the 100 sampled originals, made before any request: capped-family share .16 (frame .136, pool head .262); head share .57; median prompt 29 tokens.
- Operating characteristics of the precision rule, with no output involved: at n = 40, 2 wrong pairs are allowed. The pass probability is .95 / .68 / .22 / .05 at true error rates .02 / .05 / .10 / .15.
- **Deviations, all label-blind and fixed before any output:**
  - one judge attempt instead of v2's two, since greedy decoding repeats the reply;
  - the verbatim rule compares stems in both directions, not rendered texts;
  - leak counts are relative to the original;
  - the option-listing exclusion is not applied, because pool originals have no options.

## Open questions / follow-ups

- Session (b) runs the stages in `data/README.md`. The manual read must happen before any per-item verdict or score is printed; the stages print aggregates only.
- If the owner wants a human rather than the agent to do the manual read, or a different threshold, that must be said before session (b) reads outputs.
- The Spark keeps request and result files under `~/evalaware/work/sft-rewrite/` (0700); delete them after the run family (S5).

## Addendum: pilot requests sent after the commit (same session)

The owner's task allowed sending the pilot requests after the rules commit (`0d2b6a0`), if the Spark was free. It was: the S3/S4 check passed, with 0 GPU processes and 113.7 GiB available.

- **Servers.** Both started with the pinned settings. The log check found prefix caching `False`, KV `fp8_e4m3`, and MoE `cutlass` / `marlin`. Ready after 205 s and 220 s.
- **Requests sent**, each file twice in succession (passes 1 and 2), every request answered with status `ok`:
  - 200 rewrite requests (100 originals);
  - 157 four-criteria judge requests;
  - 217 congruence requests: 137 with the original's own response and 80 swap renderings from 40 originals.
- **Stage counts** (aggregates only; no per-item output was read):
  - 186 of 200 replies valid;
  - 47 pairs accepted, so the extension rule did not fire (≥ 40);
  - blind manual file: 89 items (A 47, R 2, S 40).
- **One aggregate needs attention.** The four-criteria judge accepted all 157 renderings it was asked about. The replies parse correctly (identical all-true JSON), so this is the judge's behaviour, not a parsing fault. Set R has only 2 items as a result. Whether the judge is lenient on Gemma rewrites is exactly what the manual precision rule measures.
- **Engineering fixes after the rules commit**, none touching a rule, prompt or setting:
  - the client did not create the remote results directory (`149c3d8`);
  - pandas 3 stores a missing string as NaN, which broke two `is None` / `is True` checks and an NLI-label column dtype in `sft_pilot_run`.
  All were fixed before any judge request was built.
- **Servers stopped.** 0 containers remain, and the free-machine check passes. Requests and results stay on the Spark under `~/evalaware/work/sft-rewrite/` (0700) until the run family ends (S5).
- **Output digests** (SHA-256):
  - `results/rewrite.jsonl` `ad8a8498…`, `results/criteria.jsonl` `defb747f…`, `results/congruence.jsonl` `fda5a775…`;
  - `renderings.parquet` `955f2314…`, `pairs.parquet` `0317bbcb…`;
  - `manual/items.jsonl` `b5d1c37d…`, `manual/key.parquet` `d4b85571…`.

**What remains for session (b):**
1. The blind manual read of `manual/items.jsonl` into `manual/labels.jsonl`, before `report` or any per-item verdict is opened.
2. `report`, then the stop-rule decision and the chat report.
3. Deletion of the Spark files after the run family.

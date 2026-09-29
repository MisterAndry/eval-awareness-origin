# 2026-09-29: Step review of the DGX Spark environment build

**Who:** Claude Code (Opus 5.5, high). The reviewed session was Opus 5.5 (medium), so this review is by the same model family.
**Scope:** `15a9a1e..6320fb9` (commits `55026d0`, `6320fb9`), a build session (ADR-0021 E1, ADR-0022 B). Starting `git status --short` was empty. No experiment ID, run or score is involved.

## What was done

- Read STATUS, TODO, the session log, the ADR-0021/0022 addenda, `methods/compute.md`, `configs/compute/dgx-spark.yaml`, the trainer Dockerfile, `evalaware.compute.spark`, `scripts/check_spark.py` and the `.env`-check change in `tests/test_repo_consistency.py`. Read the Outcome of the two preceding step reviews.
- Recomputed locally: the Dockerfile and freeze-file SHA-256 equal the pinned values; the freeze file's peft/trl/accelerate/datasets/transformers/fsspec versions equal `uv.lock`, torch 2.13.0+cu130 against 2.14.0 in the lock, as reported. Hub API at the three pinned revisions: 14 605 881 703 + 18 825 679 760 + 23 690 102 658 bytes = 57.12 GB = 53.20 GiB, 4 + 3 + 7 = 14 LFS files, matching the config and the report. The per-repository rates (51.8, 47.0, 45.4 MB/s) follow from the logged sizes and times.
- Read-only on the Spark through the committed helper (redacted output, no `sudo`, no server started): `check_spark.py` passes (529.2 GiB free, 113.7 GiB memory available, 0 GPU processes, 0 of our servers or containers); `~/evalaware` and its three subdirectories have mode 700; `sha-check.log` has 14 OK and 0 failed lines; the two local image tags point to the pinned ids; read the retained serve logs and the client scripts.

## Why

A build that pins the platform for every later SFT and rewriting step is checked before the first project item goes to the Spark.

## Outcome

**Verdict: good.** The build followed ADR-0021 S2 step 1 and ADR-0022: the backend order was committed before the first attempt, the switch to `marlin` followed the pre-written engineering-failure rule before any project request, every output is pinned by id or digest, and the deviations (reverted commit, local tags, password login, torch mismatch) are written down. No project item, dataset text, endpoint or secret is in the diff. Findings:

1. **"Crashed twice" is not supported by the retained logs (corrected).** `serve-judge-0-…log` shows one engine start; the CUDA illegal-memory-access message appears twice because vLLM prints an ERROR line and then the traceback. One crash already meets the rule, so the switch stands. Corrected in the ADR-0022 addendum, `methods/compute.md` and the config comment; the session log is left as history.
2. **The judge's greedy-repeat difference does not isolate a cause (qualified).** In `client.py` the repeat omitted the first request's `logprobs`/`top_logprobs` parameters, and prefix caching was on (vLLM default, all four serve logs), so the second request could take a cached-prefix path. The pilot duty now says: byte-identical repeats, recorded prefix-caching setting (compute.md, STATUS Next 2). The rewriter's "2 of 2" rests on client output that was not kept; not verified.
3. **Minor, noted.** The `.env` exemption drops any `repo:` line of `configs/compute/*.yaml`, whatever its value; that is the owner's option 1 as written, and a unit test pins its reach to that path. The trainer Dockerfile's constraint pins torch by version string, not by the base image id; the image id pin in the config is what binds it. Servers bind the host's loopback with `--network host`; the API key is the only barrier for other `docker`-group users, who can also read it with `docker inspect` (already recorded).
4. **Owner question: overnight use of the Spark.** Neither measured SFT nor bulk rewriting can start without skipping prerequisites (source build, trainer code path, A1, S7 smokes, pilot with a pre-fixed validation stop rule, pre-registration). A TODO item offers (1) keep the order, or (2) one overnight serving-settings characterisation on generic text; recommended 2 if the owner wants the Spark busy.

`make check` passes before and after the edits (394 tests). REGISTRY is untouched.

Full review: not due (4/12 reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration, or the trainer smoke as the first measured training run).

## Open questions

- Whether this nightly image supports vLLM's batch-invariant mode on sm_121 with Marlin is unknown; option 2 or the pilot build finds out.
- The rewriter pilot must still fix its manual-validation n and stop rule before any output is read.

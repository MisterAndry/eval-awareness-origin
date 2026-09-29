# 2026-09-29: DGX Spark environment build

**Who:** Claude Code (Opus 5.5, medium).
**Scope:** Build session, STATUS Next step 1 (ADR-0021 E1, ADR-0022 B). No experiment ID touched; no project item sent to the Spark; no `sudo`; no rewriter pilot.

## What was done

- **Access.** Wrote `evalaware.compute.spark`. It runs password SSH through `SSH_ASKPASS` from the `.env` keys, and redacts every `.env` value plus the host, port and user from its output. It also holds the S3/S4 probe and checks, and the `docker run … vllm serve` builder. Added `scripts/check_spark.py` and `configs/compute/dgx-spark.yaml` (`SparkConfig` in `utils/config.py`, strict validation), with tests in `tests/test_spark.py`. Key-only SSH (`BatchMode`) is refused by the host; password login works.
- **Fallback order before the first attempt.** The rewriter and judge backend order was committed in `55026d0` before any server started (ADR-0022 reviewer note). The first commit attempt had failed `make check`, because `HELDOUT_JUDGE_MODEL` equals the judge's public repository id. It was undone locally before any further commit; there is no remote. The owner chose a narrow exception (TODO item, ADR-0022 addendum, AGENTS.md §9, `_allowed_pin_text`). The undone commit object may remain in the local reflog until `git gc`; it holds only that public id.
- **Images.** The serving image is pinned by image id and registry digest. It has a local tag `evalaware/vllm-serve:pinned`, because BuildKit cannot resolve a bare id. The trainer image was built from it (`configs/compute/trainer.Dockerfile`), tagged `evalaware/trainer:env-build`, and pinned by id; its pip freeze is `configs/compute/trainer-freeze.txt`, checked by hash. Pip replaced `fsspec` 2026.7.0 with 2026.6.0 in the trainer image only.
- **Weights.** Downloaded the three pinned repositories by revision into `~/evalaware/hf` (mode 0700; S4 check: 529 GiB would stay free). Their bytes and all 14 LFS SHA-256 values match the Hub.
- **GPU.** Matmul checks ran from both images, and a tiny random-model LoRA step from the trainer image.
- **Serving.** Generic prompts went to both models, following the committed order. Both servers ran at once under a concurrent load of 16 requests. Checked the chat-template renderings for thought tags. Stopped every server; the S3 check afterwards was clean (0 GPU processes, 0 of our containers, 113.6 GiB available).

## Why

STATUS Next step 1: ADR-0021's environment build is the first Spark session. No project item may go to the Spark before the pinned stack serves generic prompts.

## Outcome

All measured values and the pinned stack are in [`methods/compute.md`](../methods/compute.md#spark-environment-build-of-2026-09-29-measured-engineering-checks-only). In short:
- **Rewriter:** NVFP4 Gemma with `cutlass`, first attempt.
- **Judge:** Qwen NVFP4-Fast with `marlin`, the second attempt. `flashinfer_b12x`, the Unsloth card's Spark backend, crashed twice with a CUDA illegal memory access (ADR-0022 addendum).
- **Both at once:** yes, at memory fractions 0.30 and 0.35, with 31 GiB left available.
- **Download:** ≈ 47 MB/s, 53.2 GiB in 20 min.
- **Trainer image:** derived from the serving image, provisional until the S7 parity smoke (ADR-0021 addendum).

Nothing here is a scientific number. Serving throughput is unmeasured (S9, pilot).

On the Spark, under `~/evalaware` (0700): `hf/` (weights), `secrets/` (0600 connection and key files of the last servers), and `work/` (download times, hash log, serve logs, client scripts; no project data).

## Open questions / follow-ups

- **Pilot build.** Pin determinism settings, because the judge's greedy repeats differed in 2 of 2 while the rewriter's matched. Candidates: prefix caching off, vLLM's batch-invariant mode; measure repeat agreement before any output is read. Also pin KV dtype (vLLM chose fp8_e4m3 from both checkpoints), memory fractions, `max_num_seqs`, `max_tokens`, the manual-validation n and the stop rule.
- The image's `b12x_loader` plugin fails to import at every start. It is harmless for the pinned backends, but a later rebuild of the image should not be assumed to fix `flashinfer_b12x`.
- The shared host keeps our two local tags; other `docker`-group users can read container environments, including the server API key.

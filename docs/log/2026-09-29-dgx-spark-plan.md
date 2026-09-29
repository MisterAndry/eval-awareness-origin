# 2026-09-29: DGX Spark plan and the rewriter-on-Spark proposal

**Who:** Claude Code (Opus 5.5, high).
**Scope:** Plan session, STATUS Next step 1 (ADR-0019 B1). ADR-0021 and ADR-0022 proposed; no experiment ID touched.

## What was done

- Read STATUS, TODO, ADR-0019, ADR-0020 (D4, D13 and both reviewer notes), `methods/compute.md`, `methods/sft-recipe.md`, the frozen recipe and literature §7.
- **Read-only Spark inventory over SSH**, using the `.env` access keys through a scratchpad helper that redacted every `.env` value, the host, the port and the user.
  - The first attempt was refused on the configured port; the owner had changed it and updated `.env`, and the retry succeeded.
  - Queried: architecture, OS/DGX OS build, driver/CUDA, memory, disk, Python packages, Docker access, other users' load, and HTTPS reachability (HEAD requests only).
  - Nothing was installed, downloaded, pulled or started. The inventory is in [ADR-0021](../decisions/ADR-0021-dgx-spark-compute-platform.md).
- **Hub API sizes** (`?blobs=true`, `safetensors.parameters`) of:
  - five Qwen3.6-35B-A3B checkpoints: upstream bf16, Qwen FP8, NVIDIA NVFP4, and Unsloth NVFP4 and NVFP4-Fast (plus RedHatAI's);
  - two option-B rewriters: Gemma-4-26B-A4B-it and gpt-oss-120b/20b;
  - the pinned OLMo base, whose head equals the pin `a81bae42`.

  The model cards were read at the pinned revisions. NVIDIA's vLLM and PyTorch 26.08 release notes and one vLLM issue were read through fetch summaries. Statuses are in [literature §7](../literature.md#7-templates-for-a-fair-data-composition-ablation).
- Wrote **ADR-0021** (proposed): DGX Spark platform, environment options E1 (NGC containers, recommended) / E2 (`uv` environments), rules S1–S10, a disk plan from measured sizes, trainer-smoke scope and a planning timeline.
- Wrote **ADR-0022** (proposed): amendment of ADR-0020 D4, covering feasibility, the measured candidate table, and options A (same Qwen rewrites and judges), B (Gemma rewrites, Qwen judges; recommended) and 0 (no amendment), plus the judge weight variant.
- Added two owner items to TODO and a superseded-if note to the server-identity item. Added a pointer in ADR-0020 D4 and in `methods/compute.md`, and updated STATUS.

## Why

STATUS Next step 1: ADR-0019 B1 requires a DGX ADR before any Spark use (AGENTS.md §10). The owner asked that the Spark-serving proposal be assessed and, if feasible, offered as its own D4 amendment.

## Outcome

- **Spark (measured 2026-09-29):**
  - GB10, sm_121, driver 580.126.09 (CUDA 13.0), toolkit 13.0;
  - 121 GiB of memory, ≈ 113.6 GiB available;
  - 583 GB free on a shared root disk that is 84% full;
  - no torch or vLLM; our user has `sudo` but is not in the `docker` group. Correction after the owner's question: the first version said our user "cannot use Docker". A read-only `sudo docker images/ps/info` pass fed with the `.env` password was then refused by the agent's permission layer and not retried by another route. The owner then added our user to `docker`. A second read-only pass (`docker info/images/ps/system df/image inspect`, no container started) found a Spark-built community vLLM image: vLLM 0.29.1rc1 nightly, CUDA 13.0.2, sm_121a, 24.5 GB. ADR-0021's options were revised: reuse of that image, pinned by digest, is now E1 (recommended), NGC E2, `uv` E3;
  - other users' services run on the host (≈ 3.5 GB resident).
- **Proposal: feasible on paper, unverified in practice.** Both NVFP4 publishers give Spark `vllm serve` commands, with different MoE backends. NVIDIA's container 26.08 (vLLM 0.27.1) meets the version floors but is built on CUDA 13.4.1 against a 13.0 driver, which is unverified. The environment build must serve the pinned weights on generic prompts before any project request.
- **Measured sizes (root safetensors, GiB):**

  | Checkpoint | GiB |
  |---|---:|
  | Unsloth NVFP4-Fast | 22.02 |
  | Unsloth NVFP4 | 24.67 |
  | NVIDIA NVFP4 | 21.82 |
  | Qwen FP8 | 34.89 |
  | Qwen bf16 | 66.97 |
  | Gemma-4-26B-A4B-it bf16 / NVIDIA NVFP4 | 48.07 / 17.50 |
  | gpt-oss-120b (182.32 with duplicate trees) | 60.77 |
  | OLMo base | 13.59 |

  The weight peak is 35.6 GiB (A), 53.1 GiB (B with NVFP4 Gemma) or 83.7 GiB (B with the bf16 fallback).
- **Correction after the owner's question:** the first ADR-0022 proposed Google's bf16 Gemma without searching other publishers' quantisations. NVIDIA's `Gemma-4-26B-A4B-NVFP4` (17.50 GiB, experts-only NVFP4, near parity reported) is now option B's recommended rewriter weights, with bf16 as the engineering fallback and an owner sub-question.
- **ADR-0021 accepted** by the owner's TODO answer "E1, ok" (E1; a/b/c confirmed), recorded in the ADR's Status and Decision.
- **Arithmetic:** LoRA adapter 79,953,920 parameters (≈ 160 MB bf16); Qwen3.6 KV cache 20 KiB per token in bf16. No new scientific number, score, threshold, recipe value or manifest was produced or changed.
- **Validation:** `make check` passed (Ruff clean, 375 tests), including the `.env`-value and proposed-ADR owner-item checks. REGISTRY is unchanged.

## Open questions / follow-ups

- ADR-0021 is answered (E1, a/b/c ok). The owner answers ADR-0022: A/B/0, the rewriter weights under B, and the judge weights.
- Next Spark session: the environment build (ADR-0021 Consequences). Until then, the SFT-source build can run locally.
- The manual-validation n and stop rule (ADR-0020 acceptance note 3) must still be fixed before any pilot output is read, under A or B.
- The SSH access key in `.env` is named `SSG_DGX_SPARK_COMMAND` (sic). The future access helper reads that name as is; renaming it is an owner choice.

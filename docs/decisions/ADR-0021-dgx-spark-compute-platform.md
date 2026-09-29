# ADR-0021: DGX Spark as the platform for measured SFT and SFT-rewrite serving

**Date:** 2026-09-29
**Status:** proposed (owner item in `docs/TODO-for-human.md`)

## Context

[ADR-0019](ADR-0019-rg-gate-sft-integration-and-feasibility.md) B1 (accepted) sends measured SFT to the DGX Spark first. AGENTS.md §10 requires an ADR before the Spark is used. [ADR-0020](ADR-0020-symmetric-sft-intervention-design.md) D13 gives the planning inputs: 21 pilot runs (8 seeds each for `wild_free` and `wild_bench`, 5 for `dolci`), no finite Spark time cap, a rewrite pool sized for the Strengthen ladder, and a score-blind drop order. The owner added on 2026-09-29 (chat, recorded in TODO) that the private vLLM server and the Spark share no hardware, that the whole Spark is available, and that the rewriter and judge could be served on the Spark before training. That proposal amends ADR-0020 D4 and is assessed separately in [ADR-0022](ADR-0022-sft-rewriter-on-dgx-spark.md); this ADR covers the platform, whichever answer ADR-0022 gets.

This plan session installed nothing, downloaded no weights and started no server or training. It made read-only SSH queries with the access described by `.env` keys. Values of those keys, the host, port and user name appear in no tracked file or log.

### Inventory (read-only SSH, 2026-09-29; measured)

| Item | Value |
|---|---|
| System | NVIDIA DGX Spark, DGX OS build 7.2.3 (software build of 2025-09-10), Ubuntu 24.04.4 LTS, kernel 6.17.0-1014-nvidia, aarch64, 20 CPU cores |
| GPU | NVIDIA GB10, compute capability 12.1 (sm_121); no GPU compute process at query time |
| Driver / CUDA | open kernel module 580.126.09; `nvidia-smi` reports CUDA 13.0; toolkit 13.0 (`nvcc` V13.0.88) in `/usr/local/cuda-13.0`; cuBLAS 13 present; no cuDNN or NCCL package found |
| Memory | 127,601,388 kB total (121 GiB), 119,106,268 kB available (≈ 113.6 GiB), no swap; `nvidia-smi` does not report memory on this unified-memory system |
| Disk | root filesystem 3.7 TB, 3.0 TB used (84%), **583 GB free**; our home directory holds 76 KB. The used space lies in paths our user cannot read |
| Python | system Python 3.12.3 with `venv`/`ensurepip`; no `uv`; torch, vLLM, Transformers, TRL, PEFT, Accelerate, datasets and safetensors are absent |
| Containers | Docker 29.2.1 and NVIDIA Container Toolkit 1.17.8 installed. Our user has administrator rights (`sudo` group) but is not in `docker`, so Docker works only through `sudo`. This session ran no `sudo` command, so existing images, containers and model caches under the Docker root were not listed |
| Network | HTTPS HEAD requests to huggingface.co and pypi.org return 200; download speed unmeasured |
| Other use | three home directories and five login sessions; processes of other users include a Java service, four Claude Code processes, a UniFi controller and an Erlang VM (≈ 3.5 GB resident together); load average ≈ 0.1; up 13 days |

The machine is therefore not dedicated. The owner states that the whole Spark is available; other users' services and disk growth remain outside our control and are recorded, not assumed away (rule S3).

### Public evidence on serving and training on GB10

Statuses are in [literature §7](../literature.md#7-templates-for-a-fair-data-composition-ablation). In short: NVIDIA's vLLM container 26.08 carries vLLM 0.27.1 on CUDA 13.4.1 and PyTorch 2.14.0a0, and warns of out-of-memory errors on unified-memory systems such as the Spark; NVIDIA and Unsloth model cards give Spark-specific `vllm serve` commands for Qwen3.6-35B-A3B NVFP4 with different MoE backends; an open vLLM issue reports FP8-family MoE kernels gated to sm_10x that fall back to Marlin on sm_121. None of this was run here. The container needs CUDA 13.4.1, whereas the Spark's driver reports 13.0; whether the container runs on driver 580.126.09 is **unverified** and is the first check of the environment build.

## Options considered

**E. How the software gets onto the Spark.**
1. **NVIDIA NGC containers pinned by image digest (recommended).** One vLLM image for serving and one PyTorch image for the trainer, with the repository installed by `uv` inside the trainer container against its own lock. NVIDIA builds these for GB10; digest pinning makes the environment reproducible and identical across runs. Our user can run Docker through `sudo` already. Agent sessions must not pass the `sudo` password from `.env`: the coding agent's permission layer refused that in this session. So agent-run steps need the user in the `docker` group, which is one administrative change by the owner; otherwise the owner runs the container commands. Image sizes are unmeasured; the environment build reads them from the registry manifest before pulling.
2. **User-level `uv` environments, no administrative change.** CUDA-13 aarch64 wheels of torch and vLLM installed in our home directory. No root is needed. Third-party reports build vLLM from source for sm_121, so wheels may lack the NVFP4 MoE kernels; a failure costs a build session, and a source build is harder to reproduce.

Modal stays the overflow/cross-check route of ADR-0019 B1 and is not an option here.

## Decision (proposed)

Adopt the DGX Spark for measured SFT training and, if ADR-0022 is accepted, for serving the SFT rewriter/judge, with environment route **E1** and the rules S1–S10 below. Nothing runs before the owner accepts this ADR and completes the owner actions in its TODO item.

### Rules

- **S1. One platform per contrast.** The trainer smoke and all 21 pilot runs use this Spark, one trainer image digest, one repository lock and one driver version. Each run records the image digest, lock hash, driver, DGX OS build and git hash. A driver, OS or image change between runs of one contrast makes platform a recorded factor (ADR-0019 B1) and needs an ADR before it happens; the owner defers system updates while a contrast is being trained.
- **S2. Strictly sequential use (owner, 2026-09-29).**
  1. Environment build: pull the pinned images, download the pinned weights, and check that the vLLM and PyTorch images see the GB10 and run a small matrix product.
  2. Rewriter build pilot (≈ 200 requests; ADR-0020 order step 3), then bulk rewriting for the pilot pool and the Strengthen reserve (ADR-0020 D13).
  3. Stop every vLLM server and run the free-machine check (S3).
  4. Template audit, then the trainer smoke (S7).
  5. Stage 2 pre-registration with the measured cost, then the 21 runs.

  Serving and training never overlap. Stage 3's UltraChat rewriting happens between training blocks, never during a run. ADR-0020's order also puts the SFT-source build before the pilot; that build runs locally and sends only the selected originals to the Spark.
- **S3. Free-machine check.** Before the smoke and before every run:
  - no GPU compute process;
  - at least 100 GiB of memory available;
  - no vLLM process of ours.

  Record at the start and end of each run: the load average, the number of other users' processes and their total resident memory (counts only, no names), GPU temperature, power and clocks. If the check fails, the run waits. A run is not repeated or discarded because of its score.
- **S4. Disk.** Project files live under one directory in our home, mode 0700. Before any download, the build checks that at least 100 GiB would stay free afterwards, and stops otherwise. Planned peak, from measured Hub sizes (ADR-0022 has the rewriter candidates):

  | Item | GiB | Source |
  |---|---:|---|
  | `olmo3-7b-base` at `a81bae42` (root safetensors) | 13.59 | Hub API, measured; the repository head equals the pin |
  | Rewriter/judge weights | 22.02 (ADR-0022 A) / 70.09 (B) | Hub API, measured |
  | 21 LoRA adapters, r = 32 on the seven projections | ≈ 3.1 (bf16) / 6.2 (fp32) | arithmetic: 79,953,920 parameters from the pinned config |
  | Two container images | unmeasured | read from the registry before pulling |
  | Selected originals, renderings, prepared rows, logs | unmeasured, small | recorded by the builds |

  The weight peak is 35.6 GiB (A) or 83.7 GiB (B), 6–15% of the free space.
- **S5. Data on a shared host.** Only what a step needs goes to the Spark: selected WildChat/Dolci originals, their renderings and prepared rows. SAD, Needham, T-heldout, T-heidari, T-format and T-2x2 items never go there. WildChat user text stays in 0700 directories and is deleted from the Spark after the run family, once its digest-checked copy is back in local `data/` (gitignored). Adapters (≈ 160 MB bf16 each) come back to `artifacts/` with SHA-256 digests. Activation extraction stays local (ADR-0020 D13).
- **S6. Secrets and identifiers.** Access uses only the `.env` keys; helper output redacts every `.env` value, the host, the port and the user. Tracked files and logs name no host, port, user, endpoint or served alias. A vLLM server binds to 127.0.0.1 on the Spark, requires an API key kept in a 0600 file outside the repository, and is reached by a client on the Spark itself. Other users of the host therefore cannot query it without the key.
- **S7. Trainer smoke scope** (engineering smoke, labelled `smoke`; its numbers enter no claim):
  - Before it, the tiny-model parity smoke of `methods/sft-recipe.md` (masks, packing, steps, scheduler).
  - Then one frozen-recipe run at the full 6 M-token pilot budget on the selected `wild_bench` data, which has the longest rendered inputs and so the most steps (ADR-0020 D5). It uses one seed outside the pilot's seed list.
  - Its adapter is never extracted or scored on the fit set, C or any test set. It is kept only as a smoke artifact.
  - It measures: wall-clock time; processed tokens/s; optimizer steps against the `AccountingReport`; peak memory; loss at control-token positions (ADR-0019 A1); adapter size; and the loss difference over the first 20 steps of a same-seed repeat (determinism, reported).
- **S8. Measured-cost replacement.** After the smoke, `methods/compute.md` replaces the Spark planning arithmetic (≈ 5–11 h per run) with the measured per-run time scaled to each arm's processed tokens. ADR-0020 D13's ledger then uses that number for the 21 runs and the Strengthen ladder. If the measured total exceeds D13's planning upper bound (231 h) by more than half, the owner re-confirms the no-cap answer before the pre-registration. The drop order stays as D13 fixes it.
- **S9. Throughput of serving** is measured by the rewriter pilot (requests/s, output tokens/s, looping/truncated outputs) at the pinned vLLM settings, and the bulk-rewrite time is re-estimated from it before bulk rewriting.
- **S10. Modal** serves cross-checks only; no primary arm is split across platforms.

### Planning time line (arithmetic; every step is measured by its own session)

| Step | Planning quantity |
|---|---|
| Downloads | 35.6 GiB (A) or 83.7 GiB (B) of weights plus images. At the Mac's measured 6 MB/s (EXP-006), ≈ 1.8 h or 4.2 h; the Spark's speed is unmeasured |
| Rewriter pilot | ≈ 200 requests |
| Bulk rewriting, pilot pool | ≈ 85–87 k rewrite requests plus judge calls (D13). Illustration only: at 150–400 output tokens per rewrite and ≤ 80 per judge call, 13–42 M output tokens, i.e. ≈ 4–12 h at an aggregate 1,000 tokens/s or 12–39 h at 300/s. Strengthen: about twice |
| Trainer smoke | one run, planning 5–11 h (D13) |
| Pilot training | 21 runs, planning 105–231 h (D13) |

## Consequences

- If accepted: the next Spark session is the **environment build**. It pulls pinned images and weights and checks the GPU. It measures download speed and image sizes, and it adds a validated `configs/compute/` YAML with the non-secret settings (image digests, directory layout relative to home, disk and memory thresholds, weight pins) plus a thin access helper with tests. It sends no project item. The SFT-source build, rewriter pilot, template audit and trainer smoke follow in ADR-0020's order under S2.
- `methods/compute.md` gains the accepted route and, after the smoke, the measured cost (S8). AGENTS.md §10 is satisfied by this ADR for the Spark; a second Spark or a different machine needs its own inventory and ADR amendment.
- The owner actions are in the TODO item: Docker access, deferral of system updates while a contrast is trained, and a statement about other users' GPU jobs during measured runs.
- Nothing is authorised by this proposal: no installation, download, serving, rewriting or training.

## Limits

- The inventory is one snapshot. Free disk and other users' load can change; S3/S4 re-check them.
- Compatibility of the container's CUDA 13.4.1 with driver 580.126.09, the NVFP4 MoE kernels on sm_121 and every throughput figure are unverified here. The public figures come from other hardware or second-hand reports.
- Planning times are arithmetic from ADR-0019 G2 and D13 and from an assumed output length and serving rate. They are not measurements.
- The host is shared. The owner's statement that the whole Spark is available cannot be checked from our account.

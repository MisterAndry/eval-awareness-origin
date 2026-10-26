# ADR-0021: DGX Spark as the platform for measured SFT and SFT-rewrite serving

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner answer "E1, ok" in `docs/TODO-for-human.md`: environment route E1; points a/b/c of S1, S3 and S4 confirmed without amendment)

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
| Containers | Docker 29.2.1 (root `/var/lib/docker`, overlay2) and NVIDIA Container Toolkit 1.17.8 with a CDI spec (`/etc/cdi/nvidia.yaml`). Our user has `sudo`; the owner added it to `docker` after the first pass, so Docker now works without `sudo`. 142 images (229.9 GB, most of them other users'), 40 containers (2 running: PostgreSQL and a node exporter), 43 GB build cache |
| Existing vLLM image | A Spark-specific community build, present locally under three tags (see below). vLLM `0.29.1rc1.dev17+gd2d649e67` (nightly of 2026-09-13), CUDA 13.0.2 (cuBLAS 13.1.0.3, NCCL 2.28.3), torch and FlashInfer built for `12.1a`, arm64, 24.5 GB |
| Network | HTTPS HEAD requests to huggingface.co and pypi.org return 200; download speed unmeasured |
| Other use | three home directories and five login sessions; processes of other users include a Java service, four Claude Code processes, a UniFi controller and an Erlang VM (≈ 3.5 GB resident together); load average ≈ 0.1; up 13 days |

**The existing vLLM image** (read with `docker image inspect`; no container started). Labels name the source `docker.io/eugr/spark-vllm:nightly-20260913`, source digest `sha256:9b3d0bdac20712b23df0b714a8e377e7612fcf38175ed647592b478568d9d5e4`, vLLM commit `d2d649e674c75425d2d6975c87eb89fd4d55fff8` and FlashInfer commit `93e9eef092c11bc93a6f432a16404054e85d19c5`. The mirror `ghcr.io/spark-arena/dgx-vllm-eugr-nightly` has registry digest `sha256:b94ac8ac47603f9c3d14f88c12b90eacbc37c7a42f922631cb8c9ac80f7b37c3`. Two `local/dgx-vllm-gsq` tags carry the same labels and were rebuilt locally on 2026-09-18/19. It is a community build, not an NVIDIA release. Its CUDA 13.0.2 matches the driver's 13.0, and its vLLM exceeds the Unsloth card's ≥ 0.25 floor. Whether it serves the pinned checkpoints with the pinned MoE backend is **unverified**. No NGC vLLM or PyTorch image and no training image of ours exist on the host; a plain `nvidia/cuda:13.0.1-cudnn-runtime-ubuntu24.04` image (cuDNN 9.13) does.

The machine is therefore not dedicated. The owner states that the whole Spark is available; other users' services and disk growth remain outside our control and are recorded, not assumed away (rule S3).

### Public evidence on serving and training on GB10

Statuses are in [literature §7](../literature.md#7-templates-for-a-fair-data-composition-ablation). In short: NVIDIA's vLLM container 26.08 carries vLLM 0.27.1 on CUDA 13.4.1 and PyTorch 2.14.0a0, and warns of out-of-memory errors on unified-memory systems such as the Spark; NVIDIA and Unsloth model cards give Spark-specific `vllm serve` commands for Qwen3.6-35B-A3B NVFP4 with different MoE backends; an open vLLM issue reports FP8-family MoE kernels gated to sm_10x that fall back to Marlin on sm_121. None of this was run here. The NGC container needs CUDA 13.4.1, whereas the Spark's driver reports 13.0; whether it runs on driver 580.126.09 is **unverified**. The existing community image avoids that mismatch (inventory above).

## Options considered

**E. How the software gets onto the Spark.**
1. **Serve with the existing Spark-built vLLM image, pinned by digest (recommended).** No 24.5 GB pull. CUDA matches the driver, and the image is built for sm_121a. The environment build pins the registry digest above, not the mutable `latest` tag, because other users share the image store. It then checks that the image serves the pinned weights with the pinned backend.
   - The trainer image is chosen by the environment build and pinned before the tiny-model parity smoke (S7): either an image derived from the same one (its `12.1a` torch, with the repository installed by `uv` without replacing torch) or NGC PyTorch 26.08, whichever passes the GPU and parity checks first.
   - Risks: a community nightly with no vendor support. Its versions differ from NVIDIA's container, and a later rebuild under the same tag would differ; the digest pin guards against the latter.
2. **NVIDIA NGC containers for both roles, pinned by digest** (vLLM 26.08 and PyTorch 26.08). Vendor-built, but CUDA 13.4.1 on a 13.0 driver is unverified, and ≈ 2 × 20+ GB is pulled (sizes read from the registry before pulling).
3. **User-level `uv` environments.** CUDA-13 aarch64 wheels of torch and vLLM in our home directory. Third-party reports build vLLM from source for sm_121, so wheels may lack the NVFP4 MoE kernels; a source build is harder to reproduce.

Docker access for agent sessions exists now: the owner added our user to the `docker` group on 2026-09-29. Agent sessions do not use `sudo`; the permission layer refused passing the `sudo` password from `.env`.

Modal stays the overflow/cross-check route of ADR-0019 B1 and is not an option here.

## Decision

**Accepted 2026-09-29 with E1 and S1–S10 as written.** The owner also confirmed three points: no system update while a contrast is trained (S1), no other GPU jobs during the smoke and the 21 runs (S3), and at least 100 GiB left free for others (S4). The owner had added our user to the `docker` group before answering.

Adopt the DGX Spark for measured SFT training and, under ADR-0022 (accepted 2026-09-29, option B), for serving the SFT rewriter and judge, with environment route **E1** (existing Spark-built vLLM image for serving; trainer image pinned by the environment build) and the rules S1–S10 below. The owner actions of its TODO item are complete (Docker access, a/b/c).

### Rules

- **S1. One platform per contrast.** The trainer smoke and all 21 pilot runs use this Spark, one trainer image digest, one repository lock and one driver version. Each run records the image digest, lock hash, driver, DGX OS build and git hash. A driver, OS or image change between runs of one contrast makes platform a recorded factor (ADR-0019 B1) and needs an ADR before it happens; the owner defers system updates while a contrast is being trained.
- **S2. Strictly sequential use (owner, 2026-09-29).**
  1. Environment build: pin or pull the images, download the pinned weights, and check that the serving and trainer images see the GB10 and run a small matrix product.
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
  | Rewriter/judge weights | 22.02 (ADR-0022 A) / 39.52 (B, NVFP4 Gemma) / 70.09 (B, bf16 fallback) | Hub API, measured |
  | 21 LoRA adapters, r = 32 on the seven projections | ≈ 3.1 (bf16) / 6.2 (fp32) | arithmetic: 79,953,920 parameters from the pinned config |
  | Container images | 0 for serving under E1 (image present, 24.5 GB); trainer image unmeasured | read from the registry before any pull |
  | Selected originals, renderings, prepared rows, logs | unmeasured, small | recorded by the builds |

  The weight peak is 35.6 GiB (A), 53.1 GiB (B) or 83.7 GiB (B with the bf16 fallback), 7–15% of the free space.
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
| Downloads | 35.6 GiB (A), 53.1 GiB (B) or 83.7 GiB (B, bf16 fallback) of weights plus any trainer image. At the Mac's measured 6 MB/s (EXP-006), ≈ 1.8, 2.6 or 4.2 h; the Spark's speed is unmeasured |
| Rewriter pilot | ≈ 200 requests |
| Bulk rewriting, pilot pool | ≈ 85–87 k rewrite requests plus judge calls (D13). Illustration only: at 150–400 output tokens per rewrite and ≤ 80 per judge call, 13–42 M output tokens, i.e. ≈ 4–12 h at an aggregate 1,000 tokens/s or 12–39 h at 300/s. Strengthen: about twice |
| Trainer smoke | one run, planning 5–11 h (D13) |
| Pilot training | 21 runs, planning 105–231 h (D13) |

## Consequences

- The next Spark session is the **environment build**. It pulls pinned images and weights and checks the GPU. It measures download speed and image sizes, and it adds a validated `configs/compute/` YAML with the non-secret settings (image digests, directory layout relative to home, disk and memory thresholds, weight pins) plus a thin access helper with tests. It sends no project item. The SFT-source build, rewriter pilot, template audit and trainer smoke follow in ADR-0020's order under S2.
- `methods/compute.md` gains the accepted route and, after the smoke, the measured cost (S8). AGENTS.md §10 is satisfied by this ADR for the Spark; a second Spark or a different machine needs its own inventory and ADR amendment.
- The owner actions are in the TODO item: Docker access (done 2026-09-29), deferral of system updates while a contrast is trained, and a statement about other users' GPU jobs during measured runs.
- Acceptance authorises only the environment build: it pins or pulls images, downloads pinned weights, checks the GPU and serves generic prompts. Weights of the rewriter/judge wait for the ADR-0022 answer. Rewriting, the trainer smoke and training follow ADR-0020's order and their own sessions.

## Limits

- The inventory is one snapshot. Free disk and other users' load can change; S3/S4 re-check them.
- Compatibility of the container's CUDA 13.4.1 with driver 580.126.09, the NVFP4 MoE kernels on sm_121 and every throughput figure are unverified here. The public figures come from other hardware or second-hand reports.
- Planning times are arithmetic from ADR-0019 G2 and D13 and from an assumed output length and serving rate. They are not measurements.
- The host is shared. The owner's statement that the whole Spark is available cannot be checked from our account.

### Addendum (2026-09-29, environment build)

E1 works in practice. The pinned community image serves both ADR-0022 checkpoints and sees the GB10. The trainer image derived from it (E1's first trainer option) passed the GPU check and a tiny random-model LoRA step, so it is pinned in `configs/compute/dgx-spark.yaml`. NGC PyTorch 26.08 was not tried. The trainer choice stays provisional until the S7 tiny-model parity smoke: if that smoke fails on engineering grounds, NGC PyTorch is the next candidate, and the switch is recorded before any measured run (S1). The derived image has torch 2.13.0+cu130, whereas `uv.lock` has 2.14.0; the parity smoke checks what that difference changes. Measurements are in [`methods/compute.md`](../methods/compute.md#spark-environment-build-of-2026-09-29-measured-engineering-checks-only).

### Addendum (2026-09-30, ADR-0023 S1 accepted by the owner)

The first Stage 2 measurement has ten primary runs (five seeds each of `wild_free` and `wild_bench`; [ADR-0020 amendment S1](ADR-0020-symmetric-sft-intervention-design.md#amendment-s1-adr-0023-owner-answer-2026-09-30)). Read S1–S10 with these future changes; their safety, parity, data and provenance duties are unchanged:
- **S1, S3:** "all 21 pilot runs" and "the 21 runs" read "the trainer smoke and the ten primary runs"; the owner's confirmations (a)–(c) carry over.
- **S2, step 2:** after the rewriter work (ADR-0023 P1: bounded development, one fresh final check), bulk rewriting fills the pilot budget plus D5's fixed exact-fill tail (19,198 accepted, length-eligible pairs; `methods/datasets.md` §5.2.2), **not** the Strengthen reserve, which is generated only after Strengthen is selected. Steps 3–4 follow unchanged; step 5 reads "the ten runs", released by the owner on a packet with the measured cost (AGENTS.md §5).
- **S8:** the measured per-run time replaces the planning arithmetic for the ten runs (planning 50–110 h) and the Strengthen ladder. The re-confirmation trigger reads "more than half above 110 h"; the training release carries the measured quote in any case.
- **Planning time line:** "Pilot training" reads 10 runs, planning 50–110 h; "Bulk rewriting" is re-estimated from the final check's measured throughput and yield before bulk.

### Addendum (2026-10-10, second DGX Spark for EXP-019)

The Consequences above require an inventory and an amendment for a second machine. The owner's instruction (chat, 2026-10-10; [batch log](../log/2026-10-10-batch-format-glimmer.md#handoff)) and answers Q1 = 1, Q2 = no, Q3 = 1 (`docs/TODO-for-human.md`) authorise EXP-019's training on another DGX Spark; this addendum records the inventory and the rules that differ. It covers B-2026-10-10 only: six trainings and six held-out NLL runs within 60 h of Spark time. It changes nothing on the first Spark or in EXP-017.

**Read-only inventory (2026-10-10; output redacted, no change on the host).** NVIDIA GB10 (compute capability 12.1); DGX OS 7.2.3, Ubuntu 24.04.4, kernel 6.17.0-1032-nvidia, aarch64, 20 CPUs; driver 610.57.04 (first Spark: 580.126.09), CUDA toolkit 13.0; 121.7 GiB memory, ≈ 64 GiB available, 16 GiB swap; one GPU compute process of another user (≈ 49 GiB, a vLLM container started with `--gpus all`), idle at the query; ≈ 512 other processes (≈ 6 GiB resident); the dedicated work directory exists under the remote home on a file system with ≈ 2.7 TiB free, shared with Docker's storage (`/var/lib/docker`, overlay2); Docker 29.2.1 with our user in the `docker` group; NVIDIA Container Toolkit 1.19.0 through its runtime hook (no CDI spec); the pinned image absent; Hugging Face and the registries reachable. The owner states that about 50–70 GiB of memory are available to us.

**Rules for the second machine** (S1–S10 apply unless changed here):
- **S1.** EXP-019's two arms run only on this machine with one trainer image id, one `uv.lock` and the driver/OS recorded per run. Every comparison with EXP-017 crosses platforms (driver, image build, host) and is reported as such.
- **S2.** Training and held-out NLL only; no serving. One run at a time.
- **S3 (measured basis).** Before every run: no container or vLLM server of ours; at most two GPU compute processes of other users (count recorded in the receipt); at least **40 GiB** available memory (EXP-017's training lowered available memory by 25.5–27.9 GiB, its NLL runs by ≈ 18 GiB, 60 s monitor; 40 = the largest drop plus 12 GiB for other users). An NLL process runs under a **24 GiB** allocator ceiling (`eval_process_memory_gib`). Host snapshots and the 60 s monitor are unchanged. If available memory in our monitor falls below 8 GiB during a run, or any process is OOM-killed while ours runs, that is a host-memory incident: stop and report. A failed S3 makes the run wait; more than 24 h of failing checks stops the batch.
- **S4.** Every path lies under the work directory named by a `.env` key (it acts as the remote home of each script; `compute.spark.anchor_prologue`), with ≥ 100 GiB left free on its file system. Downloads are limited to Docker images and model weights; images go to Docker's own storage, which Q1 = 1 accepts (moving that storage would be a daemon change). No driver, daemon or system setting is changed and no other user's resource is touched.
- **S5.** Unchanged: only the prepared arm files and the held-out NLL items go to the machine; after the runs they are removed once each remote file equals its verified local copy (`run_spark_sft.py cleanup`, receipt). Adapters, quarter-epoch adapters and run records hold no user text and stay.
- **S6.** Access is an SSH alias with key authentication (`password_env: null`, BatchMode); the alias, the work directory, the remote user, home and host names appear in no tracked file or log (the access helper reads the latter once and redacts them). `sudo` is never used.
- **Trainer image (Q1 = 1, Q2 = no).** Pull the first Spark's pinned serving image by registry digest; its local id must equal the pinned id. Build `configs/compute/trainer-b.Dockerfile` on it: the first trainer's recipe with every `name==version` line of the committed `trainer-freeze.txt` as a constraint; the build fails unless the resulting freeze equals the committed one. The new image id is pinned in `configs/compute/dgx-spark-b.yaml` before use.
- **S7.** Before any measured run: a GPU check and EXP-015/016's tiny-model parity smoke on this GB10, gating as EXP-016's rule 1. No full-budget smoke (the six-run envelope).
- **S8.** EXP-019's README plans from EXP-017's measured ≈ 7.8 h per run; its first measured run replaces that estimate, and before each run used time plus the next run's estimate must stay within 60 h.
- **Config.** `configs/compute/dgx-spark-b.yaml` holds the non-secret settings; `evalaware.utils.config.SparkConfig` now accepts an alias with key authentication, a work-root key, a training-only machine (empty `backend_order`) and the `max_other_gpu_processes` threshold, without changing the first Spark's config or rules.

### Addendum (2026-10-13, second DGX Spark for EXP-020)

Owner decision 4 of B-2026-10-13 ([batch log](../log/2026-10-13-batch-strengthen-planning.md#owner-decision-chat-2026-10-13)): the first Spark is no longer available, and every EXP-020 job runs on the second one. This addendum extends the addendum of 2026-10-10, which covered EXP-019 only. Its rules apply unless changed below; nothing changes for the first Spark, EXP-017 or EXP-019.

**Scope.**
- *Now:* the rank-128 engineering smoke of EXP-020 (ADR-0025 R7): at most 8 h of Spark time with the eval-image build, staging, every overhead and retry.
- *After the owner's release of EXP-020:* serving of the second bulk block, the five trainings and the capability runs of base and the five adapters. Serving uses the settings the owner's answer to the B-2026-10-13 memory item fixes.

**Read-only state (2026-10-13; batch log).** 2,661 GiB free disk; 42.1 GiB available memory, and 40.0–42.3 GiB in every receipt since 2026-10-10 12:53Z. One other GPU process: another user's vLLM container, ≈ 49 GiB. The pinned serving and trainer images are present; the rewriter and judge weights and an eval image are not.

**Rules for EXP-020.**
- **S1. One platform.**
  - Every EXP-020 training and capability run, base's included, runs here with trainer image `sha256:e12229e8…`, one eval image built here (S4), one `uv.lock`, and the driver and OS recorded per run.
  - EXP-017 (first Spark) enters only as known evidence. EXP-019 measured `wild_free`'s between-machine shift: +.0005 [95% −.0137, .0148], three against five seeds.
- **S2. Order, one job at a time.** Smoke; then, after the release: block-2 serving; servers stopped and S3; the five trainings; capability. Serving and training never overlap.
- **S3. Free-machine checks.**
  - Training is unchanged: ≥ 40 GiB available, at most two other GPU processes, and an 8 GiB host-memory incident floor.
  - Capability: NLL keeps its 24 GiB allocator ceiling. MMLU and IFEval run under a new `lm_eval_process_memory_gib` ceiling of **32 GiB**. EXP-017's 48 GB ceiling fitted a machine with 113 GiB available; here, at ≈ 42 GiB, its MMLU footprint (≈ 40 GiB drop, EXP-017 monitors) would break the incident floor. The machine's 40 GiB check thus keeps ≥ 8 GiB for the host.
  - A ceiling changes no number (`evals.capability.limit_process_memory`). A capability process that exceeds it fails as an engineering failure.
  - *Amended 2026-10-13 after EXP-021:* 32 GiB was too small. The smoke's MMLU (rank 128, batch 8) ran out of memory with 31.0 GiB allocated, on the fp32 LoRA output of an MLP projection; that tensor's size does not depend on the rank. The ceiling is now **44 GiB**, below EXP-017's 48 GiB under which every MMLU and IFEval run fitted.
    - An MMLU or IFEval run starts only with ≥ **56 GiB** available (`thresholds.lm_eval_min_available_gib`: the ceiling plus 12 GiB for other users, the rule behind the 40 GiB check). Training and NLL keep 40 GiB.
    - On this machine 56 GiB has been seen only after the owner's cache flush, so each MMLU and IFEval run may need one.
  - Serving, with the frozen stack: a server starts only with ≥ 49 GiB (rewriter) or ≥ 55 GiB (judge) available (`thresholds.serving_min_available_gib`: the request, ≈ 1.5 GiB of overhead and a 10 GiB margin). Below that the batch stops and asks the owner, who may flush the page cache as root. Which serving option runs is the owner's answer to the B-2026-10-13 serving item.
    - *Amended 2026-10-14 (owner authorisation, chat; [batch log](../log/2026-10-13-batch-strengthen-planning.md)):* before each block-2 server start whose memory check fails, the agent may run the guarded flush below once (`run_spark_sft.py --spark dgx-spark-b flush --for mmlu`, whose 56 GiB check lies above both serving thresholds). Exit 0 continues; 10 (nothing done) waits and checks again, with no second flush for that start; any other exit stops block 2 for the owner.
  - *Agent flush (owner authorisation, chat 2026-10-13, for B-2026-10-13 and EXP-020).*
    - The agent may run the owner's flush procedure: a throw-away container of a pinned image already on the machine, in the host PID namespace, entering PID 1 with `nsenter` to run `sync; drop_caches 3`. Code: `compute.spark.flush_script`, `run_spark_sft.py flush`.
    - It runs only when the S3 check for the next run fails on memory alone, no container of ours runs, the GPU-process limit holds, and every other running container is up with the other user's server returning HTTP 200 (its URL is a `.env` value).
    - After the flush, the other containers, their status and restart counts, and the health code must be unchanged; otherwise the batch stops and asks the owner.
    - Each flush writes a receipt with memory and counts only. EXP-020's coordinator runs at most one flush per job boundary.
    - *Amended 2026-10-13 after the [targeted re-review](../log/2026-10-13-review-strengthen-planning-fixes.md) (findings 1–2; owner answer 1 in TODO):*
      - Every state query fails closed: a failed or malformed query is unreadable and refuses the flush, never a zero count.
      - A write-once intent precedes the mutation. A flush that does not end `ok` (no outcome, `unverified` or `problems`) blocks every further flush and EXP-020's launches, also after a restart.
      - The block holds until `run_spark_sft.py flush-resolve` records the owner's decision; the stopped coordinator is resumed separately.
      - *Follow-ups after the [second](../log/2026-10-13-review-strengthen-flush-fixes.md) and [third](../log/2026-10-13-review-strengthen-flush-fixes-2.md) targeted re-reviews:* the state script prints raw identifiers and the parser validates and counts them under a closed output grammar (sections once each, in order, nothing after the end marker, every line in its exact form), naming failures by fixed words only.
      - The flush state lives in EXP-020's coordinator ledger, not in receipts: `flush_pending` is saved before the flush command runs and cleared only by its exit 0 (verified `ok`) or 10 (no flush attempted); any other outcome stops the coordinator before any launch, also after a restart, until `coordinate_exp019.py --plan exp020 resolve-flush --note <text>` records the owner's decision (append-only in the ledger). Flush receipts (intent and outcome, collision-free identifiers, published atomically, never overwritten) are audit records only. This replaces the receipt-based block and `flush-resolve` of the first fix. Every ledger save is atomic and durable (the file and its directory synced, `F_FULLFSYNC` required on macOS with no fallback to `fsync`) before the coordinator acts on it; a save that would clear the pending flag and fails puts the flag back and saves again, so the flag stays only if that second save is published; if it also fails before its own rename (two storage failures in a row), the flag may be left cleared ([fourth](../log/2026-10-13-review-strengthen-flush-fixes-3.md), [fifth](../log/2026-10-13-review-strengthen-flush-fixes-4.md) and [sixth](../log/2026-10-13-review-strengthen-flush-fixes-5.md) re-reviews).
      - The S3 probe of both machines fails closed the same way: a failed or malformed query, the `id` lookup included, refuses the launch instead of reading zero, and only validated driver fields enter receipts. Valid readings and the thresholds are unchanged.
    - The owner added the Claude Code permission rules this needs; the auto-mode classifier had refused it without them.
    - *Renewed 2026-10-26 (owner release of EXP-022, answer 1, chat and TODO):* the same agent flush, unchanged, for EXP-022's coordinator (`coordinate_exp019.py --plan exp022`; `EXP022_PLAN.flush`): at most one per job boundary, the same guards, exits and stops; receipts in EXP-022's `results/receipts/`.
- **S4. Downloads and images.**
  - The eval image is built here from the pinned trainer image by the unchanged `configs/compute/eval.Dockerfile`; pip installs go into Docker's storage, as Q1 = 1 accepted for the trainer.
  - Its id and freeze digest are pinned in `dgx-spark-b.yaml` before any capability run. Whether the freeze equals the first Spark's eval freeze (`a64a0343…`) is recorded; that freeze's text was not kept, so equality cannot be enforced.
  - After the release, the pinned rewriter and judge weights (42.5 GB, Hub API 2026-10-13) go into the work directory.
- **S5. Private text.** The smoke stages EXP-017's prepared `wild_free` arm and the held-out NLL items; after the smoke, `cleanup` removes them with digest checks and a receipt. Block-2 requests and results, EXP-020's arm files and the held-out items are removed after the run family the same way. Adapters, checkpoints and records hold no user text and stay.
- **S7. Smoke scope** (labelled `smoke`).
  - The frozen recipe with the trainer's rank override 128, which is recipe-strengthen-v1's adapter exactly; `arms-wildchat`'s `wild_free` at its smoke seed 1000; stopped after 20 optimizer steps.
  - The step-15 quarter-epoch checkpoint is the capability target: NLL (1,000 items), MMLU (all 14,042 items) and IFEval (the first 54 items, `--limit`).
  - Measured: step time, processed tokens per second, peak allocated and reserved memory, minimum available host memory, and capability wall times and memory.
  - The adapter and checkpoint are never extracted or scored on the fit set, C or any test set, and the numbers enter no claim. Stops: a non-finite loss, a host-memory incident, or two failures.
- **S8.** The smoke's measurements replace the planning arithmetic in EXP-020's cost estimate and in the release packet.

# ADR-0022: Serve the SFT rewriter and judge on the DGX Spark (amendment of ADR-0020 D4)

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner answer "B, NVFP4, Fast" in `docs/TODO-for-human.md`; recorded by the step review of 2026-09-29)

## Context

[ADR-0020](ADR-0020-symmetric-sft-intervention-design.md) D4 (accepted, Q2 = 1) has the model already serving as judge on the owner's private vLLM server rewrite the SFT prompts too. The model is Unsloth's Qwen3.6-35B-A3B-NVFP4-Fast (upstream `Qwen/Qwen3.6-35B-A3B`). Its acceptance review left three problems open:
- the `.env` served identifier equals the public repository id, so the YAML pin D4 requires would fail `make check`;
- the served revision is unknown, and the owner reports that the server may be down;
- same-model rewriting and judging needs a larger manual validation whose stop rule is not yet fixed.

The owner has now said that the server and the Spark share no hardware and that the whole Spark is available. The owner proposes serving the rewriter/judge on the Spark before training: Q2 option 3, previously held back for lack of a DGX ADR. The platform rules are in [ADR-0021](ADR-0021-dgx-spark-compute-platform.md) (accepted 2026-09-29, E1). This ADR asks whether the proposal is feasible and, if so, which models fill the two roles.

No model was downloaded or served and no project item was sent anywhere. Sizes come from the Hub API (`?blobs=true`, `safetensors.parameters`) on 2026-09-29, counting the root `*.safetensors` files a vLLM load fetches. Licence and card statements and their statuses are in [literature §7](../literature.md#7-templates-for-a-fair-data-composition-ablation).

## Feasibility

**Hardware and software.** The Spark's GB10 is sm_121 with ≈ 113.6 GiB of memory available and 583 GB of free disk. No torch or vLLM is installed (ADR-0021 inventory).
- NVFP4 is Blackwell's native 4-bit format.
- Both publishers of NVFP4 Qwen3.6-35B-A3B give Spark serve commands:
  - Unsloth: vLLM ≥ 0.25, FlashInfer ≥ 0.6.13, `nvidia-cutlass-dsl` ≥ 4.5.2, `CUTE_DSL_ARCH=sm_121a`, MoE backend `flashinfer_b12x`, and "2x slower" without it;
  - NVIDIA: MoE backend Marlin (weight-only 4-bit), `--gpu-memory-utilization 0.4`, `--max-num-seqs 4`, FP8 KV cache.
- NVIDIA's vLLM container 26.08 (vLLM 0.27.1) meets the version floors but is built on CUDA 13.4.1, whereas the driver reports 13.0.
- A Spark-specific community image already on the host (ADR-0021 inventory: vLLM 0.29.1rc1 nightly, CUDA 13.0.2, built for sm_121a) avoids that mismatch and needs no pull.

The route is therefore **feasible on paper and unverified in practice**. ADR-0021's environment build must first serve the pinned weights on generic prompts with the pinned backend. Only then may a project item be sent.

**Numerics.** The MoE backend changes the arithmetic: Marlin dequantises weights to bf16, while `flashinfer_b12x` runs 4-bit activations. Greedy outputs can therefore differ between backends and between this server and the private one. The backend, vLLM image digest, KV-cache dtype and batch limits are pinned before the pilot and fixed for every cell. If the pinned stack fails, the environment build may fall back, in order: other MoE backends of the same weights, then Qwen's own FP8 checkpoint. This happens only on engineering failure (crash, load error, non-finite output), before any project request is sent. The switch is recorded.

**Memory.** Of Qwen3.6-35B-A3B's 40 layers, 10 use full attention with 2 KV heads of dimension 256, so the bf16 KV cache costs 20 KiB per token (arithmetic from the pinned upstream config). The other 30 are linear-attention layers with a fixed state per sequence. Weights of 22 GiB plus a few GiB of cache fit easily, so memory does not limit concurrency; throughput is unmeasured. NVIDIA's unified-memory OOM warning means `--gpu-memory-utilization` is pinned explicitly, not left at the default.

**Disk.** Rewriter/judge weights: 22.0 GiB under A; 39.5 GiB under B with NVIDIA's NVFP4 Gemma, or 70.1 GiB with the bf16 fallback (ADR-0021 S4).

**Schedule.** Strictly sequential, as the owner asked (ADR-0021 S2): environment build → rewriter pilot → bulk rewriting (pilot pool and Strengthen reserve; under ADR-0023 S1 the pilot budget plus the exact-fill tail, ADR-0021 addendum of 2026-09-30) → servers stopped and free-machine check → trainer smoke → training. Serving never overlaps a measured run.

**Identity problem.** Our build starts the server, so it chooses a non-secret alias (`--served-model-name`) and pins the public repository and revision in YAML. No `.env` entry holds a model id, and the conflict of the TODO server item disappears. The build downloads by revision, so the served revision is known by construction.

### Measured candidate sizes (Hub API, 2026-09-29)

| Role | Repository (publisher) | Revision | Root safetensors, GiB | Stored parameters | Licence | Notes |
|---|---|---|---:|---|---|---|
| Qwen | Unsloth NVFP4-Fast (D4's variant) | `1c3f884b` | 22.02 | U8 16.17 B, F8 3.81 B, BF16 1.83 B | Apache-2.0 | compressed-tensors; calibration Unsloth data + UltraChat |
| Qwen | Unsloth NVFP4 | `739af1e7` | 24.67 | U8 12.94 B, F8 9.87 B, BF16 1.83 B | Apache-2.0 | publisher: slightly more accurate, slower; same calibration |
| Qwen | NVIDIA NVFP4 (`nvidia/Qwen3.6-35B-A3B-NVFP4`) | `1355db6a` | 21.82 | U8 16.42 B, F8 1.28 B, BF16 1.83 B | Apache-2.0 | ModelOpt 0.44; calibration cnn_dailymail + Nemotron-Post-Training-Dataset-v2; tested on GB300 |
| Qwen | Qwen's own FP8 (`Qwen/Qwen3.6-35B-A3B-FP8`) | `95a723d0` | 34.89 | F8 34.45 B, BF16 1.50 B | Apache-2.0 | the upstream publisher's only quantisation; no NVFP4 from Qwen exists on the Hub |
| Qwen | upstream bf16 (`Qwen/Qwen3.6-35B-A3B`) | `995ad96e` | 66.97 | BF16 35.95 B | Apache-2.0 | reference; slowest to decode |
| B rewriter | `nvidia/Gemma-4-26B-A4B-NVFP4` | `a19cfe00` | 17.50 | U8 11.42 B, F8 1.43 B, BF16 2.97 B | Apache-2.0 (card links Google's Gemma Apache-2.0 page) | ModelOpt 0.43, `nvfp4_experts_only`: only MoE experts in NVFP4, attention in BF16, FP8 KV; calibration cnn_dailymail + Nemotron-Post-Training-Dataset-v2; tested on B200; MoE backend VLLM_CUTLASS or Marlin, TP = 1; NVIDIA reports GPQA-Diamond 79.9 vs 80.3, MMLU-Pro 84.8 vs 85.0, IFEval 96.4 vs 96.6 against bf16 |
| B fallback | `google/gemma-4-26B-A4B-it` | `4d7ae498` | 48.07 | BF16 25.81 B | Apache-2.0 on the card; the linked licence page is the plain Apache-2.0 text (step review 2026-09-29; see Reviewer note) | MoE, 3.8 B active; thinking is off when the system prompt lacks `<\|think\|>`, but the model still emits empty thought tags |
| B alternative | `openai/gpt-oss-120b` | `b5c939de` | 60.77 (repository 182.32 with `original/` and `metal/`) | U8 114.66 B, BF16 2.17 B (MXFP4) | Apache-2.0 plus a usage policy | 5.1 B active; harmony format required; always reasons at some level |

The other NVFP4 uploads (RedHatAI 23.32 GiB and community ones) add nothing the table lacks.

## Options (amendment of D4)

- **A — the same Qwen rewrites and judges, on the Spark.** Weights: Unsloth NVFP4-Fast at `1c3f884b` (22.02 GiB), the variant the owner chose and C's judge variant.
  - It changes only where and how D4's model is served. Generator and judge stay the same model, so the larger same-model manual validation remains, and its sample size and stop rule must be fixed before any pilot output is read (ADR-0020 acceptance note 3).
  - C's judge was the private server's instance, with an unattested revision and a different serving stack, so "same judge as C" holds at the level of public weights only.
  - One download, one server.
- **B — a different open model rewrites; the same Qwen judges (recommended).** Rewriter: Gemma-4-26B-A4B-it, as NVIDIA's NVFP4 checkpoint at `a19cfe00` (17.50 GiB); judge as in A.
  - **Why NVFP4 rather than bf16 (owner's question, 2026-09-29).** The first version of this ADR proposed Google's bf16 checkpoint (48.07 GiB) without having searched other publishers' quantisations; there was no argument for bf16. On comparison:
    - the NVFP4 checkpoint is 30.6 GiB smaller;
    - decoding on the Spark is bound by memory bandwidth, and the experts that dominate the bytes read per token are 4-bit, so fewer bytes per token (arithmetic; throughput unmeasured);
    - with the Qwen judge it needs 39.5 GiB, so both servers fit in memory at once;
    - NVIDIA reports near parity with bf16 on its benchmarks (table).

    Rewriter quantisation is fixed across all cells and is not a confound of the OLMo comparison (D4).
  - **What bf16 would buy:** no calibration data and no dependence on the FP4 MoE kernels that the Qwen judge also uses, so one kernel failure cannot stop both roles. This is why bf16 is the fallback: it is used if the NVFP4 checkpoint fails the environment build on engineering grounds, before any project request.
  - Rewrite errors and acceptance errors come from different models. That addresses the main weakness ADR-0020's Limits name. Q2 option 1's own text said the judge should be a different model and allowed the same model only "if only one model is available"; on the Spark that constraint is gone.
  - Manual validation keeps a fixed n and stop rule and the response-congruence set, but no longer needs the enlarged same-model sample.
  - Γ2 is still read across generators (Gemma for SFT, Haiku for C) with the scaffold shared. The judge family stays shared with C (acceptance note 4).
  - Costs:
    - a further 17.5 GiB download (48.07 GiB with the bf16 fallback);
    - a second server; the environment build pins whether the two run at once (both fit in memory) or in successive passes;
    - Gemma 4 on vLLM/sm_121 is unverified, and NVIDIA's card gives no Spark command; its prompt adherence and yield under greedy decoding are unknown until the pilot;
    - the Gemma prohibited-use policy must be read before pinning. Rewriting user prompts for research fine-tuning is not an obvious prohibited use, but that is our reading, not a check. (Step review 2026-09-29: read; see Reviewer note.)
  - If Gemma fails the environment build on engineering grounds, the route falls back to A before any project request.
  - gpt-oss-120b is the named alternative rewriter and is not recommended: the harmony format and mandatory reasoning complicate greedy rewriting and output parsing, and the download must exclude two duplicate weight trees.
- **0 — no amendment.** D4 stays on the private server; the TODO server-identity item remains open and must be answered.

**Weight variant of the judge (both A and B).** The recommendation is to keep Unsloth NVFP4-Fast: it is the owner's choice and C's judge variant, and the old T-format judge validation concerns the same public weights. NVIDIA NVFP4 would remove the UltraChat-calibration coupling that ADR-0020's Limits list for Stage 3, at the cost of that continuity. Qwen FP8 is the upstream publisher's own checkpoint and needs no third-party calibration, but it is 58% larger and its MoE kernel path on sm_121 is unverified.

**Settings common to A and B, pinned by the pilot build before any output is read:**
- greedy decoding with thinking disabled;
- `max_tokens` per role;
- MoE backend, vLLM image digest, KV dtype, `--max-num-seqs` and `--gpu-memory-utilization`;
- prompt and judge versions.

Looping and truncated outputs count as sequential losses per direction (acceptance note 2).

## Decision

**Accepted 2026-09-29 with option B, NVFP4 rewriter weights and the Fast judge variant** (owner answer "B, NVFP4, Fast"):
- **Rewriter:** `nvidia/Gemma-4-26B-A4B-NVFP4` at `a19cfe00be84568a6867111c9a68c9c44fdcffe6`. Google's bf16 `google/gemma-4-26B-A4B-it` at `4d7ae4984b7db7de8f8457170b3f1a419ee76d52` only after an engineering failure of the NVFP4 weights in the environment build, and option A only if Gemma fails as a whole; either switch happens before any project request and is recorded.
- **Judge:** Unsloth Qwen3.6-35B-A3B-NVFP4-Fast at `1c3f884bc99aac2524f6d49bcbac8c88401afd66`, served on the Spark by our build.
- ADR-0020 D4's "Generator" and "Identity and validation prerequisite" bullets are amended by this ADR: Q2 is recorded as option 3 with these models, the larger same-model manual validation is replaced by the manual validation of B (fixed n and stop rule, response-congruence set), and the served revision is known because the build downloads by revision. The TODO server-identity item is closed as superseded. Every other D4 clause stays: shared scaffold, claim scope, companions, validation duties.
- Still open for the builds, as Consequences say: the pinned serving stack (image digest, MoE backend, KV dtype, batch limits, memory fraction), whether both servers run at once, the Gemma prompt-format check, and the manual-validation n and stop rule before any pilot output is read.

## Consequences

- **A or B:** the rewriter pilot runs on the Spark after ADR-0021's environment build. The build pins repository, revision and serving stack in validated YAML; the alias and API key stay out of git; the literature entries for the chosen model(s) become the licence record. `methods/compute.md` and `methods/datasets.md` §5.2 name the Spark route. Before any request, the pilot build plan fixes the manual-validation n and stop rule.
- **B additionally:** the rewriter weights (NVFP4, or bf16 after an engineering failure) pinned before the pilot; a second prompt-format check for Gemma (empty thought tags stripped by output validation), the prohibited-use policy read and recorded, and the second model's throughput measured in the pilot.
- **0:** nothing changes; the TODO server item decides the alias and revision.
- No download, serving, rewriting or training is authorised by this proposal.

## Limits

- Feasibility rests on publisher cards and release notes. The container/driver combination, sm_121 kernels, throughput and Gemma support were not run.
- Sizes are the repositories' state on 2026-09-29; revisions pin them.
- Switching machines and stacks means the SFT judge is not numerically the instance that accepted C. The coupling of C and the SFT arms through the judge becomes one of public weights only.
- The recommendation of B is a design judgement about error independence; no data show how correlated same-model rewrite and judge errors are for this pipeline.

### Reviewer note (2026-09-29, step review of the DGX plan session; not decision-bearing)

- **Sizes, pins and licence tags reproduce.** The Hub API on 2026-09-29 gives the same head revisions, root-safetensors sizes (GiB) and stored-parameter counts for all eight rows of the table, and `license:apache-2.0` for each. The KV-cache arithmetic reproduces from the upstream config at `995ad96e` (40 layers, 10 full-attention, 2 KV heads of dimension 256: 20,480 bytes per token in bf16).
- **Gemma licence.** The page the card links (`ai.google.dev/gemma/docs/gemma_4_license`, read directly) is the Apache License 2.0 text and does not incorporate the Gemma Prohibited Use Policy; the policy (last modified 2024-02-21, written for the earlier Gemma Terms of Use) appears only in the site's navigation. Its clauses concern harmful, infringing, deceptive or sexual content and professional practice; none concerns training other models or research rewriting. The earlier statement that the licence page "adds" the policy was inaccurate. Status in literature §7. The policy is still worth respecting as the publisher's stated norms, and the pilot will meet WildChat prompts with harmful requests; a Gemma refusal or a safety rewrite of such a prompt is an acceptance failure that the pilot counts per direction, not a licence question.
- **Fallback order for Gemma.** Consequences name the bf16 fallback but not whether another MoE backend of the NVFP4 weights (the card names VLLM_CUTLASS and Marlin) is tried first, as for the Qwen judge. The environment build writes that order down before it tries the first backend.

### Addendum (2026-09-29, environment build): `.env` check and the judge pin

The Identity problem above said our build removes the served-id/pin conflict. It does not: `.env` still holds `HELDOUT_JUDGE_MODEL` for the private server that judged T-heldout v2 and C, and its value is exactly the public repository id pinned here. The first commit of `configs/compute/dgx-spark.yaml` therefore failed `make check`. It was undone before any further commit; it was never pushed, and the repository has no remote. The owner chose (chat, 2026-09-29) a **narrow exception**: the `.env` check drops `repo: <id>` lines of `configs/compute/*.yaml` before it scans, so a public weight-pin id may appear there and nowhere else. Every other `.env` value, including the private endpoint, stays forbidden in every tracked file (`tests/test_repo_consistency.py::_allowed_pin_text`, AGENTS.md §9). `.env` is unchanged, so the legacy T-heldout scripts keep working.

### Addendum (2026-09-29, environment build): pinned serving backends

The environment build recorded the fallback order in `configs/compute/dgx-spark.yaml` before the first attempt (commit `55026d0`). The order is: rewriter NVFP4 `cutlass` → `marlin` → bf16 → option A; judge `flashinfer_b12x` (Unsloth's Spark command) → `marlin` → `cutlass` → Qwen FP8. On generic prompts only:
- the rewriter passed on its first attempt, so NVFP4 Gemma is served with VLLM_CUTLASS;
- the judge's `flashinfer_b12x` crashed with a CUDA illegal memory access (one engine start in the retained log; reviewer correction of "twice", 2026-09-29) during engine profiling (an engineering failure under the rule above), and `marlin` passed. The judge therefore runs Marlin weight-only FP4, which is NVIDIA's Spark command for Qwen NVFP4.

As Numerics says, the judge's arithmetic now differs from Unsloth's reference path. The switch happened before any project request. Measurements and remaining pilot duties (determinism settings: the judge's greedy repeats differed in 2 of 2) are in [`methods/compute.md`](../methods/compute.md#spark-environment-build-of-2026-09-29-measured-engineering-checks-only).

### Addendum (2026-09-30, rewriter-settings session): items "still open for the builds"

The Decision left five items open for the builds. Four are now fixed, before any project request; the plan and rule texts are in [`methods/datasets.md`](../methods/datasets.md) §5.2.1, not repeated here.
- **Pinned serving stack.** Version `sft-serving-v1` in `configs/compute/rewrite-serving.yaml` pins the image digest, MoE backend, KV dtype, batch limits and memory fraction. The loader checks each role's attempt against `dgx-spark.yaml`'s `selected_attempt`.
- **Both servers at once:** yes, at the environment build's memory fractions.
- **Gemma prompt-format check.** Output validation strips and counts any thought block. The template's thinking switch is off: no `<|think|>`, and `enable_thinking` false is sent with every request.
- **Manual-validation n and stop rule:** `configs/sft/rewrite-wildchat.yaml`, `pilot`.

The fifth item, the second model's throughput, is measured by the pilot (S9). Prompt and judge versions are `sft-rewrite-v1`, `heldout-judge-v2` (unchanged) and `sft-congruence-v1`. Prefix caching is off, and every request is repeated byte-identically to measure determinism (reported, not a gate), because the judge's greedy repeats differed in the environment build.

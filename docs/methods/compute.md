# Compute: what runs where and what it costs

## Local (Apple M1 Max, 64 GB unified memory)

- Inference and activation extraction in bf16 for models ≤ 14B (7B ≈ 14 GB, 14B ≈ 28 GB weights). Batch sizes 8–16 at 1 024 tokens are fine. 32B models do not fit in bf16; run those on a rented GPU.
- Extraction cost is small: ~2 000 prompts × all layers ≈ minutes for ≤ 4B models, tens of minutes for 7–14B.
- LoRA fine-tuning on MPS is slow and only for debugging on ≤ 2B models (`mlx-lm` or TRL on MPS with tiny data). Never for measured runs.
- SFT rewriting uses the owner's private vLLM server under ADR-0020 D4; the previous local-Qwen/Modal suggestion is not the selected route. Rewriter throughput and sequential yield are measured in its separate build pilot before bulk generation.
- **Llama-3.1-8B family (EXP-006, ADR-0011).** The base is bf16 on the Hub (14.97 GiB of root safetensors; its `original/consolidated.00.pth` is not fetched), the three `nyu-dice-lab` SFT arms are stored in **float32** (29.93 GiB each) and are cast to bf16 at load, so the download and the transient disk cost double while extraction is unchanged. Measured download pace is ~6 MB/s, so the four arms of option 2 are ~5 h of downloading on top of ~1.2–1.5 h of extraction each.
- **Disk is the binding local constraint, not memory.** On 2026-09-22: 138 GiB free, `artifacts/` 97 GB, the Hugging Face cache 159 GiB (~98 GiB of it the seven OLMo-3-7B repos). Weight files of a 7–8B checkpoint are deleted from the Hugging Face cache once its activations are cached (`artifacts/activations/<model>/<dataset>/`): the caches are what the probes read, and the weights are re-downloadable. Every multi-checkpoint experiment states its peak in the README.

## Modal (USD 30/month credit, resets monthly)

- Historical measured-SFT default; the current route is ADR-0019 B1 below. Planning assumptions (verify current prices before each experiment): A100-80GB ≈ USD 2–2.5/h, H100 ≈ USD 4/h.
- Throughput estimate for 7B LoRA (bf16, packed, 2 048 tokens): ~5–7 k tokens/s on an A100. A pilot run of ~12 M tokens (6 M assistant tokens × 2 epochs) ≈ 30–40 min ≈ USD 1.5–2.5, plus extraction/eval overhead. Measure on the first run and update this table.
  - **Full-review correction (2026-09-29, arithmetic, not measured).** With the recipe's gradient checkpointing, this rate would need 69–97% of the A100's dense BF16 peak. Tokens processed also include prompts and template tokens, not only loss tokens. [ADR-0019](../decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md) G2 gives the planning range, a per-run cost about 2–3 × the figure above, and the run counts that five or more seeds per arm imply. The "Stage 2 ≈ USD 15–25 (9 runs)" line below predates that seed requirement. Neither figure should be used for planning until the trainer smoke measures one run.
- Budget per stage: Stage 2 ≈ USD 15–25 (9 runs); Stage 3 ≈ USD 70–110 (30 + 12 runs); Stage 4 ≈ USD 20–60.
- Rule: write the cost estimate in the experiment README before launching; launch one seed of every condition first.
- Artifacts (adapters, activations of fine-tuned models) live in a Modal volume named in the experiment README; download only the small results.

## Route for measured SFT (ADR-0019 B1, accepted 2026-09-29)

DGX Spark first, Modal for overflow or cross-checks. Before any run on the Spark, a DGX plan session proposes its ADR (AGENTS.md §10) and the trainer smoke measures one frozen-recipe run; that measurement replaces the planning arithmetic above and in ADR-0019 G2. All seeds of one contrast run on one platform, or platform becomes a recorded factor. The pilot's owner-selected run count, explicit no-finite-time-cap answer, Strengthen sizing and score-blind drop order are in [ADR-0020](../decisions/ADR-0020-symmetric-sft-intervention-design.md) D13. Its ledger includes the corrected conditional rewriting volume; real filtering/yield, exact-fill reserve, actual packing and overheads remain to be measured. That design decision supplies inputs to the separate DGX plan, not an environment plan, download estimate or launch approval.

## Alternatives

- RunPod / Vast.ai A100 or 4090 by the hour (≈ USD 0.35–2/h) to compress Stage 3 into days instead of months. Avoid QLoRA on 24 GB cards for measured conditions (quantisation confound).
- DGX Spark (possible SSH access): would allow full fine-tuning of 7B and 14B transfer checks. Requires an ADR before use.
  - Public numbers (read 2026-09-26; second-hand, not measured here; the NVIDIA figures were re-read against the blog by the reviewer on 2026-09-26, verified): GB10, 128 GB unified memory at 273 GB/s ([LMSYS review](https://www.lmsys.org/blog/2025-10-13-nvidia-dgx-spark/)). NVIDIA's [blog of 2025-10-24](https://developer.nvidia.com/blog/how-nvidia-dgx-sparks-performance-enables-intensive-ai-tasks) gives two inconsistent sets for Llama 3.1 8B LoRA (batch 4, seq 2 048): 53 658 tok/s in the text, 6 970 tok/s in Table 1, both counted as batch × steps × seq_len / time (nominal, padded tokens); precision unstated. Even 6 970 tok/s would need ≈ 220 TFLOPS at ≈ 4 × 8 B FLOP per LoRA token, far above the ≈ 100 TFLOPS BF16 users report, so neither is a usable planning figure. An independent comparison finds an RTX 4090 ≈ 3–4× faster in training ([mrdbourke/gpu-benchmarking](https://github.com/mrdbourke/gpu-benchmarking), no per-task numbers in its README). Full fine-tuning of Llama-3.1-8B at 16k context, batch 16, bf16 fits (≈ 80% memory peak, ≈ 8 h per epoch on ToolACE's 11k conversations; [PyTorch blog](https://pytorch.org/blog/unlock-reasoning-in-llama-3-1-8b-via-full-fine-tuning-on-nvidia-dgx-spark/)). One user reports memory fragmentation and hangs in long LoRA sessions ([AIXplore](https://ai.rundatarun.io/practical-applications/dgx-lab-benchmarks-vs-reality-day-4)). Planning estimate (arithmetic, not measured): ≈ 3–4× slower than one A100 per run, so the ≈ 12 M-token pilot run above takes ≈ 2 h and Stage 3's ≈ 42 runs ≈ 4 days of machine time at no cost. Its decode bandwidth is below the local M1 Max's 400 GB/s, so it would not speed up generation-bound inference much. The first Spark session measures one frozen-recipe run before any plan relies on it.

## Evaluation harness

`lm-eval` (lm-evaluation-harness) for MMLU 5-shot (`--num_fewshot 5`, `--limit` per subtask for a cheap subset), IFEval and GSM8K; AlpacaEval-2 length-controlled win rate with a local judge only if chat quality must be compared. `--model vllm` on rented GPUs for speed.

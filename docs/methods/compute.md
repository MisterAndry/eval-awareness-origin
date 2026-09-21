# Compute: what runs where and what it costs

## Local (Apple M1 Max, 64 GB unified memory)

- Inference and activation extraction in bf16 for models ≤ 14B (7B ≈ 14 GB, 14B ≈ 28 GB weights). Batch sizes 8–16 at 1 024 tokens are fine. 32B models do not fit in bf16; run those on a rented GPU.
- Extraction cost is small: ~2 000 prompts × all layers ≈ minutes for ≤ 4B models, tens of minutes for 7–14B.
- LoRA fine-tuning on MPS is slow and only for debugging on ≤ 2B models (`mlx-lm` or TRL on MPS with tiny data). Never for measured runs.
- Rewriting prompts (Stage 3) with `Qwen3-14B` locally is feasible but slow (~10–20 tokens/s); prefer vLLM on Modal for tens of thousands of rewrites.
- **Llama-3.1-8B family (EXP-006, ADR-0011).** The base is bf16 on the Hub (14.97 GiB of root safetensors; its `original/consolidated.00.pth` is not fetched), the three `nyu-dice-lab` SFT arms are stored in **float32** (29.93 GiB each) and are cast to bf16 at load, so the download and the transient disk cost double while extraction is unchanged. Measured download pace is ~6 MB/s, so the four arms of option 2 are ~5 h of downloading on top of ~1.2–1.5 h of extraction each.
- **Disk is the binding local constraint, not memory.** On 2026-09-22: 138 GiB free, `artifacts/` 97 GB, the Hugging Face cache 159 GiB (~98 GiB of it the seven OLMo-3-7B repos). Weight files of a 7–8B checkpoint are deleted from the Hugging Face cache once its activations are cached (`artifacts/activations/<model>/<dataset>/`): the caches are what the probes read, and the weights are re-downloadable. Every multi-checkpoint experiment states its peak in the README.

## Modal (USD 30/month credit, resets monthly)

- All measured SFT runs. Planning assumptions (verify current prices before each experiment): A100-80GB ≈ USD 2–2.5/h, H100 ≈ USD 4/h.
- Throughput estimate for 7B LoRA (bf16, packed, 2 048 tokens): ~5–7 k tokens/s on an A100. A pilot run of ~12 M tokens (6 M assistant tokens × 2 epochs) ≈ 30–40 min ≈ USD 1.5–2.5, plus extraction/eval overhead. Measure on the first run and update this table.
- Budget per stage: Stage 2 ≈ USD 15–25 (9 runs); Stage 3 ≈ USD 70–110 (30 + 12 runs); Stage 4 ≈ USD 20–60.
- Rule: write the cost estimate in the experiment README before launching; launch one seed of every condition first.
- Artifacts (adapters, activations of fine-tuned models) live in a Modal volume named in the experiment README; download only the small results.

## Alternatives

- RunPod / Vast.ai A100 or 4090 by the hour (≈ USD 0.35–2/h) to compress Stage 3 into days instead of months. Avoid QLoRA on 24 GB cards for measured conditions (quantisation confound).
- DGX Spark (possible SSH access): would allow full fine-tuning of 7B and 14B transfer checks. Requires an ADR before use.

## Evaluation harness

`lm-eval` (lm-evaluation-harness) for MMLU 5-shot (`--num_fewshot 5`, `--limit` per subtask for a cheap subset), IFEval and GSM8K; AlpacaEval-2 length-controlled win rate with a local judge only if chat quality must be compared. `--model vllm` on rented GPUs for speed.

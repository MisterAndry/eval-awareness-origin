# Compute: what runs where and what it costs

## Local (Apple M1 Max, 64 GB unified memory)

- Inference and activation extraction in bf16 for models ≤ 14B (7B ≈ 14 GB, 14B ≈ 28 GB weights). Batch sizes 8–16 at 1 024 tokens are fine. 32B models do not fit in bf16; run those on a rented GPU.
- Extraction cost is small: ~2 000 prompts × all layers ≈ minutes for ≤ 4B models, tens of minutes for 7–14B.
- LoRA fine-tuning on MPS is slow and only for debugging on ≤ 2B models (`mlx-lm` or TRL on MPS with tiny data). Never for measured runs.
- Rewriting prompts (Stage 3) with `Qwen3-14B` locally is feasible but slow (~10–20 tokens/s); prefer vLLM on Modal for tens of thousands of rewrites.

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

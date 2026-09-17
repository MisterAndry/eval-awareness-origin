# ADR-0003: OLMo-3-7B as the base model for the SFT ablation

**Date:** 2026-09-17
**Status:** accepted

## Context
Stages 2–3 fine-tune one base model under several data conditions. We need (a) a genuinely pre-trained base whose pretraining data is known, (b) an official SFT checkpoint and its SFT data so that the strength of our LoRA intervention can be calibrated against "real" SFT, (c) a permissive licence, (d) a size that runs locally for probing (bf16 on 64 GB) and cheaply on a rented A100 for LoRA.

## Options considered
1. **`allenai/Olmo-3-1025-7B`** (Apache-2.0, ungated). Fully open pretraining data; official chain Base → Instruct-SFT → Instruct-DPO → Instruct (+ Think chain); SFT data public (`allenai/Dolci-Instruct-SFT`, ODC-BY, with a `source_dataset` column). Directly comparable with Heidari et al. (2026) and Bharadwaj & Kirk (2026), who used the same ladder. Weaker capabilities than Qwen3-8B. No intermediate SFT checkpoints on the Hub (only `main`).
2. **`Qwen/Qwen3-8B-Base`** (Apache-2.0, ungated). Stronger model, clean base/post-trained pair. But pretraining data is undisclosed and likely already contains instruction-style data, which muddies "origin" claims; no official SFT data for calibration.
3. **Both from the start.** Doubles Stage 2–3 cost (~USD 150–200 total) for a transferability check that can be done later on two arms only.

## Decision
Option 1: OLMo-3-7B is the primary base model. Qwen3-8B-Base is used only in Stage 4 to check transfer on the two main 2×2 arms. Local pipeline debugging uses `Qwen/Qwen3-1.7B-Base` (cached, cheap) and does not produce measured results.

## Consequences
- Stage 2 gains a calibration arm (LoRA on a Dolci subsample vs. the official `Olmo-3-7B-Instruct-SFT`).
- Within-SFT emergence curves are not available from published checkpoints; if needed we save our own LoRA checkpoints every N steps.
- Absolute AUROC levels will be lower than for frontier-adjacent models; claims are positioned as "science of eval-awareness on open models", not statements about frontier systems.

# EXP-070-s3-instruct-wild-sft: Archived WildChat SFT on official final Instruct

**Status:** done, artifact-ready (run 2026-12-04, code `47e8c9b`).
**Stage / research direction:** Stage 3, paired behavioral follow-up after EXP-068.
**Question:** Can one archived `wild_free` adapter be produced from the official final OLMo-3-7B-Instruct checkpoint for a future paired comparison?

## Design

One seed (`0`) on Spark B. Starting checkpoint `allenai/Olmo-3-7B-Instruct`, revision `6e5971d9eba42665f5bd5a0fcf047f299e1dccc`. Archived EXP-017 `wild_free` selection, 15,910 exchanges, A1 template, rank-32 rsLoRA, alpha 64, 6,000,000 assistant-loss labels per pass, two epochs, bf16, 2,048-token packing. The pinned prepared arm digest is `4f3c44165593af926400e935e46f46e976239dc1517295c5f77dafba17916d61` and packed digest is `4ba9732513957e2e73ecab731b3f08860edc8faf0b3f82cd957a8ade98380571`.

## Admission result

The single guarded run exited 0. It completed 122 optimizer steps and 12,000,000 trained assistant-loss labels with 15,900,492 processed input tokens. The final adapter is 319,876,032 bytes with SHA-256 `fedfa96db3af2d55c01280211c8e81395ea3270936e3337b5e890b667d9abc59`. Seven intermediate adapters were retained at steps 15, 30, 46, 61, 76, 91 and 107. The run's held-out curve ended at NLL 1.1893 over 43,500 tokens. This curve is a training diagnostic, not a final capability result.

The final adapter metadata records the official Instruct base, rank 32, alpha 64 and rsLoRA. The complete run bundle, watchdog history, receipts and checkpoints are under `artifacts/EXP-070-recovery/` locally. The three private staged inputs were removed from Spark after local fetch and digest verification.

## Limits and next

One training seed gives no estimate of training-seed variation. This artifact establishes no behavioral or general capability effect. A future authorized comparison must register its before/after bank, inference protocol, capability controls and result review separately.

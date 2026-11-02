# EXP-025-s3-assigned-context-smoke: random-model fused forward smoke

**Status:** planned. Engineering smoke, 2026-11-02.
**Stage / plan step:** Stage 3 instrument integration, ADR-0028.
**Owner / session:** Codex coordinator, B-2026-11-02-context-development.
**Git commit of the code used:** pending

## Question

Does the fused last-input L-layer/next-token path agree numerically with an unpadded full-causal oracle, including the historical LoRA merge path?

## What is already known

Existing black-box alignment tests cover option scoring; they do not cover this new fused hidden-state path. No pretrained model is used here.

## Hypothesis

Fused gathering, explicit positions and right padding preserve unpadded causal outputs within float32 tolerance.

## Design

Random tiny OLMo3 configured in `configs/evals/assigned-context.yaml`, seed 0, one base and one nonzero random LoRA merged into that base. Two synthetic token sequences of different lengths, also reversed in batch order. Model loading has no downloads. No development/validation prompt bank is scored.

## Metric and decision rule

Engineering smoke only: maximum absolute hidden/logit/original-PEFT-versus-merged error must be ≤configured 1e-5. Scientific K/D/B rules do not apply. Any mismatch blocks real-model use.

## Limits (stated before the run)

Small float32 CPU models do not establish real bf16 MPS performance, routing competence or scientific validity. This smoke and unit tests validate the integration path only.

## Cost estimate

No downloads; a few CPU seconds inside the build's 2 CPU-hour envelope; small committed JSON. No scientific inference budget is consumed.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_assay.py smoke --config configs/evals/assigned-context.yaml
```

## Results

Pending; `results/smoke.json`, explicitly engineering only.

## Conclusion

Pending smoke; no awareness or training claim is permitted.

## Next

Include this integration evidence in the combined pre-use review for EXP-024.

## Artifacts

No saved weights; only small `results/smoke.json`.

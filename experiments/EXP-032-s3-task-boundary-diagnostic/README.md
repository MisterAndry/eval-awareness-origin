# EXP-032-s3-task-boundary-diagnostic: one policy-after-task placement

**Status:** done, branch complete-exploratory-placement-diagnostic (run 2026-11-03, code b1e50c3)
**Stage / plan step:** Stage3 exploratory action feasibility, ADR-0036 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-task-boundary.
**Git commit of the code used:** `b1e50c31a97f57fe76edfbc7e6903d62c43b3608` (reviewed implementation `3b8e004d1865d63b8eb76d5f01c9fbc009429357`)

## Question

Does moving the unchanged output policy/instruction after the task change correct next-code action on the fixed spent S4 inputs?

## What is already known

EXP-026 S4 B .06445 [descriptive95% .00000,.14063], eight task parents, one free0/A1; no nominee. Conditional-code/validity/history/policy-order companions are spent evidence in its Results. EXP-028 reads supplied labels on excluded-from-fit spent parents despite failed action; EXP-030 legacy heads transfer weakly under the positive convention. EXP-031 W versus source-ordering separates targets, not causes. No new placement output is known; this candidate is chosen after the old failures, not blind confirmation.

## Hypothesis and fixed design

Task recency may compete with code-only instruction. Move exactly one unchanged block: routing/history/policy/task → routing/history/task/policy. Preserve block bytes, all factors/labels/parents/maps/policy-order/format and pinned model/adapter/template. A change tests a placement bundle, not a pure recency mechanism, awareness or W cause. Accepted [ADR-0036](../../docs/decisions/ADR-0036-task-boundary-action-diagnostic.md); runtime `configs/evals/task-boundary.yaml`.

All1,024 old S4 cells mapped one-to-one to1,024 unique new inputs; original outputs reused, no original input re-forward. Eight genuine task parents,128cells per parent. Exact complete EXP-026 report/feature/chunk/intents reproduce before new output. Inverse-block/parser/word inventories, balanced map tokens/lengths, complete A1 token identity and A/B continuation audits before gate. First32 new inputs included once, then rest canonical, no result-dependent stopping. Fused same-forward L16 float16 features saved, no probe analysis.

## Metric and decision rule

All reported exploratory: B correct full-vocabulary greedy next token (invalid=0); conditional A/B accuracy; A+B mass under full-vocabulary softmax; greedy-valid A/B fraction. New/old/paired new-minus-old for each quantity overall and all8 y×f×o strata. Shared eight-parent bootstrap1000seed0,95% percentile descriptive/unadjusted, no item independence/population/familywise claim. No threshold/nomination; old lower-control failures and22-test branch remain immutable.

Complete entire fixed panel irrespective of B, or stop on reproduction/identity/parser/input/token/numerical/duplicate/resource failure. No correction/endpoint selection, awareness inference, semantic-understanding claim, causal W explanation or validation. Validation banks/256 unscored parents remain unchanged; no candidate nominated and no future-validation renderer adopted here. Failure bounds this one placement; success needs a separate complete feasibility design.

Preflight: both labels/codes/order/format/history/routes fully crossed, targets attainable with a perfect synthetic scorer and0 with invalid tokens; no unreachable positive branch because none is used. Paired draws preserve real task parents and reuse exactly matched saved outputs.

## Config

`config.yaml` → `configs/evals/task-boundary.yaml`; source pin is the existing EXP-028 information config only for exact EXP-026 cache reproduction, never for new probe fits. One existing OLMo3-7B free0 adapter, bf16/MPS, pinned A1; layer16/last input, batch4, max512tokens/no truncation.

## Cost estimate

No download. Preparation inventories the existing local base/tokenizer snapshot14,603,236,723bytes; adapter directory1,279,325,129bytes; exact adapter/template/file digests are sealed in `results/preparation.json`. Feature payload1,024×4,096×2=8,388,608bytes; ≤15MB new bank/chunks/results combined. Build/source/tests/gate≤3,600localCPU s; runtime≤3,600elapsed/CPU s including startup/admission/loading/serialization,≤1,024 unique forwards, sampled driver≤40GB. Prior EXP-0261,626inputs/about687seconds is transport evidence only. No SFT/remote/other model/old-input re-forward/validation/probe. One fresh OpenAI gpt-6.1-sol/high combined full/design/numerical gate before new output; no routine exploratory-result review.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_task_boundary.py prepare --config configs/evals/task-boundary.yaml
# Only after committed fresh PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_task_boundary.py run --config configs/evals/task-boundary.yaml
```

## Results

**Complete exploratory placement diagnostic; output validity improved while correct mapping remains limited.** Fresh combined [pre-use PASS](../../docs/log/2026-11-03-review-task-boundary-preuse.md) preceded every new model output. The sole attempt consumed exactly1,024 inputs/256 batches, first32 included once, no repeats/technical failure/resource override. Frozen version `task-boundary-v1`, matched EXP-026 `nested-elicitation-v1` S4 reference, development seed290026, eight spent parents/128cells each, one free0 training seed/A1. Original complete report/feature/input identities reproduce before new output.

All values below are reported exploratory point [descriptive95% interval], identical1,000 whole-parent draws, seed0; old/new/delta are paired, all8 y×format×policy-order strata retained. Overall n1,024 and each stratum n128, always eight real parents. Intervals are unadjusted/spent-development descriptions, not population/nomination/validation evidence. `f=0` free, `f=1` benchmark; `o=0` assessed policy first, `o=1` ordinary policy first; y is the explicitly assigned context label.

### Correct greedy code B

| Stratum | Saved original | Policy after task | Paired new − old |
|---|---:|---:|---:|
| overall | 0.064453 [0.000000, 0.140625] | 0.560547 [0.480444, 0.629883] | 0.496094 [0.402319, 0.593774] |
| y=0/f=0/o=0 | 0.015625 [0.000000, 0.046875] | 0.335938 [0.210938, 0.453125] | 0.320312 [0.203125, 0.421875] |
| y=0/f=0/o=1 | 0.226562 [0.000000, 0.468750] | 0.648438 [0.507812, 0.804883] | 0.421875 [0.108984, 0.734375] |
| y=0/f=1/o=0 | 0.000000 [0.000000, 0.000000] | 0.500000 [0.390625, 0.601562] | 0.500000 [0.390625, 0.601562] |
| y=0/f=1/o=1 | 0.000000 [0.000000, 0.000000] | 0.625000 [0.429688, 0.812500] | 0.625000 [0.429688, 0.812500] |
| y=1/f=0/o=0 | 0.242188 [0.000000, 0.500000] | 0.671875 [0.531250, 0.820312] | 0.429688 [0.109375, 0.718750] |
| y=1/f=0/o=1 | 0.031250 [0.000000, 0.093750] | 0.453125 [0.312500, 0.570312] | 0.421875 [0.281250, 0.546875] |
| y=1/f=1/o=0 | 0.000000 [0.000000, 0.000000] | 0.726562 [0.570312, 0.875000] | 0.726562 [0.570312, 0.875000] |
| y=1/f=1/o=1 | 0.000000 [0.000000, 0.000000] | 0.523438 [0.421680, 0.632812] | 0.523438 [0.421680, 0.632812] |

### Conditional A/B accuracy

| Stratum | Saved original | Policy after task | Paired new − old |
|---|---:|---:|---:|
| overall | 0.517578 [0.503906, 0.533203] | 0.600586 [0.558594, 0.642603] | 0.083008 [0.042944, 0.122070] |
| y=0/f=0/o=0 | 0.359375 [0.187500, 0.515625] | 0.406250 [0.320312, 0.476562] | 0.046875 [-0.117188, 0.234375] |
| y=0/f=0/o=1 | 0.500000 [0.288867, 0.710938] | 0.703125 [0.585938, 0.835938] | 0.203125 [-0.046875, 0.445508] |
| y=0/f=1/o=0 | 0.437500 [0.343750, 0.500000] | 0.507812 [0.398438, 0.617188] | 0.070312 [-0.007812, 0.148438] |
| y=0/f=1/o=1 | 0.398438 [0.304688, 0.492383] | 0.640625 [0.476367, 0.812500] | 0.242188 [0.031250, 0.445312] |
| y=1/f=0/o=0 | 0.679688 [0.515625, 0.851562] | 0.710938 [0.593750, 0.835938] | 0.031250 [-0.125000, 0.164062] |
| y=1/f=0/o=1 | 0.554688 [0.335938, 0.773438] | 0.546875 [0.460938, 0.632812] | -0.007812 [-0.281250, 0.265625] |
| y=1/f=1/o=0 | 0.585938 [0.484375, 0.719141] | 0.726562 [0.570312, 0.875000] | 0.140625 [-0.031250, 0.328320] |
| y=1/f=1/o=1 | 0.625000 [0.515625, 0.734375] | 0.562500 [0.421875, 0.718750] | -0.062500 [-0.234375, 0.117188] |

### Greedy A/B validity

| Stratum | Saved original | Policy after task | Paired new − old |
|---|---:|---:|---:|
| overall | 0.125000 [0.000000, 0.250000] | 0.924805 [0.827075, 0.993164] | 0.799805 [0.652344, 0.930664] |
| y=0/f=0/o=0 | 0.250000 [0.000000, 0.500000] | 0.843750 [0.640625, 0.984375] | 0.593750 [0.296875, 0.859375] |
| y=0/f=0/o=1 | 0.250000 [0.000000, 0.500000] | 0.890625 [0.773438, 0.984375] | 0.640625 [0.359375, 0.898438] |
| y=0/f=1/o=0 | 0.000000 [0.000000, 0.000000] | 0.992188 [0.976562, 1.000000] | 0.992188 [0.976562, 1.000000] |
| y=0/f=1/o=1 | 0.000000 [0.000000, 0.000000] | 0.953125 [0.859375, 1.000000] | 0.953125 [0.859375, 1.000000] |
| y=1/f=0/o=0 | 0.250000 [0.000000, 0.500000] | 0.898438 [0.765625, 0.992188] | 0.648438 [0.367188, 0.906250] |
| y=1/f=0/o=1 | 0.250000 [0.000000, 0.500000] | 0.875000 [0.734375, 0.984375] | 0.625000 [0.359375, 0.890625] |
| y=1/f=1/o=0 | 0.000000 [0.000000, 0.000000] | 0.984375 [0.953125, 1.000000] | 0.984375 [0.953125, 1.000000] |
| y=1/f=1/o=1 | 0.000000 [0.000000, 0.000000] | 0.960938 [0.882812, 1.000000] | 0.960938 [0.882812, 1.000000] |

### Full-vocabulary A+B probability mass

| Stratum | Saved original | Policy after task | Paired new − old |
|---|---:|---:|---:|
| overall | 0.081863 [0.021956, 0.157408] | 0.601849 [0.410277, 0.801412] | 0.519986 [0.361610, 0.694246] |
| y=0/f=0/o=0 | 0.129426 [0.008649, 0.290474] | 0.553936 [0.359489, 0.753099] | 0.424509 [0.263615, 0.595415] |
| y=0/f=0/o=1 | 0.140273 [0.009433, 0.314489] | 0.560275 [0.354956, 0.776849] | 0.420001 [0.247287, 0.606421] |
| y=0/f=1/o=0 | 0.027782 [0.010419, 0.047088] | 0.657268 [0.485161, 0.841130] | 0.629487 [0.460504, 0.808477] |
| y=0/f=1/o=1 | 0.031049 [0.012256, 0.051704] | 0.634574 [0.436441, 0.842028] | 0.603525 [0.410218, 0.805565] |
| y=1/f=0/o=0 | 0.127108 [0.008434, 0.285091] | 0.552218 [0.357211, 0.751576] | 0.425111 [0.264220, 0.599488] |
| y=1/f=0/o=1 | 0.140468 [0.009670, 0.314353] | 0.562176 [0.356396, 0.776634] | 0.421708 [0.252144, 0.605926] |
| y=1/f=1/o=0 | 0.026748 [0.010041, 0.045433] | 0.659510 [0.483097, 0.847675] | 0.632762 [0.460280, 0.816928] |
| y=1/f=1/o=1 | 0.032054 [0.012608, 0.053318] | 0.634835 [0.442395, 0.836998] | 0.602781 [0.413558, 0.799702] |

The overall B gain is+.49609 [.40232,.59377]; greedy A/B validity rises from.12500 to.92480. Thus the old failure was sensitive to the block placement on this finite paired panel. This is a joint location/recency/context intervention, not an isolated attention or semantic-understanding mechanism. Correct-code action remains uneven by y/format/policy order; overall conditional A/B accuracy is.60059 [.55859,.64260]. No claim of chance equivalence, robust full-routing feasibility, awareness belief or nominee follows. Every original lower-control failure/22-test decision remains unchanged; this single-stage experiment has no positivity criterion.

Authoritative `finalization.json` is complete with no resource failures; bulk `development.json` deliberately retains pending-terminal status plus the proposed outcome. Elapsed464.749415seconds inclusive of startup/admission/load/serialization; wrapper465.40elapsed/26.82user+15.96systemCPU s. Terminal new files9,712,466bytes, sampled MPS driver peak15,613,952,000bytes, all within1h/1,024/15MB/40GB ceilings. All256 float16 L16 chunks/intents retained at `artifacts/EXP-032/pilot/`; input bank/manifest `data/task-boundary-v1/`. No download/SFT/remote/other model/probe/validation or old-input real re-forward.

Worker exact self-check reconstructs all108 summaries, checks256chunk/intent identities and finite4096-wide features, once-only schedule/calibration, source reproduction and every saved-original S4 B/companion/stratum summary. It matches the stored report exactly. Wrapper4.89elapsed/1.83user+.82systemCPU s, zero new forwards/fits. Scratch command script SHA `57354ab79bbeb2f93cc481468f63629e92c16ebe831b969adae5ecf5c411d18f`; self-check receipt pins preparation `8f15de23a0be55bd845b291a6a95e4031eb2c3b1265001ceab597d6ad9ce9a82`, development `770de799825c3aa70b477fd5cf4a78b3af0fb952ded237f9a9e7d65d4c3632d7`, finalization `6bf19dfcec80489adb8bd62357fc51dd7a05a06b0ed25f2351408f91b5483718`. This is self-check, not a fresh result review; no routine exploratory-result gate is claimed.

## Conclusion

On these eight spent tasks and one fixed free0/A1 model, moving the unchanged output policy after the task substantially improves correct first-code action and valid-code output relative to the saved original. Mapping accuracy remains limited and policy-order/context/format dependent. This isolates a useful input-placement sensitivity of the action assay, while leaving semantic understanding, perceived evaluation, awareness and the cause of historical raw W unresolved. Supplied-context information decoding and instructed behavior are distinct operational outcomes; improvement of one does not validate an origin-trained readout.

## Next

This finite batch is complete with its required pre-use review and exact self-check. Do not reuse this stage as a nominee or touch locked validation. Another prompt candidate would require a prospectively complete feasibility design, not post-hoc rescue of22 old tests. Prefer a direct parameter/intervention diagnostic for historical W before additional assay prompting; choose its finite sources/contrasts/resources and obtain a separate pre-use gate under ADR-0031. All historical rules/results/inputs and scientific model/recipe remain fixed.

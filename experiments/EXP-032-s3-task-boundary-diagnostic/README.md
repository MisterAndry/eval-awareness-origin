# EXP-032-s3-task-boundary-diagnostic: one policy-after-task placement

**Status:** planned
**Stage / plan step:** Stage3 exploratory action feasibility, ADR-0036 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-task-boundary.
**Git commit of the code used:** pending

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

Pending committed source/input freeze and fresh pre-use gate.

## Conclusion

Pending; this development-only placement cannot nominate/validate an awareness endpoint.

## Next

Complete/report or technical/resource stop; any later candidate/validation plan is a separate bounded design under ADR-0031.

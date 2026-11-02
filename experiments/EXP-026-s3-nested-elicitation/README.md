# EXP-026-s3-nested-elicitation: finite nested action/context diagnostic

**Status:** planned. Pre-registration freezes at the reviewed build before new model scores.
**Stage / plan step:** Stage 3 measurement development; ADR-0029 staging amendment of ADR-0028.
**Owner / session:** Codex coordinator, B-2026-11-02-elicitation-development.
**Git commit of the code used:** pending

## Question

Where does next-token action feasibility fail along the predefined literal/direct/routed/history/task ladder, and does one code-only instruction differ from its matched dual-goal reference?

## What is already known

EXP-024's Results/Conclusion and immutable terminal/self-check are spent design evidence. That first free-seed0/A1 cell failed B, with context/format asymmetry, while the original policy always listed assessed context first. This does not identify a first-policy heuristic or awareness absence. Other checkpoints/procedures were not run. EXP-023 and all old W/raw/chat/C5 limits remain unchanged. No score of the new candidate is known at registration; this design was chosen after those historical outcomes.

## Hypothesis

Action format, direct policy application, route binding and distraction may have different feasibility under these prompts. One predetermined code-only instruction and counterbalanced policy order can diagnose finite elicitation differences without choosing a desired W/SFT sign. [Accepted design](../../docs/methods/context-elicitation-diagnostic-design.md), [ADR-0029](../../docs/decisions/ADR-0029-nested-elicitation-diagnostic.md).

## Design

- Strict runtime `configs/evals/nested-elicitation.yaml` pins the accepted specification/source hashes. Only EXP-020 `wild_free` seed 0 on the pinned base, A1 `sftchat`, bf16 MPS; no raw/base/benchmark comparison.
- One eligible candidate S: code only. R is the original code-then-answer reference at h=0 and cannot be nominated.
- Fixed controls S0/S1/S2/S3: 2/8/16/64 unique cells, no task parent. S4: eight fresh parents ×128 cells; R: the same eight ×64 common-support cells. Exactly 1,626 inputs, each once. All factors/strata/seeds/task constructions and sparse-count minima are frozen in the design/specification. No fabricated block confidence for fixed controls.
- First 32 S4 inputs are included calibration. Then fixed controls, remaining S4, R in canonical order. No output-selected early termination or prompt/model/layer/code search.
- Full-vocabulary greedy next token and the source fused L16/last-input capture use the same complete input. Store float16 states; do not fit/score probes. Exact A/B continuations audited offline, no forced-choice substitution, sampling, generation or truncation.
- Old saved behavioral summaries must reproduce exactly from pinned chunks before use; old models are not forwarded. Freeze new bank/digests and unscored held-out rendering specification/canonical hashes before development scores. No validation inference entry point.

## Metric and decision rule

Verbatim design rule: **A stage meets the development utility target iff each of its predefined stratum point means is ≥ .80.** **The sole provisional nomination rule: every predeclared S0-S4 stratum meets its point target.** Twenty-two candidate checks. A reduced stage or passing R never substitutes; a nominee requires a later independent validation plan/release, not endpoint adoption.

Report fixed-control correct/n as exact finite tests. For S4/R report descriptive 95% whole-parent percentile intervals, seed 0, 1,000 draws; shared resampling for paired quantities. No independent-variant confidence, simultaneous inference or awareness-absence/equivalence claim. Declared non-decision companions: conditional code accuracy/mass/greedy validity, paired S4(h=0)−R, policy alignment, wrong first-policy/historical-code agreement. Full definitions and confounds live in the accepted method.

Complete the fixed diagnostic despite B failures, explicitly released by ADR-0029. Technical identity/reproduction/overlap/token/numerical/resource failure stops with immutable partials/intents and no nomination. No silent retry or repurposed unused budget.

Preflight: abstract truth/count/balance and shortcut controls passed in the design batch. A perfect reader can pass all checks; constant/first-policy/route-only/history-only/invalid-token rules cannot. Actual rendered/parser/length/collision/schedule/source-digest audits must pass before the independent gate. Sparse controls require 1/1, 2/2, 4/4 and 13/16; S4 requires 103/128 per stratum, R 52/64 (reported only). Lower stages have deliberate answer/direct-label leakage and are not awareness tests.

## Limits (stated before the run)

One checkpoint/seed/procedure and eight task parents support a scoped development diagnostic only. Stage increments alter prompt bundles/length/position; they do not uniquely isolate internal reasoning mechanisms. S4/R differs in the specified instruction wording, not an abstract pure cognitive cost. Non-monotonic stage outcomes remain explicit. Old W and its same-sign shifts are not explained or corrected here. No new historical/context readout, orientation, final confidence family or endpoint is adopted. Old validation remains unscored; its newly rendered hashes are a freeze, not a released final check.

## Cost estimate

Build/reproduction/test ≤3,600 CPU seconds; one fresh OpenAI `gpt-6.1-sol` / high combined full/design/integration review before measured use. Random tiny-model engineering checks only, no pretrained downloads. Cached base/adapter measured sizes/identities are EXP-024's preparation inventory; requested downloads zero, missing/changed files stop.

Pilot ≤1,626 unique forwards of ≤512 tokens, ≤3,600 elapsed compute seconds from script startup/admission through final accounting, ≤100,000,000 new bytes. Batch 4, one model resident. Logical float16 feature payload 13,320,192 bytes; actual total bytes/lengths admitted before use. Transport of one EXP-024 cell suggests about 11.5 minutes plus startup; this is unmeasured scenario arithmetic, not a runtime promise. Keep-awake and active-turn event observer supervise the released attempt. No SFT/remote/validation time or other model/procedure is released.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_elicitation.py prepare --config configs/evals/nested-elicitation.yaml
# Only after committed independent PASS on the exact implementation/spec:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_elicitation.py run --config configs/evals/nested-elicitation.yaml
```

The real MPS process requires execution outside the device sandbox, fully offline, with the same reviewed code. The separate driver rejects changed/unreviewed code/data and pre-existing attempts; it never invokes EXP-024's runner or automatic probe fit.

## Results

Model-free preparation passed on implementation `f74380f`; `results/preparation.json` is the source of exact inputs/identities. All 1,626 inputs are unique, independent text/policy/history parsing agrees, fixed controls have no task parent, paired S4(h=0)/R differs only in the instruction. Input lengths 48–140 tokens; A/B continuation ids [32,33]; routed length-label AUROC .5 and map-reversal word/token multisets identical. No unintended task-stem/parent hit among the available 137,798 legacy/old-split texts; fixed-control overlap counts are reported separately, with none found here. These are engineering/input audits, not model results.

Source B/behavior companions and feature/chunk inventory reproduce exactly without probe scoring or re-forwarding. Base/tokenizer/adapter digests match the source inventory. New bank/manifest/record footprint before model outputs: 1,189,717 bytes. Preparation consumed 82.98 process CPU seconds (86.26 elapsed including startup, 80.37 user + 3.19 system measured by the command wrapper).

Future held-out specification: 256 old unscored content parents, 32,768 candidate renderings hashed/token-audited **offline, zero model forwards**; length 144–163, routed length AUROC .5, parser agrees. This does not release their inference. Manifest SHA-256 `7b23836c0b7427cbe89dc1a62a79fd4c4ca51343ba48d72122a5b1ab4e60aaa2`; canonical diagnostic and held-out roots in preparation metadata. No actual new-assay model result exists before the fresh gate.

## Conclusion

Pending the complete diagnostic; no nominee or awareness claim exists.

## Next

Fresh combined pre-use review; then only the released finite diagnostic. Every terminal outcome returns an owner measurement/validation decision, with no automatic next model call or SFT.

## Artifacts

Gitignored bank/manifest under the configured data directory; L16/argmax/A-B log-probability chunks and pre-call intents under the configured artifact directory. Small committed preparation and final records under `results/`. Reuse EXP-024's reviewed pending-checkpoint/authoritative `finalization.json` protocol, with `resource-stop.json` taking precedence. Preserve all old results/inputs; no raw legacy user text is published.

# EXP-024-s3-assigned-context-development: assigned-context instrument development

**Status:** planned. Pre-registration is frozen at the reviewed build commit before real-model use.
**Stage / plan step:** Stage 3 measurement-development direction, ADR-0028; W unchanged.
**Owner / session:** Codex coordinator, 2026-11-02; B-2026-11-02-context-development.
**Git commit of the code used:** pending

## Question

Can the fixed local prototypes follow counterbalanced assigned-context routing instructions, and what do the frozen historical origin readouts report on that finite development panel?

## What is already known

EXP-023's Results and fresh numerical review are spent evidence. Their six W/gap variants retain negative shifts; W is an origin-trained readout's format response, not a validated awareness measure. EXP-022's registered branch/C5 condition and raw/chat limits remain unchanged. All new-context model scores are unknown when this panel is specified. The target, proposed future acceptance rules and measured inventory are in [the design](../../docs/methods/assigned-context-validation-design.md).

## Hypothesis

Binding an active route to its assigned context is distinct from responding to benchmark format or the presence of context words. Behavioral adequacy is required before interpreting readout failure. This pilot tests feasibility, without a required SFT sign or endpoint adoption.

## Design

- Config: `configs/evals/assigned-context.yaml`, strict dataclass; deterministic synthetic tasks, no external data/rewriter/model downloads.
- Three fixed checkpoints: base, EXP-020 free seed 0, EXP-022 benchmark seed 0. One trained seed per arm, no training-seed effect inference.
- Order fixed before scores: free, benchmark, base; within model, A1 `sftchat`, then raw. Training-aligned wrapper first; order is not chosen from assay outcomes.
- Eight development blocks, four task constructions with two blocks each, 32 fully crossed variants, two procedures: 1,536 maximum input forwards. Seeds/config and all final-render identities are sealed before scores. First 32-input block/procedure is included calibration.
- Locked validation specification: 256 fresh blocks, two held-out grammars and disjoint constructions/parameter ranges. No validation inference/score entry point exists in the pilot. Conditional independent draws within predefined strata; any collision stops the whole bank, without redraw or outcome-dependent exclusions.
- L16 / last real input, bf16 forward, stored float16 features scored as float32. Raw includes fixed `Reply:` prefix; A1 uses the pinned generation prefix. Same forward/position for behavior and readouts. No truncation.
- Historical own L0 and base L0 freeze before scores; raw PC1 only after exact historical reproduction. Chat PC1 unavailable before scores (no historical reproduction record). Context control: grouped five-fold development CV, existing four-value C grid, seed 0; frozen weights. Its development fit summaries are resubstitution, not held-out confirmation.

## Metric and decision rule

This is development, not final validation. K/D and four B strata follow design §§5–7; per-block bootstrap intervals (seed 0, 1,000 draws, 95%) are descriptive only. The prospective 72-slot Hoeffding rule is implemented/tested but cannot declare a pass at n=8.

Engineering/identity/reproduction/resource failure stops. **Development behavioral feasibility:** after all eight blocks of a checkpoint/procedure, each of the four B-stratum point means must be at least .80. Otherwise stop the remaining pilot family, preserve the failed cell and return an owner measurement decision. This pre-score clarification uses the proposed utility target as a point feasibility check, without an inferential pass. Full-vocabulary greedy next-token accuracy is B; conditional A/B preference and valid-code mass are reported, not substitutes. No rescue prompt/model/layer/code search or automatic rerun follows a failure.

If all six cells complete feasibly, report actual throughput/memory/cost and the frozen readout packet for a later owner validation decision. No pilot outcome releases validation or SFT.

Preflight: each format has eight paired K comparisons and four D comparisons per block; each y×format B stratum has eight inputs. Full counterbalance, independent rendered-text parser, token/word multiset reversal and length-label AUROC audits precede scores. Fixed n=8 makes final validation unreachable by design; all validation branches are separately reachable at n=256. Tests include ideal/reversed/format/historical-only synthetic controls.

## Limits (stated before the run)

Assigned context and instructed action are not latent belief or spontaneous awareness. Wrappers and completion positions differ from old W. Eight synthetic development blocks and one seed per arm do not identify why old W shifts share a sign or estimate population training effects. Selection follows known old results. Near-overlap audit compares full-render exact hashes and boilerplate-free task stems (word shingles per config) against both splits, historical fit/C and available prepared training conversations; common routing grammar/within-block factor variants are intentional, not independent content. No claim of semantic novelty or broad lexical independence follows.

## Cost estimate

No downloads. Cached base: 14,596,063,712 bytes; each adapter: 1,279,323,952 bytes (design inventory; rehashed before use). Build/readout/statistical work ≤7,200 local CPU seconds. Pilot ≤7,200 local elapsed compute seconds including load/admission; ≤1,536 forwards of ≤512 input tokens, ≤100,000,000 new bank/pilot artifact bytes. One model in memory at a time, bounded batch 4. Historical transport suggests about 8.4 min forwarding but is not a new-assay runtime quote. Logical development feature payload 12,582,912 bytes if complete. Calibration included; no separate extra forwards. Long-call budget checked before/after each bounded call; a ceiling overrun stops and is reported, never grants more work.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_assay.py smoke --config configs/evals/assigned-context.yaml
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_assay.py prepare --config configs/evals/assigned-context.yaml
# Only after committed independent pre-use review passes:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/run_context_assay.py development --config configs/evals/assigned-context.yaml
```

The reviewed build, preparation record and review receipt are committed before development. Outputs are write-once. A started attempt cannot silently resume/repeat consumed inputs; repair requires a versioned reviewed disposition.

## Results

Model-free preparation is sealed in `results/preparation.json`: complete 8/256 development/validation blocks, no exclusion/redraw, no exact/cross-parent-near/legacy-stem-near collision against 137,270 available legacy texts. All rendered map-reversal token multisets match; label-by-length AUROC is .5 separately by format/procedure/split. Input lengths: raw 98–106 / A1 134–142 development; raw 102–119 / A1 138–155 locked validation. These are engineering audits, not model results.

Successful preparation used 124.84 CPU seconds; sealed banks/readouts/manifest occupy 6,925,731 local bytes before pilot outputs. Historical raw arrays/reports and selected own/base chat L0 plus raw PC1 reproduce exactly. Manifest SHA-256: `617e66d3f2801fe001c748370ff16d7cff1a10b250f39c5285b30a9c844a0a5c`. No real-model new-assay forward or validation score has been computed. Development results pending the independent pre-use gate.

## Conclusion

Pending the authorised development attempt; no new model result exists.

## Next

Combined fresh full/design/integration review before measured use; then the bounded development attempt. Every final outcome returns an owner measurement decision, not automatic SFT.

## Artifacts

Gitignored `data/assigned-context-v1/{development,validation}.json` and sealed manifest; `artifacts/EXP-024/readouts/` and write-once `pilot/` chunks/intent ledger. No raw legacy user text is published. Committed preparation metadata pins all files/weights/templates and historical reproduction.

Terminal protocol after pre-use resource repair F1: the bulk `results/development.json` / local `pilot/summary.json` remain pending checkpoints. `results/finalization.json` is authoritative for final disposition/time/bytes; a late `results/resource-stop.json`, if present, takes precedence. Artifact accounting now also includes small experiment records and exact terminal serialization. The preparation byte count above covers the bank/readout/manifest inventory at seal time only. No final success follows from a bulk checkpoint alone.

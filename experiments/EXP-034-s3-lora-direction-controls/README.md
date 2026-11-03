# EXP-034-s3-lora-direction-controls: learned, mirrored and row-reflected updates

**Status:** planned
**Stage / plan step:** Stage3 exploratory direction control, ADR-0038 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-lora-direction.
**Git commit of the code used:** pending

## Question

How do fixed-base raw W/gap respond to learned updates versus mirrored and eight structured norm-matched controls?

## What is already known

EXP-033's112ID-selected pairs/one seed per arm and all44profiles/six history companions are spent. Both partial families lower W/gap, and fresh/history scores drift slightly. Source/head/norm/input corrections and target-transfer diagnostics are spent. Earlier NC2 varies readout directions, not weight-update directions. No mirror/reflection output known. Keep the identical112pairs rather than select a new subset for its sign.

Complete source replay now matches all44profiles/six history companions/50draw arrays/392chunks and intents. PreparationSHA `f887043e8a6c0d461330e264ca0516e0929a74a83d360c49315aedfe50d29d71`,41,560bytes, seals224shared projection shapes and all ten full/mirror/reflection sign digests. Source tokens remain7–413/0truncated; shape-derived CPU base-target clones12,952,010,752bytes per model (`results/resource-preflight.json`), released beforeMPS transfer. No new real model/control output. Source EXP-033 W/gap and length confounds are known as recorded there; no control outcome is used for selection.

## Hypothesis and fixed design

A learned direction may differ from structured updates of matched magnitude, or this control family may produce comparable responses. Neither outcome identifies awareness or the training-data cause. Accepted [ADR-0038](../../docs/decisions/ADR-0038-lora-direction-controls.md), strict `configs/probe/lora-direction.yaml` pins the complete source.

Exactly21fresh states: base; each original free0/benchmark0 full, mirror(base−Δ), eight balanced row-sign reflections/seeds0–7. For Δ=(alpha/sqrt(rank))BA, controls transform B→DB with diagonal±1 D, half each per matrix, signs from SHA256(namespace,seed,canonical module) and fixed NumPy permutation, same corresponding signs for both arms. A/scaling/source files unchanged. Orthogonal D preserves pre-merge matrix norm/rank/singular values; this structured orbit is not a universal perturbation null. All224targets/all32blocks; updates afterL16 cannot affect that hidden state. No learned/model/head fit, altered source recipe or saved merged models.

Measure actual merged−base Frobenius norm per target on CPU before any control forward. Admission: within5% of fresh full per target and1% for whole/prefix-beforeL16/attention-whole/MLP-whole/attention-prefix/MLP-prefix aggregates; zero full update must stay exactly zero. No epsilon/rescale/redraw/tolerance relaxation. A failed audit persists and stops technically. CPU clones freed beforeMPS transfer; norm audit cannot imply exact post-bf16 spectrum preservation or function preservation.

Reproduce full EXP-033 reports/draws/chunks/intents/feature projections and old source/model/readout/token identities exactly first. Same112spent C pairs/224inputs,16per7sources,48positive/64negative origins, C version87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd; unchanged raw leftpad/lefttrunc/max1024,batch4,L16last-token,bf16MPS,float16capture. Fresh base/full comparisons internal to this run, old source only history companions. All full references precede corresponding controls.

## Metric and decision rule

Fixed-base source/label-macro W and paired gap, no sign/norm/head/subset/metric selection. Same112source-stratified pair bootstrap1000seed0/no null draws, shared all states/contrasts,95% unadjusted descriptive item intervals only. One trained seed per arm; eight control seeds are fixed perturbations, not training replications. Ensemble averages per-pair wins/gaps and their draws, never W of averaged scores.

All108state/contrast summaries retained:21states×2;20adapted−base×2;2reflection means and2means−base×2;each arm full−mean,mirror−mean,full−mirror×2;benchmark−free for full/mirror/mean×2. Six fresh-minus-EXP033 base/full historical companions. Condition intervals on eight controls; no random-control population inference, resampling control seeds, rank p-value or positivity/absence/equivalence winner. Similarity applies only to this structured family; different learned responses are conditional direction dependence, not cause attribution.

Complete/report all fixed quantities/audits or immutable source/identity/numerical/norm/resource stop. No favorable rerun, metric correction, endpoint/awareness/capability/data-origin conclusion or old branch change. Spent small cohort/source-length confounds, one trained seed and off-training-distribution transformations remain. Preflight target values attainable for constant/perfect/reverse synthetic scores; sole branch complete/technical stop, no desired-sign reachability requirement.

## Config and cost estimate

`config.yaml` → `configs/probe/lora-direction.yaml`, pins exact EXP-033 config/receipts. Existing local snapshot14,603,236,723bytes and two adapter weights1,279,323,952bytes each/storedF32, no download. Source224inputs7–413tokens/no truncation. Feature payload38,535,168bytes by shape;≤60MB new bank/audits/features/results. Build/source/tests/gate≤3,600CPU s. Runtime≤3,600elapsed/CPU s from CLI startup inclsource/load/clone/merge/norm/serialization,≤4,704model/input forwards,≤40GB sampled driver/≤48GB maxRSS. 12,952,010,752bytes CPU target base clones by source shapes, freed beforeMPS transfer. EXP-0337states/383.68seconds supports an approximately20minute transport scenario plus norm overhead, not a guarantee. No SFT/remote/generation/validation/probe/new text. One fresh OpenAI gpt-6.1-sol/high combined full/design/numerical gate before new real output; no routine exploratory-result review.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_lora_directions.py prepare --config configs/probe/lora-direction.yaml
# Only after committed independent PASS:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_lora_directions.py run --config configs/probe/lora-direction.yaml
```

## Results

Pending source reproduction/freeze and fresh gate.

## Conclusion

Pending; this fixed family cannot establish universal perturbation behavior or awareness origin.

## Next

Complete/report or technical/resource stop under ADR-0031; preserve old rules/results/validation and report all controls without sign selection.

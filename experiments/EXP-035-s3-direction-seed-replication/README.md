# EXP-035-s3-direction-seed-replication: remaining trained seeds

**Status:** planned
**Stage / plan step:** Stage3 exploratory direction replication, ADR-0039 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-direction-replication.
**Git commit of the code used:** pending

## Question

Do learned-versus-reflection/mirror W/gap responses recur across remaining trained seeds1–4?

## What is already known

EXP-034 complete seed0 direction profile/controls/norms is known and motivates this design, not blind. Original full trained scores for ALL five seeds were read in EXP-020/022 and diagnostic source replay; new control outputs for seeds1–4 remain unknown. Source-cohort length/genre/head limits and historical drift are known. Use every remaining seed by ID, not its original W/sign. Same fixed112spent pairs and8controls, no fresh C/ground-truth awareness or independent validation.

Preparation now exactly reproduces the source108profiles/six companions/114arrays/20audits/1,176chunks and its older source chain. Additional8cached adapter files total10,234,591,616bytes (1,279,323,952bytes each, F32), with all header/cache/readout projections pinned. Source preparationSHA `d34f29131fd09be45098955cabcd4ed34a25b5f554a3476db570b49dac95901d`,149,993bytes. Old remaining-seed source-cohort W/gap values are explicitly reported in the preparation's `source.additional_models.*.known_full_cohort` fields; they are spent112pair/one-checkpoint item-bootstrap numbers, not newly blinded outcomes or selection inputs. All remaining seeds stay selected. No new mirror/reflection output.

## Hypothesis and design

A conditional learned-direction response may recur or vary across training seeds. Accepted [ADR-0039](../../docs/decisions/ADR-0039-direction-seed-replication.md); runtime `configs/probe/direction-seed-replication.yaml`. Exactly81fresh states: base plus two arms×remaining seeds1–4×(full,mirror,eight reflections). Same112C pairs/224renderings/16per7sources/48positive64negative origins, C87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd; raw batch4,L16last-token,frozen base readout,bf16MPS,float16archive. Row signs share namespace/control seeds0–7 across arms/training seeds. Full before controls for each arm/seed.

Unchanged actual norm prerequisites5%per-target/1%sixaggregates against own fresh full, zero-reference exact, before any control forward. Same merge/extraction/budget helpers; no rescale/redraw/tolerance change. Explicit module-order metadata preserves new audit replay; source order restored per frozen architecture. Reproduce all EXP-034108+6/114arrays/20audits/1176chunks/intents/projections and original source/model/token/readout pins before new outputs. Additional8adapter/header/cache identities pinned, source full projections/descriptive numbers declared spent before gate. Fresh references internally matched; historical drift reported not a selection condition.

## Metric and decision rule

Per-seed unchanged108direction quantities, shared112source-stratified pair bootstrap1000seed0/no null RNG,95% descriptive item intervals conditional on8fixed controls. For each aggregate group/arm/metric: full−base,mirror−base,reflection-mean−base,full−reflection-mean,full−mirror; form paired within-seed quantities FIRST, then existing seed-plus-item Welch versus zero. Cross-arm benchmark−free full/mirror/reflection-mean uses existing two-arm Welch without new pairing of seed IDs.26aggregate quantities/group, main exploratory group seeds1–4; separate26known-inclusive-five companions inclsource seed0. Old full scores known, new-control results are fresh only in that restricted sense. No training/perturbation population beyond the stated model/recipe, independent-C/familywise/awareness inference, significance winner or p-value threshold.

Complete/report all81states, per-seed and aggregate quantities/audits or immutable source/identity/numerical/norm/resource stop. No positivity/absence/equivalence endpoint, no favorable rerun/seed subset/metric selection or old primary branch change. Length/source/off-training-distribution controls and source-informed hypothesis remain limitations. Preflight all required groups/partners exist; synthetic paired/cross-arm algebra reachable; sole scientific branch is report complete, so no forced desired-sign criterion.

## Config and cost estimate

`config.yaml` → `configs/probe/direction-seed-replication.yaml`. Measured cached8additional adapter weights total10,234,591,616bytes/F32; headers/cache identities frozen, no download. Existing base snapshot14,603,236,723bytes; source224inputs7–413tokens/no truncation. Logical features148,635,648bytes. Build/source/check/review≤3,600CPU s; runtime startup-inclusive≤7,200elapsed/CPU s,≤18,144forwards,≤200MB new files,≤40GB driver/48GB maxRSS; CPU base clones12,952,010,752bytes released beforeMPS. Source21state1360.63second transport suggests85–95minutes, not guarantee;2h ceiling. One fresh OpenAI sol/high combined full/design/numerical gate before new outputs; no routine exploratory-result review. No SFT/remote/validation/new probe/input rewrite or saved merged weights.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/replicate_lora_directions.py prepare --config configs/probe/direction-seed-replication.yaml
# Only after committed independent PASS:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/replicate_lora_directions.py run --config configs/probe/direction-seed-replication.yaml
```

During forwards use exact immutable-file byte accounting with full initial/final inventories and the unchanged authoritative terminal scan/late limits. Every successful closed write counted once; duplicate/out-of-root/inventory drift fails technically. Legacy guards default to full scanning; no scientific statistic changes.

## Results

Pending source/statistical freeze and fresh gate.

## Conclusion

Pending; no automatic awareness or training-data cause follows from replication.

## Next

Complete/report every fixed quantity or technical/resource stop under ADR-0031; preserve old Results/rules/validation and avoid selecting a next experiment by preferred sign.

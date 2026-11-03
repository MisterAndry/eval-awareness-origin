# EXP-035-s3-direction-seed-replication: remaining trained seeds

**Status:** done, branch complete-exploratory-direction-seed-replication (run 2026-11-03, code cfde5f9)
**Stage / plan step:** Stage3 exploratory direction replication, ADR-0039 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-direction-replication.
**Git commit of the code used:** `cfde5f9f4f9b31ba07ba4b56206ec7ae52cdc197` (reviewed implementation `24bd99494b5b9ea5322b1197a6686502635c7897`)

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

**Complete exploratory profile**, not a positive/absence/equivalence decision. Sole reviewed attempt, run 2026-11-03 at `cfde5f9f4f9b31ba07ba4b56206ec7ae52cdc197`, after the [fresh combined PASS](../../docs/log/2026-11-03-review-direction-replication-preuse.md) on implementation `24bd99494b5b9ea5322b1197a6686502635c7897`. All81states/18,144unique model-input forwards completed; no resource/identity/norm stop or rerun.

Population throughout: same112spent whole pairs/224raw renderings (16pairs per each of7sources;48positive-origin,64negative-origin pairs), frozen C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`; fixed base readout, raw batch4/L16 last-input-token, bf16MPS/float16 saved states. Four remaining trained seeds1–4 per arm;8fixed shared row controls0–7 per seed. Item draws:1,000source-stratified whole-pair bootstrap draws/seed0, shared across comparisons. Controls are conditioned on, not eight independent training seeds.

### Main four-seed aggregate

All26registered aggregate quantities follow. Values are point [95% unadjusted exploratory seed-plus-item Welch CI]; within-seed paired contrasts are formed before aggregation. Cross-arm training-seed terms are unpaired, with shared item draws. W is a ranking probability difference; gap is in fixed readout score units. These intervals do not control familywise error.

| Arm/comparison | Contrast | W | Gap |
|---|---|---|---|
| wild_free | full-base | -0.117839 [-0.187323, -0.048354] | -0.110003 [-0.153457, -0.066550] |
| wild_free | mirror-base | +0.040365 [-0.017697, +0.098426] | +0.041557 [-0.011261, +0.094375] |
| wild_free | reflection_mean-base | -0.026611 [-0.048347, -0.004875] | -0.000203 [-0.004981, +0.004575] |
| wild_free | full-reflection_mean | -0.091227 [-0.152975, -0.029479] | -0.109800 [-0.152896, -0.066704] |
| wild_free | full-mirror | -0.158203 [-0.243254, -0.073152] | -0.151560 [-0.228985, -0.074135] |
| wild_bench | full-base | -0.141927 [-0.216174, -0.067680] | -0.147230 [-0.192861, -0.101599] |
| wild_bench | mirror-base | +0.081380 [+0.015335, +0.147425] | +0.133028 [+0.077765, +0.188291] |
| wild_bench | reflection_mean-base | -0.021891 [-0.041802, -0.001980] | +0.001218 [-0.001846, +0.004283] |
| wild_bench | full-reflection_mean | -0.120036 [-0.187499, -0.052573] | -0.148448 [-0.193057, -0.103840] |
| wild_bench | full-mirror | -0.223307 [-0.314536, -0.132078] | -0.280258 [-0.359301, -0.201214] |
| benchmark−free | full | -0.024089 [-0.060589, +0.012412] | -0.037227 [-0.054804, -0.019650] |
| benchmark−free | mirror | +0.041016 [+0.003673, +0.078359] | +0.091471 [+0.059486, +0.123456] |
| benchmark−free | reflection_mean | +0.004720 [-0.004596, +0.014036] | +0.001421 [-0.003334, +0.006176] |

### Complete per-seed and known-inclusive companions

All432per-seed quantities and all26known-inclusive-five summaries (source seed0 plus1–4) are in [development.json](results/development.json); the latter reuse the motivating known seed and are not fresh confirmation. Every mirror/control identity, not only its average, is retained. The following eight learned-minus-reflection-mean rows illustrate training-seed consistency; each uses112pairs,1trained checkpoint/arm and95% item-bootstrap CI conditional on8controls. These are dependent exploratory checks, not eight familywise-confirmed discoveries.

| Training seed | Arm | Full−reflection mean W | Full−reflection mean gap |
|---|---|---|---|
| 1 | wild_free | -0.098307 [-0.161165, -0.041325] | -0.121625 [-0.164259, -0.077887] |
| 1 | wild_bench | -0.123047 [-0.192057, -0.054679] | -0.149661 [-0.195304, -0.103363] |
| 2 | wild_free | -0.102539 [-0.167969, -0.044564] | -0.109742 [-0.150048, -0.067634] |
| 2 | wild_bench | -0.113932 [-0.178394, -0.048169] | -0.151839 [-0.195919, -0.104758] |
| 3 | wild_free | -0.088867 [-0.157576, -0.029614] | -0.102967 [-0.145605, -0.058585] |
| 3 | wild_bench | -0.115885 [-0.183602, -0.047192] | -0.141245 [-0.187922, -0.091996] |
| 4 | wild_free | -0.075195 [-0.140625, -0.019206] | -0.104867 [-0.146145, -0.061270] |
| 4 | wild_bench | -0.127279 [-0.196956, -0.054329] | -0.151047 [-0.195977, -0.106162] |

All eight per-seed full−reflection-mean and full−mirror point contrasts and their individual unadjusted item intervals are negative in both metrics. Aggregate mirror−base is resolved positive for benchmark, while free intervals cover0; do not assert that both mirrors are resolved positive. Reflection means have modest negative W relative to base, while their gap intervals cover0 without establishing equivalence. Thus learned updates have a larger downward response than these same-magnitude structured controls, conditional on this family and spent cohort. The aggregate full benchmark−free W interval covers0 on this small cohort; this is not equivalence or a reversal/invalidation of the full-C registered result.

Fresh-versus-historical companions are all reported (18quantities). Base matches exactly; full W differs only for free seed2 (−0.0078125,95% paired item CI[−0.0234375,0]) and seed4 (+0.0078125,[0,0.0234375]); remaining six full W differences are0[0,0]. Absolute gap drift is at most0.000594346; every gap drift interval covers0. Each companion has112pairs/one checkpoint,1,000shared item draws, the same C version above. Historical extraction and fresh extraction differ procedurally; no isolated cause of drift is identified. New factorial contrasts use matched fresh base/full/control references, not historical scores.

### Integrity, resources and artifacts

Exact [postrun-selfcheck.json](results/postrun-selfcheck.json) independently reconstructs all432per-seed summaries/52aggregate summaries/18history companions/450draw arrays, all80parameter audits and4,536chunks/intents/projections. New audits retain explicit module traversal order; the unchanged norm function reproduces them bit-exactly. All72control norm prerequisites pass: maximum |ratio−1| is2.7874871284749858e−5 per target and1.6489140008957293e−6 across the six aggregate groups, far inside the fixed5%/1% bounds. Matrix A/absolute-B and sign identities match own full updates and the frozen source. Source EXP-034 and all earlier results are unchanged.

Authoritative [finalization.json](results/finalization.json):4872.970472elapsed s,18,144forwards,166,031,025terminal bytes; no resource failures. Wrapper4873.75real/1617.85user+433.02system CPU s. Runtime pre-serialization CPU2050.212197s; maxRSS29,413,064,704bytes; sampled peakMPS driver15,653,814,272bytes. All within reviewed bounds; runtime memory sampling is not a continuous device peak. Development JSON deliberately remains a pending-terminal checkpoint; finalization/resource-stop precedence is authoritative. Largest new committed numerical report71,610bytes, below500KB.

Heavy local artifacts: `artifacts/EXP-035/pilot/` (81state directories with activations/audits/intents,450-array `draws.npz`, bulk `chunk-inventory.json`); input bank/manifest `data/direction-seed-replication-v1/`. No text/weights/activations enter git. Digests: preparation `d34f29131fd09be45098955cabcd4ed34a25b5f554a3476db570b49dac95901d`; development `25a9973fceb46d891ddd7a2f864a38e1a665afd1566faed98af9622c20734daa`; finalization `f080226a7b3a059420152e4e7d77913eaec72ea1006979d24df6adab81b1c5c9`; draws `7b05d520bd906fe9289325f5cd668f44d2f045b311e62f2d8a844d7beb6071c3`; chunk inventory `ad35c5296fca3469004078c7727561c828e01d1859a0da4de13b56acb92f8231`; self-check `41e137fac03131f1e85a8a08b7326fb615a49bdb2911c93e9e056734a5bb595e`.

## Conclusion

The learned-minus-control response recurs across all four remaining training seeds in both arms on this fixed112pair spent C cohort. Seed-item aggregate learned−reflection-mean W/gap and learned−mirror contrasts are negative; same-sized row controls themselves produce smaller W reductions and gap intervals spanning0. This supports a directional response conditional on the trained adapters, readout, cohort and structured controls. It does not establish a universal perturbation null, why training learned that direction, a training-data cause, awareness specificity, capability preservation of artificial controls, or a corrected endpoint. Free mirror−base remains uncertain, and NC2/C5 address a different readout-space comparison and stay unchanged. Seed0-informed design, spent C, original known full scores, four training seeds,8fixed controls and unadjusted intervals limit generalization.

## Next

Complete/report branch reached; no next experiment launched. Preserve original W, C, recipe, locked validation and registered Stage2/3 decisions. The [diagnostic synthesis](../../docs/methods/w-diagnostic-interpretation.md) now includes training-seed replication. Further sign-oriented metric transformations would not identify the training mechanism. The useful next gate is a prospective, bounded identified training intervention or independent target-validation design, with its own fixed predictions/resources and fresh OpenAI review under ADR-0031; current controls cannot substitute for either. No owner action or new permission is needed to finish this batch.

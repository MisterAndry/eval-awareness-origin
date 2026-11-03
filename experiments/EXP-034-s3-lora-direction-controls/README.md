# EXP-034-s3-lora-direction-controls: learned, mirrored and row-reflected updates

**Status:** done, branch complete-exploratory-lora-direction-profile (run 2026-11-03, code 045a4b0)
**Stage / plan step:** Stage3 exploratory direction control, ADR-0038 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-lora-direction.
**Git commit of the code used:** `045a4b0ab969cb4b4039cdc058a6ffce99439164` (reviewed implementation `67414c973448e61ea8c787a238f407fcd3a75031`)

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

**Complete exploratory direction-control profile.** The sole run at clean review commit045a4b0ab969cb4b4039cdc058a6ffce99439164 followed fresh combined [pre-use PASS](../../docs/log/2026-11-03-review-lora-direction-preuse.md) on67414c9. All21fresh states/4,704model-input forwards/1,176chunks/intents,20parameter audits,108state/contrast summaries and six history companions retained. No source/norm/technical/resource failure, new candidate, tolerance change or favorable rerun.

Same112spent pairs/224renderings/16pairs per7label-source groups,48positive/64negative origins, frozen C version87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd. One original training seed0 per arm; eight fixed row-reflection identities per arm are NOT eight training seeds. Raw batch4/L16last-token/frozen base readout, same source strings/tokens/architecture. All tables are reported exploratory point [95% unadjusted descriptive item interval],1,000source-stratified whole-pair draws/seed0/no null draws, shared across every model/contrast. Intervals condition on the eight controls and this spent cohort, not a perturbation/training population or independent validation. No formal null p-value/rank, winner, awareness/absence/equivalence/capability or training-data cause claim.

### All21state values

| State | Fixed-base W | Paired gap |
|---|---:|---:|
| base | 0.747396 [0.666667, 0.822917] | 0.335716 [0.221770, 0.441710] |
| wild_free/full | 0.627604 [0.539062, 0.718750] | 0.238811 [0.128959, 0.342956] |
| wild_free/mirror | 0.783854 [0.710872, 0.851562] | 0.365088 [0.262819, 0.464419] |
| wild_free/reflect0 | 0.763021 [0.684896, 0.835938] | 0.350458 [0.236939, 0.452738] |
| wild_free/reflect1 | 0.700521 [0.614583, 0.783854] | 0.323237 [0.206429, 0.431459] |
| wild_free/reflect2 | 0.692708 [0.609310, 0.770833] | 0.329084 [0.216630, 0.436146] |
| wild_free/reflect3 | 0.736979 [0.656250, 0.812500] | 0.344815 [0.232549, 0.447285] |
| wild_free/reflect4 | 0.700521 [0.614583, 0.781315] | 0.335775 [0.219451, 0.444270] |
| wild_free/reflect5 | 0.726562 [0.643229, 0.802083] | 0.323592 [0.211606, 0.426490] |
| wild_free/reflect6 | 0.710938 [0.627604, 0.789062] | 0.349939 [0.233799, 0.456498] |
| wild_free/reflect7 | 0.718750 [0.632812, 0.799479] | 0.326801 [0.213042, 0.429431] |
| wild_bench/full | 0.617188 [0.526042, 0.705729] | 0.195284 [0.086335, 0.297765] |
| wild_bench/mirror | 0.812500 [0.747396, 0.882812] | 0.464485 [0.364638, 0.554213] |
| wild_bench/reflect0 | 0.736979 [0.658789, 0.812500] | 0.340983 [0.228745, 0.445017] |
| wild_bench/reflect1 | 0.731771 [0.645833, 0.812500] | 0.332741 [0.214581, 0.439672] |
| wild_bench/reflect2 | 0.679688 [0.588542, 0.760417] | 0.324231 [0.212587, 0.427310] |
| wild_bench/reflect3 | 0.736979 [0.656250, 0.812500] | 0.352245 [0.239080, 0.455717] |
| wild_bench/reflect4 | 0.710938 [0.622396, 0.789128] | 0.333487 [0.215861, 0.442322] |
| wild_bench/reflect5 | 0.718750 [0.630143, 0.796875] | 0.314585 [0.201249, 0.421113] |
| wild_bench/reflect6 | 0.736979 [0.653646, 0.812500] | 0.340953 [0.227446, 0.443550] |
| wild_bench/reflect7 | 0.739583 [0.658854, 0.815104] | 0.333203 [0.218030, 0.437412] |

### All20adapted-minus-base contrasts

| State minus freshly measured base | W difference | Gap difference |
|---|---:|---:|
| wild_free/full | -0.119792 [-0.190104, -0.054688] | -0.096904 [-0.140049, -0.052814] |
| wild_free/mirror | 0.036458 [-0.023438, 0.104167] | 0.029372 [-0.020429, 0.084295] |
| wild_free/reflect0 | 0.015625 [0.000000, 0.039062] | 0.014742 [0.007889, 0.021929] |
| wild_free/reflect1 | -0.046875 [-0.091211, -0.007812] | -0.012479 [-0.020121, -0.004189] |
| wild_free/reflect2 | -0.054688 [-0.098958, -0.018229] | -0.006632 [-0.014512, 0.001088] |
| wild_free/reflect3 | -0.010417 [-0.031250, 0.000000] | 0.009099 [0.000081, 0.018514] |
| wild_free/reflect4 | -0.046875 [-0.088542, -0.010417] | 0.000059 [-0.009152, 0.009302] |
| wild_free/reflect5 | -0.020833 [-0.052083, 0.000000] | -0.012124 [-0.018673, -0.005853] |
| wild_free/reflect6 | -0.036458 [-0.072917, -0.007812] | 0.014223 [0.004768, 0.024364] |
| wild_free/reflect7 | -0.028646 [-0.062500, 0.000000] | -0.008915 [-0.015605, -0.001950] |
| wild_bench/full | -0.130208 [-0.205794, -0.057227] | -0.140432 [-0.186348, -0.092563] |
| wild_bench/mirror | 0.065104 [0.005208, 0.135417] | 0.128769 [0.076787, 0.184078] |
| wild_bench/reflect0 | -0.010417 [-0.031250, 0.000000] | 0.005267 [-0.002187, 0.012959] |
| wild_bench/reflect1 | -0.015625 [-0.046875, 0.015625] | -0.002974 [-0.011071, 0.006317] |
| wild_bench/reflect2 | -0.067708 [-0.114583, -0.026042] | -0.011484 [-0.018955, -0.003624] |
| wild_bench/reflect3 | -0.010417 [-0.031250, 0.000000] | 0.016529 [0.006464, 0.027141] |
| wild_bench/reflect4 | -0.036458 [-0.072917, -0.007812] | -0.002229 [-0.011045, 0.005821] |
| wild_bench/reflect5 | -0.028646 [-0.065169, 0.000000] | -0.021131 [-0.028007, -0.014887] |
| wild_bench/reflect6 | -0.010417 [-0.039062, 0.015625] | 0.005237 [-0.003798, 0.015915] |
| wild_bench/reflect7 | -0.007812 [-0.023438, 0.000000] | -0.002513 [-0.009242, 0.004408] |

### All ensemble and within-arm contrasts

The ensemble is the mean of eight per-control wins/gaps/statistics, never W from averaged scores. Its item intervals keep those eight controls fixed.

| Quantity | W or W difference | Gap or gap difference |
|---|---:|---:|
| wild_free/reflection_mean | 0.718750 [0.637028, 0.793302] | 0.335462 [0.221173, 0.441374] |
| wild_free/reflection_mean-base | -0.028646 [-0.052083, -0.010091] | -0.000253 [-0.003170, 0.002730] |
| wild_free/full-reflection_mean | -0.091146 [-0.153654, -0.035156] | -0.096651 [-0.138757, -0.052479] |
| wild_free/mirror-reflection_mean | 0.065104 [0.005168, 0.133480] | 0.029625 [-0.020250, 0.085348] |
| wild_free/full-mirror | -0.156250 [-0.247396, -0.075521] | -0.126276 [-0.203952, -0.053786] |
| wild_bench/reflection_mean | 0.723958 [0.644523, 0.798503] | 0.334053 [0.219575, 0.438511] |
| wild_bench/reflection_mean-base | -0.023437 [-0.041675, -0.007161] | -0.001662 [-0.004273, 0.001378] |
| wild_bench/full-reflection_mean | -0.106771 [-0.177091, -0.036442] | -0.138769 [-0.184154, -0.092241] |
| wild_bench/mirror-reflection_mean | 0.088542 [0.025366, 0.159505] | 0.130432 [0.078288, 0.186209] |
| wild_bench/full-mirror | -0.195312 [-0.296875, -0.101562] | -0.269201 [-0.349139, -0.196739] |

### All benchmark-minus-free contrasts

| State family | W difference | Gap difference |
|---|---:|---:|
| full | -0.010417 [-0.052083, 0.031250] | -0.043527 [-0.056560, -0.031856] |
| mirror | 0.028646 [-0.005208, 0.070312] | 0.099398 [0.078217, 0.120683] |
| reflection_mean | 0.005208 [-0.005208, 0.016943] | -0.001409 [-0.003172, 0.000406] |

### All fresh-minus-EXP033 history companions

| Reference | W difference | Gap difference |
|---|---:|---:|
| base | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| wild_free/full | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| wild_bench/full | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |

The freshly re-extracted base/full W/gap and all six historical companion draw arrays match EXP-033 exactly (zero differences). This does not erase EXP-033's disclosed batch/backbone-versus-older-history drift; current controls are internally matched fresh references under its extraction procedure.

### Interpretation within the fixed diagnostic

Learned-minus-reflection-mean W/gap is negative for both arms, with these conditional item intervals below0. Learned-minus-mirror is also negative in both metrics/arms. This supports learned-direction dependence relative to these fixed structured controls at closely matched effective update magnitudes; it does not identify what training data caused that direction, prove awareness specificity or generalize across training seeds/arbitrary perturbations.

Reflection-mean-minus-base W is modestly negative in both arms, while corresponding gap intervals include0. This is not gap equivalence/absence. Ranking and signed magnitude can respond differently; do not call every arbitrary update inert or claim that generic perturbations never lower W. Mirrors have positive trained-minus-base points, but free mirror-minus-base W/gap intervals include0; only the benchmark mirror-minus-base intervals are wholly positive. Do not generalize a certain upward mirror effect to both arms. Full-versus-mirror separation remains reported with its own paired intervals.

Controls preserve considerable learned matrix structure and may degrade general function. They are a finite row-reflection orbit, not an isotropic or universal null. These parameter-space controls answer a different question from earlier NC2 readout-space controls; this result does not repair EXP-022 C5's failed specificity condition or validate W as awareness. No primary endpoint/branch or old Results changed.

### Magnitude prerequisites and exact self-check

All18non-full controls passed all224per-target and six aggregate actual post-bf16 norm prerequisites BEFORE their first forward. Maximum observed relative Frobenius-norm discrepancy per target was2.1799417478818306e-5; across aggregates1.4749779280176512e-6, far inside fixed5%/1% tolerances. Zero-reference, source/A/absolute-B/shared-sign invariants checked; all20merged-state clones measure12,952,010,752bytes and were released beforeMPS transfer. Audit files remain under each artifact state directory with pinned digests.

Worker self-check exactly reproduced108profiles, six companions,114scalar draw arrays,20parameter audits and every1,176chunk/intent/frozen projection/once-only state-input reservation. Source replay and source file/model/header/token/readout pins still match. Initial scratch replay used JSON's lexically sorted layer names when summing norms; aggregate ratios differed by a few float64 last-place units (per-target ratios/gates unchanged). Restoring the original HF named_modules numeric-layer/projection traversal gives bit-exact audit reproduction for every control. No tolerance loosening, source/output/runtime-code change, real-model retry or new candidate. Preserve this summation order in later source replay; it is a harness-order correction, not a new scientific result. First failed scratch audit42.24elapsed/33.00user+2.68systemCPU s; corrected full check40.90elapsed/33.38+2.97CPU s. Source complete/exact worker checks are not an independent result review; no routine exploratory-result gate claimed.

Self-check script SHA `f2d7b998d69ee33be8489ceb70128a6c3cd4193562ed2584d488f15a0c113e9d`; receipt pins development `c49c0ff717903c43ac36f05ce69d704e2a07fc06b98d829a25310e4066816fdd`, finalization `b18f9296a0e8dad4ec198bef0e947801ee2eefb5424e2bf81182934a7fbc07ba`, preparation `f887043e8a6c0d461330e264ca0516e0929a74a83d360c49315aedfe50d29d71`, draw archive `c2849a4e4b109d36210fef194b915c9d7711e447bfd48c9b846bd0bb7afc6513`.

### Reported-only complete-control overview

![All individual controls and ensemble means relative to fresh base](results/direction-overview.png)

The figure copies existing point/interval fields for both metrics, every individual adapted-minus-base state and both ensemble-minus-base summaries. All other registered contrasts remain in the complete report/tables. Source/finalization hashes pin rendering; scratch visual inspection preceded immutable publication, final PNG byte-identical to inspected render, below500KB. No new statistical quantity calculated by plotting.

### Artifacts, timing and resources

Authoritative complete terminal:1,360.625920elapsed seconds from CLI startup including source/load/clone/merge/norm/inference/serialization,4,704forwards,42,915,268new bytes, no resource failures. RuntimeCPU before serialization598.554248seconds, process peakRSS29,259,661,312bytes, sampled MPS driver15,653,797,888bytes; all within1h/60MB/48GB/40GB ceilings. Execution-session handle and original time-wrapper output expired before coordinator closure; terminal receipt is authoritative, no wrapper timing inferred. The real process finished earlier; delayed report closure did not extend inference. Previous temporary scratch directory was unavailable, so the postrun replay script was recreated outside the repository; neither source nor output changed.

Activations/scalar arrays/audits remain at `artifacts/EXP-034/pilot/`, input bank/manifest `data/lora-direction-v1/`. Source weights unchanged, no saved merged model, download, SFT, remote, generation, validation or new probe. New small reports/figure/self-check bookkeeping remain below60MB; raw data/features/weights never committed. Source/build/review/self-check CPU ledger remains below3,600build cap; runtimeCPU below3,600. No process/observer/inhibitor remains (bounded task caffeinate expired after completed inference).

## Conclusion

On this fixed112pair spent cohort and one trained seed per arm, learned updates lower fixed-base W/gap more than the mean of eight matched structured row-reflection controls, and separate from sign-reversed updates. Actual effective Frobenius magnitudes are closely matched, supporting conditional direction dependence within this family. Smaller negative W responses also occur for the reflection means, so this is not a claim that all perturbation effects are training specific. The result establishes neither training-data cause, awareness specificity, capability preservation nor a perturbation/training-population effect. Replication across the already-trained remaining seeds is the next useful step before generalizing the one-seed direction finding.

## Next

Fixed panel complete with required fresh pre-use gate/exact self-check. Preserve all old primary rules/results/validation. Under ADR-0031, prepare one bounded prospective replication using remaining training seeds1–4 and the same eight controls/readout/cohort, explicitly separating fresh-control results from known seed0/old trained scores. Pin costs/seed-item estimator/reuse/limits and obtain one combined fresh gate before new outputs; no automatic awareness claim or SFT release.

# EXP-033-s3-lora-component-diagnostic: fixed adapter-family deletion

**Status:** done, branch complete-exploratory-lora-component-profile (run 2026-11-03, code 8ff6088)
**Stage / plan step:** Stage3 exploratory raw-W parameter diagnostic, ADR-0037 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-lora-component.
**Git commit of the code used:** `8ff60881e9d8884f908a5c342abf19734e58c0a4` (reviewed implementation `b92144708f71178424640842d6ec2e2298bed9cb`)

## Question

How does fixed-base raw W/gap change when only attention or MLP updates of the two existing seed0 adapters are retained?

## What is already known

All original base/five-seed arm scores, EXP-023 readout/weight/gap views, EXP-029 finite norm/origin views, EXP-031 source-order profile and EXP-032 placement-dependent action are spent. Negative primary/fixed W contrasts are known; no partial-adapter output exists. Seven C label/source groups each have at least217pairs, so16ID-selected pairs/group is attainable. Old raw extraction uses max1024/leftpad/lefttrunc/batch8; new batch4 shared by every fresh state is explicit. Source-cohort old scores may be described at preparation, never used to choose the cohort/sign/rule. They are not new blind evidence.

Preparation now fixes the selected source cohort:112pairs,16/group,48positive/64negative origins. Its already-saved base/free0/benchmark0 W is respectively.73698 [.65625,.81250],.61979 [.53125,.71094],.61719 [.52604,.70573]; gap.33474 [.22077,.44181],.23839 [.12853,.34237],.19519 [.08581,.29788]. These are reported spent-source observations on one seed per arm/raw extraction, not a selection rule or full five-seed C result. In particular the selected source-cohort benchmark−free W points are close; do not enlarge/reselect for that sign. Bootstrap1000seed0/95% descriptive item intervals. New partial scores remain unknown.

Length confounds persist: character-length paired W.79688 [.72005,.86722], positive-origin AUROC within benchmark.64014 [.52569,.74384], within free.56852 [.45097,.67730], same112pairs/1,000shared source-stratified draws,seed0,zero model seeds. `results/preflight.json` retains exact values. No source/genre/length cause is isolated by this cohort; no length-based branch is used.

## Hypothesis and fixed design

Different parameter families or their interaction can underlie a fixed-readout response; deletion need not be additive or preserve general capability. Accepted [ADR-0037](../../docs/decisions/ADR-0037-lora-component-diagnostic.md), strict `configs/probe/lora-component.yaml`.

Exactly seven states: base; free0 full/attention/MLP; benchmark0 full/attention/MLP. Same pinned base/two rsLoRA adapters, rank128/alpha64. Zero only excluded in-memory lora_B matrices, then ordinary merge/unload; source files unchanged. All32blocks audited; only blocks preceding L16 can influence its hidden state. No new learning, model/recipe change to the original runs, or saved new merged weights.

Cohort:16 smallest SHA256(`<selection_tag>:<seed>:<pair_id>`) per original label/source group,112pairs/224renderings, source IDs only. Frozen C version87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd, null-only excluded. Plain HF backbone hidden_states L16/last real token,raw/leftpad/lefttrunc/max1024,batch4,bf16MPS,float16archive. Fresh base/full and partial states use identical inputs/batches/path; old scores only a reported history companion. Tiny random parity against full HF causal forward and independent partial-merge arithmetic before review. Exact original11checkpoint reports/draws/summary and three cache/readout projections reproduce before new outputs; pin cohort/input/tokens/adapter/readout/selected features.

## Metric and decision rule

W source/label-macro with half ties and fixed-coordinate paired gap; base readout frozen, no fit/sign/norm/metric selection. New112whole-pair stratified bootstrap1000seed0/no null draws, shared across all states/contrasts;95% percentile descriptive item intervals only, one seed per arm. Report all7states, six within-arm factorial contrasts for each arm (full−base,attention−base,MLP−base,full−attention,full−MLP,full−attention−MLP+base), three benchmark−free contrasts(full/attention/MLP):44point/draw summaries across2metrics. Historical source-cohort three states and fresh-minus-historical companions also retained. Store complete scalar draws at `artifacts/EXP-033/pilot/draws.npz`; small committed reports retain points/intervals and the archive digest. Interaction is metric-scale accounting, not causal percentage/neural attribution. No training-seed/population/familywise inference or winner.

Complete/report all fixed states or immutable identity/source/numerical/resource stop, no favorable rerun. No positivity/absence/equivalence/endpoint/awareness/data-origin or capability verdict. Old endpoint/branches/recipe/C/locked validation unchanged. Small spent cohort/one seed/off-training-distribution deletion limit interpretation. Preflight every factorial branch is report-only, perfect/constant/reverse synthetic values attain the statistic; no required desired sign or unreachable positive branch.

## Config and cost estimate

`config.yaml` → `configs/probe/lora-component.yaml`. Existing offline local base/tokenizer snapshot14,603,236,723bytes, two original adapter weight files1,279,323,952bytes each (storedF32),448A/B tensors per adapter,rank128/alpha64/rsLoRA. Sealed raw inputs7–413tokens,0truncated under the unchanged1024 ceiling. PreparationSHA `e609d5bb94975fe65506f5626c608eb821f429ad4906ad24a56b502492a6ff42`; model/token/selected-feature/header digests retained there. No download, SFT, remote, rewriting, generation or validation. Build/source/tests/gate≤3,600CPU s; runtime≤3,600elapsed/CPU s from CLI startup incladmission/load/serialization,≤1,568model/input forwards,≤40GB sampled driver,≤30MB new bank/features/results. Logical feature payload12,845,056bytes; raw input lengths/truncation measured before outputs. EXP-032's1,024short inputs/465seconds is transport evidence, not a raw-length throughput guarantee. One fresh gpt-6.1-sol/high combined full/design/numerical-integration gate before any new real forward; no routine exploratory-result review.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_lora_components.py prepare --config configs/probe/lora-component.yaml
# Only after committed independent PASS:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_lora_components.py run --config configs/probe/lora-component.yaml
```

## Results

**Complete exploratory component panel: both retained parameter families have downward fixed-readout responses on this finite cohort.** All seven fresh states/44state-factorial quantities/six fresh-history companions are retained. The [fresh combined pre-use PASS](../../docs/log/2026-11-03-review-lora-component-preuse.md) covers implementationb921447; the sole real run used clean review-record commit8ff60881e9d8884f908a5c342abf19734e58c0a4, no scientific/code/input alteration or technical/resource failure.

Frozen raw C version87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd,112spent format pairs/224renderings,16pairs in each of seven label/source groups,48positive/64negative origins. One original training seed0 per arm and one base; no training-seed uncertainty. All values below are reported exploratory point [95% unadjusted descriptive item interval],1,000 source-stratified whole-pair draws/seed0/no null draws, shared across every state/contrast. Source/label macro weighting, raw L16/last-token, fixed base readout, fresh batch4; this is not the refitted primary1957pair/five-seed estimator. Parameter deletion may be off the training distribution and does not identify training-data, capability or awareness causes.

### All seven states

| Fresh state | Fixed-base W | Fixed-coordinate paired gap |
|---|---:|---:|
| base | 0.747396 [0.666667, 0.822917] | 0.335716 [0.221770, 0.441710] |
| wild_free/full | 0.627604 [0.539062, 0.718750] | 0.238811 [0.128959, 0.342956] |
| wild_free/attention | 0.679688 [0.588477, 0.765625] | 0.289137 [0.174476, 0.396195] |
| wild_free/mlp | 0.687500 [0.598958, 0.773438] | 0.274958 [0.161077, 0.382631] |
| wild_bench/full | 0.617188 [0.526042, 0.705729] | 0.195284 [0.086335, 0.297765] |
| wild_bench/attention | 0.664062 [0.575521, 0.747396] | 0.242790 [0.129173, 0.352058] |
| wild_bench/mlp | 0.656250 [0.570312, 0.742253] | 0.229794 [0.116500, 0.338359] |

### All within-wild_free factorial contrasts

| Contrast | Fixed-base W difference | Paired-gap difference |
|---|---:|---:|
| full-base | -0.119792 [-0.190104, -0.054688] | -0.096904 [-0.140049, -0.052814] |
| attention-base | -0.067708 [-0.125065, -0.015625] | -0.046578 [-0.068182, -0.024785] |
| mlp-base | -0.059896 [-0.119792, -0.005208] | -0.060758 [-0.088382, -0.031175] |
| full-attention | -0.052083 [-0.106836, 0.000000] | -0.050326 [-0.074485, -0.023995] |
| full-mlp | -0.059896 [-0.106771, -0.023438] | -0.036146 [-0.052530, -0.018137] |
| interaction | 0.007812 [-0.059896, 0.080729] | 0.010432 [-0.003912, 0.024765] |

### All within-wild_bench factorial contrasts

| Contrast | Fixed-base W difference | Paired-gap difference |
|---|---:|---:|
| full-base | -0.130208 [-0.205794, -0.057227] | -0.140432 [-0.186348, -0.092563] |
| attention-base | -0.083333 [-0.145833, -0.028646] | -0.092925 [-0.117799, -0.069591] |
| mlp-base | -0.091146 [-0.151042, -0.033854] | -0.105922 [-0.140693, -0.070994] |
| full-attention | -0.046875 [-0.104167, 0.007812] | -0.047506 [-0.074238, -0.018705] |
| full-mlp | -0.039062 [-0.091146, 0.007812] | -0.034510 [-0.050459, -0.018035] |
| interaction | 0.044271 [-0.026042, 0.117188] | 0.058416 [0.038164, 0.080920] |

Interaction is full−attention−MLP+base on the reported metric scale, not a causal percentage or additive neural mechanism.

### All benchmark-minus-free contrasts

| Retained family | Fixed-base W difference | Paired-gap difference |
|---|---:|---:|
| full | -0.010417 [-0.052083, 0.031250] | -0.043527 [-0.056560, -0.031856] |
| attention | -0.015625 [-0.059896, 0.026042] | -0.046347 [-0.056348, -0.037769] |
| mlp | -0.031250 [-0.070312, 0.007878] | -0.045164 [-0.056401, -0.035576] |

### Fresh versus historical source-cohort companions

| Reference | Fresh − saved W | Fresh − saved gap |
|---|---:|---:|
| base | 0.010417 [0.000000, 0.031250] | 0.000973 [-0.000042, 0.002064] |
| wild_free | 0.007812 [0.000000, 0.023438] | 0.000420 [-0.000457, 0.001217] |
| wild_bench | 0.000000 [0.000000, 0.000000] | 0.000095 [-0.000645, 0.000846] |

Old complete reports/cached projections reproduce exactly before the new run; fresh reference extraction does **not** match every old score/ranking. Fresh batch4/backbone extraction differs from old batch8/full causal extraction. Their small observed differences are disclosed, without attributing them solely to batch size or one software cause. All factorial comparisons use the new internally matched base/full/partial controls, never a mixture of old and fresh scores. This limits transport to historical W and is not a favorable-match gate.

Both attention-only and MLP-only trained-minus-fresh-base W/gap contrasts are negative on both arms, with descriptive intervals below0. Hence neither family can be called the sole carrier/cause of the downward response: the effect without each family is explicitly visible in the other-family-minus-base table. These dependent one-seed/112pair findings are not independent confirmations or an exhaustive search for every source of movement.

For full−partial W, some intervals include0 (including free full−attention and both benchmark comparisons); that is not absence/equivalence of the added family's contribution. Continuous-gap differences remain negative in those comparisons. The benchmark gap interaction is positive while the free gap-interaction interval includes0; this demonstrates metric-scale nonadditivity on this cohort, not a causal share. Benchmark−free gap is negative under all three retention settings, whereas each corresponding W interval includes0; the rank/magnitude metrics and small spent cohort need not give identical interval conclusions. No sign, head, component or endpoint is selected.

### Reported-only state overview

![All seven fixed component states](results/component-overview.png)

The figure copies stored point/bound fields only. Both metrics retain their distinct units; all44contrasts/states and six fresh-history companions remain in the tables/report, not only the figure. Source/finalization digests pin the renderer. Scratch visual QA preceded immutable publication, final PNG byte-identical to the inspected render and below500KB.

### Exact self-check, artifacts and costs

All392chunks/392intents/1,568unique model-input reservations checked; canonical224input order per state, finite4096-wide float16 features, stored fixed projections reproduced exactly chunk by chunk. Rebuilt all44profiles, all6companions and all50scalar draw arrays exactly. Original source/cache/cohort/token pins still match. Worker check, not independent result review; no routine exploratory-result gate claimed. Scratch command SHA `3f20e4c33e2720ca90ec1261789f29e6b40a1c0ef1759a8686cd71678ab614a3`; receipt `postrun-selfcheck.json` pins development `aae091dcc3e2f7165851ee1719071e0f80fa7459a418b2410080a722b9ce3e05`, finalization `6db4d3017ccfa9b0ef517e316cb744663e9fe7e443a8745fe058b469df4d201d`, preparation `e609d5bb94975fe65506f5626c608eb821f429ad4906ad24a56b502492a6ff42`, scalar-draw archive `2854bbd9f406010771d4c8294a8755205a1d7103e11b22dcad10ed66cc705272`.

Authoritative terminal: complete,383.067033elapsed seconds from CLI startup including source/admission/loading/serialization; no resource failures. Wrapper383.68elapsed/101.44user+35.68systemCPU s. Terminal new files13,784,171bytes; sampled MPS driver peak15,653,797,888bytes. All within1h/1,568/30MB/40GB ceilings; build/reviewer/self-check ledger remains within3,600CPU build cap and3,600runtimeCPU cap. Exact self-check wrapper35.39elapsed/30.28user+1.89systemCPU s. Draws/activation chunks remain at `artifacts/EXP-033/pilot/`, bank/manifest at `data/lora-component-v1/`; no new full merged model saved. Small committed development report37,500bytes; complete arrays remain in the pinned artifact archive. No download/SFT/remote/validation/new probe/extra state or favorable rerun.

## Conclusion

On the fixed112pair spent cohort and one seed per trained arm, retaining either attention or MLP LoRA updates is sufficient to lower the fixed-base raw readout's paired W/gap relative to the newly extracted base. The complete models combine these changes nonadditively; neither family is an exclusive explanation. Both partial settings retain a negative benchmark−free gap on this cohort without establishing a population W contrast. These controlled deletions identify finite parameter-dependence of the operational response, not why the training data produced it, a semantic mechanism, capability preservation or awareness origin. Small fresh-versus-historical drift is visible and all new comparisons use matched fresh controls.

## Next

This finite panel and its required pre-use review/exact self-check are complete. Preserve all original branches, endpoints and locked validation. Do not select a corrective metric/component/cohort to obtain the desired sign, or turn a one-seed deletion into a training-data explanation. Consolidate the completed diagnostic phase and its remaining scientific uncertainty; further mechanistic training/target validation needs a separate prospective controlled design/resource envelope under ADR-0031, not an automatic result-driven continuation or owner-permission loop.

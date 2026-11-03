# EXP-033-s3-lora-component-diagnostic: fixed adapter-family deletion

**Status:** planned
**Stage / plan step:** Stage3 exploratory raw-W parameter diagnostic, ADR-0037 under ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-03-lora-component.
**Git commit of the code used:** pending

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

Pending source/cohort freeze and fresh gate.

## Conclusion

Pending; one-seed parameter deletions cannot establish the training-data cause or awareness origin.

## Next

Complete/report fixed panel or technical/resource stop under ADR-0031; no sign-selected next experiment.

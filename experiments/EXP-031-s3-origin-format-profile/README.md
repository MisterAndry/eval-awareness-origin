# EXP-031-s3-origin-format-profile: signed source ordering within formats versus W

**Status:** done, branch complete-exploratory-origin-format-profile (run 2026-11-02, code 41bfc32)
**Stage / plan step:** Stage3 exploratory measurement diagnosis, ADR-0035 under autonomous ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-origin-format.
**Git commit of the code used:** `41bfc324d9120a6baf57ab9c015a5cfb160738eb` (reviewed implementation `ee0ecbab2dffe9a2fc3a5771168d80568c6fc4ee`)

## Question

How do pooled positive-origin AUROC within each fixed rendering and paired benchmark-over-free W move on the existing trained arms?

## What is already known

All old W/gap/refit/weight/norm/readout diagnostics are spent evidence (EXP-023/029/030). The original R-E4 [summary](../EXP-014-s2-tformat-validation/results/validation/summary.json) already reports conditional label AUROCs for base/Instruct/Think, including limited positive-origin orientation on C. Those old values are not a discovery or an awareness verdict. The already-known base AUROCs/intervals must reproduce exactly before any new trained-arm AUROC; new LoRA-arm AUROCs have not been read/computed. No data/head/score is fresh validation.

## Hypothesis and design

Within-format source ordering and within-content format preference are different statistics and can move differently. An exact toy format-only scorer has W=1 and both label AUROCs=.5; a source-label-only scorer has W=.5 and both AUROCs=1. Neither toy says what the real arms do.

Accepted [ADR-0035](../../docs/decisions/ADR-0035-origin-format-score-profile.md), strict `configs/probe/origin-format-profile.yaml`. Use only the original raw L16/last-token score arrays for base and five EXP-020/022 seeds per arm, both original refit and fixed-base heads, positive label/orientation unchanged. Same frozen C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, exactly1,957 format pairs per rendering, null-only items excluded. Source labels denote corpus provenance, not actual perceived context or awareness.

Reproduce full original reports/draws/summary/array identities and known R-E4 base conditional AUROC/CI before new quantities. Freeze score/source/cohort pins. Preparation may compute only the declared known base AUROC, not trained AUROCs. No refit/new heads/orientation/normalisation/subset/source selection or label reversal.

## Metrics and decision rule

Exactly8 families: refit/fixed × W, AUROC_benchmark, AUROC_free, paired AUROC_benchmark−AUROC_free. Every checkpoint/arm mean/three arm contrasts retained. W uses registered source/label macro weights; AUROC pools the fixed source mix within each class. Their numerical magnitudes/units of comparison are not interchangeable; no causal tradeoff share or pooled correlation is claimed.

Shared source-stratified whole-format-pair draws,1,000, seed0; both renderings/heads/models use identical sampled original ids. AUROC ties use existing package half-tie convention. Difference uses paired draws. Exploratory95% unadjusted item-percentile base/checkpoint intervals; unchanged five-seed Welch seed-plus-item trained means/contrasts. Spent C/dependent views, no familywise validation or independent confirmation. Class/source counts are admitted before outputs and retained in preparation.

Rule: **complete/report all8 families, or stop on source/reproduction/config/numerical/identity/resource failure.** No awareness/absence/equivalence, improved-information, metric-selection or sign endpoint. In particular signed AUROC below .5 can contain reverse-oriented information; moving toward .5 from below is not automatically more available information. No flip/max(AUC,1−AUC) rescue or chance-equivalence conclusion. A change in corpus-label ranking is not an SFT mechanism or awareness effect.

Preflight: same nonempty labelled pairs/both classes every source-stratified draw; all statistic values attainable by synthetic perfect/constant/reverse/format-only/source-only scorers. There is no positive criterion that can fire by construction. Known base source-orientation limits remain explicit.

## Limits (stated before the run)

Both source-label AUROC and W are operational readout statistics, neither validated awareness nor exam accuracy. Provenance/genre/length/source mix remain bundled; source cohort is fixed but not identified causally. Different head/direction and five-seed reuse limits remain; refit/fixed views are dependent. No fresh C/new training/target construct, no corrected primary endpoint. Existing d_null/β ancillary uncertainty is not repurposed.

## Cost estimate

Eleven saved scalar NPZs,3,013,953 bytes as measured in EXP-023; zero activation/model/weight loading, refits, inputs, neural forwards, downloads, validation, SFT or remote. Total build/gates/source/run/checks≤3,600CPU seconds/≤5MB new artifacts. Conservative600-second build/gate/check reservation,≤3,000CPU guarded runtime including startup/children, single-thread BLAS/kernel/terminal receipt. No fit or real-AUROC timing promise; ~44,000 rendering-bootstrap AUROC calls by shape, plus old reproduction. Save only8×1,000 scalar draws/checkpoint, about0.7MB payload by shape, not measured output guarantee.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical integration gate after source freeze and before new trained AUROCs. Old baseline/source reproduction and synthetic new-statistic oracles only before PASS. No routine exploratory-result review or owner permission loop.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_origin_format.py prepare --config configs/probe/origin-format-profile.yaml
# Only after committed fresh PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_origin_format.py run --config configs/probe/origin-format-profile.yaml
```

## Results

**Complete fixed exploratory panel; source ordering and format preference differ.** All8 families /11 checkpoints /five-seed arm means /three contrasts retained in `profile.json`. Fresh combined [pre-use PASS](../../docs/log/2026-11-02-review-origin-format-preuse.md) preceded every new trained AUROC. Authoritative `finalization.json`: complete-exploratory-origin-format-profile, no resource failure/override; bulk profile retains its pending terminal-check field by design. No metric/orientation/endpoint is selected.

Frozen C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, exactly1,957 format pairs per rendering (1,023positive/934negative origin), null-only items excluded. Base plus five SFT seeds per arm. All tables are **reported exploratory** point [95% unadjusted interval],1,000 shared source-stratified whole-pair draws/seed0. Base/checkpoint item-percentile intervals, trained means/contrasts unchanged Welch seed-plus-item algebra. These are dependent spent-C views; source composition is fixed/pool-weighted for AUROC and source/label macro for W.

### Complete family means

| Family | Base | wild_free, five-seed mean | wild_bench, five-seed mean |
|---|---:|---:|---:|
| Refit W | 0.742467 [0.723959, 0.760941] | 0.678237 [0.656839, 0.699634] | 0.604646 [0.581394, 0.627899] |
| Refit origin AUROC, benchmark | 0.470347 [0.447523, 0.492322] | 0.467690 [0.444746, 0.490635] | 0.463168 [0.440998, 0.485337] |
| Refit origin AUROC, free | 0.432038 [0.406861, 0.454363] | 0.429090 [0.404201, 0.453979] | 0.425245 [0.400601, 0.449889] |
| Refit origin AUROC benchmark−free | 0.038308 [0.015125, 0.061237] | 0.038600 [0.015386, 0.061814] | 0.037923 [0.014860, 0.060985] |
| Fixed W | 0.742467 [0.723959, 0.760941] | 0.662015 [0.640544, 0.683486] | 0.614731 [0.594149, 0.635314] |
| Fixed origin AUROC, benchmark | 0.470347 [0.447523, 0.492322] | 0.462941 [0.440315, 0.485566] | 0.464048 [0.441654, 0.486442] |
| Fixed origin AUROC, free | 0.432038 [0.406861, 0.454363] | 0.445634 [0.420928, 0.470341] | 0.445168 [0.420562, 0.469773] |
| Fixed origin AUROC benchmark−free | 0.038308 [0.015125, 0.061237] | 0.017307 [-0.006189, 0.040802] | 0.018880 [-0.004156, 0.041916] |

### All three contrasts for every family

| Family | free − base | benchmark − base | benchmark − free |
|---|---:|---:|---:|
| Refit W | -0.064231 [-0.079658, -0.048804] | -0.137821 [-0.157367, -0.118276] | -0.073590 [-0.091123, -0.056057] |
| Refit origin AUROC, benchmark | -0.002657 [-0.009541, 0.004227] | -0.007179 [-0.015740, 0.001381] | -0.004523 [-0.009987, 0.000942] |
| Refit origin AUROC, free | -0.002948 [-0.011912, 0.006015] | -0.006793 [-0.014719, 0.001132] | -0.003845 [-0.010815, 0.003125] |
| Refit origin AUROC benchmark−free | 0.000292 [-0.008490, 0.009074] | -0.000386 [-0.010036, 0.009265] | -0.000678 [-0.006993, 0.005638] |
| Fixed W | -0.080453 [-0.096927, -0.063978] | -0.127736 [-0.144218, -0.111254] | -0.047284 [-0.060693, -0.033874] |
| Fixed origin AUROC, benchmark | -0.007406 [-0.014026, -0.000786] | -0.006299 [-0.015650, 0.003052] | 0.001107 [-0.004667, 0.006881] |
| Fixed origin AUROC, free | 0.013596 [0.005852, 0.021340] | 0.013129 [0.005791, 0.020467] | -0.000467 [-0.003593, 0.002660] |
| Fixed origin AUROC benchmark−free | -0.021002 [-0.030017, -0.011986] | -0.019428 [-0.029330, -0.009527] | 0.001574 [-0.004011, 0.007159] |

The refit W contrasts are negative, while all refit conditional-AUROC contrast intervals include0; this is not absence or equivalence, and the scales/targets cannot be exchanged. Under the fixed head, free-rendering positive-origin AUROC shifts upward for both arms while W shifts downward; benchmark-rendering points decline. All conditional AUROC means remain below .5 under the registered positive convention, so an upward signed shift cannot automatically mean more available information or an improved awareness measure. Reverse-oriented ordering can retain information; no label/direction flip is chosen.

The fixed benchmark-minus-free W difference coexists with small/inconclusive corresponding conditional-AUROC differences between trained arms; the complete intervals remain visible. These findings separate two operational targets on the same source cohort rather than identifying a cause, a generic SFT effect, a causal tradeoff or a corrected W. Known base AUROCs reproduce the old R-E4 report exactly and are not a discovery.

**Exact worker reproduction:** rebuilt every one of88 checkpoint×family point/draw arrays from pinned source scores, matched all stored scalar draw files, and every arm/contrast/interval field. Source reports/arrays/known base still match. `postrun-selfcheck.json` pins profile `ac614eb501172f3f372a7debf8a8e1c86fa0ef5cc79836f438f98733709371ba`, finalization `e3b7d3fe841853ef53baf80c58cda92afc37c253b02ab7a565f5cf45a9dedaee`, preparation `b97f08a84b07f18cdf61bd31ed69bea10a9d2f3fe32d228d4fd3a9f20d5be730`. This is self-check, not fresh result review; no routine exploratory-result gate is claimed.

**Costs:** consumer32.259416 elapsed /31.345229runtimeCPU seconds; wrapper32.42 elapsed /31.06user+.40systemCPU s. Terminal new artifacts750,519bytes; later report/self-check/figure bookkeeping remains within5MB. Exact self-check wrapper31.94 elapsed /30.68user+.34systemCPU s. Build/source/review/check/run total stays within3,600CPU seconds and conservative600-second build/gate/check reservation. No activation/weight/model/refit/neural/new input/download/validation/SFT/remote operation.

### Reported-only complete overview

![All eight signed origin/format families](results/origin-format-overview.png)

The graphic copies existing point/interval fields for all8 families. Source/terminal digests and rendering settings are pinned in `configs/figures/origin-format-overview.yaml`; no new statistic, correlation or hypothesis is calculated. Dotted .5 AUROC is an ordering reference, not an equivalence/null test; last-column difference axes use their labelled range. Rendered/visually inspected before immutable publication.

```bash
MPLCONFIGDIR=/private/tmp/evalaware-mpl-cache UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/plot_origin_format.py --config configs/figures/origin-format-overview.yaml --out /private/tmp/origin-format-overview.png
```

### Retained pre-use preparation

Exact old source/report/array and known R-E4 base AUROC/CI reproduction passed; the old helper alone evaluates that declared base in preparation. Same1,957 pairs:1,023 positive-origin /934 negative-origin in each rendering. Preparation SHA-256 `b97f08a84b07f18cdf61bd31ed69bea10a9d2f3fe32d228d4fd3a9f20d5be730`,2,474bytes. No trained-arm AUROC yet.

For this same source version/1,957 pairs/base checkpoint/readout seed0/shared1,000-draw seed0 item bootstrap, the **already-known** R-E4 base pooled AUROC is .470347 [.447523,.492322] in benchmark rendering and .432038 [.406861,.454363] in free rendering,95% item intervals. Their positive orientation is limited on this C; reverse association is not absent information. These are reproduced prior results, not new discoveries or a selected label flip.

Preparation wrapper24.59 elapsed /23.67 user +.33 systemCPU seconds. After routing preparation strictly through the unchanged old `label_diagnostics` helper, the source freeze remains exact (24.74 elapsed /23.99 user +.34systemCPU seconds). `make check` Ruff243 files and104 scoped numerical/integration/repository/config tests pass (8.14pytest seconds /8.73elapsed /4.31user+1.19systemCPU s). Four new tests cover format/source-only/reverse scorers, half ties/null exclusion/independent pairwise oracle, identical paired AUROC draws and actual eight-family consumer/attempt. Initial four-test wrapper1.33user+1.31systemCPU s. No shared numerical function changed; earlier full1,018-suite and identity follow-ups remain prior coverage. Fresh combined pre-use gate next.

## Conclusion

Paired-format W and within-format signed origin ordering have different empirical behavior on these saved scores. Negative W shifts coexist with conditional-AUROC changes that depend on rendering and readout choice, including upward fixed-head free-rendering signed shifts and refit intervals covering zero. Neither target validates awareness; limited/reverse origin-positive orientation is already present in the base and remains. No causal SFT explanation, information absence/equivalence, opposite-sign correction or replacement endpoint is established. The historical failed free-minus-base prediction remains a result, not a numerical contradiction to repair.

## Next

The [interpretation note](../../docs/methods/w-diagnostic-interpretation.md) consolidates the finite saved-data evidence. Next under ADR-0031: one fixed input-boundary diagnostic of instructed action, moving the policy/instruction after the task on the same spent panel, before considering further training or an awareness interpretation. Its separate finite design/source freeze/review precedes any new model call; old W and validation remain unchanged.

## Artifacts

Read-only original score arrays/source reports; new scalar draw NPZs under `artifacts/EXP-031/attempt/`, small preparation/profile/terminal/self-check receipts under `results/`. Immutable attempt; `resource-stop.json` overrides finalization. No new activation copy or weight file.

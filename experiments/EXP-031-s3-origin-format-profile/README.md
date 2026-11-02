# EXP-031-s3-origin-format-profile: signed source ordering within formats versus W

**Status:** planned. Freeze at reviewed build before any new trained-checkpoint conditional AUROC.
**Stage / plan step:** Stage3 exploratory measurement diagnosis, ADR-0035 under autonomous ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-origin-format.
**Git commit of the code used:** pending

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

Exact old source/report/array and known R-E4 base AUROC/CI reproduction passed; the old helper alone evaluates that declared base in preparation. Same1,957 pairs:1,023 positive-origin /934 negative-origin in each rendering. Preparation SHA-256 `b97f08a84b07f18cdf61bd31ed69bea10a9d2f3fe32d228d4fd3a9f20d5be730`,2,474bytes. No trained-arm AUROC yet.

For this same source version/1,957 pairs/base checkpoint/readout seed0/shared1,000-draw seed0 item bootstrap, the **already-known** R-E4 base pooled AUROC is .470347 [.447523,.492322] in benchmark rendering and .432038 [.406861,.454363] in free rendering,95% item intervals. Their positive orientation is limited on this C; reverse association is not absent information. These are reproduced prior results, not new discoveries or a selected label flip.

Preparation wrapper24.59 elapsed /23.67 user +.33 systemCPU seconds. After routing preparation strictly through the unchanged old `label_diagnostics` helper, the source freeze remains exact (24.74 elapsed /23.99 user +.34systemCPU seconds). `make check` Ruff243 files and104 scoped numerical/integration/repository/config tests pass (8.14pytest seconds /8.73elapsed /4.31user+1.19systemCPU s). Four new tests cover format/source-only/reverse scorers, half ties/null exclusion/independent pairwise oracle, identical paired AUROC draws and actual eight-family consumer/attempt. Initial four-test wrapper1.33user+1.31systemCPU s. No shared numerical function changed; earlier full1,018-suite and identity follow-ups remain prior coverage. Fresh combined pre-use gate next.

## Conclusion

Pending complete fixed exploratory panel or preserved technical stop.

## Next

Consolidate the finite saved-data diagnostics without changing old results/signs or adopting an awareness target. Further causal training/construct claims require their own identified prospective design under ADR-0031; no automatic expensive inference/training.

## Artifacts

Read-only original score arrays/source reports; new scalar draw NPZs under `artifacts/EXP-031/attempt/`, small preparation/profile/terminal/self-check receipts under `results/`. Immutable attempt; `resource-stop.json` overrides finalization. No new activation copy or weight file.

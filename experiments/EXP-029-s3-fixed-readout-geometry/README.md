# EXP-029-s3-fixed-readout-geometry: norm sensitivity and radial/angular gap accounting

**Status:** done, branch complete-exploratory-geometry-panel (run 2026-11-02, code 6276067)
**Stage / plan step:** Stage 3 exploratory measurement diagnosis; ADR-0033 under owner autonomy ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-w-geometry.
**Git commit of the code used:** `62760672468ec601e84db27d54ca25c3b127dced` (reviewed implementation `043a3878d088f3c6e48ecf85dbce95e8e6324a76`)

## Question

Do the negative fixed-readout W changes persist after per-item magnitude normalisation, and how do radial/directional terms account for raw pair gaps under two fixed origins?

## What is already known

EXP-020/022 and [EXP-023 Results](../EXP-023-s3-endpoint-diagnostics/README.md#results) supply prior W/gap/weight/readout/flip numbers and uncertainties. All six W/gap views retained negative trained-minus-base shifts; these are dependent spent-C views, not independent confirmations or awareness validation. Existing PC1/rung/crossed/chat/C5 results remain unchanged and are not rerun/substituted. EXP-028 shows supplied-context information can remain linearly predictable despite failed instructed action, on four spent test tasks; it does not explain W. New norm/origin/angular/radial scores are unknown at registration.

## Hypothesis and design

Per-item magnitude changes might affect raw score ordering and gap magnitude. Removing them changes the measurement and may remove valid signal; it is not an established awareness correction. Allocation between magnitude/direction depends on the origin.

Accepted [ADR-0033](../../docs/decisions/ADR-0033-fixed-readout-geometry-diagnostic.md), strict `configs/probe/fixed-readout-geometry.yaml`. Same frozen raw T-format C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 format pairs / 4,409 total items, base and five seeds per arm from EXP-020/022. Only L16/last token, float16 states; one unchanged base L0 unit direction/bias from the original saved primary output, no new readout fit. Same source/label macro weights and shared source-stratified pair draws as before.

Two and only two origins: zero, and the unlabelled mean of all 5,733 base fit-set L16 states (`devbunova-2x2-clean`). No C-adapted centering/scaling or new layer/readout/coordinate/sign search. Freeze source config/report/score/cache/centre hashes before outputs. Preparation reproduces full original reports/draws/summary fields and EXP-023 fixed macro W/gap exactly, validates cache identity and old fixed-score projections within 1e-5; it does not calculate norms/new geometry scores. Existing adapter files are hash-verified for cache identity only, never loaded into a neural model.

## Metric and decision rule

Exactly ten reported families: raw W and gap reproduction; for each origin, normalised W, normalised gap, angular raw-unit gap and radial raw-unit gap. For origin mu, frozen q/b and saved s, define r=||x-mu||, a=(s-b-q.mu)/r, then for each benchmark/free pair:

`s_b-s_f = mean(r)*(a_b-a_f) + mean(a)*(r_b-r_f)`.

Saved float32 score projections are retained, with float64 norm/accounting arithmetic. Bias is removed before normalisation. Zero/nonfinite norm stops; no epsilon fallback. Verify the decomposition pairwise and for every macro point/draw to absolute tolerance 1e-10. Report every checkpoint, arm mean and all three arm/base contrasts. Component points/draws add; uncertainty endpoints need not.

Rule: **complete/report the entire fixed exploratory panel, or stop on source/reproduction/config/numerical/identity/resource failure.** No sign-based winner, endpoint, awareness/absence/equivalence cutoff or automatic validation/SFT. A changed sign is sensitivity, not selection of a corrected metric; persistence limits explanations only for these two fixed operations. Radial/angular allocation is descriptive, origin dependent and not a causal share of SFT.

Preflight: every original pair/cache/source is available; raw old baselines are already known/spent. A synthetic norm change can reverse W under zero-origin normalisation while another fixed origin reverses that sensitivity; positive global rescaling at jointly rescaled origin preserves wins. Thus no desired-sign branch is assumed. The complete-profile branch is purely engineering; no positive-signal gate is introduced.

Use 1,000 shared source-stratified item draws, seed 0, exploratory 95% unadjusted intervals. Base/checkpoints use item-percentile intervals; five-seed trained means/contrasts use the unchanged Welch seed-plus-item algebra. All views are dependent on spent C; no new familywise inference or validation confidence. Normalised gaps and raw gaps have different units and are not compared in magnitude.

## Limits (stated before the run)

Common translations leave raw pair rankings unchanged but change zero-origin normalisation; the second origin exposes that dependence. Two origins do not exhaust all coordinate/geometry choices. Frozen base projection can reflect transport/orientation changes; this is not awareness validity or an identified SFT mechanism. No fraction-of-cause calculation. Existing readout-specificity, model/seed/source reuse, length/format, raw/chat and recipe/step limits remain. No source/training contrast beyond old arms, new endpoint or preferred-sign correction is adopted.

## Cost estimate

Downloads/forwards/refits/new inputs/remote time: zero. Measured local input sizes: 11 C cache files total 26,222,631,468 bytes, selected L16 NPY entries 397,305,216 bytes; base fit file 3,099,736,076 bytes, selected entry 46,964,864 bytes. Only selected entries are read, not every layer. Ten existing adapters total 12,793,239,520 bytes are read for identity hashes; no neural weight loader/model/tokenizer is invoked. No Hub request is needed.

Total build/gates/preparation/checks/run ≤3,600 CPU seconds, ≤5 MB new artifacts; 600-second conservative build/gate/check reservation, ≤3,000 runtime CPU seconds including startup/children. Single-thread BLAS, kernel and source/checkpoint/postprocessing/terminal guards, immutable attempt/terminal override. New pair-level scalar NPZs are about 2.7 MB by shape arithmetic, not a measured output guarantee. No timing quote is established; a resource failure stops.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical-integration review after source freeze and before scores. No worker context/personal memory; only synthetic new-score oracles and old reproduction before PASS. No routine exploratory-result review.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_geometry.py prepare --config configs/probe/fixed-readout-geometry.yaml
# Only after committed fresh PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_geometry.py run --config configs/probe/fixed-readout-geometry.yaml
```

## Results

**Complete fixed exploratory panel; both trained-minus-base W changes remain negative after either normalisation.** All ten scalar families / 11 checkpoints / arm means / three contrasts are retained in `profile.json`, including normalised gaps and every item/seed interval. Authoritative `finalization.json` records complete-exploratory-geometry-panel with no resource failure/override; the bulk profile keeps its pending terminal-check decision by design. No winner/endpoint is selected.

Same frozen raw C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, n=1,957 pairs, one base checkpoint and five seeds per trained arm. All tables below are **reported exploratory**, 95% unadjusted intervals: shared source-stratified 1,000 item draws/seed 0; item-percentile base, unchanged Welch seed-plus-item trained means/contrasts. These are dependent views of spent C, not independent validation. The readout is the unchanged base L0; values below are not refitted W.

### W means and all three contrasts

| Procedure | Base | wild_free, five-seed mean | wild_bench, five-seed mean |
|---|---:|---:|---:|
| Original fixed W | 0.742467 [0.723959, 0.760941] | 0.662015 [0.640544, 0.683486] | 0.614731 [0.594149, 0.635314] |
| Norm, zero origin | 0.708667 [0.688862, 0.729405] | 0.607886 [0.584433, 0.631339] | 0.564288 [0.542941, 0.585634] |
| Norm, frozen base-fit mean | 0.719131 [0.701324, 0.738773] | 0.616810 [0.593349, 0.640271] | 0.573604 [0.551952, 0.595256] |

| Procedure | free − base | benchmark − base | benchmark − free |
|---|---:|---:|---:|
| Original fixed W | -0.080453 [-0.096927, -0.063978] | -0.127736 [-0.144218, -0.111254] | -0.047284 [-0.060693, -0.033874] |
| Norm, zero origin | -0.100781 [-0.120245, -0.081316] | -0.144379 [-0.162422, -0.126337] | -0.043598 [-0.060675, -0.026522] |
| Norm, frozen base-fit mean | -0.102321 [-0.121791, -0.082850] | -0.145527 [-0.163718, -0.127335] | -0.043206 [-0.060439, -0.025973] |

Both normalised W trained-minus-base contrasts and benchmark-minus-free are negative under each fixed origin, with the displayed exploratory intervals. Both normalised continuous-gap contrast profiles are also negative (complete values in `profile.json`; normalised and raw gap units differ). These two operations do not remove the same-sign pattern; this is not a statement about all normalisations or awareness validity.

### Exact raw-gap accounting, not causal shares

| Raw-unit gap family | free − base | benchmark − base | benchmark − free |
|---|---:|---:|---:|
| Raw pair gap | -0.105057 [-0.116360, -0.093753] | -0.159107 [-0.170730, -0.147483] | -0.054050 [-0.065203, -0.042897] |
| Zero-origin angular gap | -0.100215 [-0.111658, -0.088773] | -0.143759 [-0.155015, -0.132504] | -0.043544 [-0.055296, -0.031792] |
| Zero-origin radial gap | -0.004841 [-0.006980, -0.002702] | -0.015347 [-0.017710, -0.012984] | -0.010506 [-0.012299, -0.008713] |
| Base-fit-centred angular gap | -0.113654 [-0.125726, -0.101582] | -0.158599 [-0.170924, -0.146274] | -0.044945 [-0.057663, -0.032228] |
| Base-fit-centred radial gap | +0.008597 [+0.006583, +0.010612] | -0.000507 [-0.003097, +0.002083] | -0.009105 [-0.011750, -0.006460] |

For every pair and every macro point/bootstrap draw, angular + radial equals the raw gap within the fixed 1e-10 tolerance. Thus their contrast points/draws add too; interval endpoints do not. Negative angular contrast remains under both origins. Radial free-minus-base changes sign between origins, while centred radial benchmark-minus-base has an interval spanning zero. This directly demonstrates origin dependence: none of these allocations is a causal percentage or a unique mechanism for training effects. Removing radius may also remove valid signal.

**Reproduction:** the worker exactly regenerated every saved pair-level scalar and shared item-draw array from frozen source states/readout/origins, then every checkpoint/arm/contrast report field. All 11 scalar NPZ digests, old source reproduction and cache identities agree; no refit or neural call. `postrun-selfcheck.json` pins profile SHA-256 `3cf3d84cf55397e0d3d4eafe102a2cada233ef21cec9221d5539a9ac647c926b` and terminal `d523c2293325ce35ef0de4759ba7076661cc3886ea12b3f60fb8062cd2bb3177`. This is a self-check; no automatic fresh exploratory-result review is claimed. Fresh combined pre-use [review](../../docs/log/2026-11-02-review-w-geometry-preuse.md) independently verified source/algebra/uncertainty/integration before use.

**Measured costs:** consumer 38.795057 elapsed / 37.717860 runtime CPU seconds; wrapper 39.04 elapsed / 35.57 user + 2.30 system CPU seconds. Terminal new outputs 2,694,439 bytes (later small self-check bookkeeping additional). Exact post-run reproduction wrapper 38.71 elapsed / 35.60 user + 2.10 system CPU seconds. Build/gates/preparation/closure plus run remain inside the 3,600-CPU-second/5-MB batch envelope. No new inputs/downloads/refits/neural/remote/SFT/validation. Existing adapters were digest-read only.

### Retained pre-use preparation

Source/cache/origin preparation passed: all old original score reports/draws/summary fields and EXP-023 fixed macro W/gap tables reproduce exactly. All 11 selected C caches and the base fit cache validate; their fixed-readout projections match saved arrays **exactly** (largest difference zero). Base fit shape 5,733×4,096; each C shape 4,409×4,096. Preparation SHA-256 `886aa8c62b875839a2bc7c21a618a35f5ef1f0c64f0f7b41b2d6e19ad058fee1`; frozen origin SHA-256 `ea37353f3075cb18601b1d6e3b2a60459d8c4e28298c2994f2b2cee1bd953e79`.

Successful preparation wrapper 35.87 elapsed / 32.62 user + 2.61 system CPU seconds. An earlier build-only preparation stopped before a freeze/new score on the offline Hub loader; existing exact-fingerprint local Arrow loading resolved it, without download (24.71 elapsed / 23.57 user + .40 system CPU seconds, counted in the same envelope).

Full `make check` passes Ruff (233 files) and 1,014 tests, 89.61 pytest seconds / 91.01 wrapper elapsed / 49.00 user + 17.49 system CPU seconds. Six new geometry tests cover independent algebra, bias/translation/rescaling, norm/origin reversal, zero/nonfinite guard, strict config, and actual-consumer all-family/scalar/draw/attempt integration. Shared context-budget numerical behavior is unchanged (only structural type annotations). No new norm/geometry score existed at this preparation checkpoint; the fresh combined gate was pending.

## Conclusion

The same-sign trained-minus-base pattern survives both predefined per-item magnitude normalisations with an unchanged readout on spent C. Negative fixed raw-gap changes retain negative angular components under either origin, while the radial allocation is origin dependent and can reverse sign. Simple magnitude removal under these two origins is therefore insufficient as the sole operational explanation; no unique causal geometry share, awareness measure or training-origin mechanism is established. All original W/branch results and their limitations stand; no corrected metric is adopted.

## Next

Under ADR-0031, next prospectively specify a cache-only comparison of the frozen template-matched historical origin readouts with the already frozen held-out-from-fit assigned-context probes. Reproduce old/new source reports before that new score and obtain the required fresh combined gate. This asks which target each readout can recover under fixed grammar, not whether a desired W sign can be selected. No new training/validation or awareness endpoint follows automatically.

## Artifacts

Read-only existing activation caches/adapters/primary scores. New scalar pair values and draws under `artifacts/EXP-029/attempt/`; small preparation/profile/terminal receipts under `results/`. No activation copy. `resource-stop.json` overrides finalization; never overwrite/resume an existing attempt.

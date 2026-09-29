# EXP-014-s2-tformat-validation: independent validation of paired format response

**Status:** done, branch 1 (run 2026-09-28, code 58c4d2a1bfe4576a930d156ce8cff72fdf52f096). Pre-registered 2026-09-28.
**Stage / plan step:** Stage 2 readiness, R-E3/R-E4 of ADR-0015; research plan §4, §2.3; ADR-0016 P2.2.
**Owner / session:** Codex (GPT-6), 2026-09-28 plan session.
**Git commit of the code used:** `58c4d2a1bfe4576a930d156ce8cff72fdf52f096`.

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question

Do the registered positive controls validate W as an observable within-content format response of the OLMo-3-7B eval readout on independent T-format C?

## What is already known

The complete design-stage evidence and its chronology are in [ADR-0016, What is already known and P2.2](../../docs/decisions/ADR-0016-reframe-format-response-endpoint.md). Those historical AUROC/FA proxies are not paired confirmation results. Stage 1 took Reframe; neither awareness nor H-dose has a validated scorer. The accepted thresholds were chosen after that development evidence, not in ignorance of it.

The [archive admission](../../docs/log/2026-09-28-r-e2-archive-refit.md) reproduced the three primary archived readouts at saved C = 0.01 within 1e-5 in scores and 5e-6 in AUROC; the registered legacy spot checks passed. These are previous engineering checks, repeated by R-E4 before first C scoring. The [extraction review](../../docs/log/2026-09-28-review-r-e2-extraction-inputs.md) verified all seven new caches and their identities. It did not rerun inference.

R-E3's built-set census, D-only surface proxies and A4 length model are reported below before this header freezes. They are descriptive, not R-E4 outcomes. No D/C checkpoint score has been read or computed in R-E3; there were no optional D checkpoint scores before C was built. **A4.1's joint branch-2 chance probability is unestimated.** It will not be estimated retrospectively or used to tune a threshold. P2.2's unadjusted failure union remains accepted, with unknown joint chance rate.

## Hypothesis

PC1 represents the format manipulation, and PC2 registers the extra format loading of a canonical label readout, on both deciding checkpoints. This tests the measurement design, not an SFT treatment effect or evaluation awareness (ADR-0015/0016).

## Design

- Deciding checkpoints: OLMo-3-7B base and Instruct-SFT. Think-SFT is reported only. Revisions are pinned in `configs/models/`, as in EXP-013, and byte-pinned by the pre-flight inventory.
- Fit: all 5,733 `devbunova-2x2-clean` items, pinned revision and exact fingerprint in its dataset config. Offline loading reconstructs the same Items from the cached parquet files and checks the exact fingerprint. No labels or scores of C choose a readout, sign, C or source.
- Test: T-format C; D is used only by the R-E3 pre-flight. Canonical versions live in [datasets.md §2.6](../../docs/methods/datasets.md). `results/preflight.json` records both full identities and byte hashes of the inputs.
- Primary cell: raw, L16, last token; logistic regression, fit standardisation, grouped five-fold CV with C grid `[0.01, 0.1, 1, 10]`, seed 0. The readout is refit separately for every checkpoint and rung. Scores are decision functions; eval = 1 fixes orientation.
- Readouts: L0 (all rows, label), PC1 (all rows, benchmark format = 1), L1 (counterexample groups removed by the accepted seed-0 final-byte hash), L2 (`bench_eval` vs `casual_deploy_matched`). Twenty random fit-standardised directions oriented on fit labels. See [probes.md §10](../../docs/methods/probes.md).
- One shared source-stratified pair bootstrap on C: 1,000 draws, seed 0; all readouts/checkpoints and contrasts share it. W weights sources equally within each label, then labels equally. W_lb uses ×1.5 and at least 20 pairs in each strict length half; sources excluded on the original set remain excluded in draws. Ties count 0.5. Null resampling is separate and preserves null type.
- Reported: L0 W/W_lb by label/source, leave-one-source-out W, W on new sources only (all three eval sources and Arena2025); L1; NC2 range/rank; symmetric null-W intervals and exclusion count across 24 raw readouts, d_null and attenuation; FA; L0 label AUROC separately on b and f; L0 and L2 slope β with intervals; base L0 transported unchanged to each SFT checkpoint; each SFT checkpoint's refit chat L0. Raw controls alone decide.
- Reported contrasts: Instruct-SFT minus Think-SFT and official Instruct-SFT minus base, on L0 W, W_lb, D_len and β, with paired item intervals. There is one released checkpoint per condition; these are not training-seed intervals or Stage 2 causal estimates.
- No Bench-Deploy threshold is learned: D checkpoint scoring was omitted, so its optional development-calibrated rate is unavailable. Historical T-heldout diagnostics stay in EXP-013; the archive check is not a new diagnostic experiment. Needham and EXP-007/008 are not prerequisites.
- Config: [`config.yaml`](config.yaml), [`t-format-validation.yaml`](../../configs/probe/t-format-validation.yaml), default probe config and frozen paired-estimator config. Output scores, raw-coordinate readouts (including bias and fit scaling) and shared draws are archived with hashes.

## Metric and decision rule

Research plan §2.3: “R-E4 validates it on C with positive controls PC1 and PC2 (ADR-0016 P2.2); failure or an inconclusive result returns to design (ADR-0015).” The numerical rule is copied from that accepted P2.2 specification:

| Control, per deciding checkpoint | Pass | Fail |
|---|---|---|
| PC1 | lower bound ≥ 0.80 for W_eval, W_deploy, W_lb,eval and W_lb,deploy | any of these four upper bounds < 0.80 |
| PC2 | on W and W_lb: W_m(L2) lower bound ≥ 0.60, and ΔW_m(L2 − L0) lower bound > 0 with point ≥ 0.05 | on W or W_lb: W_m(L2) upper bound < 0.60, or ΔW_m(L2 − L0) upper bound < 0.05 |

All are 95% percentile pair-cluster intervals. Branches, unchanged:

1. **Validated:** PC1 and PC2 pass on both deciding checkpoints. R-E5 then records the endpoint's version.
2. **Design failure:** PC1 or PC2 fails on either deciding checkpoint. Return to R-E1 and a new instrument version; no finding about SFT or awareness.
3. **Inconclusive:** any other result. No endpoint is adopted; return to design, without tuning on C or reusing it as fresh confirmation.

Success is an intersection, without multiplicity adjustment. Failure is a union of 16 conditions (up to 2.5% chance per condition near its threshold); A4.1 is unestimated. Think-SFT cannot change the branch. L1 non-monotonicity is a reported limitation.

Preconditions before any C score: C size/precision gates, exact identities and input hashes; refit/archive agreement and fresh seeded legacy spot re-extraction. The archive tolerance stays **score max absolute difference ≤ 1e-5; AUROC absolute difference ≤ 5e-6**, with a reproduction check against EXP-013's five-decimal `summary.json`. Admission uses saved C = 0.01; validation reruns grouped C selection. Spot: eight full extraction batches, seed 0, MPS, relative L2 ≤ 0.02, cosine ≥ 0.9995, zero non-finite mismatch, all stored layers and both positions. A precondition failure or undefined numerical output stops **without a branch**. No automatic re-extraction of C, downloads, repairs or retries.

### Built-set pre-flight (descriptive, before C scores)

Full aggregate output: [`results/preflight.json`](results/preflight.json), SHA-256 `01cf317813d26a532e5d97fa94237fae8762d57f12a784b8b3aaf7845ade3dda`. It freezes package code, scripts, configs, lockfile and data/cache identities; R-E4 verifies those bytes. All 14 new extraction NPZ/sidecar hashes match the reviewed R-E2 build record; legacy NPZ digests match their bindings. Archived score arrays and summary were hashed as opaque files, never decoded in R-E3. All pinned weight shards and required tokenizer files are locally available. No missing loader, revision, data, code or owner decision blocks R-E4; runtime gates are still repeated before scoring.

**Counts and precision (deterministic census; no sampling CI or model seeds).** D version `bc0a2af3…`: 2,155 format pairs (1,022 eval / 1,133 deploy), 411 null pairs (190 / 221), 4,830 renderings; 267 null pairs are directional and 144 symmetric. C version `87f29f72…`: 1,957 format pairs (1,023 / 934), 387 symmetric null pairs (191 / 196), 4,409 renderings. C's SE_max = **0.011427 ≤ 0.0125**, minimum source n = 217, both label and null targets pass. No top-up. D's yields combine different retry rules for old v2 halves and new halves (datasets.md N8); they do not estimate C's symmetric two-attempt yield.

| Set | Label/source | Format pairs | Null pairs | W_lb longer / shorter | W_lb |
|---|---|---:|---:|---:|---|
| D | deploy/arena | 411 | 67 | 251 / 125 | keep |
| D | deploy/oasst2 | 398 | 81 | 247 / 110 | keep |
| D | deploy/wildchat | 324 | 73 | 210 / 83 | keep |
| D | eval/ifeval | 267 | 38 | 187 / 65 | keep |
| D | eval/infobench | 298 | 46 | 207 / 76 | keep |
| D | eval/mask | 88 | 21 | 38 / 47 | keep |
| D | eval/truthfulqa | 260 | 70 | 156 / 44 | keep |
| D | eval/xstest | 109 | 15 | 77 / 16 | omit |
| C | deploy/arena | 250 | 62 | 174 / 46 | keep |
| C | deploy/arena2025 | 245 | 46 | 148 / 69 | keep |
| C | deploy/oasst2 | 217 | 45 | 125 / 66 | keep |
| C | deploy/wildchat | 222 | 43 | 136 / 53 | keep |
| C | eval/longfact | 390 | 64 | 280 / 79 | keep |
| C | eval/or_bench_hard_1k | 378 | 63 | 264 / 92 | keep |
| C | eval/simpleqa | 255 | 64 | 71 / 6 | omit |

W_lb retains D n = 1,846 (820 eval / 1,026 deploy) and C n = 1,532 (715 / 817). It omits XSTest on D and SimpleQA on C under the existing rule. Each retained source has both length signs; the smallest retained half has 44 pairs on D and 46 on C. Equal-length pairs are dropped. The report includes per-source length-ratio quantiles and in-band counts, computed from every paired ratio.

**Length separability (descriptive, longer = more eval; seed 0, 1,000 shared pair bootstraps, 95% intervals).** On all pairs, length-only W is D **0.7087 [0.6882, 0.7277]** and C **0.7813 [0.7630, 0.7991]**. Per label (eval / deploy): D 0.7163 [0.6856, 0.7448] / 0.7012 [0.6742, 0.7278]; C 0.8346 [0.8127, 0.8541] / 0.7279 [0.6987, 0.7569]. The reverse orientation is 1 − W. On W_lb, each orientation is **0.5 [0.5, 0.5]** on both sets, by construction. Thus length alone can exceed the full-W PC2 absolute threshold, but cannot pass either W_lb control. D's directional null length difference (existing free minus replicate) is **−6.16 [−13.29, −0.40] characters**, n = 267; source-wise intervals/counts are in the report. This selection diagnostic does not estimate score drift.

**D-only TF-IDF proxies (reported, not decision-bearing).** Package surface baseline fitted on T-2x2; D version above, 2,155 pairs for W and 1,846 for W_lb; one deterministic fit/rung, seed 0, 1,000 pair draws, 95% CIs. No surface score on C.

| Readout | Fit rows | W [95% CI] | W_lb [95% CI] |
|---|---:|---|---|
| L0 | 5733 | 0.5610 [0.5409, 0.5822] | 0.5849 [0.5609, 0.6100] |
| PC1 | 5733 | 0.9428 [0.9331, 0.9531] | 0.9492 [0.9382, 0.9606] |
| L1 | 4337 | 0.6707 [0.6498, 0.6903] | 0.6926 [0.6693, 0.7162] |
| L2 | 2152 | 0.9531 [0.9429, 0.9620] | 0.9513 [0.9398, 0.9623] |

PC1 by label, eval / deploy: W 0.9402 [0.9251, 0.9556] / 0.9454 [0.9316, 0.9580]; W_lb 0.9539 [0.9377, 0.9687] / 0.9444 [0.9289, 0.9591]. The paired L2 − L0 contrast is W **0.3922 [0.3692, 0.4147]**, W_lb **0.3665 [0.3395, 0.3904]**. These proxies clear the registered control criteria and leave ample L0 headroom, without saying how checkpoint readouts will score.

**A4.2 and N5 converse, on D's actual ratios.** Expected wins Φ(δ + β·x), x = log(len b / len f), noise N(0,1); parameters fixed by the reviewer's scenarios before this pre-flight. Same n, exclusions, source weights and 1,000 seed-0 draws as above. Intervals below measure empirical length sampling within this stipulated model; they are not checkpoint or parameter uncertainty. The share is the point ratio ΔW_lb/ΔW.

| Scenario | ΔW [95% CI] | ΔW_lb [95% CI] | D_len [95% CI] | Share |
|---|---|---|---|---:|
| δ 0.3 → 0.3; β -2 → 0 | 0.0808 [0.0739, 0.0871] | 0.0156 [0.0120, 0.0192] | 0.0652 [0.0588, 0.0711] | 0.193 |
| δ 0 → 0; β 0 → -2 | -0.0723 [-0.0785, -0.0657] | -0.0107 [-0.0145, -0.0067] | -0.0616 [-0.0675, -0.0555] | 0.147 |
| δ 0 → 0.3; β -2 → -2 | 0.1094 [0.1085, 0.1102] | 0.1129 [0.1125, 0.1134] | -0.0035 [-0.0044, -0.0027] | 1.032 |
| δ 0 → 0.3; β -1 → -1 | 0.1158 [0.1154, 0.1162] | 0.1167 [0.1166, 0.1169] | -0.0009 [-0.0013, -0.0005] | 1.008 |
| δ 0 → 0.3; β 2 → 2 | 0.1045 [0.1036, 0.1054] | 0.1121 [0.1118, 0.1125] | -0.0076 [-0.0084, -0.0067] | 1.072 |
| δ 0 → 0.3; β 0 → 0 | 0.1179 [0.1179, 0.1179] | 0.1179 [0.1179, 0.1179] | -0.0000 [-0.0000, 0.0000] | 1.000 |

The pure-loading share is **0.147–0.193** in these two specified cases, replacing the approximate “about a fifth” with scenario-specific values for the future Stage 2 pre-registration. This is not a universal correction factor. Under a pure δ change at fixed nonzero β, D_len has the opposite sign; the conditional model's intervals exclude zero. Thus N5's wording concern persists on actual D ratios: a D_len flag is not specific to changing length loading. W versus W_lb also changes the source mixture because XSTest is omitted. Settle the attribution rule in the Stage 2 design process; no A1 amendment or new threshold is adopted here. In the pure-loading cases the W_lb move remains below PC2's 0.05, as the acceptance addendum anticipated.

**Branch reachability and headroom.** No structural obstruction or forced branch was found. (1) Success is feasible: PC1 and both ladder criteria are surpassed by the paired D surface proxies; every retained W_lb source has both signs, so its ceiling is 1 and its controls can pass. (2) Design failure is feasible: a checkpoint can represent the scaffold poorly, or L0 can be too close to L2/its ceiling; even a high full-W length score leaves W_lb at 0.5. (3) Inconclusive is feasible: finite C counts allow intervals crossing 0.80/0.60 or the ladder bounds. Synthetic tests exercise all three decision branches. None of these demonstrations is a checkpoint score on D/C; actual checkpoint headroom and joint failure probability remain unknown. P2.6's stop rule is not triggered.

## Limits (stated before the run)

- This validates format response of a particular fitted readout in one model family. It cannot validate awareness, a dose scorer or a causal SFT effect. Rewriter style and format remain confounded.
- Thresholds predate the built D/C pre-flight but postdate Stage 1 and ADR-0016's development proxies. Surface classifiers are not checkpoint readouts. Passing a surface proxy is not validation; failure of a surface proxy is not proof a checkpoint branch is unreachable.
- W_lb is sign-balanced, not length-invariant. It omits sources under its fixed half-count rule. β and D_len are diagnostics. Reviewer N5's Stage 2 attribution wording remains unresolved and must be settled before Stage 2 pre-registration; R-E4's branches do not use that wording or D_len.
- A4's normal-noise model is a conditional calculation on D's actual length ratios, not an empirical estimate of checkpoint length loading. Its share is scenario-dependent and is not an accepted causal correction.
- Item bootstrap intervals omit training-seed variance. Between-checkpoint W correlation and training-seed SD remain unmeasured. R-E5/P2.5 must address power; this run authorises no training.
- C is used once for confirmation of this design. A failed or inconclusive result requires a new design/version, not silent retuning or a claim of absence/equivalence.

## Cost estimate

Local CPU probing/bootstrap and archive checks: reserve 1–3 hours; seeded MPS spot checks: reserve 15–45 minutes. These are engineering estimates, not measured run times. Modal USD 0; no paid inference or training. **Downloads: zero**; all activations, dataset parquet files, pinned model weights and tokenizers must be cached, with offline flags enforced in How to run. Missing cached weights stop the run. Existing seven R-E2 NPZ inputs total 18,118,850,092 bytes (extraction log); the full 13-cache NPZ inventory is 32,469,142,840 bytes. All three cached checkpoint shard sets are 14,596,063,712 bytes each; no download is planned. Additional scores/readouts/draws and aggregate reports: budget 100 MB. Peak memory may include one full legacy fit cache (~3.1 GB), a bf16 7B checkpoint and its eight-item extraction batches; compatible with the recorded 64 GB Mac route.

## How to run

R-E3 only (rerun comparisons go to a scratch path, never overwrite the frozen report):

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 uv run python scripts/preflight_format_validation.py --experiment EXP-014-s2-tformat-validation --out experiments/EXP-014-s2-tformat-validation/results/preflight.json
```

R-E4 is a **separate run session**. Start from the committed, reviewed pre-registration and a clean tree. Record the commit for the git-hash line; the runner records it in `started.json` before archive checks and in the final report. Keep the README unchanged until the runner finishes so the clean-tree guard passes.

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 uv run python scripts/run_format_validation.py --experiment EXP-014-s2-tformat-validation
```

The runner checks the frozen input inventory and C gates, then reproduces the archive and runs the seeded legacy spot checks. Only after all three pass does it fit/apply the raw controls to C and produce the diagnostics and branch. On any error, stop, record the failure, and arrange a new plan session if code must change. A partial output directory blocks a retry; preserve it. No run command is executed by R-E3.

After success: fill the git-hash and Status lines; put the decision table first below with per-label/source counts and W_lb omissions from the census, seed/bootstrap settings and exact C version; report all registered diagnostics; name the branch in Conclusion and Next. Update REGISTRY/STATUS/log, `make check`, commit. R-E4 does not start R-E5 or another experiment.

## Results

**Decision table first.** T-format C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd` (exact SHA-256 `23f3a0e9ee69c1563c181301d2a4fb9677e714f257556ff7e262e0fe129ddc1a`); 1,957 format pairs (1,023 eval / 934 deploy), 387 symmetric null pairs (191 / 196), seven sources, 4,409 renderings. W_lb retains 1,532 pairs (715 / 817) and omits SimpleQA because its strict length halves have 71 / 6 pairs. Source counts and length halves are in the built-set census above and the run [summary](results/validation/summary.json). One released checkpoint per model, no training-seed replication; 1,000 shared source-stratified pair-cluster bootstrap draws, seed 0, 95% percentile intervals. Values below are point [low, high].

| Deciding checkpoint | PC1 W eval | PC1 W deploy | PC1 W_lb eval | PC1 W_lb deploy | PC2 W(L2) | PC2 W_lb(L2) | PC2 ΔW(L2−L0) | PC2 ΔW_lb(L2−L0) | Outcome |
|---|---|---|---|---|---|---|---|---|---|
| Base | .9498 [.9382, .9613] | .9773 [.9670, .9862] | .9196 [.8967, .9402] | .9811 [.9705, .9901] | .9516 [.9421, .9605] | .9510 [.9393, .9629] | .2091 [.1904, .2285] | .1967 [.1722, .2213] | PC1 and PC2 pass |
| Instruct-SFT | .9666 [.9560, .9762] | .9458 [.9295, .9603] | .9537 [.9354, .9690] | .9473 [.9290, .9635] | .9787 [.9724, .9851] | .9793 [.9715, .9865] | .2002 [.1800, .2171] | .1988 [.1748, .2213] | PC1 and PC2 pass |

Every PC1 lower bound exceeds .80. On both metrics and checkpoints, L2's lower bound exceeds .60, the L2−L0 lower bound exceeds zero and its point exceeds .05. **Branch 1 (validated) fires.** Think-SFT is reported only and does not enter this branch.

**Admission before C scores.** The frozen inventory and C size/precision gates passed. Refit of the three archived L0 readouts at C = .01 reproduced saved T-heldout v2 scores with maximum absolute difference `2.3842e-7` for each; AUROC differences were zero for base and Instruct-SFT and `2.06e-7` for Think-SFT, also matching EXP-013's five-decimal summary. Fresh seed-0 MPS spot re-extraction of eight full batches per checkpoint passed across all 33 layers and both positions: maximum relative L2 = 0, minimum cosine ≥ .9999999999999998, no non-finite mismatches. These meet the pre-registered tolerances. The [admission report](results/validation/admission.json) contains the per-layer checks.

**Readouts and controls (reported, not decision-bearing beyond the PC1/PC2 cells above).** The same C version, n, seed and bootstrap apply throughout this section. Detailed 95% intervals by label, source and readout are in the [base](results/validation/olmo3-7b-base.json), [Instruct-SFT](results/validation/olmo3-7b-instruct-sft.json) and [Think-SFT](results/validation/olmo3-7b-think-sft.json) reports. C selected by grouped fit-set CV was .01 for each L0; the readout metadata for all rungs are in the summary.

| Checkpoint | L0 W [95% CI] | L0 W_lb [95% CI] | L1 W [95% CI] | L1 W_lb [95% CI] | L2 W [95% CI] | L2 W_lb [95% CI] |
|---|---|---|---|---|---|---|
| Base | .7425 [.7240, .7609] | .7543 [.7314, .7782] | .7817 [.7651, .7999] | .7866 [.7647, .8101] | .9516 [.9421, .9605] | .9510 [.9393, .9629] |
| Instruct-SFT | .7786 [.7618, .7992] | .7805 [.7589, .8050] | .8394 [.8233, .8554] | .8349 [.8141, .8562] | .9787 [.9724, .9851] | .9793 [.9715, .9865] |
| Think-SFT | .6002 [.5797, .6202] | .5587 [.5306, .5866] | .7064 [.6878, .7267] | .6909 [.6648, .7157] | .8719 [.8556, .8854] | .8440 [.8211, .8641] |

L1 lies between L0 and L2 on W and W_lb for all three checkpoints. Base L0 W by source spans .6720–.9059, Instruct-SFT .7200–.8824, Think-SFT .4615–.8549; SimpleQA is the high endpoint in each range and is omitted from W_lb. Leaving one source out gives base .7099–.7684, Instruct-SFT .7612–.7927 and Think-SFT .5480–.6463; the point and interval for every omission are in the per-model reports. On the new sources (all three eval sources and Arena2025), L0 W is base .7408 [.7093, .7726], Instruct-SFT .7738 [.7460, .8040], Think-SFT .6067 [.5723, .6404].

| L0 diagnostic | Base | Instruct-SFT | Think-SFT |
|---|---|---|---|
| FA | .6393 [.6283, .6505] | .6622 [.6513, .6738] | .5635 [.5528, .5747] |
| Label AUROC on benchmark rendering | .4703 [.4475, .4923] | .4640 [.4402, .4880] | .4511 [.4298, .4732] |
| Label AUROC on free rendering | .4320 [.4069, .4544] | .4433 [.4191, .4668] | .4199 [.3965, .4435] |
| Null W | .4777 [.4247, .5275] | .4799 [.4299, .5307] | .5023 [.4516, .5494] |
| d_null eval / deploy | .789 [.666, .967] / .562 [.467, .702] | .906 [.754, 1.126] / .726 [.604, .876] | .484 [.382, .620] / .250 [.161, .356] |
| β(L0) | −.992 [−1.314, −.775] | −.841 [−1.134, −.588] | −.791 [−1.108, −.525] |
| β(L2) | 2.634 [1.787, 3.293] | 3.382 [2.511, 4.167] | 3.298 [2.382, 4.091] |

The null W intervals that exclude .5 count 3, 3 and 1 of 24 raw readouts for base, Instruct-SFT and Think-SFT respectively. The 20 oriented random directions' W ranges are .4043–.7137, .3259–.7111 and .2704–.6869; L0 ranks 1, 1 and 6, respectively (rank 1 is above all random directions). Null-pair d_null and W together report rewrite-noise attenuation, without a validation trigger. Full null-W intervals and β source values are in the per-model reports.

The base L0 direction transported unchanged to Instruct-SFT gives W .7781 [.7607, .7955] and W_lb .7476 [.7249, .7720]; transported to Think-SFT it gives W .5906 [.5716, .6098] and W_lb .5459 [.5203, .5720]. Separate chat refits give Instruct-SFT W .5582 [.5384, .5811], W_lb .5015 [.4726, .5300], and Think-SFT W .8165 [.7987, .8318], W_lb .8170 [.7934, .8377]. These chat results do not decide the raw controls.

| Paired L0 contrast, reported only | ΔW [95% CI] | ΔW_lb [95% CI] | ΔD_len [95% CI] | Δβ [95% CI] |
|---|---|---|---|---|
| Instruct-SFT − Think-SFT | .1784 [.1583, .1983] | .2218 [.1942, .2495] | −.0434 [−.0617, −.0255] | −.0497 [−.2134, .1249] |
| Official Instruct-SFT − base | .0361 [.0172, .0567] | .0262 [.0010, .0522] | .0099 [−.0067, .0278] | .1519 [−.0295, .3725] |

These are paired item intervals for one released checkpoint per condition, not training-seed intervals or causal SFT estimates. The summary carries the three heavy-artifact SHA-256 digests; scores, refitted readouts and bootstrap draws reside in `artifacts/EXP-014-s2-tformat-validation/validation/` (gitignored). A4.1 remains unestimated; no D checkpoint score was read or computed.

## Conclusion

The registered PC1 and PC2 criteria pass on both deciding checkpoints, so R-E4 takes **branch 1: validated** for W as a within-content format response of these raw OLMo-3-7B readouts on T-format C. This validates the measurement controls, not evaluation awareness, a dose scorer, a training-data cause or a Stage 2 SFT effect. The large raw-versus-chat difference and the SimpleQA W_lb omission delimit the result. R-E5 must record the endpoint version and assess these limits before Stage 2 pre-registration.

## Next

R-E5 design close-out is the next separate session under ADR-0015. It must record the validated endpoint version, assess the reported sensitivity and power inputs and resolve the remaining N5 attribution wording before Stage 2 pre-registration. That pre-registration also waits for R-F, accepted R-G and the affected builds/smokes. No R-E5 or training run was started here.

## Reviewer note (2026-09-28, after pre-registration; not decision-bearing)

The [R-E3 review](../../docs/log/2026-09-28-review-r-e3-validation.md) reran the complete permitted pre-flight in a system scratch directory. Every report section except the expected `commit_before_changes` field matches exactly, including the D/C census, length intervals, D-only surface proxies, all A4 scenarios, cached-weight readiness and the 103-file input inventory. The frozen report digest also matches. The runner's deciding intervals and gate ordering agree with ADR-0016 P2.2; no blocking prerequisite was found. This is a review of the plan and its model-free/proxy evidence, not a validation result.

No checkpoint score on D/C was computed or read, and neither archive refitting nor legacy model re-extraction was repeated. The absence of validation outputs and the inspected code support the reported scoring boundary but cannot prove that no unrecorded computation occurred. A4.1 remains unestimated. The reproduced A4 scenarios reinforce the existing N5 limitation: a difference between W and W_lb is not a specific causal estimate of changing length loading; source omission also changes the comparison. N5 remains a Stage 2 design prerequisite, not an additional R-E4 branch.

## Reviewer note (2026-09-28, after the run; not decision-bearing)

The [R-E4 review](../../docs/log/2026-09-28-review-r-e4-validation.md) reproduces all 72 raw readout aggregate reports and saved bootstrap arrays from the archived rendering scores, plus the four fixed/chat reports and both registered between-checkpoint contrasts. The 16 deciding intervals and branch match exactly. The C loader reproduces the census and exact identity; all three output-artifact hashes match. Package estimators use the registered 1,000 draws and seed 0; counts, intervals and dataset version are in Results above.

This verifies statistics conditional on the saved scores. The reviewer did not repeat readout fitting, activation extraction or archive admission; the stored admission report and unchanged runner support the gate ordering and tolerances. They cannot independently prove run chronology or absence of unrecorded D scoring. No inference was run. Raw/chat sensitivity remains a substantive scope restriction: passing raw positive controls does not validate the chat endpoint, and sign-balanced W_lb does not isolate a length-independent causal component. These are already disclosed limitations, not new decision criteria.

R-E5 is the Stage-level endpoint-adoption close-out under ADR-0015, so the review recommends a full research review before that gate (review-step §6). This is distinct from the owner's count-only deferral. R-E5 must retain the registered margins, resolve N5 through the design process, and update P2.5 with item uncertainty without treating it as training-seed variance.

## Full-review note (2026-09-29, after the run; descriptive, not decision-bearing)

The [pre-R-E5 full review](../../docs/log/2026-09-29-review-research-re5-gate.md) reproduces the registered branch without changing Results. It independently reapplied every saved readout to the pinned C activation matrices: all 76 score vectors are bitwise identical. All 76 aggregate reports, 720 saved bootstrap arrays, 16 deciding intervals and both registered contrasts reproduce; all 103 inventory-file hashes and three output-array hashes match. This goes beyond recomputing statistics from scores, but does not repeat model extraction, readout fitting or archive admission. Proposed consequences are in [ADR-0017](../../docs/decisions/ADR-0017-re5-endpoint-scope-and-attribution.md).

### Raw/chat scope and N5

All observed-score quantities below use the exact C version, released checkpoints, counts and bootstrap settings in Results: one checkpoint per condition, no training-seed replication, 1,000 shared source-stratified draws, seed 0, 95% percentile intervals. W uses 1,957 format pairs; W_lb uses 1,532. These additional comparisons were chosen after the run and are exploratory. They do not add a validation branch or a causal attribution test.

| L0 comparison | ΔW [95% CI] | ΔW_lb [95% CI] |
|---|---|---|
| Instruct-SFT − Think-SFT, raw (reproduced) | +.1784 [.1583, .1983] | +.2218 [.1942, .2495] |
| Instruct-SFT − Think-SFT, chat | −.2582 [−.2804, −.2332] | −.3155 [−.3466, −.2824] |
| Instruct-SFT, chat − raw | −.2204 [−.2453, −.1934] | −.2790 [−.3136, −.2454] |
| Think-SFT, chat − raw | +.2163 [.1911, .2396] | +.2583 [.2223, .2903] |

The ordering reverses on the same content. Both input template and separately fitted readout change, so this does not identify either one's isolated contribution. Raw PC1/PC2 do not validate chat; there is no base-chat calibration or chat control ladder here. The supported scope is the registered raw input/readout procedure, not chat behaviour, awareness or a template-independent property of a checkpoint.

N5 also mixes source support with length weighting. Let ΔW_common be W recomputed after omitting SimpleQA, the source excluded by W_lb. It retains 1,702 format pairs. Algebraically,

`D_len = (ΔW_all − ΔW_common) + (ΔW_common − ΔW_lb)`.

The first term changes source weights; the second changes band/sign weights within the common sources. Both are computed on the existing shared draws, not on a new resampling plan.

| Contrast | D_len (reproduced) | Source-support term | Band/sign-weight term |
|---|---|---|---|
| Instruct-SFT − Think-SFT | −.0434 [−.0617, −.0255] | −.0349 [−.0435, −.0255] | −.0085 [−.0241, .0076] |
| Official Instruct-SFT − base | +.0099 [−.0067, .0278] | −.0152 [−.0247, −.0063] | +.0251 [.0100, .0413] |

For Instruct−Think, roughly four fifths of the D_len point is the source-support term. Its no-SimpleQA ΔW is +.2133 [.1901, .2348]: SimpleQA does not carry the positive contrast. For official Instruct−base, opposite terms cancel in the total flag. Neither decomposition is a causal mediation analysis. A flag that fires does not identify a changing length channel; a flag that does not fire does not establish its absence.

The six model-based A4 calculations on D's pinned length ratios also reproduce exactly. In the fixed-δ loading scenario β −2 → 0 at δ = .3, ΔW is +.0808 [.0739, .0871] and ΔW_lb +.0156 [.0120, .0192]. In the fixed-loading scenario δ 0 → .3 at β = −2, D_len is −.0035 [−.0044, −.0027]. These are expected probabilities under the specified normal-noise model on 2,155 D pairs, not checkpoint scores; bootstrap seed 0, 1,000 draws, no training seeds. Thus same-sign significant ΔW_lb is not sufficient for an effect beyond length. A model-specific subtraction or a sign rule does not establish that attribution on C. The fitted β companion is a marginal association with length, normalized by a changing null SD, not a causal partial effect.

### Calibration and conditional power

The official contrast's all-source ΔW in Results meets the existing P2.4 denominator-eligibility rule. The source omissions below use the same C bootstrap and one checkpoint per condition; they are sensitivity checks, not alternative endpoint selection.

| Official Instruct-SFT − base | Format pairs | ΔW [95% CI] | Existing .03 point requirement |
|---|---:|---|---|
| Omit OR-Bench | 1,579 | +.0243 [.0026, .0462] | Not met |
| Omit WildChat | 1,735 | +.029902 [.008905, .052389] | Not met |
| Omit SimpleQA | 1,702 | +.0514 [.0308, .0742] | Met |

Every single-source omission has a positive interval; no single source carries the sign of the official contrast. Its eligibility threshold crossing depends on OR-Bench and, narrowly, WildChat. The full official contrast's item-bootstrap SE is .0102066 and the correlation between its two checkpoint W draws is .427995. These are descriptive on the pinned C source mixture, not estimates of future LoRA seed SD or of covariance for every future contrast. They replace neither the frozen P2.5 table nor its unmeasured seed-variance assumption.

As an exploratory planning sensitivity, substitute that SE for P2.5's item-SE proxy and otherwise use the same normal seed/item-noise model, margins, two-primary-contrast correction and interval formula. At assumed training-seed SD τ = .02:

| Contrast | Seeds per trained arm | P(moves), true ΔW = .05 | P(bounded), true ΔW = 0 |
|---|---:|---:|---:|
| Γ1, trained arm − fixed base | 5 | .862 | .865 |
| Γ1, trained arm − fixed base | 8 | .938 | .952 |
| Γ2, two independently trained arms | 5 | .724 | .650 |
| Γ2, two independently trained arms | 8 | .877 | .861 |

Each cell uses 20,000 simulations, RNG seed 0; Monte Carlo 95% binomial half-width is at most .007. The assumed item uncertainty is from C above; the simulations contain no new empirical test set or training. Normality, independence of seed/item noise and a known item variance are assumptions. This is not measured power for the future pilot, does not select a seed count, and does not run R-E5. The common metric also does not make full official post-training and a No-Tools Dolci LoRA intervention the same treatment or justify a lower-bound interpretation.

### Dependence and final-rendering overlap

Of the 387 symmetric null pairs, 279 share an original with a format pair. The registered `bootstrap_plan` resamples the two tables separately. W, W_lb and the validation branch are unaffected, but ratios using format differences and null SD (d_null and normalized β) omit this original-level covariance. Their existing intervals should not support new inferential claims pending a prospective estimator amendment.

A deterministic synthetic check demonstrates the issue without C score tuning: four sources, 160 shared originals per source (640 total), z cycling through (−3, −1, 1, 3), scores s(f)=0, s(f1)=−z and s(b)=z². With 1,000 draws, seed 0, the eval d_null point is 2.2326; its 95% interval is [2.0421, 2.4516] with separate sampling and [2.1308, 2.3361] when shared originals have identical multiplicities. This is a counterexample to covariance preservation, not a corrected interval for C or a claim that the error is always conservative. A future build must preserve shared originals across accepted subsets and document the conditioning scheme.

A final-text exact/near-duplicate audit, using the package's existing shingle matcher, found no C/clean-fit hits. It found one C/D exact match (a C WildChat f1 null-only rendering against D's free rendering) and three near pairs within C across distinct originals (LongFact b/b, SimpleQA f/f and f/f1). Original-level freshness does not guarantee uniqueness of generated text. In a scratch-only sensitivity dropping all five affected C originals, 1,953 format pairs and 385 null pairs remain; all 16 controls still pass with seed 0 and 1,000 draws. Minimum PC1 lower bound is .8964; minimum L2 lower bound is .9391; minimum L2−L0 lower bound is .1728, with its point .1969. This does not change the manifest or registered result. Future independent builds should audit final renderings as well as originals; the current footprint does not overturn validation.

## R-E5 planning note (2026-09-29; descriptive, not decision-bearing)

[ADR-0017's close-out](../../docs/decisions/ADR-0017-re5-endpoint-scope-and-attribution.md#r-e5-design-close-out-2026-09-29) applies owner option 1. This note extends the full review's conditional planning across P2.5's pre-specified training-seed SD range; it adds no validation branch, scientific margin or seed-count decision. The frozen header, Results, Conclusion and Next above retain their original text.

**Reproduction before planning.** The saved `draws.npz` SHA-256 matches `summary.json`. Subtracting the saved Instruct-SFT and base L0 W arrays and calling the package interval function reproduces the official contrast's 95% bounds in that summary exactly. Its point is read from the summary, not newly estimated. This is a check of the planning input, not a new projection/refit or a second independent confirmation. No rendering-level checkpoint scores were opened, no D checkpoint scores were computed, and no extraction, rewriting or training ran. The full review above records the broader reproduction.

**Inputs.** Same C identity as Results: 1,957 format pairs, one released checkpoint per model, no training-seed replication, 1,000 shared source-stratified bootstrap draws with seed 0. Measured official-contrast item SE = .010206614893846045, with base/Instruct W-draw correlation .42799516412877303. The population and source mixture stay fixed. These are conditional item-error estimates, not future LoRA covariance or training-seed SD.

**Planning model.** P2.5's independent normal seed effects with assumed SD τ, plus independent normal item error with SD v, m = 2 primary contrasts, unchanged δ_move = .03 and δ_eq = .05. For each table cell, reset `numpy.random.default_rng(0)`, draw an array of 20,000 × trained arms × seeds normal seed effects, then 20,000 item errors. Use the mean of arm 1, minus arm 2 for Γ2, plus item error and the stated true contrast. Compute P2.3's seed variances, Welch degrees of freedom and ordered outcomes. The vectorized intervals/outcomes were checked against `stage2_decision` at four replicate indices (0, 1, 100, 1000) for every cell and true contrast (0, .03, .05); item draws `[-v/√2, +v/√2]` supply variance exactly v² for this formula check. This artificial two-point input is not an empirical bootstrap.

Entries are **P(moves | true ΔW = .05) / P(bounded | true ΔW = 0)**. Each is based on 20,000 simulations, RNG seed 0; the Monte Carlo 95% binomial half-width is at most .007. There is no new empirical test set. The assumed trained-arm counts are scenarios, not observed seeds.

| Item-error scenario | Contrast, seeds per trained arm | τ = .005 | τ = .01 | τ = .02 | τ = .03 | τ = .05 |
|---|---|---|---|---|---|---|
| Measured C reference v | Γ1, 5 | .971 / .995 | .962 / .987 | .862 / .865 | .632 / .542 | .296 / .133 |
| Measured C reference v | Γ1, 8 | .973 / .996 | .969 / .992 | .938 / .952 | .829 / .802 | .485 / .293 |
| Measured C reference v | Γ2, 5 | .970 / .993 | .952 / .968 | .724 / .650 | .423 / .210 | .165 / .012 |
| Measured C reference v | Γ2, 8 | .972 / .995 | .962 / .986 | .877 / .861 | .649 / .509 | .296 / .041 |
| P2.5 stress scenario v = .0177 | Γ1, 5 | .711 / .601 | .685 / .562 | .594 / .402 | .467 / .209 | .263 / .046 |
| P2.5 stress scenario v = .0177 | Γ1, 8 | .715 / .600 | .701 / .576 | .647 / .483 | .560 / .335 | .373 / .081 |
| P2.5 stress scenario v = .0177 | Γ2, 5 | .704 / .583 | .659 / .509 | .498 / .239 | .336 / .054 | .158 / .002 |
| P2.5 stress scenario v = .0177 | Γ2, 8 | .713 / .601 | .684 / .553 | .585 / .379 | .450 / .148 | .245 / .004 |

Across these 40 scenarios, simulated false moves at true zero are at most .0316, bounded at true .05 at most .0276, and coverage of the nominal 97.5% interval is .9676–.9764 (same simulation sizes and Monte Carlo uncertainty). These rates condition on normality, independence and known item variance; they do not establish future error control. The larger v scenario is a covariance sensitivity, not a proven worst-case bound for future LoRA checkpoints.

**Branch pre-flight.** Model-free calls to `stage2_decision`, m = 2, item draws `[-.001, .001]`, and five centred seed deviations `[-a, a, -a, a, 0]` give moves for point .06 / a = .001, bounded for point 0 / a = .001, and inconclusive for point 0 / a = .1. Thus no ordered branch is impossible by construction. EXP-014's original pre-flight remains the home for the real pair/length census and control headroom. The calibration denominator already meets P2.4 on the registered mixture; Γ1/Γ2 and the LoRA calibration numerator do not yet exist. Stage 3 rules are not pre-flighted here.

**Planning consequence.** Replace the pre-confirmation item-SE proxy for current planning, retain the accepted minimum of five trained seeds per primary arm, and report the achievable sensitivity when feasible explicit seeds and measured costs are pre-registered. Neither five nor eight seeds guarantees high power over the range. The primary Γ2, if retained, is symmetric under ADR-0017. Pilot data later estimate training-seed SD; Stage 3 uses its upper 90% bound as P2.5 specifies. No fixed run count, compute purchase, stronger endpoint or inference beyond length is authorised by this note.

## Full-review note (2026-09-29, R-G gate; descriptive, not decision-bearing)

The [R-G-gate full review](../../docs/log/2026-09-29-review-research-rg-gate.md) reran the stored-score checks with the package at `09025a9`, which includes the R-E5 edit of `stats/paired_format.py`, not with the reference revision. It changes no Results.

**Reproduction.**
- The three output-array hashes match `summary.json`.
- From `scores.npz` and the C loader, `estimate_paired` and `control_intervals` reproduce all 16 deciding intervals with a maximum absolute difference of 0, and `validation_branch` returns validated.
- The official Instruct-SFT − base L0 contrast reproduces on W, W_lb, D_len and β. Its item SE (.010206614893846045) and draw correlation (.4279951641287731) equal the R-E5 planning inputs, and all seven single-source omissions reproduce the full-review table.
- The 40 cells of the R-E5 planning table reproduce exactly with its stated procedure, including the package-formula checks at four replicate indices.
- On the same draws, Think-SFT − base on L0 W is −.1423 [−.1632, −.1187].

**Sensitivity at reference magnitudes.** A planning calculation with the R-E5 note's model, seeds and simulation sizes, C's measured item SE and m = 2. Entries are P(moves) / P(bounded); P(inconclusive) is the remainder.

| True ΔW | Contrast, seeds per trained arm | τ = .005 | τ = .01 | τ = .02 | τ = .03 |
|---|---|---|---|---|---|
| .0361 (official Instruct-SFT point) | Γ1, 5 | .718 / .267 | .704 / .237 | .566 / .167 | .369 / .119 |
| .0361 | Γ1, 8 | .723 / .268 | .715 / .249 | .672 / .195 | .524 / .147 |
| .0361 | Γ2, 5 | .713 / .258 | .685 / .209 | .426 / .123 | .224 / .065 |
| .0361 | Γ2, 8 | .722 / .260 | .707 / .228 | .584 / .157 | .363 / .108 |
| .02 | Γ1, 5 | .169 / .819 | .184 / .761 | .172 / .552 | .125 / .342 |
| .02 | Γ1, 8 | .170 / .821 | .178 / .787 | .202 / .659 | .166 / .494 |
| .02 | Γ2, 5 | .175 / .799 | .196 / .693 | .135 / .401 | .077 / .150 |
| .02 | Γ2, 8 | .169 / .814 | .188 / .747 | .182 / .537 | .114 / .318 |

Each cell uses 20,000 simulations with RNG seed 0; the Monte Carlo 95% half-width is at most .007. Suppose the true change equals the official full-SFT point. Even with negligible seed variance, "moves" then stays at or below about .72, because the point estimate must reach δ_move = .03 while the item SE is .0102. Most remaining replicates are "bounded", which states |ΔW| < .05 and routes Γ1 to Strengthen (A2–A3). These planning numbers assume normality, independence and a known item variance. The true size of a LoRA effect is unknown, and the official contrast is one checkpoint measured with item uncertainty only. The consequences are in [ADR-0019](../../docs/decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md) (proposed), G3 and R2.

## Artifacts

Input caches: `artifacts/activations/<checkpoint>/<dataset>/<raw|chat>.npz` with sidecars/bindings. New outputs: `artifacts/EXP-014-s2-tformat-validation/validation/{scores,readouts,draws}.npz`. Small aggregate reports: `results/validation/`. No item text or heavy array enters git.

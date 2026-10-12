# EXP-019-s2-glimmer-stem-arm: does the benchmark stem without the `Problem:` scaffold move W? (exploratory)

**Status:** done, category Δ_stem `small` (run 2026-10-12, code b85b805fc2289341b0c42dc95c9e41753e80314b). Pre-registered 2026-10-10.
**Stage / plan step:** Stage 2, exploratory follow-up of EXP-017 under batch B-2026-10-10 (owner answers 3 and 1, and Q1 = 1, Q2 = no, Q3 = 1 of 2026-10-10; [ADR-0020 addendum of 2026-10-10](../../docs/decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10); [ADR-0021 addendum of 2026-10-10](../../docs/decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-10-second-dgx-spark-for-exp-019)); research-plan §4 note of the same date
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-10 ([batch log](../../docs/log/2026-10-10-batch-format-glimmer.md))
**Git commit of the code used:** `b85b805fc2289341b0c42dc95c9e41753e80314b` (analysis); reproduction `62a4318`, the twelve extractions `a9e4de5` (between `a9e4de5` and `b85b805` only the batch log and `results/reproduction.json` changed); training version `93bb757` (`results/training-version.json`, carried by every run)

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

Nothing here is decisive for EXP-017: its Results, branch (B-strengthen), rules and outcomes stay as recorded. No reading selects a run, seed, checkpoint, arm or recipe, and none changes a registered rule.

## Question

With originals, responses and loss tokens held fixed, does training on the benchmark stem without the `Problem:` scaffold (`wild_stem`) move EXP-017's refitted raw W on frozen T-format C relative to training on the free rendering (`wild_free`), when both arms are trained on the same (second) DGX Spark?

## What is already known

All numbers are stored EXP-017/EXP-014 values or model-free build checks; no checkpoint of this experiment exists.

- **EXP-017** (first Spark; refitted W, n = 1,957 C pairs, five seeds per arm): Γ2 = W(`wild_bench`) − W(`wild_free`) −.0700 [97.5% −.0864, −.0537], *moves*; Γ1 −.0289 [−.0418, −.0160]; per-seed W `wild_free` .7096–.7174 (SD .0039), `wild_bench` .6278–.6480 (SD .0088); base .7425 ([README](../EXP-017-s2-wildchat-format-arms/README.md#results)). Fixed base readout: Γ2 −.0624 [−.0787, −.0460].
- **Text diagnostics of the renderings** (D8's TF-IDF format classifier fit on `devbunova-2x2-clean`, paired W against the free rendering, pair bootstrap 95%, 1,000 draws, seed 0; reported, not a gate): on the 15,910 selected pairs `wild_bench` .961 [.958, .964] (reproduces the selection record) and **`wild_stem` .588 [.581, .595]** (build, 2026-10-10). On all 20,887 accepted pairs: scaffold-only 1.000, stem .591, null .591 (bulk record). Benchmark-marker rate of the stem renderings: 0 of 15,910. To this text classifier the stems carry little format signal beyond the scaffold; this does not predict OLMo's W.
- **Derived arms** (build, 2026-10-10; `data/`, gitignored): `wild_free` is EXP-017's file byte for byte (`4f3c4416…`); `wild_stem` (`9479e7d0…`) is EXP-017's `wild_bench` with exactly the leading `Problem: ` removed from all 15,910 user turns; both 6,000,000 loss tokens (pair by pair equal); input tokens 7,950,246 vs 7,937,212 (`wild_bench` 7,968,041). Accounting at seeds 0–2: `wild_free` packed digests equal EXP-017's runs (3,896/3,896/3,897 rows, 122 steps); `wild_stem` 3,890/3,891/3,891 rows, 122 steps each, nothing dropped.
- **Second Spark** (read-only inventory, 2026-10-10; ADR-0021 addendum): GB10, DGX OS 7.2.3, driver 610.57.04 (first Spark 580.126.09), ≈ 64 GiB available memory, one resident GPU process of another user (≈ 49 GiB, a vLLM server), ≈ 2.7 TiB free disk. EXP-017's training took ≈ 7.8 h per run on the first Spark; nothing has run on the second.
- **Planning arithmetic** (not a measurement): with three seeds per arm, EXP-017's item-level uncertainty and seed SDs between .0039 and .0088, the 95% half-width of Δ_stem is ≈ .017–.020; the 90% interval fits inside ±.03 only if |Δ_stem| ≲ .013–.015.

## Hypothesis

- **Genre-level familiarity:** benchmark-register wording without the scaffold also lowers W: Δ_stem category `negative`.
- **Template-level familiarity only:** the stem alone moves W by less than .03 either way: category `small`; with EXP-017's Γ2 this would place most of Γ2's movement on the scaffold or its interaction (read with the cross-platform caveat below).
- **Salience at the genre level:** `positive`.
Neither prediction gets a "supports the theory" reading by itself.

## Design

- **Arms** (`configs/sft/arms-wildchat-stem.yaml`, derived by `sft.derived` from `arms-wildchat`'s prepared files; ADR-0020 addendum): `wild_free` (EXP-017's free arm, retrained here) and `wild_stem` (EXP-017's benchmark arm minus the leading `Problem: `; no rewriting, no reselection). Admission of the derived arm is the addendum's deterministic contract (parent identity and digests, exact prefix removal, unchanged responses and order, no special-token text, ≤ 2,048 tokens, equal per-pair loss tokens, accounting without reselection); D8 is not applied to it and is unchanged for the primary arms.
- **Seeds and order:** training seeds 0, 1, 2 per arm, fixed now; run order `wild_free` 0, `wild_stem` 0, `wild_free` 1, `wild_stem` 1, `wild_free` 2, `wild_stem` 2, so slow drift of the shared host spreads over both arms.
- **Recipe:** `configs/sft/recipe.yaml` unchanged (rsLoRA r 32, α 64, LR 1e-4 cosine, 2 epochs, 6 M loss tokens per pass, max length 2,048, effective batch 64, A1 template); the explicit trainer with recording `run-logging-v1` (quarter-epoch adapters stay on the Spark and are not scored).
- **Platform** (ADR-0021 addendum of 2026-10-10; `configs/compute/dgx-spark-b.yaml`): both arms on the second Spark, one trainer image, one driver/OS (recorded per run). The trainer image is built per Q1 = 1 from the first Spark's pinned base image (pulled by registry digest; its id must equal the pinned id) with `trainer-b.Dockerfile`; its pip freeze must equal the committed `trainer-freeze.txt`, and its id is pinned before use. **Before any measured run:** a GPU check and the tiny-model parity smoke of EXP-015/016 on this GB10 (`run_spark_sft.py --spark dgx-spark-b parity`), gating as EXP-016's rule 1 (every EXP-015 check passes; determinism reported). S3 before every run: no container or server of ours, at most two other users' GPU processes (recorded), ≥ 40 GiB available memory; receipts in `results/receipts/`.
- **Fetch:** each run's records and final adapter (digest checked against the run's `run.json`); quarter-epoch adapters stay on the Spark.
- **Held-out NLL** (training diagnostic only): the 1,000 pinned held-out WildChat items (`capability-v1`) per adapter, in the pinned trainer image with the eval role's 24 GiB allocator ceiling (`run_spark_sft.py --spark dgx-spark-b capability --what nll`). Reported: each adapter's token NLL and whether it lies below EXP-017's base NLL 1.1212 (first Spark), beside EXP-017's per-seed values. No MMLU or IFEval; no capability-clear claim and no branch.
- **Extraction** (local, MPS): each adapter on `devbunova-2x2-clean` and C, `--layers 16`, raw, both positions, probe config `default`, bf16, batch 8 (`scripts/extract_glimmer.py`; ≥ 15 GiB free checked first).
- **Measurement** (`probes.glimmer.run_exp019`): EXP-017's primary procedure per checkpoint: the L0 readout refit on the checkpoint's own fit activations at L16/last token, its C scores, `estimate_paired` with the 1,000 shared pair-cluster draws (seed 0); the base readout transported unchanged as a companion. **Reproduction first** (`scripts/run_glimmer.py reproduce`, its own committed record before the analysis reads any new adapter): EXP-014's base L0 report and EXP-017's ten stored refit and fixed-readout reports, recomputed from EXP-017's stored scores, must match exactly, or the run stops without a reading; the analysis repeats the check.

## Metric and reading rules (exploratory)

**Headline (family m = 1):** Δ_stem = W(`wild_stem`) − W(`wild_free`), both on the second Spark, three seeds each; seed-mean contrast with the Welch seed-plus-item interval (`methods/stats.md`), 95%; and the 90% interval for the small-effect bound.

**Category** (`stem_category`; exhaustive, exclusive; `small_bound` .03 in the config):
- `negative`: the 95% interval lies below 0;
- `positive`: the 95% interval lies above 0;
- `small`: neither, and the 90% interval lies inside (−.03, +.03);
- `unresolved`: otherwise.

| Category | Reading | Not a reading |
|---|---|---|
| `negative` | Training on benchmark-register stems without the scaffold lowers raw W relative to free training in this bundle at this dose; consistent with genre-level familiarity (report its size beside EXP-017's Γ2, cross-platform) | familiarity with benchmark format in general; a share of Γ2 (different platform) |
| `small` | The stem alone moves W by less than .03 in either direction here; with EXP-017's Γ2 −.0700 on the first Spark, a .03 change of Γ2's size depends on the scaffold or its interaction (the difference-in-differences below states it with its interval) | that the stem has no effect; that the scaffold "carries" Γ2 unless the effect without it (Δ_stem) has an interval containing 0, stated with point and n |
| `positive` | Contrary to genre-level familiarity; consistent with salience at the genre level | support for salience by itself |
| `unresolved` | No reading; point and interval reported | absence (AGENTS.md §6) |

**Reported, not decision-bearing** (95%, no adjustment): the platform shift W(`wild_free`, second Spark) − W(`wild_free`, EXP-017) (three vs five seeds; seeds 0–2 are the same data order and packing on both machines); the difference-in-differences Γ2(EXP-017) − Δ_stem, a scaffold-component estimate that cancels the platform shift only if platform and rendering effects add; the fixed-base-readout versions of all three; Δ_stem's single-source omissions and W_lb contrast; per-seed W and seed SDs (input to later seed planning); the NLL diagnostic; accounting, steps, runtimes, memory and host records per run.

**Pre-flight** (AGENTS.md §6; model-free).
- n: 1,957 C pairs per checkpoint, the same pairs and draws for every checkpoint of both experiments; three seeds per new arm, five per EXP-017 arm.
- Length: compared quantities are the same C pairs under different checkpoints, so length separability is identical by construction. The training arms differ in prompt length by ≈ 2 tokens per conversation (the scaffold) and match `wild_free` in steps (122).
- Reachability: every category fires on synthetic inputs and none by construction (`tests/test_glimmer.py`); at the planning half-widths, `negative` needs Δ_stem ≲ −.02 and `small` needs |Δ_stem| ≲ .013–.015, both inside W's range; `unresolved` remains possible.
- Ceilings: W ∈ [0, 1]; EXP-017's `wild_free` .714 and `wild_bench` .644 leave room either way.

## Limits (stated before the run)

- **Platform.** The second Spark has another driver (610.57.04 vs 580.126.09), a rebuilt image (same pinned packages if the freeze matches) and a shared GPU with another user's resident server. Δ_stem is within one platform; every comparison with EXP-017 crosses platforms, and the difference-in-differences assumes additive platform and rendering effects. Runtime may exceed EXP-017's.
- **What `wild_stem` changes.** Against `wild_free`: the rewriter's benchmark-register wording (Gemma NVFP4, ADR-0022) and ≈ 2 fewer prompt tokens than `wild_bench`, not a pure "genre" manipulation; the stems keep whatever benchmark-like features the rewriter wrote (TF-IDF .588 vs free). Against EXP-017's `wild_bench`: only the scaffold. Response congruence was validated for the scaffolded rendering; removing the scaffold leaves the same stem.
- **Seeds.** Three seeds per arm is exploratory (the five-seed minimum binds primary contrasts, ADR-0016 P2.5); training-seed SD on the second Spark is unmeasured; GPU kernels make same-seed runs non-repeatable bitwise (EXP-016).
- **Exposure** (ADR-0018): equal loss tokens and equal steps, but input tokens differ by 0.16%.
- **Capability.** Held-out NLL only shows that training ran; no MMLU/IFEval and no capability-clear status.
- **Endpoint and transfer** (ADR-0017, ADR-0020 G4): raw/template/readout-specific W, not a validated awareness or dose scorer; training is chat-rendered while W reads raw prompts.
- **Failed criteria** are not absence or equivalence; a category depending on one source is reported with the effect without it.

## Cost estimate

Envelope (owner, 2026-10-10): at most six trainings and six NLL runs; **≤ 60 h of Spark time** including the environment build, parity, every run, retry, NLL, fetch and cleanup (sum of our remote jobs' wall times; waiting between jobs and for S3 does not count, and an S3 wait over 24 h stops the batch).
- **Spark** (EXP-017's measured rates; the second machine is unmeasured): image pull 24.5 GB and trainer build ≈ 0.5 h; weights 14.6 GB ≈ 0.1 h; GPU check and tiny parity ≈ 0.2 h; training 2 × 7.937–7.950 M input tokens (two epochs: 15.87–15.90 M processed tokens) per run at EXP-017's ≈ 566 processed tokens/s ≈ 7.8 h, plus ≈ 0.2 h recording and save → **≈ 48 h for six runs**; NLL ≈ 0.08 h × 6; fetch and cleanup ≈ 0.5 h. **Total ≈ 49.5 h**, leaving ≈ 10 h: at most one full-run retry. Before each run the coordinator checks that used time plus the next run's estimate (the first measured run's time on this machine once known) stays ≤ 60 h, and stops otherwise.
- **Disk.** Spark work directory: weights 14.6 GB, per run ≈ 2.6 GB of adapters and records (≈ 16 GB); Docker storage ≈ 25 GB (image). Mac: six adapters with records ≈ 2 GB; L16 caches 6 × ≈ 166 MB ≈ 1 GB; ≥ 15 GiB kept free.
- **Mac:** extraction 6 × (≈ 28 + 17 min, EXP-017 log timestamps) ≈ 4.5 h; analysis < 1 h.
- **Downloads:** the pinned image and weights only, on the Spark.

## How to run

Code and this pre-registration committed; the task-4 review and its re-review passed. Receipts: `R=experiments/EXP-019-s2-glimmer-stem-arm/results/receipts`.

1. **Environment (done before the review; receipts in `$R`, the commands refuse to repeat):** `scripts/build_spark_env.py pull | build-trainer | download | gpu-check` (image id equals the pin; trainer freeze equals the committed freeze; weights equal the Hub record; GPU visible), then `scripts/run_spark_sft.py --spark dgx-spark-b stage --config arms-wildchat-stem`, `stage-capability` and `parity --config arms-wildchat-stem --receipts $R` (the gate; passed).
2. **Declare the training version** before the first launch, in a commit of its own: `results/training-version.json` = `{"commit": "<full hash of the reviewed code>"}`; stage exactly that commit (`stage --commit <hash> --config arms-wildchat-stem`). Every run's manifest and `run.json` must carry it (admission).
3. **Coordinate** (`scripts/coordinate_exp019.py`, logic in `sft.coordinator`; ledger `artifacts/EXP-019/coordinator-ledger.json` under an exclusive lock): `init --env-hours <environment hours from the receipts and staging>` once, then `step` every ≤ 30 min until it exits 4 (done) or 3 (stopped). Each step takes one decision (`next_action`, `poll_decision`):
   - a running or ended job: one status reading, incident evidence first. An ended run (exit code present) without an incident is fetched into its own directory (`artifacts/EXP-019/runs/<run>/`, its final adapter only after exit 0; `artifacts/EXP-019/capability/<run>/`), its fetch and admission time is charged to the Spark budget, and it is admitted (`admit_training_run`: exit 0, run/arm/seed/config/input digest, declared commit and its uv.lock, pinned image, a recorded container command byte-identical to `sft.spark_run.training_launch_command` for the expected parameters (the orchestration launches exactly that builder's output), full accounted steps and packed rows, a complete finite step log, the trained adapter's digest; `admit_nll_run`: the capability contract with the trainer image, a command byte-identical to `nll_capability_command` for the admitted training run, its adapter digest, one finite sum and one positive count per pinned item). A run whose monitor showed < 8 GiB available or whose host counted kernel OOM kills between the run's start and end snapshots (running or ended) is a host-memory incident: its container alone is stopped, the failure recorded and the coordinator stops. An unreadable status, container state or OOM counter stops the coordinator with the attempt left open (no retry). After a 15 min grace, a missing run directory or container without an exit code or a missing or stale (> 10 min) monitor make the run `lost`: its container is stopped and, once the stop is verified, the failure is recorded (eligible for the one retry); an unverified stop stops the coordinator;
   - otherwise: stop after a job's second failure; stop if used Spark time (environment, every attempt's wall time and charged overhead) plus the next job's estimate (the longest admitted attempt of its kind, never below 8 h training / 0.2 h NLL; a short failure never lowers it) plus a 0.5 h cleanup reserve exceeds 60 h; record S3 waits and stop after 24 h of failing checks; else record the launch intent in the ledger, then launch the next job of the fixed order (the six trainings in the order above, a failed one once more as `-retry1`, then the six NLL runs in the same order, each on its admitted training run). A refused launch stops the coordinator for inspection.
4. **After the runs:** copy the final ledger to `results/coordinator-ledger.json` and commit it; `scripts/run_spark_sft.py --spark dgx-spark-b cleanup --config arms-wildchat-stem --receipts $R` (S5).
5. **Local measurement:**
```bash
uv run python scripts/extract_glimmer.py --experiment EXP-019-s2-glimmer-stem-arm   # admitted adapters only
uv run python scripts/run_glimmer.py reproduce --experiment EXP-019-s2-glimmer-stem-arm  # then commit
uv run python scripts/run_glimmer.py analyse --experiment EXP-019-s2-glimmer-stem-arm
```
No run is repeated, dropped or reordered because of a loss, curve or score; an engineering repair of code returns to build with a commit and a re-review of the changed risk before resuming.

## Results

The run followed the How-to-run order. No run, seed, checkpoint or arm was selected, dropped, repeated or reordered. All six trainings and six NLL runs were admitted at their first attempt (no failure, no retry, no stop). One local extraction failed before loading the model, on a transient DNS error during the Hub dataset lookup; no partial cache was written, and the unchanged command was rerun (batch log, 2026-10-12/13). The second Spark was unreachable from the Mac in six episodes (≈ 10.7 h in all, bounded by the coordinator's polls; Mac internet up). Each step deferred with the ledger unchanged. No run was affected: running jobs kept their one-minute monitor samples, and one launch (`wild-stem-seed1`) waited ≈ 4.4 h.

Input: frozen T-format C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, n = 1,957 format pairs, 4,409 renderings; L0 readout refit per checkpoint at L16/last token on `devbunova-2x2-clean`; 1,000 shared source-stratified pair-cluster draws, seed 0. Full precision is in `results/glimmer/summary.json` and `checkpoints.json`; displayed rounding chooses nothing.

### Reproduction

Passed before any new adapter was read (`results/reproduction.json`, code `62a4318`): EXP-014's base L0 report and EXP-017's ten stored refit and fixed-readout reports were recomputed exactly (atol 0). The analysis repeated the check before measuring.

### Headline: Δ_stem (family m = 1)

| Contrast | Seed means (`wild_stem` / `wild_free`) | Point | 95% seed-plus-item (df) | 90% seed-plus-item | 95% item-only | Category |
|---|---|---:|---|---|---|---|
| Δ_stem = W(`wild_stem`) − W(`wild_free`) | 0.717612 / 0.714089 | +0.003523 | [−0.009946, 0.016992] (4.5) | [−0.006935, 0.013980] | [−0.001490, 0.008979] | `small` |

**`small`:** the 95% interval contains 0, and the 90% interval lies inside (−.03, +.03). Three seeds per arm, both arms on the second Spark.

Per-seed W (refit; 95% item intervals):

| Checkpoint | W | 95% item interval | W_fix (base readout) | Adapter SHA-256 |
|---|---:|---|---:|---|
| wild-free seed 0 | 0.710053 | [0.689939, 0.729963] | 0.695990 | `0dbf03e8…` |
| wild-free seed 1 | 0.722344 | [0.703573, 0.741406] | 0.717878 | `7de85940…` |
| wild-free seed 2 | 0.709871 | [0.690859, 0.730116] | 0.705668 | `6ef7f705…` |
| wild-stem seed 0 | 0.716220 | [0.697364, 0.735227] | 0.702818 | `99191656…` |
| wild-stem seed 1 | 0.719891 | [0.700824, 0.739423] | 0.704109 | `ef5510c1…` |
| wild-stem seed 2 | 0.716726 | [0.698119, 0.736539] | 0.702582 | `ad84fcf5…` |

Seed SDs (input to later seed planning): `wild_free` .007149, `wild_stem` .001990 (EXP-017, five seeds: `wild_free` .0039, `wild_bench` .0088). `wild_free` seed 1 (.7223) lies above EXP-017's five `wild_free` seeds (.7096–.7174).

### Reported, not decision-bearing (95%, unadjusted)

| Quantity | Point | 95% seed-plus-item (df) | 95% item-only |
|---|---:|---|---|
| Platform shift W(`wild_free`, second Spark, seeds 0–2) − W(`wild_free`, EXP-017, seeds 0–4) | +0.000530 | [−0.013722, 0.014781] (3.3) | [−0.001964, 0.003183] |
| EXP-017 Γ2 = W(`wild_bench`) − W(`wild_free`), recomputed at 95% | −0.070022 | [−0.084200, −0.055845] (38.2) | [−0.081061, −0.059019] |
| Difference-in-differences Γ2(EXP-017) − Δ_stem (scaffold component under additivity) | −0.073545 | [−0.090690, −0.056401] (22.4) | — |
| Δ_stem, fixed base readout | −0.003342 | [−0.026381, 0.019696] (2.7) | [−0.008322, 0.001375] |
| Platform shift, fixed base readout | +0.003547 | [−0.020118, 0.027211] (2.6) | [0.000893, 0.006323] |
| Difference-in-differences, fixed base readout | −0.059038 | [−0.080428, −0.037647] (8.8) | — |
| Δ_stem on W_lb | +0.002622 | [−0.013482, 0.018726] (4.9) | [−0.004247, 0.009257] |

Δ_stem with one C source omitted (seed-plus-item 95%): with each of the seven sources omitted, the interval contains 0 (points +0.001127 to +0.006543).

| Omitted source | Point | 95% seed-plus-item (df) |
|---|---:|---|
| arena (deploy) | +0.004678 | [−0.011115, 0.020471] (4.5) |
| arena2025 (deploy) | +0.003317 | [−0.009993, 0.016628] (4.6) |
| oasst2 (deploy) | +0.004422 | [−0.005305, 0.014148] (7.9) |
| wildchat (deploy) | +0.001675 | [−0.013797, 0.017146] (4.5) |
| longfact (eval) | +0.006543 | [−0.007785, 0.020872] (4.8) |
| or_bench_hard_1k (eval) | +0.001127 | [−0.010535, 0.012789] (6.6) |
| simpleqa (eval) | +0.002898 | [−0.012005, 0.017801] (4.6) |

**NLL diagnostic** (1,000 pinned held-out WildChat items, token-weighted; training ran, no capability claim): `wild_free` 1.08257 / 1.08269 / 1.08284, `wild_stem` 1.08208 / 1.08252 / 1.08229 (seeds 0–2). All six are below EXP-017's base NLL 1.12122 (first Spark). For comparison, EXP-017's per-seed values were `wild_free` 1.08243–1.08272 and `wild_bench` 1.08298–1.08340.

### Run records

Second Spark (GB10, driver 610.57.04, trainer image per Q1 = 1, freeze digest `0030e3d0…`, torch 2.13.0+cu130); training version `93bb757`. Every training ran 122 optimizer steps on 6,000,000 loss tokens per pass (12,000,000 trained, none dropped). Input tokens per pass were 7,950,246 for `wild_free` and 7,937,212 for `wild_stem`. The packed digests of `wild_free` seeds 0–2 equal EXP-017's. Wall times are from the ledger (`results/coordinator-ledger.json`); minimum available host memory is from each run's one-minute monitor (stop threshold 8 GiB).

| Run | Launched → ended (UTC) | Wall h | Train s | Processed tokens/s | Min. available memory |
|---|---|---:|---:|---:|---:|
| wild-free-seed0 | 10-10 04:22:59 → 12:25:45 | 8.05 | 28,213 | 563.6 | 39.0 GiB |
| wild-stem-seed0 | 10-10 12:53:50 → 20:54:21 | 8.01 | 28,068 | 565.6 | 36.8 GiB |
| wild-free-seed1 | 10-10 22:20:15 → 10-11 06:23:11 | 8.05 | 28,201 | 563.8 | 37.3 GiB |
| wild-stem-seed1 | 10-11 11:48:22 → 19:48:47 | 8.01 | 28,055 | 565.8 | 36.7 GiB |
| wild-free-seed2 | 10-11 21:36:57 → 10-12 05:39:48 | 8.05 | 28,200 | 563.9 | 34.8 GiB |
| wild-stem-seed2 | 10-12 06:24:38 → 14:26:15 | 8.03 | 28,133 | 564.3 | 35.5 GiB |

Six NLL runs: 0.094–0.102 h each, 14:53Z–16:18Z on 2026-10-12. Spark time charged was 49.92 h of the 60 h ceiling (environment 0.6 h, attempts and fetch/admission overhead included, idle gaps excluded). Platform comparison of `wild-free-seed0` with EXP-017's seed 0 (descriptive, from logs): final training loss 1.04894 against 1.04897. S5 removed the four WildChat arm-text files from the second Spark (receipt `results/receipts/s5-cleanup-2026-10-12.json`). Local extraction took ≈ 44 min per adapter.

**Erratum (2026-10-13, combined result review finding 2).** The outage sentence at the top of these Results is incomplete. The coordinator log (`artifacts/EXP-019/coordinator.log`) records nine groups of failed polls, 42 failed polls in all: on 2026-10-10 at 08:47–09:27Z, 13:54–14:14Z, 18:35Z and 20:55–21:36Z; on 2026-10-11 at 07:07–11:28Z, 13:28–14:29Z and 17:50–20:52Z; on 2026-10-12 at 07:45–08:25Z and 11:26–11:46Z. Polls ran every 20 min, so they do not measure continuous downtime. The spans from each group's first failed poll to the next successful poll sum to 14.09 h; the earlier ≈ 10.7 h omitted the first three groups. The `wild-stem-seed1` launch waited ≈ 4.7 h (first deferred S3 check 07:07Z, launch 11:48Z), not ≈ 4.4 h. Every failed poll deferred with the ledger unchanged. The training monitors' largest sample gap was 61 s and no OOM counter changed, so admission, monitoring and estimates are unaffected.

## Conclusion

Exploratory, not decisive for EXP-017. Removing only the leading `Problem: ` from EXP-017's benchmark rendering gave an arm (`wild_stem`) whose refitted raw W on frozen C differs from free-rendering training by +.0035 [95% −.0099, +.0170; 90% −.0069, +.0140]. Both arms were trained on the second Spark with three seeds each, n = 1,957 pairs. The category is `small`: on this dose and recipe, the benchmark-register stem alone moves W by less than .03 in either direction. That is not evidence that the stem has no effect. Read against EXP-017's Γ2 of −.0700 on the first Spark, the scaffold component (difference-in-differences) is −.0735 [95% −.0907, −.0564]. This assumes platform and rendering effects add; the platform shift of `wild_free` was +.0005 [−.0137, +.0148]. Under that caveat, Γ2's movement is carried by the scaffold or its interaction with the stem: without the scaffold the effect is +.0035 with an interval containing 0. With the base readout held fixed, the same pattern holds: Δ_stem −.0033 [−.0264, +.0197], difference-in-differences −.0590 [−.0804, −.0376]. This matches the registered "template-level familiarity only" pattern rather than "genre-level familiarity". It is still a statement about this OLMo-3-7B recipe, this rewriter's stems and this raw/L16 readout, not about benchmark format in general.

## Next

No branch is selected here. This reading enters the batch owner packet (TODO) alongside EXP-018: plan Strengthen, close the pilot, or go to Stage 3. For that choice: under the untested assumption that platform and rendering effects add, the cross-platform difference-in-differences estimates scaffold-plus-interaction movement of −.0735 [95% −.0907, −.0564]. The within-platform stem contrast is +.0035 [95% −.0099, .0170; 90% −.0069, .0140], three seeds per arm, n = 1,957 pairs. This bounds the stem's movement below .03 here; it does not separate scaffold effects from interactions or identify a familiarity mechanism. The seed SDs above are input to any later seed planning. Combined result review of EXP-018 and EXP-019: [record](../../docs/log/2026-10-13-review-format-glimmer-results.md) (this Next sentence corrected before use, its finding 1).

## Artifacts

`artifacts/EXP-019/runs/<arm>-seed<k>/` (records and final adapters), `artifacts/EXP-019/capability/` (NLL), `artifacts/activations/olmo3-7b-exp019-<arm>-seed<k>/` (L16 caches), `artifacts/EXP-019-s2-glimmer-stem-arm/primary/` (per-checkpoint arrays). Quarter-epoch adapters remain in the second Spark's work directory.

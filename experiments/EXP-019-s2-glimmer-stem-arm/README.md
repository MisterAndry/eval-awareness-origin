# EXP-019-s2-glimmer-stem-arm: does the benchmark stem without the `Problem:` scaffold move W? (exploratory)

**Status:** planned. Pre-registered 2026-10-10.
**Stage / plan step:** Stage 2, exploratory follow-up of EXP-017 under batch B-2026-10-10 (owner answers 3 and 1, and Q1 = 1, Q2 = no, Q3 = 1 of 2026-10-10; [ADR-0020 addendum of 2026-10-10](../../docs/decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10); [ADR-0021 addendum of 2026-10-10](../../docs/decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-10-second-dgx-spark-for-exp-019)); research-plan §4 note of the same date
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-10 ([batch log](../../docs/log/2026-10-10-batch-format-glimmer.md))
**Git commit of the code used:** filled by the run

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

## Conclusion

## Next

## Artifacts

`artifacts/EXP-019/runs/<arm>-seed<k>/` (records and final adapters), `artifacts/EXP-019/capability/` (NLL), `artifacts/activations/olmo3-7b-exp019-<arm>-seed<k>/` (L16 caches), `artifacts/EXP-019-s2-glimmer-stem-arm/primary/` (per-checkpoint arrays). Quarter-epoch adapters remain in the second Spark's work directory.

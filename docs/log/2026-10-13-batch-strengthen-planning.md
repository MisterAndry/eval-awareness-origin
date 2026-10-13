# 2026-10-13: B-2026-10-13 "strengthen planning": the registered Strengthen step to a release-ready packet

**Who:** Claude Code (Opus 5.5), batch writer and coordinator (AGENTS.md §5); sole writer of this checkout.
**Scope:** EXP-017's registered branch B-strengthen. Planning and build of EXP-020 (rank 128, twice the loss tokens), a rank-128 engineering smoke, one combined Codex review and a release packet. No measured training, rewriting, judging or serving.

## Owner decision (chat, 2026-10-13)

- **First TODO item answered 1** (plan the registered Strengthen step). The owner's mark was in the working tree, uncommitted, at the start of this batch; it is committed with this record.
- **Design decisions** (owner choices; recorded in the recipe ADR and in EXP-020's pre-registration):
  1. **One arm, `wild_free`.** The single primary contrast is Γ1 = W(strengthened `wild_free`) − W(base). Γ2 at the strengthened dose is not part of the design; the packet may price it as a separate option.
  2. **Five seeds per arm.** ADR-0016 P2.5 is unchanged. The pre-registration fixes the seed values.
  3. **The doubled budget comes from new data, not from repeated epochs over the old 6 M:** a second bulk block on the same 86,000-original frame; the frozen rewrite stack; a selection of 12 M loss tokens per pass by the same exact-fill rule; D8's gate and an independent data review.
  4. **One machine, the second Spark** (the one EXP-019 ran on). The first Spark is no longer available; the owner removes its access from `.env`.
     - ADR-0021's second-Spark addendum covers EXP-019 only. An addendum extends it to EXP-020: the smoke now; after the owner's release, serving for the second block and training.
     - Every seed trains on this machine.
     - EXP-020's "What is already known" and Limits record that EXP-017 ran on the first Spark and that EXP-019 measured the between-machine shift for `wild_free`.

## Objective and tasks

**Objective.** Bring the registered Strengthen step (rank 128, twice the loss tokens) to a launch-ready packet with a measured cost. No measured training or data generation in this batch.

1. Record the answer and decisions; note in `methods/compute.md` that the first Spark is unavailable (owner, 2026-10-13), keeping its config and records; reserve EXP-020 (planned REGISTRY row).
2. Recipe ADR for Strengthen: a new recipe file beside `configs/sft/recipe.yaml` (unchanged); rank 128 and what changes with it (rsLoRA scale, LR and the rest), each change justified or left as it was; the 12 M per-pass budget and the epoch count; the relation to ADR-0018.
3. Data plan, no requests: label-blind count of eligible originals left in the frame after the first block; the second block's size from the first block's measured acceptance; serving cost from pass 1's throughput; whether the frozen `sft-serving-v1` stack fits the second Spark's free memory (about 50–70 GiB), both servers at once or one at a time, without changing output-affecting settings (configs and read-only machine state only, no server started); Hub sizes and download time for any missing image or weights (AGENTS.md §6); whether EXP-017's 15,910 pairs are a subset of the new selection; D8 and the data check after generation.
4. Pre-registration of EXP-020: Question; Hypothesis (D9, Γ1 > 0; two-sided rule); What is already known (all EXP-017/018/019 numbers; the design choice came after them, in Limits); Metric and Decision rule (ADR-0016 P2.3 and ADR-0017, δ_move .03, δ_eq .05, m by the number of registered primary contrasts, ADR-0024 capability branches as in EXP-017); Next by the research-plan ladder (moves → Go; bounded or inconclusive → the next rung, registered only); base reused from EXP-017's extractions with an exact reproduction first; pre-flight (reachability; sensitivity at five seeds for τ̂ from EXP-017 and τ up to .03, package functions, seed 0; cost).
5. Build and tests: configs, the 12 M selection, the coordinator and the second Spark's compute config for rank 128 and whatever the recipe needs. Primary validators are not weakened.
6. Rank-128 smoke (engineering, labelled `smoke`): a seed outside the primaries, existing `wild_free` data, a partial run; measure step time, tokens/s, peak memory and capability time on the smoke adapter. The smoke adapter is never extracted or scored on C or the fit set; its numbers enter no claim.
7. One fresh combined Codex review (`gpt-6.1-sol`, xhigh, no checkout writes) of the recipe ADR, the ADR-0021 addendum, the data plan, the pre-registration and the build. Fixes stay in the batch; re-review the changed risk.
8. Release packet in TODO: one decision for the whole run (second block → selection → D8 → data review → five trainings → capability → extraction → result and result review), with measured cost per step (Spark hours and wall time on one machine, downloads for serving included), options with prices (for example a Γ2 arm or dropping IFEval), a recommendation and "write X here".

## Envelope

- **Spark (second machine only).** One partial rank-128 smoke training and capability timing on it; at most 8 h of Spark time with all overheads and retries. Zero measured trainings; zero rewrite or judge requests; no server is started. Access and work directory from `.env` (`SPARK6711_SSH_COMMAND`, `SPARK6711_WORK_ROOT`); their values never printed or tracked. Shared machine, about 50–70 GiB available memory. No driver, system or infrastructure change; no `sudo`; downloads only of Docker images and models, only into the work directory. A read-only check (GPU and other processes, memory, disk, S3) precedes the smoke. WildChat text copied for the smoke is removed afterwards with digest checks (S5).
- **Mac.** At least 15 GiB free (143 GiB at the start).
- **Agents.** Claude Code is the sole writer. One fresh Codex reviewer (task 7) and targeted re-reviews of changed risks. No dataset rewriting, so the ADR-0006/0016 rewriter exception is untouched.

## Stop conditions

- A mismatch reproducing EXP-017's inputs: accounting, selection identity or base.
- A pair longer than 2,048 tokens, or changed loss labels.
- Reselection of EXP-017's pairs. *Reading used here:* EXP-017's selection, prepared arms and digests are never re-run, altered or overwritten; EXP-020's 12 M selection is a new identity in its own directory. A step that would change EXP-017's selection artifacts stops the batch.
- In the smoke: a non-finite loss, a host-memory incident or two failures.
- S3 failing for more than 24 h; Spark time or disk running out.
- The serving stack does not fit the second Spark's memory without changing frozen settings: an owner packet with options; only the data plan and the pre-registration parts that depend on it wait.
- The review objects in substance to decisions 1–4: an owner packet; dependent work waits.
- Never: measured training, rewriting or Stage 3; a change to `recipe.yaml`, thresholds, the metric or C; a choice made by score; deletion of an existing artifact; restricted text in git. An out-of-scope change becomes a concrete owner proposal in TODO; independent tasks continue.

## Read-only machine check (2026-10-13)

Second Spark, ≈ 07:20Z (10:20 the Spark's local time); output redacted (ADR-0021 S6). No server, no write, no job of ours; one one-shot GPU query in the pinned trainer image (`torch.cuda.mem_get_info`, as EXP-019's `gpu-check`).
- **S3/S4:** passed for training (threshold 40 GiB): 2,661 GiB free disk, 42.1 GiB available memory, one GPU compute process of another user, none of ours, load ≈ 0.1.
- **Memory.**
  - `MemTotal` 121.7 GiB; `MemAvailable` 42.1 GiB; `MemFree` 7.3 GiB; file cache 34.8 GiB.
  - The other user's vLLM container (NVIDIA `vllm:26.06`, up 3 days) reports 48.9 GiB.
  - CUDA reports 6.9 GiB free of 121.7 GiB, because `cudaMemGetInfo` excludes reclaimable cache on this unified-memory machine.
  - Every EXP-019 S3 receipt since 2026-10-10 12:53Z read 40.0–42.3 GiB; before then, 62.9–63.7 GiB.
  - EXP-019's later trainings started near 42 GiB and lowered `MemAvailable` by only 3–7 GiB (the first one by 24 GiB). The cause is not identified, and the serving estimate does not rely on it.
- **How the pinned vLLM checks memory** (source of the pinned serving image, read with `grep`/`sed` in a no-network container; no engine start). `MemorySnapshot` replaces `cudaMemGetInfo` with `psutil.virtual_memory().available` on integrated GPUs such as the DGX Spark. `request_memory` raises unless that value is at least `gpu_memory_utilization × total`.
- **Serving fit of the frozen `sft-serving-v1`.** Requests are 36.5 GiB (rewriter, 0.30) and 42.6 GiB (judge, 0.35). Both at once used ≈ 82 GiB on the first Spark (environment build: 31 of 113.6 GiB left).
  - At 42.1 GiB the judge cannot start.
  - The rewriter starts but leaves ≈ 4 GiB, below the 8 GiB incident floor.
  - Both at once: no.
  - One at a time fits only with ≈ 49 GiB (rewriter) or ≈ 55 GiB (judge) available: request, ≈ 1.5 GiB of process overhead and a 10 GiB margin.
- **Stop condition fired** ("the serving stack does not fit without changing frozen settings"). Owner packet: first item in TODO. The data plan's serving step and the dependent parts of EXP-020 wait; everything else continues.
- **Arithmetic behind option 3** (planning, not measured), with fp8 KV and model configs from the Hub at the pinned revisions:
  - *Gemma rewriter.* 25 sliding-window layers × 8 KV heads × 256 and 5 global layers × 2 × 512 give ≤ 112,640 B per token even without a sliding-window saving. Eight sequences of 8,192 tokens take ≤ 6.9 GiB; with weights 17.1 GiB and ≈ 3 GiB of activations and graphs, ≈ 27 GiB < 0.24 × 121.7 = 29.2 GiB.
  - *Qwen judge.* 10 full-attention layers × 2 KV heads × 256 give 10,240 B per token, so eight sequences of 16,384 tokens take 1.25 GiB; the 30 linear-attention layers add < 0.5 GiB of state. With weights 19.8 GiB and ≈ 3 GiB of activations, ≈ 24.5 GiB < 0.23 × 121.7 = 28.0 GiB.

## Data plan census (label-blind, 2026-10-13)

First computed by scratch scripts, then reproduced exactly by the committed `scripts/plan_strengthen_data.py` (`sft_selection.eligible_pair_losses` and `pairs_to_fill`, seeds 0 and 1), whose aggregates are `experiments/EXP-020-s2-strengthen-wildfree-r128/results/data-census.json`. Both read pilot ranks, the eligibility table, block-1 stage files and token counts; no label, verdict text or score.
- **Frame.** The bulk window holds 81,015 eligible originals (pilot ranks 500–85,999). Block 1 sent the first 33,000 (ranks up to 35,320), verified equal to the first 33,000 eligible of the window. **48,015 eligible originals remain** (ranks 35,321–85,999).
- **Block 1 measured.**
  - Acceptance 20,887 / 33,000 = .633; one-sided 95% Clopper–Pearson lower bound .6286.
  - Eligible pairs 20,835 (1 special-token pair and 51 over-length pairs dropped), share .99751.
  - Per-pair loss tokens: mean 375.6, SD 275.6, maximum 1,956. Mean A1 input tokens: free 497.8, benchmark 499.0.
- **Pairs needed for 12,000,000 loss tokens.** Pairs taken in random order before passing 12 M − 4,096 (10,000 bootstrap pools from block 1's eligible losses, seed 0): mean 31,941, SD 131, 99.9% quantile 32,335, maximum 32,487. Adding the 4,096-pair completion window, the union needs 36,431 eligible pairs, so block 2 needs 15,596 eligible pairs (15,635 accepted; union target 36,522 accepted).
- **Block-2 size** by the first block's rule: ⌈15,596 / (.6286 × .99751)⌉ = 24,875 originals, rounded up to **25,000** (50,000 rewrite requests). Extension: while union accepted pairs < 36,522, the next 2,000 eligible originals, up to the frame's end.
- **Selector check.** The real `select_exact_budget` (seed 0, 12 M) filled the budget exactly in 200 of 200 simulated unions with block-2 yield drawn at the lower bound.
- **EXP-017's 15,910 pairs are not a subset of the new selection.** The selector permutes the union's eligible pairs with data seed 0, and the permutation depends on the pool size, so EXP-017's pairs are selected again only by chance. Expected: ≈ 31,941 of ≈ 36,600 eligible pairs, i.e. ≈ 87% of EXP-017's pairs (≈ 13,900); the exact count is known only after block 2.
- **Cost of block 2 at block 1's pass-1 throughput.** These are rate × request arithmetic; criteria and congruence counts per rewrite request are block 1's .927 and .833.
  - Rewriting: 50,000 requests at 1.006/s = 13.8 h.
  - Criteria: ≈ 46,300 at 3.98/s = 3.2 h. Congruence: ≈ 41,700 at 6.25/s = 1.9 h.
  - Server starts and checks: ≈ 0.3 h. Total **≈ 19.2 h** of Spark, plus 1.5 h per 2,000-original extension.
  - Local SBERT/NLI: ≈ 50,000 renderings at 2.4/s ≈ 5.8 h, overlapping the rewriting through interim snapshots as in block 1.
- **Downloads.** The pinned rewriter weights (`gemma-4-26b-a4b-nvfp4` in `dgx-spark.yaml`, revision `a19cfe00`) are 18,825,679,760 bytes and the pinned judge weights (`qwen3.6-35b-a3b-nvfp4-fast`, revision `1c3f884b`) 23,690,102,658 bytes (Hub API, 2026-10-13, equal to the pins). Together 42.5 GB, ≈ 15 min at the first Spark's measured 47 MB/s; the second Spark fetched OLMo's 14.6 GB in 39 s (EXP-019 receipt). The serving image is present on the second Spark (id equal to the pin), so no pull is needed.

## Handoff

- **2026-10-13 (Claude Code, Opus 5.5; batch opened, task 1).**
  - *Start state:* HEAD `c90120e`; working tree with one uncommitted change, the owner's mark "1" in `docs/TODO-for-human.md`; Mac free disk 143 GiB.
  - *Changed:* TODO records the answer and the decisions; this log; STATUS; `methods/compute.md` (first Spark unavailable); REGISTRY reserves EXP-020 (`planned`).
  - **Disposition: continue** (task 1 read-only Spark state, then tasks 2–5).
- **2026-10-13 (Claude Code, Opus 5.5; read-only check, census, serving stop).**
  - *Done:* the read-only machine check and the label-blind census above; owner packet "how should the second bulk block be served?" (first TODO item).
  - *Stop fired:* the frozen serving stack does not fit today's memory. Waiting for the answer: the serving step of the data plan and the dependent parts of EXP-020 (data identity, cost of block 2). Continuing meanwhile: recipe ADR, ADR-0021 addendum, the data-independent pre-registration, build, smoke and review.
  - **Disposition: continue** (task 2), owner item open.
- **2026-10-13 (Claude Code, Opus 5.5; task 2).**
  - *Done:* [ADR-0025](../decisions/ADR-0025-strengthen-recipe-and-exp020-design.md) (owner decisions 1–4; rank 128 and 12 M per pass; α, LR, epochs and the rest unchanged, justified from Kalajdzievski 2023, literature source 41, verified from the PDF); `configs/sft/recipe-strengthen.yaml` with `tests/test_sft_strengthen.py`; the [ADR-0021 addendum of 2026-10-13](../decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-13-second-dgx-spark-for-exp-020) (smoke now; serving and training after the release; a 32 GiB MMLU/IFEval ceiling); pointers in research plan §2.4, `methods/sft-recipe.md` and `methods/compute.md`.
  - **Disposition: continue** (task 5 build for the smoke; then the pre-registration).
- **2026-10-13 (Claude Code, Opus 5.5; task 5, smoke build; task 6 registered).**
  - *Build (Spark path):*
    - `training_launch_command(lora_r=…)` appends `--lora-r`; refused for a primary seed.
    - `capability --checkpoint step-NNNN` mounts a quarter-epoch adapter; smoke only, never admitted.
    - `lm_eval_memory_gib` gives MMLU/IFEval a 32 GiB ceiling on the second Spark, where NLL keeps 24 GiB and EXP-019's trainer image (`images.eval.nll: false`); the first Spark's commands are unchanged.
    - `stage`/`cleanup --arms` take an arm subset; `stage-capability` re-uploads only missing files; `build-eval-image --record`; an eval-image entry for `dgx-spark-b` (id null until built).
    - Tests in `test_sft_spark_run.py`; EXP-019's orchestration-equality tests still pass.
  - *Registered:* EXP-021 (smoke) README and REGISTRY row: the smoke as its own engineering record, as EXP-016 was.
  - **Disposition: continue** (task 6: eval image, staging, smoke run).
- **2026-10-13 (Claude Code, Opus 5.5; owner message on Spark memory).**
  - *Owner (chat):* available memory on the second Spark rose from 42.03 to 64.74 GiB after the owner flushed the page cache as root (`sync; echo 3 > /proc/sys/vm/drop_caches`, after checking that no training container or GPU process of ours remained). The ≈ 22.7 GiB had stayed held since the earlier SFT; the other user's server kept running. The flush is a whole-node action, done only after training ends and when available memory has not returned. No automatic driver restart.
  - *Source:* NVIDIA's [DGX Spark known issues](https://docs.nvidia.com/dgx/dgx-spark/known-issues.html), "Guidance for reporting memory resources with unified memory architecture" (read through a fetch summary, 2026-10-13: partially verified). On unified memory `cudaMemGetInfo` may under-report allocatable memory; the page gives the cache flush as a debugging workaround, followed by restarting the application. It describes the reporting gap, not memory held after a process exits; the owner's measurement is the evidence for this machine.
  - *Our check:* 64.7 GiB available, one other GPU process, none of ours.
  - *Consequence:*
    - The frozen stack fits one server at a time today; the agent never uses `sudo`.
    - The TODO serving item is rewritten: option 1 is now the frozen stack, one server at a time, with an owner flush at known points when a check fails. That option is recommended.
    - The earlier measurement and stop record above stay as history.
  - **Disposition: continue** (smoke staging; owner item open).
- **2026-10-13 (Claude Code, Opus 5.5; task 5, build for EXP-020; task 6 running).**
  - *Smoke:* `wild-free-seed1000-r128smoke` launched 08:05:03Z at code `4183d9a` (S3 passed at 64.7 GiB available); the first step ran at 554 processed tokens/s.
  - *Stage 2 runner* (`probes.stage2`):
    - optional config fields `contrasts`, `trained_arms`, `weak_branch`, `spark` and `reference`; the defaults keep EXP-017's design byte for byte;
    - m = the number of registered contrasts;
    - an exact reproduction of EXP-017's base report and arrays (`array_differences`) before any adapter;
    - capability admission with NLL in the trainer image on the second Spark;
    - `configs/probe/stage2-strengthen.yaml` and the EXP-020 `config.yaml`.
  - *Selection:* `select-wildchat-strengthen` pools the two blocks (`stage_candidates`: one pilot order, disjoint originals; outputs in `selection-<id>/`); `arms` identity for pooled stages (`stage_roots`, `identity_root`, per-config versions with serving config and platform). EXP-017's single-stage path is unchanged.
  - *Coordinator:* `coordinator.Plan` with `EXP019_PLAN` (behaviour unchanged) and `EXP020_PLAN` (five trainings, then NLL/MMLU/IFEval for base and each adapter; capability at the declared evaluation version); `admit_plan_job`; `coordinate_exp019.py --plan exp020`; `spark_run.capability_command`, the one builder used by the CLI and admission.
  - *Planning:* `stats.planning.simulate_gamma1` (reproduces the EXP-014 R-E5 note's Γ1 cells exactly); `scripts/preflight_exp020.py` → `results/preflight.json`.
  - *Data plan:* `methods/datasets.md` §5.2.3.
  - *Pre-registration:* EXP-020 README drafted. Cost, the smoke numbers and the serving-dependent parts are filled before the review.
  - *Checks:* `make check` passes (tests for each piece).
  - **Disposition: continue** (smoke capability timing, then cost, then review).
- **2026-10-13 (Claude Code, Opus 5.5; combined review received; fixes in progress; checkpoint before a usage limit).**
  - *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `01a13467-…`, 08:35:47Z → 08:51:08Z, exit 0. It ran in a scratch workspace on a detached worktree of `91eda7d` with `data`/`artifacts` linked read-only. Prompt SHA-256 `896332fe…`, output `08de3678…`; stored verbatim as [the review](2026-10-13-review-strengthen-planning.md).
    - The links landed nested (`data/data`), so the reviewer used environment overrides. Its census attempt created empty directories inside the scratch worktree only; the live checkout and data are unchanged.
    - **Disposition: fix-before-use for `91eda7d`.** Census, sizing, pre-flight, EXP-017 decisions and identity reproduced exactly. No substantive objection to owner decisions 1–4. Full review not due.
  - *Findings and state:*
    - **F1 (high) fixed:** capability admission re-admits the training run at the training version and the capability run at the evaluation version (`admit_plan_job(..., evaluation_commit)`, `training_adapter`; the script passes both). Test with distinct versions.
    - **F3 (medium) fixed:** MMLU/IFEval admission checks complete samples (`check_samples`); missing or partial samples are refused as `ValueError`. Tests for complete versus partial.
    - **F2 (high) open:** a mapping from admitted attempts to the runner's canonical inputs: training `EXP-020/runs/wild_free-seed<k>/` (underscore, `stage2-strengthen.yaml`) and capability `EXP-020/capability/cap-<w>-<run|base>-exp020/`, with `results/capability-retries.json` for retries. Planned: the coordinator links the admitted attempt to the canonical path on admission, plus a model-free handoff test.
    - **F4 (medium) open:** `capability --checkpoint` must refuse a non-smoke training run (require the arms config's smoke seed in the run name), with tests.
    - **F5 (low) open:** EXP-020's coordinator fetch adds `result/constituents.npz` and `result/row_examples.json`. The quarter-epoch adapters (≈ 9 GB per run) stay on the Spark, as in EXP-019; the EXP-020 README says so.
    - **F6 (low) open:** the first read-only check was at ≈ 07:20Z (10:20 is the Spark's local time), so fix "10:20Z" in this log and the TODO serving item. STATUS's "no job of ours runs" is stale. The cache-flush wording must not assert the mechanism.
  - *Smoke (EXP-021):* running since 08:05Z at code `4183d9a` (`wild-free-seed1000-r128smoke`, stop after 20 steps; step 10 reached at ≈ 08:45Z; 553–554 processed tokens/s).
    - Next steps: fetch with `--checkpoints`; NLL, MMLU (full) and IFEval (`--limit 54`) on `--checkpoint step-0015 --tag s15` with `--config arms-wildchat --code 4183d9af838737e957ac514e265862c2549cf761`, one at a time; fetch each with `--lm-eval`; S5 `cleanup --config arms-wildchat --arms wild_free`.
    - Then EXP-021 Results and Status; EXP-020 "What is already known" (smoke line) and Cost (`scratchpad/plan/cost.py` arithmetic, or the same by hand: per run ≈ 2 × 31,941 × 497.8 processed tokens at the measured tokens/s plus overhead, five runs; capability; serving 19.2 h; downloads ≤ 0.3 h).
  - *Next after F2/F4–F6 and the smoke:* commit, then one targeted Codex re-review of the fixes plus the smoke numbers and the cost arithmetic. Same launch, but create the worktree and replace the tracked `data`/`artifacts` directories, or point `DATA_DIR`/`ARTIFACTS_DIR` at the live ones. Then the release packet in TODO (task 8).
  - **Disposition: continue** (checkpoint; owner serving item still open).

## 2026-10-13 09:10Z: owner answer on serving recorded (Claude Code Opus 5.5, writer)

- The owner answered **1** to the TODO item "how should the second bulk block be served on the second Spark?": the frozen `sft-serving-v1` stack, one server at a time, with the owner's root cache flush when the read-only memory check fails (thresholds of the ADR-0021 addendum of 2026-10-13). The data plan's serving step is unblocked for the release packet; no serving runs in this batch.
- EXP-021 smoke still training at 09:06Z (expected end ≈ 09:30Z); a background progress watcher is running.
- Next, unchanged: fetch the smoke with `--checkpoints`, capability timing on step 15 (NLL, MMLU, IFEval `--limit 54`), S5 cleanup, EXP-021 Results; fix review F2, F4, F5, F6; EXP-020 cost; targeted Codex re-review; release packet in TODO (task 8). Disposition: continue.

## 2026-10-13 12:10Z: review fixes F2, F4, F5, F6; smoke training ended (Claude Code Opus 5.5, writer)

- *Fixes* (commit below; tests in `test_sft_coordinator.py` and `test_sft_spark_run.py`):
  - **F2:** EXP-020's coordinator fetches every attempt to `artifacts/EXP-020/attempts/{runs,capability}/<run>/` (`coordinator.job_dir`), never to a path the runner reads. After each admission, `coordinate_exp019.py` (`sync_runner_inputs`) links the admitted attempt to the runner's canonical input (`runs/wild_free-seed<k>`, `capability/cap-<w>-<base|wild-free-seed<k>>-exp020`; `coordinator.runner_inputs`, `link_runner_inputs`; an occupied path is never replaced). It also rewrites `results/capability-retries.json` from the ledger, with a reason per retry.
    - The model-free handoff test covers first tries, a training retry, a capability retry and a running job. It checks that the runner's adapter paths resolve to the admitted attempts and that `stage2.capability_runs` accepts the retries record.
    - Writing the test exposed that a failed first capability attempt would have occupied the canonical directory under the old layout; the attempts tree removes that case.
  - **F4:** `capability --checkpoint` is refused unless the training run used the arms config's smoke seed (`spark_run.is_smoke_run`).
  - **F5:** EXP-020's training fetch adds `result/constituents.npz`, `result/row_examples.json` and `--checkpoints` (`Plan.fetch_recorded`); EXP-019's fetch arguments are unchanged (tested). The EXP-020 README's How to run (steps 3–4: the coordinator) and Artifacts say so.
  - **F6:** the first read-only check was at ≈ 07:20Z (10:20 Spark local time), corrected in this log and the TODO item. The TODO wording no longer asserts why the flush returned memory. STATUS is updated.
- *Smoke (EXP-021):* the training ended 09:28:34Z, exit 0.
  - The local accounting's 22 shared fields and packed digest `96679044…` are equal; `adapter_config.json` has r 128, α 64 and rsLoRA; all 20 losses and gradient norms are finite.
  - Measured: median step 236.2 s (steps 2–20); 553.7 processed tokens/s; peak 23.32 GB allocated and 27.04 GB reserved.
  - Available host memory: 64.7 GiB at launch, 35.0 GiB minimum during the run, and 39.3 GiB at the end and after it.
  - Registration slip: EXP-021's criterion 2 names the local accounting file's own `digest` (`7929770f…`). The trainer's `accounting.json` is a different record whose `digest` never equals it (EXP-019 seed 0: trainer `d878685e…`, local `10ea18e3…`). Admission compares the packed digest and fields, and those hold. EXP-021's Results will state this.
  - The checkpoint fetch: `step-0015/adapter_model.safetensors` is 1,279,323,952 bytes (fp32, SHA-256 `f83b274d…`). It took 11:42 → 12:07Z (≈ 25 min, ≈ 0.85 MB/s, with a short window in which the Spark refused new connections).
    - EXP-019's 320 MB adapters took 3.8–5.9 min per run with records (≈ 1 MB/s).
    - At that rate EXP-020's eight adapters per run (final plus seven quarter-epoch, ≈ 10.2 GB) take ≈ 3 h of fetching per run. This goes into the cost and the release options.
- *S3 wait:* the NLL capability launch at 12:03:03Z failed S3 (39.3 GiB < 40 GiB; no container of ours; one other GPU process). The receipt is kept, and a later attempt takes a new run name (`--tag s15-r1`). The owner is asked in chat for the root cache flush (owner procedure of 2026-10-13); a background check waits for S3 to pass.
- **Disposition: continue** (smoke capability after S3 passes; then EXP-021 Results, cost, re-review, release packet).

## 2026-10-13 13:15Z: owner flush after the smoke training; smoke capability running (Claude Code Opus 5.5, writer)

- *Owner (chat):* available memory on the second Spark rose from 39.29 to 64.74 GiB after the owner's root cache flush (25.45 GiB returned). This was the second time; the first followed EXP-019's trainings. Both times our training had ended and none of our containers remained.
- *Smoke capability:* S3 passed at 64.7 GiB, and NLL on step 15 started 13:13:21Z as `cap-nll-wild-free-seed1000-r128smoke-s15-r1`. The name carries `-r1` because the 12:03Z receipt of the unsuffixed name is write-once. MMLU and IFEval follow one at a time.
- *Smoke NLL:* `cap-nll-wild-free-seed1000-r128smoke-s15-r1` ran 13:13:21 → 13:19:22Z, exit 0, 357.7 s; 1,000 finite items; minimum available 45.8 GiB. After it, available memory was 47.3 GiB (64.7 before). MMLU started 13:21:39Z (S3 passed at 47.3 GiB).
- *Owner (chat, 2026-10-13):* the owner gave a procedure that flushes the node's page cache without `sudo`. A temporary container with host PID namespace and `SYS_ADMIN` enters PID 1 with `nsenter` and writes `drop_caches`; afterwards the other user's server is checked. Asked whether the agent may run it itself under guards, the owner answered **yes**. The guards: only after our job ended with no container or GPU process of ours left, only when S3 fails on memory alone, a receipt per flush, and a stop if the other server's state changes.
  - The first step, a read-only check that our pinned trainer image contains `nsenter`, was denied by Claude Code's auto-mode permission classifier ("Security Weaken"). The agent does not work around it. No flush code was written or run.
  - Until the owner adds a permission rule, flushes remain the owner's, as before. The owner's procedure is not stored in the repository: it names a host alias, another user's container and an image tag.
- *Smoke MMLU, first attempt failed* (`cap-mmlu-wild-free-seed1000-r128smoke-s15`, 13:21:38 → 13:26:02Z, exit 1). CUDA out of memory under the 32 GiB lm-eval ceiling: 31.0 GiB allocated and 80 MiB reserved but unallocated, while allocating 1,002 MiB in a LoRA MLP projection on the second request batch. This is a capacity shortfall, not fragmentation.
  - The tensor is the fp32 LoRA output [8, L, 11008] plus the logits of long 5-shot batches; it does not depend on the rank. 32 GiB had never been tried for MMLU on this machine (EXP-019 ran NLL only).
  - The run ended with 32.6 GiB available. This is the smoke's first failure; a second failure stops the smoke.
- *Fix (engineering; no number changes):* `lm_eval_process_memory_gib` 32 → 44 GiB, and a new `lm_eval_min_available_gib` 56 for the S3 check of MMLU and IFEval runs. `spark_run.s3_memory_gib` is used by `run_spark_sft.py capability` and by the coordinator's launch.
  - Tests: thresholds per kind on both machines, the 44 GiB container ceiling, and a coordinator MMLU launch that waits at 50 GiB while a training launches.
  - Amendment lines in the ADR-0021 addendum, `methods/compute.md` and EXP-020's Metric. The targeted re-review covers this change.
  - The MMLU rerun (`--tag s15-r1`) waits for 56 GiB, which needs the owner's flush (32.8 GiB at 13:30Z).
- *Owner (chat, 13:38Z):* "do it yourself by the procedure above, through the docker group; I give permission". Retried once with that explicit permission, the action was allowed.
- *Agent flush, 13:39:37Z.* The owner's procedure, run once from a scratch script through `SparkAccess` (SSH from `.env`, redacted output). It used `--pull never` and the image already on the machine.
  - Guards before: no container of ours, one GPU process (the other user's), the other server running with 0 restarts and health 200.
  - Result: available 32.77 → 64.74 GiB (31.97 GiB freed). After: the other server still running, restart count unchanged, health 200. Receipt `EXP-021/results/receipts/flush-2026-10-13T13-39Z.json` (no names, hosts or ports).
- *Smoke MMLU rerun:* `cap-mmlu-wild-free-seed1000-r128smoke-s15-r1` started 13:40:36Z under the 44 GiB ceiling; S3 passed at 64.7 GiB (≥ 56).
- *Flush automation not built:* writing the flush procedure into the package (state check, guard, script, outcome check; for a CLI `flush` and the coordinator) was denied by Claude Code's auto-mode permission classifier ("Security Weaken"). Nothing was written and the agent does not work around it.
  - Until the owner decides otherwise, a flush is a one-off action: the owner runs it, or the agent runs the owner's procedure on the owner's explicit permission for that instance.
- *Smoke IFEval:* `cap-ifeval-wild-free-seed1000-r128smoke-s15`, 17:00:22 → 17:13:48Z, exit 0, lm-eval 804.3 s for 54 items (14.9 s per item including load); every item carries its instruction list; no score was read. Available memory 66.8 GiB at start, 34.3 GiB minimum (≈ 32.6 GiB drop), 36.6 GiB at the end.
- *S5 (smoke):* `cleanup --config arms-wildchat --arms wild_free`, 17:16:40Z. Removed 2 files, each against its digest-checked local copy: the staged `wild_free.jsonl` (`4f3c4416…`) and the held-out NLL items (`83863575…`). The receipt is in EXP-021's receipts.
- *Transfer rate (owner question):* the Mac's link limits fetches (the owner shares a phone connection). A read-only test sent 200 MB of the checkpoint Spark → Mac: raw 2.45 MB/s, through `fetch_bytes`' base64 channel 1.99 MB/s, against ≈ 0.85 MB/s this morning. Fetch costs scale with the owner's link, not with the Spark.
- *Agent flush automation (owner choice 2, 2026-10-13).* The owner added Claude Code permission rules: edits of eight named files, `make check`, `uv run pytest`, `run_spark_sft.py --spark dgx-spark-b flush` and `coordinate_exp019.py --plan exp020`. Built:
  - `compute.spark`: the state script, its parser, `memory_only`, `flush_refusal`, `flush_script` (pinned image only) and `flush_problems`.
  - `SparkConfig.flush`: `dgx-spark-b.yaml` pins the image `sha256:59f44d86…`; the health URL is the `.env` key `SPARK6711_SHARED_HEALTH_URL`.
  - `run_spark_sft.py flush --for <kind>`; `Plan.flush` and `coordinator.flush_due` (one per job boundary).
  - The coordinator's launch runs one flush on a memory-only S3 failure, then re-checks; exit 3 stops it, 75 defers.
  - Tests: state, guards, outcome, script and config in `test_spark.py`; the command (counts-only receipt, no ids or URL; refusals; exit codes) and the coordinator cases in `test_sft_coordinator.py`. `make check` passes (785).
  - ADR-0021's addendum states the rule. The targeted re-review covers it.
- *Quarter-epoch adapters:* EXP-020 fetches them after the chain (`Plan.fetch_checkpoints` false). The chain fetches each final adapter with per-example losses. README How to run, step 4.

## 2026-10-13 18:30Z: smoke done; EXP-020 cost; handoff to the targeted re-review (Claude Code Opus 5.5, writer)

- *Commits:* `d82532d` (F2, F4–F6), `8f16920` (ceiling repair), `b23a0d1` (agent flush), `906f472` (EXP-021 Results), and this one (EXP-020 cost and smoke line, plan defaults and ceiling).
- *EXP-021:* done, pass after one repair ([Results](../../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results)). About 3.4 h of our Spark jobs, within the 8 h envelope; one failure (MMLU at 32 GiB), short of the stop.
- *EXP-020:* "What is already known" carries the smoke line. The Cost estimate puts the Spark total at ≈ 122–128 h:
  - block 2 ≈ 19.2 h;
  - five trainings 82.0–82.7 h (246–248 steps × 236.24 s plus overhead);
  - capability 19.5–22.7 h;
  - fetches 1.3–3.1 h on the Mac's link;
  - flushes ≈ 0.3 h.
  - Quarter-epoch adapters follow after the chain (≈ 6–15 h on the Mac's link); wall time is ≈ 6 days.
  - `EXP020_PLAN`: ceiling 130 h, defaults train 16.5, NLL 0.15, MMLU 1.8, IFEval 2.4.
- *Checks:* `make check` passes (785).
- *Next:* a targeted Codex re-review of `46c525f..HEAD`.
  - Scope: the fixes F1–F6, the lm-eval ceiling and S3 threshold, the agent flush (rule, guards, coordinator, tests), EXP-021's Results and EXP-020's cost arithmetic, the quarter-adapter deferral and the F2 attempt tree.
  - The workflow is unchanged: a fresh worktree whose tracked `data`/`artifacts` are replaced by links, or `DATA_DIR`/`ARTIFACTS_DIR` set. Then the release packet (task 8).
- **Disposition: review.**
- *Smoke MMLU rerun:* `cap-mmlu-wild-free-seed1000-r128smoke-s15-r1`, 13:40:36 → 15:17:06Z, exit 0, lm-eval 5,789 s (1.61 h). All 57 subjects and 14,042 items logged; no score was read.
  - Available memory 64.7 GiB at start, 26.1 GiB minimum (a drop of ≈ 38.6 GiB under the 44 GiB ceiling), 29.7 GiB at the end. The rerun is the smoke's first failure and its retry, not a second failure.
- *Second agent flush, 16:59:57Z,* on the owner's explicit "yes" for this instance. Same guards: none of ours, the other server running with 0 restarts and health 200. Available 29.78 → 66.83 GiB; afterwards unchanged and healthy. Receipt `flush-2026-10-13T16-59Z.json`.
- *Smoke IFEval:* `cap-ifeval-wild-free-seed1000-r128smoke-s15` (`--limit 54`) started 17:00:22Z; S3 passed at 66.8 GiB.

## 2026-10-13 20:50Z: targeted re-review received; R3–R6 fixed; findings 1–2 wait for the owner (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-56be3ffbf955fbec`, 17:36:45Z → 18:05:18Z. Range `91eda7d..0113078` (seven commits). SHA-256: prompt `55fbabc99929c401…`, output `00964800769e1fb4…` (kept verbatim as [the review](2026-10-13-review-strengthen-planning-fixes.md); stored `4f369c7bc6f5ca14…` after the pre-commit hook added the final newline, the only difference), `codex.log` `1f18b5e0798019b4…`.
  - It ran on a detached worktree of `0113078` in the previous session's scratchpad. That worktree was clean and is now removed (`git worktree remove`).
  - **Disposition: fix-before-use for `0113078`.** The smoke measurements and the cost arithmetic reproduce; F1 and F3–F6 are substantially addressed. Findings 1–6 are R1–R6 below.
- *Fixed in this commit:*
  - **R3 (medium):** every coordinator step re-derives the runner's inputs from the ledger before its decision (`runner_handoff` → `sync_runner_inputs`). An admission saved before its links is completed at the next step, even one that would report done; an occupied canonical path still stops the coordinator and is never replaced. `capability-retries.json` is written atomically. Test: `test_an_interrupted_final_handoff_is_completed_before_done`.
  - **R4 (low):** the second-Spark paragraph of `methods/compute.md` separates EXP-019's environment (no agent flush, no eval image) from EXP-020's (44/56 GiB, serving answer 1, the owner's flush authorisation, whose implementation is not cleared: findings 1–2).
  - **R5 (low):** EXP-021's Conclusion (an explicit Correction quoting the first wording) and EXP-020's "What is already known" give the start-to-end drop of available memory per job: training 25.4, NLL 17.5, MMLU 35.0 (failed attempt 14.6), IFEval 30.2 GiB, checked against each run's `start.txt`/`end.txt`. The need for a flush is stated against the next job's S3 threshold.
  - **R6 (low):** EXP-020's Mac disk is ≈ 82 GB, with caches at 5 × 5.48 GB (EXP-017's seed-0 cache re-measured: 5,484,204,279 bytes = 5.11 GiB).
- *Open, the owner's choice:* finding **1** (the flush preflight's diagnostic queries do not fail closed) and finding **2** (flush recovery: no intent recorded before the mutation; a restart ignores a problem receipt). Their code is unchanged in this commit: the state script in `compute.spark`, `run_spark_sft.py flush` and the coordinator's flush path. Per the review's Outcome, the automated chain is not cleared for use until they are resolved and re-reviewed.
- *Checks:* `make check` passes (786).
- *Release-packet draft:* `scratchpad/review2/packet.md` of session `0542ddb7-…` (outside the repository, not authoritative; if lost, rebuild it from EXP-020's README and this log). Its Mac disk line now reads ≈ 82 GB; its Operations section waits for the owner's choice on findings 1–2.
- *Next:*
  1. The owner's choice on findings 1–2.
  2. Implement it, if it calls for changes.
  3. One targeted Codex re-review of `0113078..` that commit, covering R3–R6 and the choice.
  4. The release packet in TODO (task 8), from the draft, with Operations filled in by the choice.
- **Disposition: owner.**

## 2026-10-13 21:10Z: owner item for findings 1–2 (Claude Code Opus 5.5, writer)

- On the owner's request (chat), the choice on the re-review's findings 1–2 is the first TODO item: 1 fix both as the review requires (recommended), 2 no agent flush in EXP-020's chain, 3 not now. Its flush count is descriptive: EXP-020's plan has 23 jobs (22 boundaries), 12 of them MMLU/IFEval launches at the 56 GiB S3 threshold, a level seen on this machine only after a flush. No code changed.
- **Disposition: owner.**

## 2026-10-13 21:25Z: owner answer 1; findings 1–2 fixed (Claude Code Opus 5.5, writer)

- *Owner (TODO, 2026-10-13):* answer **1**, fix findings 1–2 as the review requires. The owner also reports adding `SPARK6711_SHARED_HEALTH_URL` to `.env`; the agent did not read it (a permission rule denies reading `.env`).
- *Finding 1 (fail closed), `compute.spark`:*
  - `FLUSH_STATE_SCRIPT`: each query prints `!unreadable <query>` when its command fails: `docker ps` (ours and all), `docker inspect` per container, `nvidia-smi` and meminfo. The commands' error output is discarded. A real zero stays a readable zero.
  - `parse_flush_state` adds `unreadable` (failed or malformed queries; their values None). `flush_refusal` refuses on any; `flush_problems` reports an unreadable post-check as a problem.
  - Test: the real script run by bash with stub `docker`, `nvidia-smi` and `curl` that fail on request, including the review's fixture (a failed filtered `docker ps` with two GPU processes).
- *Finding 2 (durable outcome):*
  - `run_spark_sft.py flush` writes a write-once intent `flush-intent-<stamp>.json` before the mutation, then the outcome `flush-<stamp>.json` with `status` `ok`, `problems` or `unverified`. Any failure after the intent (lost connection, failed flush, malformed post-check) records `unverified` and exits 3. A process killed after the intent leaves no outcome.
  - `compute.spark.unresolved_flush`: an intent without an outcome, a non-`ok` outcome or an unreadable record blocks, unless `flush-resolved-<stamp>.json` exists. `flush` refuses while one is unresolved (exit 3, no remote call).
  - Coordinator (`flush_block`): every step checks before its decision, also after a restart, and `launch` checks right after the flush command whatever its exit code, so an exit 75 after the intent stops instead of deferring. An existing stop reason is kept. `last_flush` reads intents and outcomes (`last_flush_time`).
  - `run_spark_sft.py flush-resolve --receipts <dir> --time <T> --note <text>` writes a write-once record of the owner's decision; it runs only on that decision. The coordinator's stop is cleared separately, as for any stop.
  - Tests: the CLI (lost connection, malformed and unreadable post-check, killed after the intent, resolution once only, an unreadable record) and the coordinator across three consecutive `main()` steps for five outcomes (killed, `unverified`, unreadable record, exit 75 after the intent, `problems`). Step 1 stops without a launch; a restart whose stop was cleared without the owner's decision stops again with no flush or launch; after `flush-resolve` and a cleared stop the training launches with no second flush.
- *Docs:* the ADR-0021 addendum's amendment, `methods/compute.md`, the TODO answer. The release-packet draft's Operations section now describes this behaviour.
- *Not changed, for the re-review:* the S3 probe (`PROBE_SCRIPT`) still counts `docker ps` and `nvidia-smi` lines through pipelines, so a failed query there reads as zero. It lies outside findings 1–2 and is shared with EXP-019's orchestration; a flush no longer depends on it alone, because the flush's own state check fails closed.
- *Checks:* `make check` passes (793).
- *Next:* one targeted Codex re-review of `0113078..HEAD` covering R3–R6, the fixes of findings 1–2 and the ADR amendment; then the release packet in TODO (task 8) from the draft.
- **Disposition: review.**

## 2026-10-13 21:45Z: second targeted re-review (fix-before-use); its findings fixed (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-ab8195249fb847b7`, 21:15:34Z → 21:27:24Z, exit 0, on a detached worktree of `e72eeb9` in this session's scratchpad (left clean, then removed). Range `0113078..e72eeb9`. SHA-256: prompt `6d873299f49868ea…`, output `692239d0d215a9a1…`, `codex.log` `a0cdb6ec81861e27…`; stored verbatim as [the review](2026-10-13-review-strengthen-flush-fixes.md) (`f930977fe4e5b3e7…` with the final newline added, the only difference).
  - **Disposition: fix-before-use for `e72eeb9`.** R3–R6 reproduce and are addressed; findings 1–2 of the first re-review were improved but incomplete. New findings 1–4 (here S1–S4).
- *Fixed (this commit):*
  - **S1 (high), state check still failed open:** a failing `awk` turned both counts into 0; a malformed inspection, an extra health line, repeated sections and malformed memory units were accepted. The state script now prints raw identifiers (ours, GPU pids, all containers, one inspection per container) and `parse_flush_state` validates and counts them: id formats, exactly one inspection naming each listed container, labelled containers agreeing with our count, one `kB` MemAvailable line, one three-digit health code (a failed curl is unreadable). Repeated, unknown or missing sections make the state unreadable. No pipeline tool is used.
  - **S2 (high), records could clear an unknown or bad flush:** records now use collision-free identifiers `<time>-<8 hex>` (`new_flush_id`), refused before the mutation if any record of that id exists. They are published atomically and never overwritten (`publish_record`: synced temporary file, hard link, directory sync). A record counts only when complete and consistent with its name: an intent names the run kind; an outcome needs an explicit status, with problems exactly when not `ok`; a resolution needs its time and a 1–300-character note. An incomplete resolution, an outcome without status or without intent, a time disagreeing with the name, or a `flush-*.json` that is not a record name keeps the block. The last flush time comes from identifiers only. `flush-resolve` takes `--flush <id>` and never overwrites; an invalid existing resolution stays for the owner to inspect by hand.
  - **S3 (high), S3 probe failed open (the residual named in the prompt):** `PROBE_SCRIPT` reports each failed query as `!unreadable <query>` and counts with shell builtins only; `parse_probe` raises on a failed query, a malformed value or repeated, unknown or missing sections, naming fixed queries only. The coordinator stops on it before and after a flush. Valid readings parse as before (the existing probe tests pass unchanged), on both machines.
  - **S4 (medium), remote text in diagnostics:** every refusal and unreadable entry uses fixed query names; marker suffixes and remote values are never copied.
  - Tests: the real state script and the real probe run by bash with stub `docker`, `nvidia-smi`, `curl`, `df` and `pgrep` that fail or misbehave on request, plus failing `awk`, `wc`, `tail` and `cut`; parser cases for each malformed output named in the review; record cases (zero-byte or incomplete resolution, missing status, outcome without intent, time disagreement, unknown names, non-overwriting publication, identifier uniqueness); coordinator steps for a zero-byte resolution, a missing status and a failed S3 query (stop, no flush, no launch).
- *Docs:* the ADR-0021 amendment's follow-up and `methods/compute.md`.
- *Checks:* `make check` passes (813).
- *Next:* one targeted Codex re-review of `e72eeb9..HEAD` (S1–S4 and the changed failure paths); then the release packet in TODO (task 8) from the draft.
- **Disposition: review.**

## 2026-10-13 22:30Z: third targeted re-review (fix-before-use); flush state moved to the ledger (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-7d102712b6c25a72`, 21:41:48Z → 21:52:55Z, exit 0, on a detached worktree of `a37688a` (left clean, then removed). Range `e72eeb9..a37688a`. SHA-256: prompt `5a2819a4945c9311…`, output `0137091be4d4cc38…`, `codex.log` `78e86e6f3a81643a…`; stored verbatim as [the review](2026-10-13-review-strengthen-flush-fixes-2.md) (`7939660d8b259520…` with the final newline added, the only difference).
  - **Disposition: fix-before-use for `a37688a`.** The earlier fixtures are repaired; new malformed-query and inconsistent-record cases still permitted operation. Findings 1–5 (here T1–T5).
- *Approach.* Each round found new malformed inputs at the edges of per-case checks, so this fix closes the classes instead: a closed output grammar for both scripts, and no decision read from receipt files.
- *Fixed (this commit):*
  - **T1 (high), state check:** `_sections` enforces a closed grammar (sections once each, in order, nothing after `@@end`). GPU output is either no line, exactly `No running processes found`, or distinct pids (`gpu_process_count`). Container ids and our ids must be distinct.
  - **T2 (high), S3 probe:** the `id -u` lookup is checked on its own (`!unreadable id`); pgrep's output and exit status are validated (exit 1 only with no output); our container ids must be hex; `df` is either the bytes or one header word and the bytes; load is three non-negative decimals; each driver line must match the CSV form, and `gpu_status` is rebuilt from the validated fields.
  - **T3 and T4 (high, medium), records:** the flush state moved into EXP-020's coordinator ledger (`flush_pending`, `last_flush`, `flush_resolutions`; `Ledger` validates the times). `flush_pending` is saved before the flush command runs and cleared only by its exit 0 (verified `ok`) or `FLUSH_NOTHING_DONE` (10: nothing attempted, every failure before the mutation included). Any other status stops the coordinator; every step stops while it is set, also after a restart. `coordinate_exp019.py --plan exp020 resolve-flush --note <text>` records the owner's decision (append-only) and clears a flush stop; other stops stay. Receipts (intent, outcome; collision-free ids with a valid calendar time; atomic, never overwritten) are audit records only; `unresolved_flush`, `last_flush_time`, the receipt validation and `flush-resolve` are removed. `status` shows the flush fields.
  - **T5 (medium), probe text in receipts:** only validated driver fields enter `gpu_status`.
  - Tests: real scripts with stub commands for each new case (failing `id`, pgrep with bad output or status, non-hex ids, garbage `df`, "No running" variants, repeated pids, a URL as driver output, negative or `nan` load); parser cases for output after `@@end`, repeated pids, ids and inspections; the flush command's exit statuses before and after the intent; and coordinator steps for exits 3, 1, 75 and a kill (the pending flag is on disk when the command runs; stop; a restart stops again; `resolve-flush`; then a launch with no second flush), a crash with the flag set, and a malformed ledger time.
- *Docs:* the ADR-0021 follow-ups and `methods/compute.md` describe the ledger design.
- *Checks:* `make check` passes (821).
- *Next:* one targeted Codex re-review of `a37688a..HEAD`. If it again finds material defects in these paths, the owner's option 2 (no agent flush in the chain) becomes the cheaper route; that is an owner choice for TODO, and it would not change the S3 probe's fail-closed fixes.
- **Disposition: review.**

## 2026-10-13 22:25Z: fourth targeted re-review (fix-before-use, one material finding); durable ledger saves (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-29da36fbe8d2ab87`, 22:03:07Z → 22:11:46Z, exit 0, on a detached worktree of `a4f94a8` (left clean, then removed). Range `a37688a..a4f94a8`. SHA-256: prompt `0cb3fffc071a54cc…`, output `4d14285de3696afd…`, `codex.log` `82ba459e7ba19dee…`; stored verbatim as [the review](2026-10-13-review-strengthen-flush-fixes-3.md) (`0c8128cf6f16bf25…` with the final newline added, the only difference). The prompt stated the threat model: plausible machine output and failures rank high; tampering with files only the coordinator writes ranks at most low.
  - **Disposition: fix-before-use for `a4f94a8`.** The third review's fixtures are repaired; process-restart recovery held under eight injected interruptions around the pending and outcome saves and two around resolution saves; all 19 stored S3 receipts (EXP-019, EXP-021) parse under the new grammar; EXP-019's ledger loads. One material finding (U1) and one low (U2).
- *Fixed (this commit):*
  - **U1 (high), the ledger save was atomic but not durable:** `save` now uses `compute.spark.replace_durably` (synced temporary file, atomic rename, synced directory; `sync_fd` uses `F_FULLFSYNC` on macOS, whose `fsync` leaves the drive cache unflushed). A failed sync raises and leaves the old ledger, so no flush runs after a failed pending publication. `publish_record` (audit receipts) uses the same syncs. Tests: the two syncs precede the flush command with the flag on disk; a failed sync before the command runs no flush and leaves the ledger unchanged; a failed save after the command keeps the flag on disk and the next step stops.
  - **U2 (low):** pgrep exit 0 must list a pid; load values must be finite (a 400-digit decimal was read as infinity). Tests for both.
- *Checks:* `make check` passes (823).
- *Next:* a targeted Codex re-review of `a4f94a8..HEAD` (U1–U2); then the release packet in TODO (task 8).
- **Disposition: review.**

## 2026-10-13 22:40Z: release packet in TODO (task 8) while the fifth re-review runs (Claude Code Opus 5.5, writer)

- On the owner's request (chat) the EXP-020 release packet is the first TODO item now, so the owner can answer while the targeted re-review of `a4f94a8..e5532f8` runs. The answer takes effect only after that review passes; any finding is fixed in the batch and re-reviewed first.
- The packet is the draft checked against EXP-020's Cost estimate (unchanged numbers), with: Mac disk ≈ 82 GB against 142 GiB free; the flush-path re-reviews listed; Operations per the owner's answer 1 (coordinator flushes, fail-closed checks, `resolve-flush`; block-2 serving flushes stay with the owner, one or two contacts expected); the branch effects as in EXP-020's Next.
- **Disposition: owner** (release answer) and **review** (running).

## 2026-10-13 22:50Z: fifth targeted re-review (fix-before-use, one material finding); full sync required (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-ddbf28e986632197`, 22:16:15Z → 22:21:55Z, exit 0, on a detached worktree of `e5532f8` (left clean, then removed). Range `a4f94a8..e5532f8`. SHA-256: prompt `508c9c1b0dba177a…`, output `6716ef6ed20c42fe…`, `codex.log` `58c64dea3e7ca3c4…`; stored verbatim as [the review](2026-10-13-review-strengthen-flush-fixes-4.md) (`4d25a4bf33aad10b…` with the final newline added, the only difference).
  - **Disposition: fix-before-use for `e5532f8`.** U2 repaired; the successful publication order is right (native `F_FULLFSYNC` worked on file and directory descriptors; publication failures at three stages ran no flush). One material finding (V1) and one low (V2).
- *Fixed (this commit):*
  - **V1 (high):** `sync_fd` fell back to plain `fsync` when `F_FULLFSYNC` failed, a weaker guarantee on the coordinator's Mac. Where the platform has `F_FULLFSYNC`, only it counts now: an interrupted call is retried, any other failure raises; elsewhere `fsync`. Receipts use the same function. Tests: no fallback, the retry, the platform without it, and coordinator steps where the full sync of the pending file or of its directory fails: no flush runs.
  - **V2 (low):** a failed directory sync after the rename leaves the new ledger visible. The save that clears the pending flag now puts the flag back (and saves again) when it fails, so a restart stops if that second save is published (sixth re-review: two failures in a row, the second before its rename, can leave the flag cleared); the docstring no longer claims the old content always stays. The 22:25Z entry's "a failed sync raises and leaves the old ledger" holds only for failures before the rename. Test: the clearing save's directory sync fails after its rename; the flag is back on disk and the next step stops.
- *Checks:* `make check` passes (825).
- *Next:* a targeted Codex re-review of `e5532f8..HEAD` (V1–V2); the release packet is already the first TODO item and takes effect only after the flush path passes.
- **Disposition: review** (and owner for the release answer).

## 2026-10-13 22:35Z: handoff to the next session (Claude Code Opus 5.5, writer)

- *State:* HEAD `a17b89d` plus this entry; working tree clean. `make check` passes (825).
- *Running at handoff:* the sixth targeted re-review (Codex `gpt-6.1-sol` xhigh, started ≈ 22:31Z) of `e5532f8..a17b89d`, on the detached worktree `<this session's scratchpad>/wt7`, writing to `<scratchpad>/review7/output.md` (with `prompt.md`, `codex.log`, `start.txt`, `end.txt`, `exit.txt`). Scratchpad: `/private/tmp/agent/project/session-6b5ca1cfa5c52d6d/scratchpad/`. This session writes nothing more; the next session is the sole writer, stores that review verbatim as `docs/log/2026-10-13-review-strengthen-flush-fixes-5.md` with its hashes and times, and removes `wt7`.
- *Owner items:* the EXP-020 release (first TODO item; effective only after the flush path passes review). Block-2 serving flushes: per the serving answer 1 they are the owner's, unless the owner's next-session prompt authorises the agent to run the guarded `run_spark_sft.py --spark dgx-spark-b flush --for mmlu` (56 GiB, above both serving thresholds; same guards and receipts) before a server start; any exit other than 0 or 10 then stops serving for the owner.
- *Next:* the sixth review → fixes and re-review if needed → the owner's release answer → the run batch per EXP-020's How to run.
- **Disposition: review** (running) and **owner** (release).

## 2026-10-13 22:50Z: sixth targeted re-review passes; release answer 1 in force; serving flush authorised; batch completed (Claude Code Opus 5.5, writer)

- *Start state:* HEAD `72490fb`, working tree clean; Mac free disk 144 GiB.
- *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, session `session-28bb367f0189d60d`, 22:25:19Z → 22:34:20Z, exit 0, on the detached worktree `wt7` of `a17b89d` (left clean, then removed with `git worktree remove`). Range `e5532f8..a17b89d`. SHA-256: prompt `78570bd2ccc1e53b…`, output `dfeaba12798cfe2a…`, `codex.log` `fd7ddfbbcf61426e…`; stored verbatim as [the review](2026-10-13-review-strengthen-flush-fixes-5.md) (`f82c2e51b1173be7…` with the final newline added, the only difference).
  - **Disposition: pass for `a17b89d`.** V1 repaired; V2's single-failure path restores the block. No material defect remains in the reviewed paths. Full review not due. Two low findings, fixed here without a new review (owner instruction):
  - **W1 (low, engineering):** if the save that clears the pending flag fails after its rename and the restoring save then fails before its own rename, the flag can stay cleared (two storage failures in a row). The guarantee is now stated conditionally in the ADR-0021 amendment, the 22:50Z entry above and the code comment: the flag stays only if the restoring save is published. A test case pins this residual: the step raises after the flush and launches nothing; the cleared flag is on disk.
  - **W2 (low, editorial):** the packet's 142 GiB now reads 141 GiB on 2026-10-13, as in EXP-020's Cost estimate, and 144 GiB on 2026-10-14. STATUS no longer calls the release answer open. The packet's Operations separate exit 10 (nothing done: not needed, refused, or a failure before the mutation; the coordinator waits for S3 without the owner) from a flush that may have run and is not verified (owner stop and `resolve-flush`).
- *Owner (chat, 2026-10-14 Moscow time):* the answer **1** to the EXP-020 release packet stands. The flush path has passed review, so the answer is in force (recorded in TODO).
- *Owner authorisation (chat, 2026-10-14), block-2 serving flush:* before each block-2 server start (rewriter, judge) whose memory check fails, the agent may run the guarded flush `uv run python scripts/run_spark_sft.py --spark dgx-spark-b flush --for mmlu --receipts experiments/EXP-020-s2-strengthen-wildfree-r128/results/receipts`.
  - Exit 0: continue.
  - Exit 10, nothing done: wait and check again. At most one flush per server start.
  - Any other exit stops block 2 until the owner decides.
  - During trainings and capability runs the coordinator flushes on its own (`--plan exp020`), as before. Recorded as an amendment line in the ADR-0021 addendum and in `methods/compute.md`.
- *Checks:* `make check` (below).
- *Batch B-2026-10-13 is completed:* its deliverable is the release-ready packet, and the required reviews are done (combined review; targeted re-reviews up to the sixth, which passed). The owner's release opens the run batch B-2026-10-14 "EXP-020 run" ([batch log](2026-10-14-batch-exp020-run.md)).
- **Disposition: done.**

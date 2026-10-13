# EXP-021-s2-strengthen-r128-smoke: rank-128 trainer and capability cost on the second Spark (smoke)

**Status:** done, branch pass after one repair (run 2026-10-13, code 4183d9a on the Spark; MMLU/IFEval ceiling repaired in 8f16920; deviations in Results 5). Registered 2026-10-13 (engineering smoke; AGENTS.md §6: its numbers enter no claim and no pre-registered rule applies).
**Stage / plan step:** Stage 2, B-2026-10-13 task 6 (the cost of EXP-020's registered Strengthen step); ADR-0025 R7, ADR-0021 addendum of 2026-10-13 (S7, S8)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-13 ([batch log](../../docs/log/2026-10-13-batch-strengthen-planning.md))
**Git commit of the code used:** `4183d9af838737e957ac514e265862c2549cf761`, staged on the Spark for every run. The local orchestration ran from the batch's later commits; the MMLU rerun and IFEval used the 44 GiB ceiling of `8f16920`.

Above Results, only the Status line and the git-hash line change after registration (AGENTS.md §6).

## Question
On the second Spark, how long does one optimizer step of the rank-128 Strengthen adapter take, at how many processed tokens per second and with how much memory, and how long do the ADR-0024 capability runs take on a rank-128 adapter? These numbers replace the planning arithmetic in EXP-020's cost estimate.

## What is already known
- **Rank 32 on this machine** (EXP-019, `wild_free` seeds 0–2, the same arm file): 28,200–28,213 s of training for 122 steps; 563.6–563.9 processed tokens/s; median step 232.1 s over steps 2–20 of seed 0; peak 19.42 GB allocated and 23.65–23.66 GB reserved; available host memory 34.8–39.0 GiB at minimum. NLL runs took 0.094–0.102 h in the trainer image under a 24 GiB ceiling.
- **Rank 32 capability on the first Spark** (EXP-017, 48 GB ceiling, ≈ 113 GiB available): per adapter, MMLU ≈ 1.6 h and IFEval ≈ 1.4–1.9 h. Host memory dropped by ≈ 18 GiB (NLL), ≈ 34 GiB (IFEval) and ≈ 40 GiB (MMLU) (EXP-017 monitors, batch log). On the smoke adapter (EXP-016), MMLU took 1.75× and NLL 1.14× the base's time.
- **Arithmetic for rank 128** (ADR-0025 R6): 319,815,680 adapter parameters, ≈ 3.6 GiB more training memory and adapter FLOPs ≈ 4.4% of the base forward (1.1% at rank 32). A FLOP-bound step would be ≈ 4% slower; skinny LoRA matmuls may cost more.
- **Machine state** (2026-10-13, read-only; batch log): 42.1 GiB available, one other GPU process (≈ 49 GiB), 2,661 GiB free disk.

## Hypothesis
The run consumes exactly the local accounting of `wild_free` at seed 1000 with finite losses. Its step time lies within +25% of EXP-019's rank-32 step on this machine. All capability runs fit under their ceilings.

## Design
- **Free-machine check (S3)** before each launch, persisted in `results/receipts/`; host snapshots at start and end and the 60 s monitor of every run (unchanged).
- **0. Eval image** (`run_spark_sft.py --spark dgx-spark-b build-eval-image --record`). The unchanged `eval.Dockerfile` is built on the pinned trainer image. Its id, size and freeze digest are pinned in `dgx-spark-b.yaml` before any capability run, and whether the freeze equals the first Spark's (`a64a0343…`) is recorded.
- **1. Staging.** The committed code; only `arms-wildchat`'s `wild_free` file (`--arms wild_free`, S5); the held-out items that EXP-019's cleanup removed (`stage-capability` re-uploads only missing files).
- **2. Training** (`launch --config arms-wildchat --arm wild_free --seed 1000 --tag r128smoke --stop-after 20 --lora-r 128`).
  - The frozen recipe with the trainer's rank override 128: recipe-strengthen-v1's adapter (r 128, α 64, rsLoRA, seven projections) at recipe-v1's 6 M budget and 122-step schedule. The step composition is the Strengthen arm's; only the schedule length differs.
  - `arms.account_arm` without reselection; recording `run-logging-v1`. The step-15 quarter-epoch adapter is saved; no final adapter (stopped run).
- **3. Capability** on that checkpoint (`capability --run wild-free-seed1000-r128smoke --checkpoint step-0015 --tag s15`):
  - NLL on the 1,000 pinned items, in the trainer image under the 24 GiB ceiling, as EXP-019 ran it on this machine;
  - MMLU, all 14,042 items, batch 8, in the eval image under the 32 GiB lm-eval ceiling;
  - IFEval, the first 54 items (`--limit 54`, smoke only), batch 16, same image and ceiling.
- **4. S5 cleanup** of the staged `wild_free` file and the held-out items, with digest checks and a receipt.
- **Never:** the checkpoint is not extracted or scored on the fit set, C or any test set, and none of its numbers is read as capability.

## Metric and decision rule
Engineering smoke. It passes if all hold; otherwise the failing path returns to build (no research-plan branch):
1. Eval image: built, its trainer packages unchanged (the Dockerfile's own check), id pinned.
2. Training: exit 0. `accounting.json` equals the local `wild_free-seed1000` accounting: digest `7929770f…`, packed digest `96679044…`, 3,897 packed rows, 122 accounted steps, 6,000,000 loss tokens per pass. `run.json` has `lora_r` 128, and the saved checkpoint's `adapter_config.json` has r 128, α 64 and rsLoRA. All 20 step losses and gradient norms are finite, and the step-15 checkpoint exists.
3. Capability: each run exits 0. NLL has 1,000 finite items; MMLU logs 14,042 items; IFEval logs 54 items with every instruction list.

Reported (cost, S8):
- step seconds (median over steps 2–20) and processed tokens/s, against EXP-019's rank 32 on this machine (the slowdown factor);
- peak allocated and reserved memory; minimum available host memory;
- control-token NLL;
- recording seconds;
- each capability run's wall time and minimum available host memory, and its ratio to EXP-017's rank-32 times;
- IFEval generation time per item.

**Stops:** a non-finite loss, a host-memory incident (available memory below 8 GiB in our monitor, or an OOM kill while ours runs), or two failures of one step. S3 failing for more than 24 h. 8 h of Spark time.

## Limits (stated before the run)
- One run on a shared machine, measured on one day; other users' load is recorded, not controlled.
- The schedule is the 6 M-budget one and the checkpoint is from step 15, so the IFEval answer lengths of a fully trained rank-128 adapter may differ (EXP-016: × 0.74 against base on a trained adapter).
- First-Spark comparisons cross machines.
- A pass says nothing about W, Γ1 or what a rank-128 adapter learns.

## Cost estimate
Within the batch envelope of ≤ 8 h of Spark time:
- eval-image build ≈ 0.3 h (lm-eval and IFEval dependencies from PyPI, ≈ 25 GB image, mostly shared layers);
- staging ≈ 0.1 h;
- training ≈ 20 × ≈ 0.07 h + load, evaluations and the checkpoint ≈ 1.6 h;
- NLL ≈ 0.12 h; MMLU ≈ 1.6–2.5 h; IFEval (54 items) ≈ 0.2–0.3 h;
- cleanup ≈ 0.05 h.

Total ≈ 4–5 h. Disk: the checkpoint ≈ 1.3 GB on the Spark (fetched, ≈ 1.3 GB on the Mac). Downloads: PyPI packages for the eval image only.

## How to run
```bash
R=experiments/EXP-021-s2-strengthen-r128-smoke/results/receipts
S="uv run python scripts/run_spark_sft.py --spark dgx-spark-b"
$S build-eval-image --record $R/env-build-eval.json   # pin id/size/freeze in dgx-spark-b.yaml, commit
$S stage --config arms-wildchat --arms wild_free
$S stage-capability
$S launch --config arms-wildchat --arm wild_free --seed 1000 --tag r128smoke --stop-after 20 \
   --lora-r 128 --receipts $R
$S progress --run wild-free-seed1000-r128smoke
$S fetch --run wild-free-seed1000-r128smoke --dest artifacts/EXP-021/runs/wild-free-seed1000-r128smoke --checkpoints
for what in nll mmlu; do
  $S capability --what $what --run wild-free-seed1000-r128smoke --checkpoint step-0015 --tag s15 --receipts $R
done
$S capability --what ifeval --run wild-free-seed1000-r128smoke --checkpoint step-0015 --tag s15 \
   --limit 54 --receipts $R
$S fetch --run cap-<what>-wild-free-seed1000-r128smoke-s15 --dest artifacts/EXP-021/capability/<name> --lm-eval
$S cleanup --config arms-wildchat --arms wild_free --receipts $R
```
One job runs at a time.

## Results
Engineering smoke, one run on a shared machine on one day. Every number is reported for cost only, enters no claim, and no score of the checkpoint was read. Sources: `artifacts/EXP-021/` (run records) and `results/receipts/` (S3 receipts, manifests, flushes, S5); chronology in the [batch log](../../docs/log/2026-10-13-batch-strengthen-planning.md).

**1. Eval image.** Built 07:44:14 → 07:44:49Z (35 s; the trainer's layers were cached): `sha256:f6a278f5…`, 25,045,527,693 bytes, freeze `b3d4cc49…`. The Dockerfile's own check passed (every trainer package unchanged, 29 added). The freeze differs from the first Spark's `a64a0343…`, whose text was not kept. Pinned in `dgx-spark-b.yaml` before any capability run.

**2. Training** (`wild-free-seed1000-r128smoke`, S3 passed at 64.8 GiB; 08:05:03 → 09:28:34Z, exit 0).
- *Pass criteria:* the 22 fields shared by the trainer's `accounting.json` and the local `wild_free-seed1000` accounting are equal: packed digest `96679044…`, 3,897 packed rows, 122 steps, 6,000,000 loss tokens per pass, conversations `4f3c4416…`. `run.json` has `lora_r` 128, and the step-15 `adapter_config.json` has r 128, α 64 and rsLoRA on the seven projections. All 20 losses and gradient norms are finite, and the step-15 checkpoint exists (1,279,323,952 bytes, fp32).
- *Step time:* median 236.24 s over steps 2–20; 553.65 processed tokens/s over steps 2–20 (553.69 overall; 2,608,864 tokens in 4,711.8 s). Against EXP-019's rank 32 on this machine (232.1 s, 563.6–563.9 tokens/s), that is **× 1.018** in step time; the hypothesis' +25% bound holds.
- *Memory:* peak 23.32 GB allocated and 27.04 GB reserved, against EXP-019's 19.42 and 23.65–23.66 GB (+3.9 and +3.4 GB; ADR-0025 R6 predicted ≈ 3.6 GiB). Available host memory was 64.7 GiB at the start and 35.0 GiB at the minimum (60 s monitor).
- *Recording:* 142.1 s of observer time (constituents 23.6 s, callback 43.0 s, three held-out evaluations 64.5 s, finalisation 10.9 s, set-up 0.1 s). Wall time beyond the 20 steps (load, evaluations, checkpoint, finalisation): 299 s. Control-token NLL over 64 positions in 8 rows: adapter 23.81, base 22.26.

**3. Capability** on `checkpoints/step-0015`:

| run | ceiling | wall (UTC) | seconds | items | available at start → minimum (GiB) | vs EXP-017 rank 32, first Spark |
|---|---|---|---|---|---|---|
| NLL (`…-s15-r1`), trainer image | 24 GiB | 13:13:21 → 13:19:22 | 357.7 | 1,000, all finite | 64.7 → 45.8 | × 1.14 (adapters 0.084–0.088 h) |
| MMLU (`…-s15`), eval image | 32 GiB | 13:21:38 → 13:26:02 | failed (exit 1) | — | 47.3 → 39.6 | — |
| MMLU (`…-s15-r1`), eval image | 44 GiB | 13:40:36 → 15:17:06 | 5,789.1 | 14,042 in 57 subjects | 64.7 → 26.1 | × 1.037 (adapters 1.548–1.554 h) |
| IFEval (`…-s15`, `--limit 54`), eval image | 44 GiB | 17:00:22 → 17:13:48 | 804.3 | 54, each with its instruction list | 66.8 → 34.3 | 14.9 s per item including load (EXP-017 adapters: 10.3–11.7 s over 541) |

- The first MMLU run ran out of memory under 32 GiB with 31.0 GiB allocated and 80 MiB reserved but unallocated, allocating 1,002 MiB for the fp32 LoRA output of an MLP projection on the second request batch. That tensor's size does not depend on the rank. The repair (`8f16920`): a 44 GiB MMLU/IFEval ceiling and a 56 GiB S3 threshold for those runs (ADR-0021 addendum, as amended).

**4. Memory after our jobs, page-cache flushes and S5.**
- Available memory did not return after our jobs: 64.7 GiB before training and 39.3 GiB after it, 47.3 GiB after NLL, 32.6 GiB at the failed MMLU's end, 29.7 GiB after MMLU and 36.6 GiB after IFEval.
- Three flushes restored it: the owner's (39.29 → 64.74 GiB) and two by the agent with the owner's procedure and permission (32.77 → 64.74 and 29.78 → 66.83 GiB). Each time the other user's server kept running with an unchanged restart count and health 200 (receipts `flush-*.json`).
- S5 at 17:16:40Z removed the staged `wild_free.jsonl` and the held-out NLL items, each against its digest-checked local copy (`s5-cleanup-2026-10-13.json`).

**5. Deviations.**
- Criterion 2 names the local accounting file's own `digest` (`7929770f…`). The trainer's `accounting.json` is a different record (it adds provenance and per-step rows) whose `digest` never equals it: EXP-019 seed 0 shows trainer `d878685e…` against local `10ea18e3…`. The comparison admission uses (the packed digest and every shared field) holds. This was a registration slip; the run is unaffected.
- The first NLL launch (12:03:03Z) failed S3 at 39.3 GiB and wrote its write-once receipt, so the run went under the name `…-s15-r1`. MMLU failed once and was repaired (Results 3). That is one failure, short of the stop at two.
- The checkpoint fetch (≈ 25 min for 1.28 GB) and the S3 waits are wall time on the Mac's link and the shared machine; they are not job time.

**Spark use.** About 3.4 h of our jobs: image 0.01 h, training 1.39 h, NLL 0.10 h, failed MMLU 0.07 h, MMLU 1.61 h, IFEval 0.22 h, flushes and S5 a few minutes. That is within the 8 h envelope. Elapsed time from the image build to S5 was 9.5 h.

## Conclusion
On the second Spark, the rank-128 Strengthen adapter costs × 1.018 the rank-32 step time (236 s per step at 554 processed tokens per second) and ≈ 3.9 GB more peak memory, so a 12 M-token run of ≈ 246 steps takes ≈ 16.4 h. NLL took 0.10 h on the checkpoint and MMLU 1.61 h, which needed a 44 GiB ceiling: the registered 32 GiB failed. IFEval ran at ≈ 14.9 s per item on 54 items. From each job's start to its end snapshot, available memory fell by 25.4 GiB (training), 17.5 GiB (NLL), 35.0 GiB (MMLU; 14.6 GiB for the failed attempt) and 30.2 GiB (IFEval), and it stayed there until the page cache was flushed. Every job ended below the 56 GiB S3 threshold of an MMLU or IFEval job, and every job except NLL (47.3 GiB) below the 40 GiB threshold of the others. These numbers feed EXP-020's cost estimate and say nothing about what a rank-128 adapter learns.

*Correction (2026-10-13, targeted re-review R5, [review](../../docs/log/2026-10-13-review-strengthen-planning-fixes.md)):* this paragraph first read "After every job, available memory stayed 25–35 GiB below its start until the page cache was flushed. Under the 40/56 GiB S3 thresholds, EXP-020 therefore needs a flush at most job boundaries; the owner has authorised the agent to run one." The start/end snapshots (`start.txt`, `end.txt` of each run) give the per-kind values above; NLL and the failed MMLU attempt fell by less than 25 GiB. The Results table was already consistent with the records.

## Artifacts
`artifacts/EXP-021/` (gitignored): run records, the step-15 checkpoint and capability outputs. Remote: the second Spark's work directory (0700); private text removed by S5.

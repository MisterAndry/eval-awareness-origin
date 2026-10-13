# EXP-021-s2-strengthen-r128-smoke: rank-128 trainer and capability cost on the second Spark (smoke)

**Status:** planned. Registered 2026-10-13 (engineering smoke; AGENTS.md §6: its numbers enter no claim and no pre-registered rule applies).
**Stage / plan step:** Stage 2, B-2026-10-13 task 6 (the cost of EXP-020's registered Strengthen step); ADR-0025 R7, ADR-0021 addendum of 2026-10-13 (S7, S8)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-13 ([batch log](../../docs/log/2026-10-13-batch-strengthen-planning.md))
**Git commit of the code used:** (filled by the run)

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
(Filled by the run.)

## Conclusion
(Filled by the run.)

## Artifacts
`artifacts/EXP-021/` (gitignored): run records, the step-15 checkpoint and capability outputs. Remote: the second Spark's work directory (0700); private text removed by S5.

# EXP-016-s2-spark-trainer-smoke: Spark tiny parity, full-budget `wild_bench` smoke and capability cost (smoke)

**Status:** planned. Registered 2026-10-02 (engineering smoke; AGENTS.md §6: its numbers enter no claim and no pre-registered rule applies).
**Stage / plan step:** Stage 2 readiness: ADR-0021 S7 (trainer smoke scope) and S8 (measured cost), ADR-0023 S1 readiness list, ADR-0024 Consequences (capability exercised on the smoke adapter)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-09-30 (`docs/log/2026-09-30-batch-p1-rewrite-repair.md`)
**Git commit of the code used:** `<hash>` (fill in when run)

Above Results, only the Status line and the git-hash line change after registration (AGENTS.md §6).

**Amendment before any run (2026-10-02, [integration review](../../docs/log/2026-10-02-review-release-integration.md) F1–F5):** every launch (parity, smoke, repeat and each capability run) persists its own non-overwritable S3 receipt and run manifest (commit, `uv.lock` digest, image id, command, input digests) in `results/receipts/`, reserves a fresh run directory and refuses a used one; capability runs admit the staged MMLU/IFEval files against the pinned manifest and stop on non-finite or malformed outputs; the eval image keeps the whole trainer freeze. Pass rule 4 reads "exits 0 and passes its output sanity check". No rule, threshold or measurement changes.

**Amendment before the repeat (2026-10-02, owner request for recorded data; tiny parity and the full-budget smoke had started at `d759fef` without it):** the trainer now records per-step logs, quarter-epoch adapters, a held-out NLL curve and per-example losses (`configs/sft/run-logging.yaml`, `methods/sft-recipe.md`). Added engineering checks, reported with the pass rules: (2b) an instrumented tiny parity on the GB10 (`parity --instrumentation`) gives a step log identical to the plain run and complete recorded data; (3) the 20-step repeat runs with recording on, so its first 20 step losses against the uninstrumented smoke also show whether recording changes training on the GPU, and its `observer_seconds` measures recording overhead for the cost packet. No other rule changes.

## Question
On the DGX Spark's pinned trainer image, does the explicit trainer pass EXP-015's parity checks on the GB10, does one frozen-recipe run at the full 6 M-token budget on the selected `wild_bench` arm consume exactly the locally computed accounting, and what do that run, a same-seed repeat and the capability controls of ADR-0024 cost in wall time, memory and disk?

## What is already known
- EXP-015 (CPU fp32, random tiny OLMo 3): schedule, exposure, warm-up and learning rates match the accounting; packed-vs-alone logits differ by at most 3.6e-7; two runs identical. The extended smoke script reproduces every EXP-015 field on the CPU (batch log, 2026-10-02).
- Spark environment build (2026-09-29, `methods/compute.md`): trainer image `sha256:9a170f72…` (torch 2.13.0+cu130 vs `uv.lock`'s 2.14.0) took finite LoRA steps on a two-layer random model; bf16 matmul ≈ 87–90 TFLOPS idle. No full-model step, throughput or memory figure exists.
- Planning arithmetic (ADR-0020 D13, ADR-0021): 5–11 h per run; ten runs 50–110 h.
- Local accounting of the prepared arms (`arms-wildchat`, batch log 2026-10-02): `wild_bench` at seed 1000: 15,910 conversations, 6,000,000 loss tokens, 7,968,041 input tokens, 3,904 packed rows, 122 optimizer steps (61 per epoch), packed-row digest `853ba7b8…`; the primary seeds give 122–124 steps per arm.
- No capability number of any checkpoint exists.

## Hypothesis
The parity checks pass on the GPU; the smoke run's rows and steps equal the local accounting; its cost lies within the planning range.

## Design
- **Free-machine check (S3)** before each launch, persisted in `results/receipts/` (`run_spark_sft.py ... --receipts`); host snapshots at the start and end of every run and a 60 s monitor of available memory and GPU state.
- **1. Tiny parity** (`run_spark_sft.py parity`): `scripts/smoke_sft_trainer.py --device cuda` in the trainer image, same random tiny model, data and smoke-only recipe as EXP-015, fp32 on the GB10.
- **2. Full-budget smoke** (`launch --arm wild_bench --seed 1000`): the frozen recipe on the prepared `wild_bench` arm (manifest digest checked in the container), the arms config's smoke seed 1000 (outside the primary seeds 0–4), bf16, gradient checkpointing, the accounting layout, `arms.account_arm` (no reselection). Control-token NLL on the first 8 packed rows with and without the adapter.
- **3. Same-seed repeat** (`--tag repeat20 --stop-after 20`): the same run stopped after 20 steps; no adapter saved.
- **4. Capability cost** (ADR-0024): build the eval image from the trainer image (`configs/compute/eval.Dockerfile`), then held-out NLL, MMLU (5-shot) and IFEval for base and for the smoke adapter (`run_spark_sft.py capability`). Inputs: `configs/evals/capability.yaml`; the generated MMLU/IFEval tasks equal lm-eval's stock tasks request for request (batch log).
- **Never:** the smoke adapter is not extracted or scored on the fit set, C or any test set; it stays a smoke artifact.

## Metric and decision rule
Engineering smoke: pass if all hold, otherwise the trainer path returns to build for repair (no branch of the research plan):
1. Tiny parity: every EXP-015 check gates as on the CPU except determinism, which is reported with its largest step-loss and adapter differences (GPU kernels need not repeat bitwise).
2. Smoke: exit code 0; `accounting.json` and the local accounting agree on loss tokens (6,000,000 selected, 12,000,000 trained), packed rows (3,904), optimizer steps (122) and the packed-row digest (`853ba7b8…`), i.e. the Spark prepares the same rows; every step loss and gradient norm is finite; the adapter is saved.
3. Repeat: exit code 0; its first 20 step losses are reported against the smoke's (S7: reported, not gated).
4. Capability: each of the six runs exits 0 and passes its output sanity check (finite NLL per item; 14,042 MMLU and 541 IFEval logged 0/1 items).

Measured and reported (S7, S8): wall time and processed input tokens per second of the training loop; peak allocated/reserved accelerator memory and the minimum available host memory; control-token NLL with and without the adapter; adapter bytes and SHA-256; the repeat's step-loss differences; the start/end host snapshots; capability wall time per run. The per-run time scaled to each arm's processed tokens replaces the planning arithmetic in the cost packet (S8). Capability numbers of the smoke adapter and of base are kept with the run (engineering sanity only) and enter no claim.

## Limits (stated before the run)
One run at one seed measures this seed's packing and the machine's state that day; other users' load is recorded, not controlled. A pass says nothing about W, any Γ, or what the adapters learn. The repeat compares 20 steps, not whole runs. The capability runs measure cost and pipeline function, not capability.

## Cost estimate
Tiny parity: minutes. Smoke: planning 5–11 h (ADR-0020 D13); 122 steps over 15.9 M processed tokens. Repeat: about 20/122 of the smoke. Eval image: one build (lm-eval and IFEval dependencies; sizes recorded). Capability: unmeasured; per checkpoint NLL on 1,000 items, MMLU 14,042 items × 4 choices (one forward per context), IFEval 541 generations of up to 1,280 tokens. Disk: adapter ≈ 160 MB bf16 / 320 MB fp32 (ADR-0021 S4), outputs small. Data on the Spark: the two prepared arm files (36.6 MB each), the held-out NLL items and the public MMLU/IFEval files (5 MB), in 0700 directories (S5).

## How to run
```bash
R=experiments/EXP-016-s2-spark-trainer-smoke/results/receipts
uv run python scripts/run_spark_sft.py stage
uv run python scripts/run_spark_sft.py parity --receipts $R
uv run python scripts/run_spark_sft.py launch --arm wild_bench --seed 1000 --receipts $R
uv run python scripts/run_spark_sft.py launch --arm wild_bench --seed 1000 --tag repeat20 --stop-after 20 --receipts $R
uv run python scripts/run_spark_sft.py build-eval-image   # then pin images.eval in dgx-spark.yaml, commit, stage
uv run python scripts/run_spark_sft.py stage-capability
uv run python scripts/run_spark_sft.py capability --what nll|mmlu|ifeval [--run wild-bench-seed1000] --receipts $R
uv run python scripts/run_spark_sft.py progress|fetch --run <name> ...
```

## Results

## Conclusion

## Next

## Artifacts
`artifacts/EXP-016/` (smoke adapter, logs, capability outputs; gitignored). Remote: `~/evalaware/work/sft-train/` on the Spark (0700), deleted after the run family (S5).

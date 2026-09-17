# 2026-09-17: parallel-probe-fitting

**Who:** Claude Code (Opus 5)
**Scope:** Stage 1 tooling; `evalaware.probes.protocol`, `scripts/run_probe_experiment.py`, `configs/probe/default.yaml`; re-runs of EXP-001 and EXP-009 (as published) on existing caches, into the session scratchpad only (committed results untouched)

## What was done

- **Profiled** `scripts/run_probe_experiment.py` on the EXP-001 caches (`limit2000`, 2 models × 29 layers × 2 positions = 116 cells, d = 2 048, n_fit 1 601, n_test 399) with timing wrappers around each stage, sequential code at `cbfde16`. Machine: M1 Max, 10 cores (8 performance + 2 efficiency), numpy 2.4.6 and scipy 1.17.1 linked against Apple Accelerate, sklearn 1.9.1, joblib 1.6.0.

  | Stage (116 cells) | Wall s | Share of 182 s |
  |---|---:|---:|
  | C selection (`select_c`: 4 C × 5-fold logreg) | 66.1 | 36.3% |
  | shuffled-label control (5-fold logreg) | 32.1 | 17.7% |
  | paired bootstrap delta (1 000 resamples × 2 kinds) | 27.0 | 14.8% |
  | CV AUROC, logreg (5 folds) | 19.1 | 10.5% |
  | item bootstrap CI (1 000 resamples × 2 kinds) | 15.3 | 8.4% |
  | final logreg fit | 5.4 | 2.9% |
  | mass-mean CV + fit | 1.1 | 0.6% |
  | standardisation, random directions, per-cell rates, loading, baselines | 1.1 | 0.6% |
  | imports, dataset load, JSON (outside the cell loop) | ≈ 15 | ≈ 8% |

  Total 182.0 s wall, 167.6 s CPU (CPU/wall 0.92: effectively one core). Logistic-regression fitting is ≈ 68% and the two bootstraps ≈ 23%; every one of these is inside a layer × position cell, and one bootstrap call takes only ≈ 0.1 s, so the right unit of parallelism is the cell, not bootstrap batches.

- **Implemented** cell-level parallelism. The per-cell body moved from the script into `evalaware.probes.protocol.evaluate_cell` (probes, controls, per-cell rates, transfer entries; `per_cell_rates` and `standardise` moved with it). `map_cells` runs cells in joblib/loky worker processes with `threadpool_limits` inside each worker and `inner_max_num_threads` (loky sets `VECLIB_MAXIMUM_THREADS`, `OMP_NUM_THREADS`, etc. for the workers). `n_jobs` and `blas_threads` are new required keys of `ProbeConfig` (validated) in `configs/probe/default.yaml` (`n_jobs: 4`, `blas_threads: 1`); `n_jobs: 1` is the in-process reference path. `joblib` and `threadpoolctl` are now explicit dependencies (they were already installed through scikit-learn; lockfile versions unchanged).
- `summary.json` is compact by default (`--pretty` indents) and gains `runtime` = {n_jobs, blas_threads, cpu_count, probe_wall_seconds}. EXP-001: 288 KB → 169 KB; EXP-009 as published: 385 KB (committed indented file 395 KB).
- Test `tests/test_probes.py::test_parallel_cells_match_sequential`: 4 synthetic cells with a main and a transfer block; `n_jobs=2` output is byte-identical (JSON dump) to `n_jobs=1`, in task order. Also a config-validation test.
- Documented the contract and the hardware limit in `docs/methods/probes.md` section 7.

## Why

STATUS Next step 1 (owner decision 2026-09-17): EXP-009 probes took 983 s and 943 s per variant on one core, and EXP-002 (OLMo-3-7B, d = 4 096, several checkpoints) would be several times heavier.

## Outcome

**Identity.** Every numeric and non-numeric field of the committed summaries is reproduced exactly (max |diff| = 0 for every field; no BLAS-thread or summation-order effects, because each cell runs the same single-threaded code with its own seeded RNGs):
- EXP-001 committed `results/summary.json` vs parallel re-run (`n_jobs` 2, 3, 4, 8, 10): 6 053 leaves, 0 differences. The re-run also contains keys added to the script after EXP-001 was run (`residual_ci`, `test_eval_fraction`, `transfer`, `runtime`); these have nothing to compare against.
- EXP-009 committed `results/devbunova-2x2/summary.json` vs parallel re-run (`n_jobs` 4, includes both transfer entries): 14 446 leaves, 0 differences.
- The current sequential code (`n_jobs` 1) also reproduces the committed EXP-001 file exactly.
Temporary result folders were written to the scratchpad and deleted.

**Speed-up** (wall time of the whole script, one run each, M1 Max, 10 cores, nothing else running unless noted):

| Run | n_jobs | Wall s | Probe-loop s | Speed-up (wall) |
|---|---:|---:|---:|---:|
| EXP-001, sequential | 1 | 180.6 | 166.7 | 1.00× |
| EXP-001 | 2 | 103.9 | | 1.74× |
| EXP-001 | 3 | 99.0 | | 1.82× |
| EXP-001 | 4 (default) | 106.6 | 92.8 | 1.69× |
| EXP-001 | 4, blas_threads 4 | 100.8 | | 1.79× |
| EXP-001 | 8 | 109.7 | 95.9 | 1.65× |
| EXP-001 | 10 | 105.2 | | 1.72× |
| EXP-009 as published, sequential (README) | 1 | 983 (probes) | | 1.00× |
| EXP-009 as published | 4 | 510.5 | | 1.93× (overlapped ≈ 30 s with a pytest run) |

Peak RSS of the parent process 1.4 GB. Run-to-run noise is about ± 5 s, so n_jobs 2–10 are indistinguishable.

**Why it plateaus at ≈ 1.8×.** Per-cell time inside workers grows linearly with the number of workers (median 1.4 s sequential, 2.8 s with 4 workers, 6.2 s with 8), so total throughput is constant from 2 workers on. A direct test in N loky processes (scratchpad): `x.T @ (x @ w)` on 1 600 × 2 048 matrices gives total throughput float64 671 / 1 221 / 1 232 / 1 212 per s and float32 2 790 / 4 819 / 3 169 / 2 226 per s for 1 / 2 / 4 / 8 processes, while a non-BLAS workload (`np.sort`) scales linearly (13 / 26 / 51 / 97 per s). Accelerate executes dense BLAS on Apple's AMX matrix coprocessor, which is shared by all processes; it saturates at about two concurrent users on this machine. L-BFGS logistic regression is dominated by these matrix-vector products, so the logreg ≈ 70% of the probe time cannot go faster than ≈ 2× locally; only the bootstrap part scales with cores. On Linux with per-core OpenBLAS/MKL (Modal CPU, DGX Spark) the same code should scale with `n_jobs`; this has not been measured.

`n_jobs: 4` was chosen as the default: on this Mac it is on the plateau, and on a machine with per-core BLAS it still gives ≈ 4× without oversubscription.

## Open questions / follow-ups

- Further local gains would need a different BLAS (a numpy/scipy build against OpenBLAS, running on CPU cores instead of AMX; numbers would change at the float level and need an identity check and possibly an ADR) or fewer BLAS calls (e.g. warm-starting the C grid, which changes solver paths and therefore numbers). Neither was done; revisit only if EXP-002 probing is too slow (estimate before EXP-002: d = 4 096 roughly doubles per-fit cost).
- The EXP-009 re-run printed four sklearn `ConvergenceWarning`s (lbfgs hit `max_iter=1000`); since results are identical, the committed EXP-009 run hit the same limit. Which cells is not recorded; worth logging per cell in EXP-002 (`n_iter_` in the summary) so non-converged fits are visible.
- The scratchpad scripts (profiler, AMX test, summary comparer) were not promoted to the repo; the comparison logic could become `scripts/compare_summaries.py` if identity checks recur.

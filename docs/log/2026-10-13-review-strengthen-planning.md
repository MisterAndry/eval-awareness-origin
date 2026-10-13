# Review: B-2026-10-13 strengthen planning

## Who

Codex, GPT-6 family, high-effort reasoning; fresh independent reviewer. Cross-family review of work authored by Claude Code Opus 5.5. Date: 2026-10-13.

## Gate

Combined pre-registration/design and numerical-integration review before consequential use of EXP-020. EXP-021’s registration and build path are covered; its unfinished results and EXP-020’s cost estimate are excluded, as instructed.

## Coverage

Exact range: `c90120ea935b5384ad530dc81803d799b810f2ae..91eda7da8cd84d4a12ecdb74163dc1644917d9fb`.

The 14 commits, in order: `1ac428e`, `750c6da`, `9fd31ab`, `505979c`, `4183d9a`, `50012cc`, `3af3e6e`, `e885b28`, `9e30459`, `2718fd1`, `3ac1f93`, `d200153`, `534fe9d`, `91eda7d`.

Read the requested policy, STATUS, batch log, owner items, research-plan sections, ADR-0016/0017/0018/0020/0021/0023/0024/0025, method documents, literature source 41, REGISTRY, and experiment records. Inspected the changed configurations, scripts, package implementations and tests, plus the existing capability-admission, trainer and exact-budget contracts.

Executed:

- Offline test suite: **737 passed, 30 skipped, 1 deselected**; the `.env` test was explicitly deselected.
- Targeted tests with live-data path overrides: **129 passed** across `test_sft_coordinator.py`, `test_sft_arms.py`, and `test_stage2.py`.
- Both planning scripts with outputs under SCRATCH; byte comparisons against committed JSON.
- EXP-017 primary-decision reproduction from digest-verified saved arrays, EXP-017 identity verification, planning-rule comparisons and synthetic integration fixtures.
- Git range/diff checks. Tracked worktree clean on entry and exit.

Confirmed `evalaware.__file__` points into REPO’s `src`. No network, SSH, `.env` contents, research-model weights, extraction or research training/inference were used. The filesystem exception is recorded under Limits.

## Verification

- **Recipe:** rank 128 and the 12 M per-pass budget are the only experimental recipe-value changes; α 64, LR `1e-4`, two epochs and the other settings remain frozen. This respects ADR-0018’s exact-token contract and explicitly bundles rank, data and optimization exposure. Fixed α/LR is a defensible rank-stable convention on the argument stated; it does not guarantee identical finite-rank updates or increased W.
- **Census:** reproduced byte for byte: **81,015** eligible originals in the bulk window; **33,000** sent; last rank **35,320**; **48,015** remaining. Acceptance **20,887/33,000 = .632939**, one-sided lower bound **.628551**. After one special-token and 51 over-length exclusions: **20,835** eligible pairs; loss-token mean **375.550**, SD **275.587**, maximum **1,956**.
- **Sizing:** seed-0 bootstrap reproduced mean **31,940.951**, SD **130.512**, 99.9% quantile **32,335**, maximum **32,487**. Required union **36,431** eligible pairs; block-2 requirement **15,596**, accepted target **15,635**, calculated originals **24,875**, rounded to **25,000**. Seed-1 selector simulation filled exactly in **200/200** unions.
- **Overlap:** the committed plug-in estimate is **.872249**. Selection is not constrained to contain EXP-017’s selection; actual overlap remains unknown until block 2 exists.
- **Preflight:** reproduced byte for byte. Item SE **.005450146**; EXP-017 seed SD **.003948702**, upper bound **.007657561**; EXP-019 SD **.007149071**. Independent replicate checks matched `stage2_decision` in **2,000/2,000** cases.
- **EXP-017 compatibility:** primary decisions reproduced exactly: Γ1 **−.028907600**, interval **[−.041792595, −.016022604]**, bounded; Γ2 **−.070022364**, **[−.086365899, −.053678830]**, moves. Branch remains **B-strengthen**. At m = 1, Γ1 remains bounded: 95% **[−.040167174, −.017648025]**, 90% **[−.038350866, −.019464333]**.
- **Identity:** `arms.verify_identity` passed unchanged for EXP-017: **20,887** candidates, **15,910** selected pairs, **6,000,000** loss tokens, selection digest `7387f73a…`.
- The displayed prior-evidence numbers agree with the stored EXP-014/017/018/019 records. D9’s sign, two-sided rule, m = 1, margins, capability routing and `B-next-rung` mapping are consistent with the governing decisions.
- The second-Spark configuration implements trainer-image NLL, eval-image MMLU/IFEval, allocator ceilings **24/32 GiB**, and serving thresholds **49/55 GiB**. These are launch safeguards, not guarantees of total host-memory consumption.
- The acceptance stop is a reasonable yield-drift alarm. Matching acceptance and passing D8 cannot establish unchanged precision on another driver. Precision transport remains conditional, as the pre-registration acknowledges.

## Findings

1. **High — engineering — capability admission uses the wrong training version.**
   Evidence: `scripts/coordinate_exp019.py:169` replaces the training commit with the evaluation commit; `src/evalaware/sft/coordinator.py:400` then passes that evaluation commit into recursive training admission. With distinct valid training/evaluation versions, adapter capability admission rejects the already admitted training. The scratch fixture reproduced this mismatch.
   **Required fix:** carry both versions separately, or use the previously admitted training identity. Add an adapter-capability admission test with different training and evaluation commits; the existing distinct-version test exercises only launch.

2. **High — engineering — coordinator outputs do not meet the primary runner’s path contract.**
   Evidence: `src/evalaware/sft/coordinator.py:339`, `scripts/coordinate_exp019.py:122`, and `configs/probe/stage2-strengthen.yaml:12`. The coordinator fetches `EXP-020/runs/wild-free-seed0/result/adapter`; the runner and README require `EXP-020/runs/wild_free-seed0/result/adapter`. Retried capabilities are also fetched to attempt-specific directories, whereas `decide_stage2` reads canonical directories (`src/evalaware/probes/stage2.py:814`).
   **Required fix:** define an explicit mapping from admitted attempts to primary-input locations, including retries and their provenance records. Test a coordinator-to-runner handoff without models.

3. **Medium — engineering — coordinator admits missing lm-eval samples.**
   Evidence: `src/evalaware/sft/coordinator.py:416` returns after provenance/command admission for MMLU and IFEval, without sample-coverage validation. A synthetic base MMLU run with valid manifest, argv and exit code, but an empty sample directory, was admitted with `outputs: {}`. Final reporting would reject it later.
   **Required fix:** validate complete sample coverage, metric values and IFEval instruction counts before marking the job admitted. Add missing/partial-sample cases for both measures.

4. **Medium — engineering — the smoke checkpoint option accepts a primary training run.**
   Evidence: `scripts/run_spark_sft.py:440` checks only the checkpoint name and presence of `--run`. A mocked invocation using `wild-free-seed0`, `step-0015` and the `exp020` tag reached `start_run` successfully. Downstream admission correctly rejects the checkpoint mount, so this does not silently produce an admitted primary result.
   **Required fix:** enforce smoke provenance before launch, using the source run’s seed/config identity. Test refusal for primary runs and acceptance for the registered smoke.

5. **Low — engineering — automated fetch omits registered exploratory artifacts.**
   Evidence: `scripts/coordinate_exp019.py:76` and `:118`; EXP-020 README `:62` and `:195`. Coordinator fetching omits `constituents.npz`, `row_examples.json` and quarter-epoch checkpoints, although these are registered local outputs.
   **Required fix:** make EXP-020’s fetch list include these artifacts and `--checkpoints`, preserving EXP-019’s existing behavior.

6. **Low — editorial — machine-state chronology and STATUS conflict.**
   Evidence: `docs/TODO-for-human.md:7–8` places a subsequent cache-flush check at approximately 08:00Z after a 10:20Z reading; `docs/STATUS.md:14` says no project job runs while its Next section records the smoke running.
   **Required fix:** reconcile timestamps and update STATUS. Describe the measured memory increase without treating the underlying allocation mechanism as established.

## Limits

The Kalajdzievski PDF was unavailable in the permitted local material; its primary-source claims were not independently verified. No live Spark behavior, rank-128 smoke results, cost arithmetic, block-2 outputs or new base-readout refit was checked.

The supplied symlinks were nested at `data/data` and `artifacts/artifacts`, rather than replacing the outer directories. Initial script attempts therefore failed on missing inputs; read-only environment overrides subsequently reached the live directories. The initial census attempt’s `Pilot.path()` helper created empty directories under REPO’s `data/processed/sft-rewrite/wildchat-1m/bulk/`. This violated the no-write constraint. No files or live data changed; those empty directories were left intact because deletion was prohibited.

## Outcome

The statistical design and reproduced numerical planning are consistent with the registered ladder. The integrated execution path needs the fixes above before use, followed by targeted re-review.

**No substantive objection to owner decisions 1–4:** one arm/contrast, five seeds, doubled budget from new data, and one machine. They are faithfully recorded as owner choices. Serving approval, completed smoke/cost review, independent data validation and measured-run release remain separate prerequisites.

Full review: not due (unchanged endpoint and registered Stage 2 ladder; this record completes the requested combined gate).

**Disposition: fix-before-use for `91eda7da8cd84d4a12ecdb74163dc1644917d9fb`**

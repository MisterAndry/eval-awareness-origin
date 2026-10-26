**Who.**

Codex, fresh independent reviewer, cross-family relative to author Claude Code Opus 5.5. Review date: 2026-10-26. Personal project context was not used as evidence.

**Gate.**

Second targeted re-check of B-2026-10-24 task 3: the pre-launch machine-comparability procedure and EXP-022’s Status chronology, following the first re-check’s fix-before-use disposition.

Both previous findings are repaired. A new inconsistency in the owner-release record requires correction before use.

**Coverage.**

Exact range: `d372bdd43cc13d991edbd732909291f8ec9ddaf8..ec861f6c25bbf79d8d1d544850e5ebbc5aca9055` (one commit). REPO was clean initially and finally; HEAD remained unchanged.

Examined all nine changed files: the package functions, both scripts, added tests, EXP-022 README, TODO, STATUS, batch-log addition and stored first re-check. Read AGENTS.md §§5–6, the relevant research-plan stage, REGISTRY, batch authorization and supporting snapshot/parser and `SparkAccess` code.

This was a targeted pre-registration/operational review. Previously accepted scientific design, numerical reproductions, data validation, companion outputs, execution-version reconstruction and cost calculations were not repeated.

**Independent verification: with observations.**

Python resolved `evalaware.__file__` into REPO’s `src`. All computations used the prescribed environment overrides and offline settings, with dotenv loading disabled.

1. **Historical reference and local script.** The reference comprises **23 attempts: five training and eighteen capability attempts**. All agree on:

   | Field | Value |
   |---|---|
   | Driver | `610.57.04` |
   | DGX OS | `7.2.3` |
   | Kernel | `6.17.0-1032-nvidia` |

   The reference image set equals the currently configured trainer and eval pins:

   - `sha256:e12229e8661e367e74d77bd7ad50757f66805180e54efa43b5f2eef5084ce237`
   - `sha256:f6a278f5a4f3e6f9ce775410b5ca4a7aad0f28d190cd726b89c5e904cdc986ed`

   Executed the local comparison script’s command-line entry path with `--attempt` for every saved attempt: **23/23 passed**, without differences. A synthetic matching `--machine` receipt under SCRATCH also passed and wrote its comparison there. Reusing the output path raised `FileExistsError`, preserving the original receipt.

   Synthetic driver, OS and kernel drift each produced exit **1** with the corresponding difference. A missing eval image produced exit **1**, reporting `image_eval: not on the machine`.

2. **Failure cases.** An independent scratch verification rejected **34 negative cases**, covering missing, empty and redacted machine fields; changed versions; absent, redacted or incorrect observed images; changed pins and reference images no longer pinned; unreadable snapshot replies; absent or disagreeing references; missing reference files; fetched-attempt drift or unknown images; and unsafe image-ID interpolation.

   Invalid inputs raise rather than produce a passing comparison. Image absence is retained as an empty observation and rejected by the comparison.

3. **Remote safety and receipt contents.** Source inspection confirms that `machine_script` uses the existing read-only snapshot plus `docker image inspect`. It contains no filesystem mutation, image pull/build or process-control operation. Process queries emit aggregate counts, not identities or PIDs. Image IDs require a full lowercase SHA-256 identifier before interpolation; role names are also checked.

   The new command calls `SparkAccess.run(...).check()` once, without `read` or its replacement-reading behavior (`scripts/run_spark_sft.py:437`). `machine_reading` retains only driver, DGX OS, kernel and requested image IDs; the wrapper adds timestamp and configuration name. Other snapshot fields are discarded (`src/evalaware/sft/spark_run.py:633`).

   The generated shell passed Bash and zsh syntax checks. It was not executed remotely.

4. **Procedure and tests.** README Design and How to run step 3 prescribe a fresh machine receipt, comparison with every reference attempt, and write-once `experiments/$E/results/receipts/comparability.json` before training. Step 4 prescribes the same local comparison for each fetched attempt, with a separate receipt. TODO step 2 describes the same sequence.

   **Five focused tests passed**: all four added machine tests and the shared snapshot/parser test. These cover plausible incorrect passes, including field drift, reference disagreement, absent eval image, changed image pins, fetched OS drift and unsafe interpolation. The independent CLI checks additionally exercised the actual script entry path and write-once behavior. Range whitespace checks passed.

**Findings, ranked.**

1. **Medium — authorization/record consistency: the release item is marked answered while the handoff still requires the owner’s answer.**

   Evidence: this commit changes `docs/TODO-for-human.md:5` from unchecked to checked and fills release option **1** at `docs/TODO-for-human.md:31`. However, `docs/STATUS.md:24` still says “then the owner’s answer,” and `docs/log/2026-10-24-batch-stage3-design.md:409` likewise identifies that answer as the next step after review.

   No dated adoption of a new training release appears in the changed batch entry. The earlier documented authorization explicitly retained “no Spark” and “no training” (`docs/log/2026-10-24-batch-stage3-design.md:204`) and required a separate release (`:210`).

   This does not establish that the owner withheld approval. It establishes contradictory launch instructions: a worker could interpret the checked option as authorization for training and renewed flush permission once review passes, while the handoff requires another owner decision.

   **Required fix:** reconcile the records before launch. If the owner supplied a new, conditional release, record its provenance, scope and review condition in the batch log and update STATUS accordingly. Otherwise restore the release item to pending and remove the entered answer. Preserve the distinct, already accepted design choice.

**Answers to questions 1–3.**

1. **Finding 1:** repaired. The procedure provides a concrete read-only pre-launch reading, compares it with all 23 reference attempts, and prescribes the required receipt before training. Failure cases reject comparison; the command uses a single `run` reading, filters process information from its receipt, and supplies the corresponding post-fetch comparison. Documentation agrees on this sequence. Local script checks and focused tests pass.

2. **Finding 2:** repaired. `experiments/EXP-022-s3-wildbench-r128/README.md:3` no longer anticipates a successful re-check. The Status edit falls within AGENTS.md §6’s explicit exception. The operational repair is documented and reviewed before use; no scientific rule or frozen Result changed.

3. **New defects/prerequisites:** reconcile the release-state inconsistency above. No further defect was identified in the changed machine-comparison implementation. Actual current-machine evidence and the launch receipts remain launch-time prerequisites; synthetic checks do not satisfy them.

**Limits.**

No repository or author-checkout files were written, staged, committed or deleted. Outputs stayed under SCRATCH. No `.env` file, SSH, model service, model-weight loading, extraction, inference, training, dataset-item inspection, benchmark decryption or network access was used.

Current Spark state was not observed. Remote-command integration was inspected, not executed. Owner chat outside the repository was unavailable, so the release finding concerns the contradictory recorded state, not an assertion about an unseen conversation.

**Outcome.**

The two previously identified risks pass this re-check. Reconcile the owner-release record before use; preserve the unchanged scientific registration and previously verified outputs. This finding does not require repeating the accepted numerical or scientific review.

**Disposition: fix-before-use for `ec861f6c25bbf79d8d1d544850e5ebbc5aca9055`**
Full review: not due (the Stage 2→3 full review is complete; this targeted re-check introduces no new scientific trigger)

# 2026-10-31: EXP-022 registered measurement and report

**Who:** Codex (GPT-6), run writer; the fresh OpenAI result review is a separate gate.
**Scope:** B-2026-10-26, EXP-022 How to run steps 7–9 after the complete Spark chain and S5. Authority, resource limits and stops remain in the [batch log](2026-10-26-batch-exp022-run.md).

## Pre-scoring record

- The Question, metric, rule, registered Next, known evidence and Limits are frozen in [EXP-022](../../experiments/EXP-022-s3-wildbench-r128/README.md). Its reviewed pre-registration and ADR-0026 remain unchanged; ADR-0027 changes only agent/reviewer workflow. No new `wild_bench` W has been read or computed before this record.
- All five training and eighteen capability jobs are fetched/admitted at their first attempts. Every one of the twenty-three fetched attempts passes the registered machine-comparability check against EXP-020's twenty-three reference attempts. No recorded failure, retry, memory stop, unresolved flush or pending termination. Coordinator reports `all jobs admitted`, exit 4.
- Training/evaluation version remains `447cb70221fc6776a64fea95a0c41f5b83800227`, as committed in EXP-022's two version files. The local analysis code, scripts, configurations and tests have no changes since the accepted pre-registration re-check head `ec861f6c25bbf79d8d1d544850e5ebbc5aca9055`.
- Actual adapter hashes match the forty raw/chat adapter cache sidecars; base raw/chat cache files and primary readout keys exist on both datasets. The legacy base-fit sidecar lacks an identity object, as recorded in the batch's score-free readiness check; the registered exact numerical reproduction remains mandatory.
- S5 completed at 02:58:45Z after local-copy/digest verification: only the staged `wild_bench` arm and held-out NLL file were removed. Receipt: `results/receipts/s5-cleanup-2026-10-31.json`. Final and quarter-epoch adapters, fetched outputs, caches and all immutable earlier results remain untouched.
- The completed coordinator loop and its own caffeinate are stopped. Independent whole-batch caffeinate PID 71617 remains active for analysis/review. The event observer's full-chain signal interrupted active clock waiting after 3,920 seconds without manual input; no post-final resumption is claimed.
- Commit this preflight and the final receipts before scoring. Record the exact launch hash outside the repository and in the runner's write-once `results/primary/started.json`. The primary runner must reproduce EXP-014's base, EXP-020's base and its reused arm before reading the new arm. Any difference stops without a branch; never overwrite a partial or existing result.

## Execution and artifacts

Pending. Each registered phase will record its exact launch commit, checks, immutable outputs and outcome here after completion. Numerical results belong in EXP-022's JSONs and final README, rather than duplicated in the batch snapshot.

## Outcome

Not scored. Independent result review, Results/Conclusion/Next and the registered next-gate owner packet remain pending. No next experiment is authorised.

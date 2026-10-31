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

### Primary measurement, 03:02–03:08Z

- Launch commit `25ef64cb6fadbcdaaa5ba4e412b8453811698709`, recorded before scoring in the session scratchpad and in `results/primary/started.json`. Ran the registered `run_stage2.py --experiment EXP-022-s3-wildbench-r128` unchanged; exit 0.
- `reproduction.json` passes with no differences, including the stored EXP-020 base arrays; the runner first checks EXP-014's base. `reused.json` passes with no differences for all five EXP-020 `wild_free` checkpoints, before the new arm is read.
- The sole primary outcome is negative *moves* under the frozen rule. Canonical estimates, intervals, seed uncertainty, omissions, fixed readout, controls and per-seed W are in `results/primary/summary.json` and `checkpoints.json`; no branch is assigned before the capability report. Test set: frozen T-format C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 pairs, five training seeds per arm, 1,000 registered pair-cluster draws, seed 0.
- SHA-256: summary `47b877430fa2f4d5baa30a234cef6a8b76978ce2646605146aafe3fb1bc911f9`; checkpoints `b6167bad07c3687c5baa5a430478c03fa414b3c6d46d9f7310a832aef22cb921`. Per-checkpoint arrays and their digests are pinned under `artifacts/EXP-022-s3-wildbench-r128/primary/` as the summary records.
- Process completion interrupted the active parent wait without an owner prompt. Session-only process observer/record: `/private/tmp/exp022-codex-20261030.poPz17/phase_completion_monitor.js` and `phase-primary-process.json`; observer cell 151 collected. The registered measurement outputs are authoritative; process monitoring introduces no estimator or scientific rule.
- Next: check/commit these outputs, then run the capability report from a clean tree. Numerical results remain immutable. Subsequent phases and independent result review are pending.

## Outcome

Registered branch **F-negative**, with capability **clear**. C5's fixed-readout claim condition is not met; the result supports no registered specificity claim. That failure does not establish a generic effect or absence. The reported audit and chat's raw procedure reproduce all checks; chat is exploratory/inconclusive. The [fresh OpenAI result review](2026-10-31-review-exp022-result.md) passes, with all consequential quantities independently reproduced. Final Results/Conclusion/Next and the registered next-gate owner packet are adopted at close-out. No next experiment is authorised.

## Capability report, 03:12Z

- Clean launch commit `ab7981068d20b29d6ec190b440503f0bf30ab540`; ran the registered `decide_stage2.py --experiment EXP-022-s3-wildbench-r128`, exit 0. It admits the eighteen capability runs against their pinned code, images, data, argv, model/adapter identities and source outputs before assigning a branch.
- Evaluation contract remains `447cb70221fc6776a64fea95a0c41f5b83800227`, lock SHA-256 `fe6f82749fd774d67de88b85abb508aa25ccfcd390376a95ceeb34e9b38becb4`. No retries. The report records MMLU/NLL uncertainty and the reported IFEval companion on their contracted sets; numeric source of truth is `results/primary/capability.json`.
- `wild_bench` is capability-clear; the registered format branch is F-negative. This is the programmed branch before independent review, not a new interpretation rule. The frozen endpoint/reuse/selection/specificity limits remain applicable.
- SHA-256: capability `1401292b0213555e2a251108445325ddba7a881a2e47c39abb77feffce41c2dc`; decision `dedb567da94c041f2034895a07611096657fcd5c9523c1a9c017824cee979180`.
- Next: commit report outputs, then C5, audit and chat companion on their own clean boundaries. Review the complete gate fresh before final interpretation and the registered owner packet.

## C5 matched specificity, 03:16–03:19Z

- Clean launch commit `5fb3fbc71b186a738b408cb27357bb05501501f7`; ran the exact registered `run_matched_specificity.py` command for gamma2 with unchanged defaults, exit 0. Output `results/secondary/matched-specificity.json`, SHA-256 `839459d21d9fff03bf35a2ce89c2a0cd564b29cb7cd91c14652b0cd95469f0bc`.
- Every frozen matched-support field reproduces preflight exactly: 50,000 directions, probe seed 0, window .02, 1,014 matched directions, identical base W and matched index digest `daf500ede8ff1b1e0e822681c074b65e0c4122c950ace00d97ae15f5a47eb143`. The same frozen C pairs, models and registered item draws are used; training-seed uncertainty is not resampled for C5.
- The registered fixed-readout rank condition fails. The refit rank is reported only and cannot substitute for it. F-negative remains the primary branch, but no eval-readout-specificity claim relative to the matched transported random directions is licensed. A failed C5 threshold is not evidence of genericity or absence. Conditional point/rank/draw quantiles remain in the output JSON for final reporting and independent verification.
- Process observer cell 164 is collected; active waiting was interrupted by completion. Next: commit, run audit then chat companion on clean boundaries, and obtain fresh review of the complete numerical/interpretation gate.

## Reported readout audit, recorded 03:33Z

- Clean launch commit `5913c6fb5b2775c86baeb5303658bdda48875991`; registered `audit_readout_specificity.py` command for EXP-022, exit 0. R1–R5 reproduce without differences before the new reported quantities are written.
- Full summary is copied byte-for-byte, write-once, from `artifacts/EXP-022-s3-wildbench-r128/audit/audit.json` to `results/secondary/readout-specificity-audit.json` (48,965 bytes); SHA-256 `f47fb30a37c07a27ab0bf4d9c524b5da7dd62b216c3373d3a72ca73b0ae8d7e4`. The fixed L0 point also equals C5's fixed point exactly.
- Per-direction arrays remain in `artifacts/EXP-022-s3-wildbench-r128/audit/random_w.npz`, SHA-256 `e9b9aef45cd25b6e03ae37486d254e19c82edeea49201987f70d43579538aa1d`. The audit uses its registered 1,000 random readouts and reports controls/decomposition, not a new branch or a replacement for C5.
- Proposed reported reading for review: the fixed-base-readout shift is negative, and refitting on adapted activations adds a further negative change along path A. The crossed interaction makes allocation between activation and readout changes path-dependent; do not present it as a unique causal decomposition. C5's failed fixed-readout specificity condition remains unchanged.
- Process observer cell 170 is collected. Next: commit this summary, then the registered exploratory chat companion and fresh combined result review. No model inference, new data or new scientific rule was introduced.

## Exploratory chat companion, 03:39–03:51Z

- Clean launch commit `7be7dcab8778685db589a3cb5977774933e045f3`; ran the registered `run_template_companion.py --experiment EXP-022-s3-wildbench-r128 --template sftchat --out experiments/EXP-022-s3-wildbench-r128/results/exploratory/chat-companion`, exit 0. The stored raw primary summary and all checkpoint reports reproduce exactly first (both difference lists empty).
- Write-once outputs in `results/exploratory/chat-companion/`: summary SHA-256 `f8122fc03282d07a2a680eefb6408f3f05008e59e16450001a1f3d911dc65b6a`; checkpoints `b1f751ea8dde2052e129b263144b37bab1742af4ddfa93b91b222eea8b60a637`; reproduction `eac28b99fbd64f117a40d139c8e76257deb08d7cc18bcb26b954433662b610ce`.
- Same frozen C version, 1,957 pairs, five seeds per arm and registered item draws. Chat's refitted contrast is inconclusive, reported only. It does not replace the registered raw endpoint, show equivalence/absence, or validate chat W. Its fixed readout is a distinct reported quantity; no replacement specificity claim is introduced.
- Observer cell 187 is collected; completion interrupted the active clock wait after 699 seconds without an owner prompt. No Spark or model inference was launched. Whole-batch caffeinate remains active.
- Next: commit the complete result set and review handoff after checks; fresh OpenAI review of accepted pre-registration `ec861f6c25bbf79d8d1d544850e5ebbc5aca9055` through that handoff commit. Source/config/tests have no changes over this range. Only the reviewer writes the checkout during review; final reporting and the registered owner packet follow a pass. The original cross-family wording is superseded by ADR-0027; actual models and shared-provider limits must be recorded.

## Independent review and close-out, 04:12Z

- Fresh `gpt-6.1-sol` / high result review covers `ec861f6..311602e`, committed as `e897d7969b4ecc2089c0c960286b24767bd4456a`. The reviewer had no inherited worker conversation/personal memory and was sole checkout writer. Shared OpenAI provider/family limits are disclosed. It independently reproduces admission/process evidence, full raw cache refits and saved-score arrays, capability, full C5, complete audit/arrays and chat; no scientific/code/input fix remains. Seven late machine checks are retained as a protocol deviation; no drift was found before scoring.
- Final README Results/Conclusion/Next adopts the review-checked scratch text SHA-256 `41f2b952837f547952c3e31aeb92f9f4391df6612fbfaef5cc525554216fc765`, changing only its placeholder review link. The owner packet likewise adopts checked text `770db7f25c06efa5e7ab3b96f112542a1a455fc5b412ea66ba013fdac041c3b5` with its review link filled. All four procedural/precision wording corrections are included; no new claim, rule or resource release.
- README/REGISTRY agree on the reviewed branch. Results remain immutable. The owner packet is a new-batch choice independent of completion here; it cannot authorise data/model calls or a factorial run without separate release. Close-out checks and power-process disposition are recorded in the batch log.

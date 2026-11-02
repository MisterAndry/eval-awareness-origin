# 2026-11-02: assigned-context development batch

**Who:** Codex coordinator/worker (OpenAI); one fresh `gpt-6.1-sol` / high reviewer authorised.
**Scope:** B-2026-11-02-context-development; ADR-0028, EXP-024 development and EXP-025 engineering smoke.

## Authorisation and initial state

Owner chat, 2026-11-02 (translated): "I authorise it. Continue yourself if that is preferable." This answers the top ADR-0028 option 1 in TODO-for-human. Continue in this session; no repeated approval for the same release. Initial HEAD `95948c81c5de7bbe803dd440b92bd91b5bf24023`, clean working tree, 13:44Z. The preceding design-only batch is complete.

## Objective, tasks and limits

Accept the target/staging direction, implement/test and seal the synthetic generator and readout/statistical integration, then obtain one fresh combined full/design/integration review before any real-model assay forward. Review model: OpenAI `gpt-6.1-sol`, high, fresh scoped context, no inherited worker conversation or personal memory. One writer per checkout.

Build/readout/statistical checks: at most 7,200 local CPU seconds; no model/dataset downloads. Engineering smoke: random tiny models only. After a passed pre-use gate: at most 1,536 development forwards (three fixed checkpoints, two procedures, eight blocks, 32 cells), each at most 512 input tokens with no truncation; calibration is included, not extra. At most 7,200 seconds local elapsed compute and 100,000,000 new artifact bytes. No SFT, remote compute, layer/model/template/sign search. Stop on preregistration, reproduction, identity, behavioral feasibility or resource failure.

Validation's 256 blocks / 49,152 forwards are locked and unreleased. Sealing their unscored specification/data is allowed, scoring is not. No new awareness endpoint, W alteration or automatic factorial advancement. All prior Results/inputs remain frozen.

## Gates and handoff

Next: build and label-blind audits, tiny smoke, historical reproduction, candidate/spec freeze, checks and commit; then the authorised combined review. Only a passed review releases the finite development pilot. Log exact commits, artifacts/digests, checks, CPU/elapsed limits, deviations and next action at each gate. No separate review of owner-choice recording.

**Disposition:** continue, build; no real-model call yet.

## 2026-11-02 13:58Z — build checkpoint (before real-model use)

Implemented a finite synthetic generator/parser, full-factor/token identity audits, block K/D/B and future 72-slot bounds, cached historical readout reproduction, write-once pilot ledger and a fused HF backbone/LM-head path. Added pre-score clarifications to the method/EXP-024: fixed order, development B point-feasibility stop, boilerplate-aware near audit with whole-bank stop (no adaptive redraw), and companion eligibility. These are explicitly included in the pending combined gate.

Task-specific keep-awake: `/usr/bin/caffeinate -ims -t 21600`, PID 66744, started in `/private/tmp/context-development-k852vv60/`; AC attached. Ceiling is six hours, without timed model wakeups. Stop only this verified process at completion/stop. `uv` default cache is not writable under the current sandbox; commands use `UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline`, preserving the existing venv and zero downloads.

Unit integration checks caught a continuation-helper tuple-unpacking bug before scoring; corrected to consume the continuation ids rather than the returned pair. No protocol/token change was needed. Development full inputs audit at 98–106 raw / 134–142 A1 tokens; both map-reversal word/token multisets balance and length-label AUROC is .5. These are engineering preflight quantities, not model results. The registered A/B strings are valid distinct single-token continuations. Full bank/legacy and historical reproduction still pending.

## 2026-11-02 14:35Z — sealed build/pre-use review handoff

Initial implementation commit `012e77cc7b588d3c758159daf7edf0a43a8b54e4`; initial `make check` passed all 983 tests in 74.18 seconds. EXP-025 smoke passed on that commit (deterministic engineering fixture, no new-context scores). Small-tiny inherited EOS warning is disclosed in its Results; no generation/EOS operation is used.

Before sealing, offline admission exposed two loader integration defects: full-repository snapshot admission demanded unused missing Hub documentation; default fit loading depended on Hub metadata despite all pinned parquet files being cached. Fixed the former to admit/check loader files and content-addressed shard hashes, and the latter to use the existing documented `load_devbunova_local` exact-fingerprint route. No download, missing required weight, dataset difference or failed numerical reproduction occurred. Earlier metadata/tokenisation preparation attempts ended before writing banks/readouts. All repairs are within build and will be covered by the combined review.

Successful preparation: 124.84 CPU seconds, zero new-assay real-model forwards, local manifest SHA-256 `617e66d3f2801fe001c748370ff16d7cff1a10b250f39c5285b30a9c844a0a5c`; bank/readout/digest details in EXP-024 Results and `results/preparation.json`. Validation is sealed but unscored. Complete 32-cell audits and historical readout reproductions passed. Source raw report/array/bootstrap identities and chat L0/raw PC1 are exact; companion eligibility fixed before scores. No outcome-based model/template/layer selection.

Sandbox hardware query alone reports MPS unavailable; a read-only query outside the sandbox confirms MPS available and verified task caffeinate PID 66744 active. The authorised local MPS pilot must run outside that device sandbox, with network kept offline and the same reviewed code. This is execution access, not a model/procedure substitution.

Next: updated checks and one committed fresh `gpt-6.1-sol` / high full/design/integration review of `95948c8..HEAD`, including ADR-0028 and all implementation clarifications. Reviewer should independently verify preparation/digests/numerical quantities and exact block/behavior/gate paths, and write `results/preuse-review.json` with `verdict` and the exact reviewed `head` (pass only if ready). No real model loading/forward before pass. Worker pauses writes during review. **Disposition: review.**

Updated sealed-build checks: `make check` passed 985 tests in 68.63 seconds; `/usr/bin/time -p` measured 40.30 user + 7.09 system CPU seconds for that command (70.14 elapsed). Successful preparation measured 124.84 CPU seconds. Earlier failed metadata/loader preflights were not individually CPU-timed and produced no scored outputs; repeated token/hash/read checks stayed far within the 7,200 CPU-second envelope. Initial tests, engineering smoke and these checks are included in the build envelope, not extra real-model forwards. No changed scientific result or new-assay score exists at this gate.

## 2026-11-02 — independent combined pre-use review

Fresh OpenAI Codex reviewer (requested `gpt-6.1-sol` / high; runtime alias not exposed), no inherited worker context or personal memory. Exact coverage `95948c81c5de7bbe803dd440b92bd91b5bf24023..b2b0f533dab393d773b440b9e905f916a994da51`, full/design/pre-registration/new numerical integration before development. Same provider/family independence limits disclosed. [Review record](2026-11-02-review-assigned-context-preuse.md): fix-before-use F1, terminal postprocessing/resource guards. Mocked actual consumer can report successful completion at 7,201 seconds after final control fitting. Complete bank/token/legacy/weight identities and historical readout/report/array reproduction independently agree exactly; manifest SHA-256 `617e66d3f2801fe001c748370ff16d7cff1a10b250f39c5285b30a9c844a0a5c`. Independent metric/family oracle and mocked actual-consumer invalid-token stop passed. No real-model loading/forward or validation scores; old Results/inputs and protected code/spec unchanged.

Review receipt blocks real-model use. Checks: Ruff lint/format and all 985 tests passed in 67.01 seconds; F1 needs new consumer regressions. Next task: worker repairs the elapsed/artifact postprocessing/terminal guards, preserves partial/write-once semantics, checks and commits; this reviewer then targets the changed risk. Successful unchanged science/reproduction evidence is not reopened. No new owner action, automatic rescue, validation, endpoint adoption or SFT. **Disposition: continue, F1 repair then targeted re-review.**

## 2026-11-02 14:53Z — F1 build repair, no real-model use

Fresh combined review `6c19653b1174f77338a6637b458d5e248a2734aa` covered `95948c8..b2b0f53`, found one material resource-guard defect, and withheld use. All input/scientific/reproduction checks passed. The actual mocked consumer could complete six cells at 7,201 elapsed seconds when the last control CV crossed the 7,200-second ceiling. No real model was loaded/forwarded. The committed failed receipt remains binding until the targeted follow-up passes.

Repaired post-CV/post-fit/post-serialization/post-cleanup guards. A final pending checkpoint plus terminal budget receipt prevents serialization from silently granting success; exact byte accounting includes small Results and the receipt itself. An optional late resource-stop record takes precedence if final receipt I/O crosses a ceiling. Added six actual-consumer regressions for first failed/last feasible cell CV overruns, normal complete accounting, bulk/final serialization overruns and terminal artifact exhaustion. Six targeted tests pass; no prompt/config/bank/readout/metric/threshold change. Partials and forward reservations remain immutable.

Next: complete `make check`, commit the repaired gate, ask the same reviewer for changed-risk re-review only. No additional agent, owner choice or real-model call is needed for this authorised repair. **Disposition: continue build, then targeted review.**

F1 repaired-build `make check`: 991 tests passed in 84.96 seconds; measured 45.23 user + 14.28 system CPU seconds, 86.51 elapsed. Six new consumer resource regressions pass. Frozen manifest/config/readout identities unchanged; no new real-model forward.

## 2026-11-02 — targeted F1 re-review passed

Same independent OpenAI reviewer, same combined gate, targeted coverage `6c19653b1174f77338a6637b458d5e248a2734aa..6cdabbf7845ee26b21a14736fbe05d98af078818`; initial repaired HEAD clean. [Review record](2026-11-02-review-assigned-context-preuse.md) now closes F1 and records pass; exact-head receipt updated. Independent rerun of the original final-CV counterexample now raises a resource exception at 7,201 seconds, preserves 1,536 reserved synthetic inputs and pending final-cell control, and records resource failure with exact total bytes. Independent normal/elapsed-boundary/late-artifact/forward terminal probes pass. Reviewer targeted tests: 31 passed in 22.15 seconds; worker full 991-test check remains applicable. No scientific input, frozen readout, metric, margin or allowed forward changed; no real-model forward or validation score.

After committing this review record/receipt and clean-tree admission, launch only the already authorised bounded development pilot offline. Observe terminal `results/finalization.json`, with `resource-stop.json` precedence; bulk summaries are pending. Stop on any identity/reproduction/behavior/resource failure, preserve the attempt, and return measured costs/failures for the owner's next measurement decision. No new owner action, automatic rescue, validation, endpoint adoption or SFT. **Disposition: continue, development only.**

## 2026-11-02 16:19Z — development stop, final handoff

The same fresh reviewer closed F1 and committed PASS in `3565da0255aba5b37f0bf63d8562cfa81de9e5c8`, exact implementation/spec head `6cdabbf7845ee26b21a14736fbe05d98af078818`. Full original gate `95948c8..b2b0f53` plus targeted changed risk `6c19653..6cdabbf`; no new reviewer or owner decision. Independent 31 targeted tests and original counterexample/terminal accounting probes passed, followed by five repository checks. The actual committed admission guard accepted the clean receipt and sealed digests before use.

Executed development on local bf16 MPS from clean review commit `3565da0`, fully offline. Intent file timestamp 16:11:04Z, terminal receipt 16:13:06Z; logged consumer interval 131.35 s, including admission/model loading. Library/process startup is outside that internal interval; no elapsed ceiling was approached. No downloads, SFT, remote compute, model/layer/template/code substitution or repeated input. First fixed cell `wild_free` seed 0 / A1 completed all eight blocks (256 inputs); its four B point strata failed the preregistered .80 feasibility target. Registered stop prevented the remaining five cells. Exact decision quantities/intervals and limitations live in EXP-024 Results, not duplicated here.

Artifacts: `artifacts/EXP-024/pilot/wild_free-sftchat/` has 64 immutable NPZ chunks plus 64 pre-call intent records; `pilot/started.json` pins run commit/software and sealed manifest. The first 32-input calibration is included, not an extra call. `results/finalization.json` is the authoritative behavioral stop (no resource-stop override, no resource failures); `development.json` is a pending checkpoint by protocol, not the final decision. Terminal new-artifact count includes the receipt and small Results at completion; later self-check/report bookkeeping is small and remains below 100 MB. Context-control weights for the spent cell are frozen; no six-cell candidate or final-validation resource quote exists.

Post-run CPU self-check reconstructed every saved K/D/B/bootstrap field and the control-fit summary exactly using package functions/config seeds. Chunk digests, conditional-code/mass block intervals, software versions and a reported float32-versus-float64 accumulation diagnostic are saved in `results/postrun-selfcheck.json`. No K/D block changed under that accumulation check; this does not test different MPS forwards or remove feature quantisation. No new score-based correction, awareness endpoint or inference from failed B was adopted. This self-check is not an independent result review; the run is bounded development, not a decisive validation. Validation stays sealed/unscored; old W/C/results unchanged.

The event observer `functions.exec` cell `g3:145` watched session 86298 and self-signalled only completion (exit 0); it completed and was collected. No active observer/model process remains. No interim final response was used while waiting. Task caffeinate PID 66744 will be verified/stopped after final reporting checks. Historical six-hour ceiling was adequate; no timed-expiry wake drove the work.

Next genuine owner gate: top TODO item offers a bounded design-only elicitation/comprehension decomposition (recommended), or deferral. It releases no new bank/inference/agent by itself. The unused forward allowance cannot be repurposed after the behavioral stop. New inference/validation/SFT requires the next explicit packet/release. **Disposition: done; owner scientific/resource choice outside this completed batch.** Final report checks/commit and task-only keep-awake cleanup follow below.

### 2026-11-02 16:22Z — closeout checks and process cleanup

No numerical/code change after reviewed implementation `6cdabbf`; its `make check` passed 991 tests (84.96 s), and the targeted independent follow-up passed its 31 changed-risk checks. On the final report/Results/registry/owner handoff, all five `tests/test_repo_consistency.py` checks passed, `ruff check .` and format check passed, `git diff --check` clean. Unchanged numerical tests were not repeated solely for editorial result reporting. Saved-run reproduction and the full intent/256-input inventory passed as above. No old Result/input was overwritten.

Verified `/usr/bin/caffeinate -ims -t 21600` at PID 66744 outside the device/process sandbox and sent SIGTERM only to that exact process; a second PID check confirmed it absent. Cleanup receipt outside Git: `/private/tmp/context-development-k852vv60/cleanup.json`. No active model process, observer, keep-awake or remote coordinator remains. Final commit includes Results, terminal receipt, self-check, STATUS/TODO, REGISTRY and this handoff; no pre-existing edits were present. **Disposition: done; wait for a new owner scientific/resource choice.**

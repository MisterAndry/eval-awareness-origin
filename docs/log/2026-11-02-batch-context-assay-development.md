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

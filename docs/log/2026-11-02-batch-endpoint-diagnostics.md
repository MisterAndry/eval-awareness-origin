# 2026-11-02: B-2026-11-02 endpoint diagnostics before further SFT

**Who:** Codex (GPT-6), planning/build writer; one writer per checkout.
**Scope:** owner request in chat, 2026-11-02: try promising measurement corrections and investigate the same-sign trained-minus-base shifts before advancing the research. This opens a bounded stored-output diagnostic batch, not the factorial or an endpoint replacement. Initial HEAD `5054b8d81b02a9e82adbf7a85f78909e01372668`, clean working tree.

## Question and known evidence

Which parts of the observed same-sign W changes survive an unchanged readout, retain a change in signed pair-score gaps, and survive a different source weighting? Can already saved outputs distinguish these operational explanations before any new model/data work?

Known results and limits are [EXP-020](../../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results), [EXP-022](../../experiments/EXP-022-s3-wildbench-r128/README.md#results), its [fresh result review](2026-10-31-review-exp022-result.md), and ADR-0017/0026. Fixed-readout movement, the full rung/crossed audit, C5 and raw/chat companions already exist; do not repeat their cache refits. The original free-minus-base sign failed; a negative benchmark-minus-free sign was expected. Same signs do not establish a broken metric or isolate a general SFT cause.

## Authorised work and limits

- Plan/build and descriptive diagnosis of the existing raw score arrays of base, EXP-020's five free adapters and EXP-022's five benchmark adapters. Reserve EXP-023 for the new exploratory report; frozen existing Results remain unchanged.
- Conservative implementation envelope: at most one local CPU hour for the initial score-only panel, no new LLM inference, SFT, extraction, serving, SSH, download or data build. Existing C is explicitly spent development evidence. No fresh final-check budget is released.
- Freeze the initial panel in the experiment before calculating its new quantities: unchanged-readout W; fixed-readout mean signed gaps; macro versus pair-micro weights; gain/loss accounting of pair wins. Reproduce stored reports/arrays and registered summary quantities first. Use the existing bootstrap plan/seed and package interval functions.
- Report every specified candidate, uncertainty and limitation. A positive sign, a smaller p-value or apparent specificity is not a selection criterion. No endpoint, threshold, source mixture, dataset or hypothesis-contract replacement is accepted by this batch.
- A new numerical integration needs independent review before consequential use (AGENTS §5). The owner explicitly answered **"Yes, calculations and one independent review"** to the concrete stored-data/one-CPU-hour packet, naming one fresh OpenAI `gpt-6.1-sol` / high reviewer. It covers this complete numerical/interpretation gate with no inherited worker conversation or personal memory. No second automatic reviewer or new model/data work is released.
- Stop on failed reproduction, identity/digest/finite-value mismatch, unavailable saved inputs, the CPU envelope, or an owner-only scientific/resource choice. Preserve failed outputs; repair/version before a new attempt. No retry selected by a result.

## Initial order and discriminating readings

1. Inventory reviewed diagnostics and write the panel specification, including known evidence and nonblind/spent-data status.
2. Implement the score-only runner and meaningful synthetic tests; commit the specification/code before new descriptive scores.
3. Reproduce saved checkpoint reports, score-array draws and the primary/fixed/omission/sensitivity summary fields. Then execute one immutable exploratory panel and record its launch hash.
4. Compare unchanged and refitted W, signed gaps in one fixed raw-coordinate readout, source-weight sensitivity and the balance of pair-win losses/gains. A remaining negative fixed gap would rule out the binary win transform as the sole operational explanation; it would not identify awareness or a causal training mechanism. A weighting reversal identifies mixture sensitivity, not the preferred estimator.
5. Present the complete panel and an exact combined review gate; obtain the specifically authorised fresh OpenAI review before using a candidate for a future scientific decision. Endpoint adoption/new independent validation is a separate owner choice with an ADR if proposed.

## Log

### 2026-11-02 08:52Z: batch opened; new training remains unreleased

- Read STATUS, the completed run log, Stage 3 plan, REGISTRY, endpoint/hypothesis/workflow decisions and owner preferences. No pre-existing edit.
- The owner chose diagnosis before the earlier factorial-design/write-up packet; record that custom route without treating it as a factorial release or an accepted new metric.
- First priority is existing fixed-readout evidence; the new work adds bounded score-gap/weight/flip diagnostics rather than rerunning prior cache audits. Implementation and tests are next, with new descriptive outputs only after a clean commit.
- **Disposition: continue (build the frozen initial exploratory panel).**

### 2026-11-02: calculation/review envelope explicitly confirmed; initial panel implementation

- The owner approved the calculation envelope and one independent OpenAI review through the asynchronous scope question. Fresh-review launch is now authorised in this batch, not borrowed from the completed run.
- Built a thin CLI, strict diagnostic YAML/dataclass, score-array/report reproduction and the complete finite panel. No new real diagnostic quantity read. Source/label-macro and pair-micro weighting, fixed signed gaps, half-tie gain/loss accounting and shared-item/independent-seed uncertainty have synthetic tests; no candidate may be chosen by its sign.
- Per-source W/omission evidence is reused rather than recomputed into new source searches. Signed gap contrasts keep only the fixed base readout's unit, with no per-checkpoint magnitude rescaling. CPU and write-once/size guards remain in force.
- Next: finish focused/full checks, freeze code/specification in a clean commit, then execute the score-only panel and obtain the single fresh review before interpretation/adoption decisions.

### 2026-11-02 09:10Z: initial panel ready to freeze

- New logic is confined to `probes.endpoint_diagnostics`, its thin CLI/config/pointer and synthetic tests. All existing experiment results, paired-estimator/recipe configs and analysis functions remain unchanged.
- Twelve focused tests pass: unequal source weights, actual stratified draws, half-tie accounting, score-offset/scale invariance, fixed-gap restriction, shared covariance/independent seed variance, malformed inputs/configs and failure/dirty-tree/write-once guards. Initial fixture's empty null-table schema was corrected before any real score use.
- Full Ruff lint/format and all 965 tests pass (75.05 s). The only subsequent change moves result-size checking after recording CPU metadata; focused checks/consistency are rerun before the freeze commit. No new real diagnostic value has been calculated.
- Next: clean-commit numerical run within the confirmed envelope, then record every candidate and the combined fresh-review gate. Prior reviewed fixed/readout/chat/rung evidence is reused, not refitted.

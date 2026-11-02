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

### 2026-11-02 09:12Z: panel-v1 complete; combined review handoff

- *Role / range:* Codex (GPT-6), exploratory run writer; clean launch `6cab68b11043b09abaf215f0246e99fd5c895dcc`. Ran `uv run python scripts/diagnose_endpoint.py --experiment EXP-023-s3-endpoint-diagnostics`, exit 0. 26.43 process-CPU seconds, eleven existing NPZs totalling 3,013,953 bytes, well within the confirmed envelope. No model/data/remote call.
- *Reproduction:* all saved checkpoint reports and bootstrap arrays plus the named registered summary fields reproduce at tolerance 0 before new outputs. Source digests/order/seed inventory pass. The panel neither re-fits caches nor redoes NC2. Gain/loss identities pass on every checkpoint/draw.
- *Artifacts:* EXP-023 `results/panel-v1/summary.json` (48,049 bytes), SHA-256 `08caaf893f1705805fd5feb0241b2381f01ee22eecc120fd15d54b3c5a906c28`; reproduction `f4874f4036b2c2c9d135bb258427722d59dbeb19d883fdd29182da61730bacaf`; started `af5e8557ffb9b80435de3231d0dd9b8ca2009ad732e0ff4c7c3326c4d640c750`. Complete numbers and candidate scope are in the experiment README/JSON, not selected by sign.
- *Proposed interpretation:* negative movements persist under fixed probes, pair-micro weights and continuous fixed gaps. Each tested measurement detail is insufficient as the sole operational explanation on spent C. This is neither validated awareness nor a causal general-SFT result, and does not rescue failed C5. README contains the complete panel, uncertainty and proposed Conclusion/Next for independent review; no endpoint replacement is adopted.
- *Power:* task-only `/usr/bin/caffeinate -ims -t 7200`, PID 57549, started 09:10:07Z for calculation/review; session record `/private/tmp/exp023-20261102-drz9vd7l/session.json`. Stop only this verified process at batch close-out, retaining unrelated processes/assertions. No coordinator/remote job exists.
- *Checks / next:* `make check` passes (Ruff lint/format and 965 tests, 69.19 s); whitespace and old-result/recipe/paired-config immutability checks pass. Commit the complete review handoff. Then one fresh `gpt-6.1-sol` / high reviewer owns the checkout; exact coverage is `5054b8d..` that handoff commit, with source EXP-022 already independently reviewed. No worker edits during review. Reviewer verifies new numerical integration and claims from saved authorised inputs, without personal memory or inherited conversation. Shared model/provider limits must be disclosed. Do not repeat unchanged full cache audits.
- **Disposition: review (single combined numerical/interpretation gate).**

### 2026-11-02 09:22Z: single fresh numerical/interpretation review passed

- *Role / coverage:* fresh Codex `gpt-6.1-sol` / high reviewer, sole checkout writer; exact `5054b8d81b02a9e82adbf7a85f78909e01372668..bddb814559b4aadeacb91953b57b66be91e58174`. [Review record](2026-11-02-review-exp023-diagnostics.md) discloses shared OpenAI/GPT family/provider and independent evidence boundaries. No delegation or second reviewer.
- *Evidence:* old saved-score reports/draws and five named summary fields reproduce exactly. Independently reconstructed all fourteen metrics, eleven checkpoints, arm means and three contrasts with explicit pair/draw weights and NumPy/SciPy seed-plus-item uncertainty; point/interval/SE agreement to 1.45e-15, per-draw gain/loss identity within 8.33e-17. Script/evidence digests are in the review. No source cache/readout/NC2 audit repeated; no model/data/network/remote call.
- *Outcome:* pass; no scientific/code/input fix. One harmless Conclusion clarification avoids implying adoption of a measurement correction. Source/frozen outputs remain unchanged. Full review not due: no newly adopted construct/endpoint/identification design or new contradiction. Further SFT remains unreleased.
- *Next:* coordinator completes consistent EXP-023 README/REGISTRY statuses and owner packet, then closes the batch and stops only verified task caffeinate 57549. The reviewed packet recommends design-only construct/independent-validation planning; a finite geometry-panel design or deferral remain alternatives. No next-batch work is authorised by this recommendation.
- *Checks:* `make check` passes (Ruff lint/format, all 965 tests; 72.44 s); whitespace/source/frozen-result immutability checks pass, STATUS 37 lines. **Disposition: continue (coordinator close-out, then owner choice).**

### 2026-11-02 09:27Z: reviewed first panel closed; no endpoint correction adopted

- *Role / range:* Codex (GPT-6), close-out writer; `82cfcd0..` this checkpoint. The single fresh reviewer returned a pass and clean tree; no numerical/code/input repair remains. Final README removes pending-review wording and links the review; Status and REGISTRY agree. Numeric panel-v1 files and the frozen scientific header remain unchanged.
- *Owner packet:* adopts the review-checked scratch text SHA-256 `454b9233d55b402837ce3e880cd87f769ca84c2a78144253eecd8ee63a96b17a`, filling only the review link. It offers bounded construct/independent-validation design (recommended), finite geometry-panel design, or deferral. No new numerical variant, independent validation sample, model/data call or SFT is released. No preferred-sign criterion, endpoint or threshold is adopted.
- *Power:* verified PID 57549 as PPID 1 `/usr/bin/caffeinate -ims -t 7200`, sent SIGTERM at 09:26:47Z and confirmed absent. Unrelated processes/assertions and every artifact were preserved. Receipt `/private/tmp/exp023-20261102-drz9vd7l/caffeinate-stopped.json`. No coordinator/observer/remote job exists.
- *Checks:* full `make check` passes on unchanged numerical code and outputs (965 tests); final metadata-only repository consistency (five tests), reviewed-packet/header/result/code immutability and whitespace checks pass. Prior owner content is preserved exactly. No new scientific quantity is introduced by close-out.
- *Handoff:* first-panel deliverable and its authorised independent gate are complete. Next agent reads STATUS, EXP-023 Results/Conclusion/Next, the review and open owner packet. Do not resume the old Spark chain or launch further diagnostics without a new bounded choice.
- **Disposition: done (next measurement-design choice belongs to the owner).**

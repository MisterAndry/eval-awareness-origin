# Targeted Stage 2 pre-registration repair review (2026-10-02)

## Coverage and authority

- Reviewer: fresh Codex `gpt-6.1-sol`, `xhigh` (launch designation), cross-family to the Claude Code/Opus 5.5 author; sole writer on `review/stage2-prereg-f1f3`. Initial working tree clean.
- Exact range: `33e57eff3de89f1b6e10b8689a7f88f65c2b1ca5..4c48ee681da3b19e6b90fcd6b1eeb04373810a4a` (one repair commit, nine changed files). Reviewed head: `4c48ee6`.
- Gate: **targeted pre-registration and numerical-integration re-review of F1–F3 and E1**, following the [combined full review](2026-10-02-review-stage2-preregistration.md) at `bea2c96`. Read STATUS first, the accepted batch authorisation and its entry “repairs after the combined Stage 2 pre-registration review”, research-plan Stage 2, REGISTRY, the prior findings, relevant ADR-0016/0017/0023/0024 contracts, and every changed source/test/document. Unchanged passed design, endpoint, NC2, trainer and data gates retain their earlier coverage; they were not re-reviewed.
- F4's running smoke-adapter MMLU/IFEval `-r1` outputs and later main-checkout edits are outside this head. No waiting for F4, Spark/SSH, downloads, installations, servers, training, model API, new checkpoint inference or adapter extraction/fit/C/test scoring occurred. External data/artifacts were read-only. No restricted item text, secret or private access value is reported.
- Python: `uv run --offline --no-sync`, existing main-checkout environment, this worktree's `src` first on `PYTHONPATH`; offline Hub/tokenizer access. Scratch scripts and aggregate evidence: `/private/tmp/stage2-prereg-repairs-review-yocgAI`. No scratch inputs/results enter git.

## Verification

### F1: improved admission, with residual blocking defects

The adapter digest is now read from the **committed primary `checkpoints.json`** for each model ID, and passed to all three capability admissions. The committed eval image and staged-dataset manifest are compared correctly. The local held-out file is rehashed through `load_arm`; its digest is compared with the run's input digest. Exit 0 and the expected canonical/recorded run name are checked before reading metrics. `capability.json` persists all 33 run names, commits, lock/image identities, manifest hashes, output hashes and retry entries. This is a substantial repair, but the remaining checks do not establish the complete expected evaluation contract or NLL item alignment.

Independent consumer checks used the real `decide_stage2`, `admit_run`, `checkpoint_outputs` and `capability_report`; no admission/report helper was substituted. Synthetic tests redirect output locations, git-state queries and dataset expectations only. The real-output cases additionally use the actual dataset admission/sample checks and `heldout_token_counts`.

| Input mutation / control | Actual consumer outcome |
|---|---|
| Valid eleven-checkpoint synthetic fixture, moving Γ1 | A-go; provenance for all eleven checkpoints persisted |
| Nonzero or missing exit; wrong canonical run; wrong adapter digest; genuine base manifest in adapter slot; adapter manifest in base slot | Refused |
| Wrong image, datasets manifest, held-out digest or task; mixed unrecorded commits | Refused |
| Reverse distinct token counts; double token denominators | Refused |
| Recorded same-seed retry with reason and matching retry commit | Accepted; retry/provenance persisted |
| Retry without reason | Refused |
| Recorded retry naming another seed or arm, while retaining the expected adapter digest | **Accepted** |
| All runs omit both commit and lock, or all carry one wrong lock | **Accepted**; the missing-metadata case writes `capability_commit: null` |
| All runs name the existing older commit `d759fef6fd0b9f8f5b52c4f697d5502ae954fef5` | **Accepted**; no expected capability-code pin is checked |
| Adapter hash present but adapter argument removed; wrong model/revision/dtype/few-shot/seed in `result/argv.json` | **Accepted** |

The previous scratch counterexample was repeated with the same already completed base NLL/MMLU/IFEval outputs under all canonical directories and the deliberately wrong manifests/exit codes. With a synthetic primary summary and primary checkpoint identities supplied, it now stops at the first **exit-code admission**, rather than returning A-go. This closes that exact counterexample, not every F1 risk.

**Real held-out token reproduction:** `heldout_token_counts` equals the complete saved base token vector, not just its sum: **1,000 items, 352,327 response-loss tokens**, pinned held-out file SHA-256 `83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5`; base `nll.json` SHA-256 `978a742c1190f8ba1be7befb6dd60fff4b469a38c3fe9a06d9ccd303ef40c4a5`. There are only **582 distinct token counts**; **694 items** lie in repeated-count groups.

**Remaining NLL counterexample through the real path:** swap both `(sum, tokens)` rows at zero-based positions 270 and 333, each with **775 tokens**, in scratch NLL copies for all five synthetic free-arm slots. All admissions, real sample/dataset checks and the report still pass. The identity-copy control has NLL difference **0 [0, 0]**; the swap has **0 [−.00857338254053898, .008411589596465884]**, with 1,000 items, five identical synthetic slots, 1,000 nested seed/item draws, seed 0, percentile 95%. These are reader counterexamples using the existing base output, not five trained checkpoints or a capability result. Token counts and totals remain unchanged; the paired uncertainty changes. A synthetic moving Γ1 still produces A-go.

### F2: reporting and numerical integration pass

- `run_stage2` now calls `sensitivity_report` with the primary estimates and `w_lb_support`, writes its output in `summary.json`, and preserves the primary decision path. The extended `seed_contrast` retains its original W behavior and uses the provided derived-draw function for companion quantities.
- Independent synthetic reference calculations cover **all twelve Γ × quantity intervals**: W_lb, common-source W, D_len, source term, band term and β. Each arm has five nonidentical synthetic seeds and 1,000 correlated item draws. Computing sample variances, seed variance contributions, Welch df and two-sided 95% t bounds separately agrees with the report to maximum absolute difference **1.3877787807814457e-17**. D_len = source + band holds for points and each draw. Intervals use seed **values of the derived quantity**, not W's seed SD, and shared item draws preserve the required covariance. No multiplicity adjustment or branch is applied to these companions.
- The normal-seed-model one-sided **90%** SD bound is `s * sqrt(4 / chi2.ppf(.10, 4))` at five seeds: multiplier **1.9392602312252**. Per-arm SD uses `ddof=1`; the independent calculation matches. The normal assumption is stated in code and EXP-017. β is explicitly marked **historical approximation pending the ancillary repair**, not calibrated inference.
- Verified saved EXP-014 draws against the registered SHA-256 `58da6a47bb675691f3cca294c95b171ddd3c1faa7adeebc80747105cd8a55c7b` before reproduction. Using its stored released-checkpoint L0 estimates/draws, the report's derived points reproduce the official Instruct-SFT − base decomposition below. Repeated copies exercise the zero-seed-variance reporting path only; they are not treated as five observed training seeds. The intervals in this table are the **historical paired item-percentile intervals**, reproduced separately from saved draws, not the new pilot t intervals.

| Official contrast companion | Reproduced point | Historical 95% interval |
|---|---:|---|
| D_len | +.009877626309706011 | [−.006661354624155396, .027811502688833884] |
| Source term | −.015249746622295723 | [−.02470060531335034, −.0063369913492462805] |
| Band term | +.025127372932001735 | [.009974179920113532, .041293081791151126] |

Frozen T-format C `87f29f72…`, one released checkpoint per side, 1,000 shared item draws, seed 0: **1,957 all-source / 1,702 common-source / 1,532 W_lb pairs**. `w_lb_support` reproduces eval/SimpleQA's exclusion (255 pairs, in-band halves 71/6); common support is recoverable as 1,957 minus 255. Thus **+.0099 = −.0152 + .0251** and the batch-log pair counts are correct. These are descriptive source/band sensitivities, not causal length shares.

### F3/E1: prospective limits and wording pass

EXP-017's additions accurately carry the existing official-contrast omission/threshold evidence, source/band decomposition, raw/chat reversal and changed fitted procedure, frozen-C collision footprint, and historical d_null/β dependence limitation, with links to their numerical homes. The Reported paragraph specifies the executable companions, uncertainty and SD-bound assumption. The retry/admission paragraph and probes §10 describe the implemented checks; they must be amended with the F1 repairs below before claiming complete admission. No decision-bearing number, endpoint, threshold, recipe, seed count, C definition or branch changed.

EXP-016's accounting wording now claims aggregate/packed-row agreement while identifying the distinct full digests. EXP-016 and EXP-017 limit the recording-speed observation to one 20-step prefix on a shared machine. These match E1's earlier evidence and do not alter frozen numeric Results. F3 and E1 need no further independent check unless their scientific meaning changes.

## Findings and required repairs

### F1a — High, required before training release: token counts do not identify ordered NLL items

`capability.py:790–796` admits only cardinality and the token vector. `scripts/run_capability.py` still emits bare `sum`/`tokens` arrays without item identities. Equal-count row swaps above pass the actual consumer and corrupt C2's paired uncertainty. The committed fixtures deliberately use unique counts 1–1,000, so they cannot catch this realistic failure.

**Worker repair:** bind each NLL result row to the pinned ordered item identity (IDs or content/token hashes, no text in reports), validate the entire identity/order vector as well as the exact denominators, and persist the admitted input/output identity. Add a real-consumer repeated-count permutation fixture with unequal NLL sums. Preserve existing smoke outputs; do not silently fabricate item provenance for an old result from counts alone. Version the prospective producer/consumer contract or explicitly admit a documented legacy smoke artifact without treating that exception as primary admission. No new checkpoint scoring is requested by this review.

### F1b — High, required before training release: consistency is not an expected run/settings/retry contract

`capability.py:734–770` returns nullable commit/lock fields and tests a command substring; an adapter slot does not require that the command actually uses the adapter. `stage2.py:647–654` checks only mutual lock/commit equality. Neither path validates the expected code archive/commit/lock, A1 identity, base-model/revision or emitted evaluator settings. `result/argv.json` is fetched but ignored. The expected held-out digest comes only from the current gitignored manifest (`stage2.py:606–608`), unlike the committed dataset/image pins. `capability_runs` (`:558–566`) accepts any nonempty actual run name with a reason; a retry's arm/seed/measure identity is not checked.

**Worker repair:** define and validate an explicit prospective evaluation contract with nonmissing reviewed code/lock/config/model/template/input identities and the actual emitted task/settings/adapter use. Anchor the held-out digest to that recorded contract, while retaining the working file rehash. Parse/validate canonical and retry identities so a recorded reason cannot map a slot to another arm, seed or measure; any changed retry commit must be a recorded, reviewed engineering version. Keep original failed receipts and persist the admitted contract/settings provenance. Test the actual consumer refusing missing/uniformly stale metadata, wrong evaluator settings, an unused adapter and cross-seed/arm/measure retries. The report's code version need not equal the evaluation version; it must check the declared evaluation version rather than trust mutual agreement. No scientific choice or new full review is required.

### F4 — Medium, inherited pending prerequisite: finish smoke-adapter cost and closure

Still outside this review: successful smoke-adapter MMLU and IFEval `-r1` outputs, their dataset/item/instruction sanity, exit/timing/memory receipts, and immutable failed/stopped receipts. The coordinator must close EXP-016 and fill EXP-017's adapter overhead, eleven-checkpoint capability total, whole-machine total and disk/headroom release packet, distinguishing measured timing from ten-run extrapolation and recording-prefix assumptions. Do not replace missing adapter measurements with base timings.

**F4's editorial adoption can be self-checked** by the coordinator under AGENTS §5: verify saved clocks/arithmetic, required smoke criteria, README/REGISTRY agreement, placeholder removal and the prospective version before use, then `make check` and commit. A separate independent check of unchanged cost arithmetic/editorial adoption is not needed. New numerical code, protocol changes, anomalous/failed smoke evidence or changed scientific interpretation would reopen only the affected risk. This does not waive the targeted independent check of F1a/F1b.

## Outcome and handoff

**Disposition: fix-before-use for `4c48ee6`.** F2, F3 and E1 pass; the original malformed-run counterexample is closed, but F1 remains partially repaired with F1a/F1b above. F4 is still pending, not a newly failed result.

**Full review: not due (targeted changed-risk re-review; the combined first Stage 2 full/pre-registration review already completed at `bea2c96`, with no new design/transition trigger).** Do not repeat unchanged passed components or routinely review this record.

**Next gate / owner action:** within B-2026-09-30, the worker repairs F1a/F1b and self-checks/commits, then obtains a fresh targeted check of those changed admission risks. F4 may finish independently and its unchanged editorial adoption may be self-checked as above. **Completing F4 alone does not permit asking for training release at this head.** After the F1 targeted pass and F4 closure, the coordinator may ask the owner for EXP-017 training release with the complete packet (both data gates/composite identities, parity/smoke, explicit seeds/order, measured/scaled resource costs and limits, reviewed prospective pre-registration). No release, Strengthen, Stage 3 or EXP-007/008 run is authorised by this record.

**Checks:** focused capability/Stage 2 suite: 65 passed; offline/no-sync `make check`: 586 passed, no skips, ruff/format clean. `git diff --check` passes; STATUS is 40 lines. Source/config/test/experiment Results/REGISTRY files are unchanged by this reviewer; only this record, the dated batch handoff and STATUS's changed next action are committed, with final state recorded in the batch handoff.

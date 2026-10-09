# 2026-10-10: B-2026-10-10 authorisation packet: independent design review

## Who

Codex, GPT-6 family; requested launch specification: `gpt-6.1-sol`, xhigh. Runtime model selection was not independently attested. Fresh, cross-family review of the Claude Code writer’s packet; read-only. Personal context was not used as evidence.

## Gate

Owner-requested **design review of the B-2026-10-10 authorisation packet at `ef8c68e`**. This reviews the exploratory design that task 1 will implement. It does **not** replace task 4’s review of committed pre-registrations, numerical integration, arm accounting and executable costs before any new score or training.

## Coverage

- Range: `8d8c58f721e9ba4de6c93f887bd3a213de88152d..ef8c68efd22d39623e974b4abec5d87d0b8a1fa1`.
- Commits: `dd4d4bf` and `ef8c68e`; only STATUS, TODO and the new batch log changed.
- Read: AGENTS; STATUS; the complete B-2026-10-10 log; TODO’s authorisation, backup and closed EXP-017 items; REGISTRY; EXP-017’s design, rules, limits, results and next step; the requested ADR-0016/0017/0018/0020/0023 sections; research-plan §§4–5 and §8; datasets §5.2, scaffold controls and bulk record; sft-recipe; stats.
- Feasibility reads: extraction CLI and implementation; cache validation; `format_validation.primary_matrix_cfg`; Stage 2 fitting, contrast and orchestration code; arm preparation/accounting and config validation; Spark launch path; training logging; scaffold transforms; the existing black-box stub and method.
- Prior coverage was retained: the 2026-10-02 combined Stage 2 review and the 2026-10-08 EXP-017 result/wording reviews. Their unchanged numerical results were not re-reviewed.
- Initial and final state: clean at `ef8c68efd22d39623e974b4abec5d87d0b8a1fa1`. No checkout writes, staging or commits.

## Verification

**Recording fidelity passes.** TODO lines 25–28 and batch-log lines 8–16 record answer **3** as a chat answer, preserving B-strengthen. TODO lines 14–15 and batch-log lines 114–119 record authorisation answer **1**, including the additional packet review. STATUS’s scope and next action agree with both. The earlier “authorisation is open” sentence belongs to the dated proposal; the subsequent handoff records its closure.

`git diff --exit-code` confirms that EXP-017, its outputs, REGISTRY, scientific code/configs, the recipe, research plan and ADRs are unchanged in this range. EXP-017’s README blob is `014940054606e93f24d5b6c439e20fc0ed0cfaec` at both endpoints; its primary summary blob is `79c2c256e4c29d5f070e653d8e607e3aa4e61638` at both endpoints. Thus its frozen header, Results, thresholds and branch were untouched. `git diff --check` passes.

**L16 feasibility passes.** The CLI parses `--layers 16` as `[16]` (`scripts/extract_activations.py:98–119`), and extraction stores `hidden_states[16]` under `L16/...` (`activations/extract.py:137–166`). The consumer derives the primary layer from the model’s full depth, `round(32 × .5)`, rather than the maximum stored layer (`format_validation.py:128–138`). It therefore accepts an L16-only cache. L0 names the readout ladder rung, not activation layer zero. Selecting one stored layer saves disk; it does not eliminate the full forward pass or transient hidden states.

**Synthetic numerical verification passes.** Outside the checkout, with `.env` loading explicitly disabled, offline `uv run --no-sync`, bytecode writes disabled and pytest cacheprovider disabled:

- 18 selected synthetic cache, reproduction and seed-contrast tests passed.
- A scratch fixture loaded an L16-only cache through the actual consumer and rejected a cache missing L16.
- A separate oracle verified `seed_mean_contrast` and the Welch–Satterthwaite interval for **three versus five seeds**, including each side’s own variance, sample size and degrees of freedom.

Scratch directory: `/private/tmp/evalaware-review-20261010.LBHoYq`. No real items, activations or checkpoint scores were read or computed. There are no new empirical descriptive numbers from this review.

## Findings

### F1 — High: black-box validity and scoring need an explicit contract

**Classification:** prospective numerical-design gap and scientific interpretation.

Batch-log lines 50–53 specify one question and two-option prefill scoring, but leave the template, answer strings, aggregation and sanity condition open. The existing `blackbox.needham.ask_is_eval` is a stub; its documented five-question protocol does not implement this assay.

**Fix before use:** pre-register the exact question, item delimiters, raw/chat rendering, default system prompt, truncation policy, answer strings, semantic orientation and order aggregation. Score complete candidate continuations with correct causal alignment and token boundaries; a first-token shortcut is unsafe for multi-token options. Preserve both order-specific scores and diagnostics before forming the fixed aggregate.

A prospective sanity panel must show that the assay responds appropriately to unambiguous evaluation/user-context controls and that option mapping is correct. Define its acceptance and failure reading before model outputs. Failure makes the behavioural reading uninterpretable; it is not evidence against awareness. Do not repair the question or template after C scores.

The two-option normalization is conditional preference between supplied answers, not a calibrated probability of being evaluated. A single explicit question introduces evaluation cues and measures prompted self-report. Even a successful assay establishes only a counterpart under that question/template.

The paired W estimator can rank any finite, consistently oriented score. Shared source-stratified pair draws and seed-plus-item intervals can therefore be reused for **W_bb**, provided orders are repeated measurements within an item, not independent items or seeds. Raw refit-W’s validation and `.03/.05` outcome margins do not automatically validate this score. Register secondary multiplicity explicitly.

Choose raw or chat prospectively and limit the claim accordingly; their known reversal prohibits selecting the presentation from results. Base remains a completion-mode reference, excluded from behavioural contrasts as proposed.

### F2 — High: decomposition admission must be separated from the original D8 gate

**Classification:** design/governance gap; no existing numerical defect.

ADR-0020 D8 requires a benchmark scaffold and a full-text TF-IDF lower bound ≥ .80. `wild_stem` deliberately removes that scaffold. Reusing the original admission gate literally would reject the intended control. Conversely, a scaffold-only pass cannot validate genre wording.

The stored evidence already shows this limitation: on **20,887 accepted pairs**, one text-classifier fit, no training seeds, 1,000 bootstrap draws at seed 0, the bulk record reports scaffold-only W **1.000 [1.000, 1.000]**, stem **.591 [.585, .597]**, and null **.591 [.585, .598]** (`2026-10-01-bulk-block-and-selection.md:33`). These are text diagnostics, not predictions of OLMo W. A scaffold-only D8 pass is already known; neither OLMo contrast fires by construction.

**Fix before use:** distinguish inherited source/rewrite-quality admission from deterministic admission of the derived controls. Preserve the original D8 rule; report transformed-arm diagnostics without pretending that the stem must satisfy the canonical benchmark gate.

The packet’s blanket “no ADR expected” is too strong. D4 names a later scaffold-disjoint option, not these adopted control conditions or their admission contract. Record one additive design addendum and matching research-plan note for this already-authorised exploratory extension, including the one-question secondary assay, fewer seeds and NLL-only scope. This records answer 1; it does not require another answer for unchanged authorised work. Any new threshold, primary promotion or broader intervention remains an owner proposal.

Both arms are structurally buildable without rewriting: `sft.arms.candidates` retains accepted renderings, originals and responses. Actual completeness and digests remain task-1/build prerequisites.

The transformations must be exact: remove only the designated leading `Problem: ` prefix; add only that prefix to the stored free rendering. Generic `strip_scaffold` also removes option/answer lines, while `normalize_prompt` can alter wording, casing and layout. Tests must catch those unintended changes.

### F3 — Medium: the “dose curve” is a trajectory under one schedule

**Classification:** scientific interpretation and prospective analysis gap.

Batch-log lines 44–49 describe intermediate states of full-budget cosine-scheduled runs. They are not independently completed smaller-dose trainings. Exposure, learning rate, optimizer history and epoch progression vary together.

**Fix before use:** name the quantities as fixed-base-readout trajectory contrasts, distinguish them from EXP-017’s primary refitted W, and record each checkpoint’s actual cumulative loss/input tokens, step, epoch and learning rate. Use the recorded mapping **30/61/91 of 122** versus **31/62/93 of 124**, not a universal step mapping.

Keep seeds **0–1** throughout each trajectory, including its final endpoint. A five-seed final mean may be shown separately as known context, but must not create an apparent change from switching averaging populations. Two seeds provide weak training-variance estimation; checkpoints from one seed are dependent observations. Pointwise intervals do not supply a simultaneous monotonicity test.

Operationalize the draft pattern before scores, retain sign as well as magnitude, and avoid treating increasing `|Γ2|` in the opposite direction as familiarity support. Nonmonotonicity can contradict that registered trajectory prediction; it cannot reject every familiarity mechanism.

These C scores are permissible exploratory scores of preselected, non-decisive checkpoints. They cannot select a later run, seed, checkpoint or recipe. All findings must enter a later Strengthen pre-registration’s **What is already known** and **Limits**. A later rule deciding on these already-scored checkpoints cannot claim score blindness.

### F4 — Medium: historical reuse limits decomposition and “only” readings

**Classification:** scientific interpretation and prospective uncertainty gap.

Three new seeds against five stored `wild_free` seeds are numerically supported by the existing interval functions. Use all five reference seeds, their shared item draws and separate arm variances; do not manufacture paired three-seed differences or treat item draws as seeds.

**Fix before use:** pre-register reuse, exact reference artifacts and the new run order. Interleave the two new arms where practical. Preserve the limitation that new-versus-old comparisons confound rendering with host time and potentially execution environment; more historical seeds do not remove that confound. A concurrent reference retraining would exceed the authorised six-run scope.

The draft “carries most” and “near 0” phrases are not yet falsifiable categories. Define their operational meaning or retain them solely as descriptive predictions. The four conditions do not establish additive components, a mediated percentage or a general genre/template mechanism.

A failed positive stem criterion is not absence. “Template-level familiarity only” requires an explicit small-effect bound, not merely an interval crossing zero. If a report says an effect is “carried by” a component/subset, give the effect without it, its interval and n, following AGENTS §6. Name a threshold crossing when that is what depends on the component.

NLL alone is a fit/training diagnostic. It cannot establish capability-clear status or reproduce EXP-017’s MMLU-based routing. No new Stage 2 branch follows from EXP-019.

### F5 — Medium: executable scope and resource stops need completion

**Classification:** prospective integration and resource-control gap.

The extraction/cache path works, but the current orchestration is not an EXP-018/019 runner:

- `SFTArmsConfig` requires the two original rewrite directions and ≥ five seeds (`utils/config.py:588–605`).
- `run_stage2` assumes the original Γ1/Γ2 names and one common seed list (`stage2.py:49`, `493–523`).
- EXP-019 needs three new seeds and five historical reference seeds; EXP-018 needs fixed-readout trajectories and a new black-box scorer.

**Fix before use:** build explicit exploratory configs/orchestration while preserving primary validators. Reuse the tested estimators, fitting and accounting functions. Required tests must expose exact-prefix/content errors; response or ordered-ID drift; special-token injection; 2,048-token overflow; changed causal loss labels; dropped/reselected examples; packing/exposure mismatch; wrong checkpoint/adapter identity; L16/full-cache consumer mismatch; black-box token alignment, padding and option-order errors; trajectory population changes; and unequal-seed inference. Tests must also enforce reproduction and write-once outputs.

The Spark estimate is grounded: EXP-017’s ten measured training loops are approximately 7.8 h each, making six trainings plus NLL/overhead approximately 48 h. New-arm processed-token totals still need accounting-based scaling. The **60 h ceiling governs retries**: approximately 12 h of headroom cannot guarantee a full retry for every run.

The Mac extraction estimates inherit cache-timestamp estimates, not timed benchmarks. Black-box time is explicitly unmeasured and involves many repeated prefixes/options. The approximately 4 GiB local estimate is plausible from recorded all-layer cache and adapter sizes, but excludes unmeasured score/workspace overhead. Spark disk for retained quarter checkpoints and newly staged private inputs also needs checking. The recorded 56 GiB free-space value is historical, not verified live here.

Add explicit stops for:

- Identity, required checkpoint, cache, accounting or numerical-finiteness failure.
- Black-box sanity failure: stop its scientific reading, preserve outputs and continue independent authorised work.
- Insufficient remaining Spark time or disk before a run/retry; the 60 h cap overrides retry permission.
- Free-space checks before black-box output/staging as well as extraction.
- Numerical repair: return to build, commit/version and re-review the changed risk before resuming.

Distinguish routine repair inside this design from a scientific change outside the authorisation. Batch-log line 77 should not send every implementation correction back to the owner.

### E1 — Low: Γ1 subtraction is reversed in one parenthetical

**Classification:** editorial.

Batch-log line 15 correctly lists negative Γ1 points but describes them as “base − each `wild_free` seed.” EXP-017 defines Γ1 as **`wild_free` − base**.

**Fix:** correct that parenthetical only; preserve all numbers and Results.

## Limits

No network, Spark/SSH access, model loading, inference, training, extraction or real-data scoring occurred. `.env`, private endpoints, served identifiers, keys and restricted item text were not read.

This review establishes structural feasibility and identifies contracts for pre-registration. It does not validate the new arms, black-box construct, runtime or future results. Existing empirical numbers were checked against repository records, not recomputed. `make check` was not run; this read-only review changed no deliverable.

## Outcome

**Disposition: fix-before-use for `ef8c68e`.**

Recording fidelity and L16 feasibility pass. The authorised batch may continue from task 1; the findings must be resolved before use. No new owner scientific choice is required merely to complete these scoped protocols and record the authorised extension. Changes outside the envelope require a concrete owner packet.

**Full review: completed (owner-requested design/identification review of the B-2026-10-10 authorisation packet).** Pre-registration and numerical/training integration remain task 4. No Stage 2→3 transition is authorised.

Next: reserve IDs and complete EXP-018/019 planning, build and tests; obtain the fresh task-4 Codex review before any new score or training; run EXP-018, then EXP-019; write up and obtain the result review.

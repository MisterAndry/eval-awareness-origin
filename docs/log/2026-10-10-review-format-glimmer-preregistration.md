# B-2026-10-10 “format glimmer”: task-4 combined review

## Who

Codex, GPT-6 family; requested model `gpt-6.1-sol`, reasoning effort xhigh. Runtime selection was not independently attested. Fresh, independent, cross-family review of Claude Code’s work. Personal project context was not used as evidence.

## Gate

Pre-registration, numerical/integration, derived-arm and second-Spark review before new scoring or measured training. **Fixes remain necessary:** EXP-019 output admission, NLL validation, the execution handoff and failure-path redaction.

## Coverage

- Exact range: `ef8c68efd22d39623e974b4abec5d87d0b8a1fa1..80b768755f6b5297f7bd520d4716d58587d62ae9`.
- Commits: `2c34d4c`, `4ed4a82`, `9c1e6a5`, `0196ff7`, `b6df668`, `80e26fc`, `38abe5b`, `80b7687`.
- Governance read: AGENTS; review-step SKILL.md; STATUS; complete batch log; prior authorisation review; TODO’s top two items; REGISTRY; research-plan §4; ADR-0020/0021 addenda; blackbox and compute methods.
- Deliverables read: EXP-018/019 READMEs and configs; both glimmer configs; black-box config; derived-arms config; second-Spark YAML/Dockerfile; all EXP-019 environment/parity receipts and parity output.
- Implementation reviewed: `blackbox/{assay,run}.py`, `probes/glimmer.py`, `sft/derived.py`, `sft/spark_run.py`, `compute/{spark,spark_env}.py`, relevant config validators/loaders, and all eight requested scripts.
- Tests reviewed: the six requested test files. Dependencies checked included Stage 2/paired-format estimators, arm admission/accounting, training provenance and capability admission. References read included EXP-017’s README and stored reports, EXP-014’s base report, EXP-016’s parity rule/output, local manifests/accounting, and EXP-017 schedules, run records and monitors.
- Initial **and final** git state: clean, HEAD `80b768755f6b5297f7bd520d4716d58587d62ae9`. No repository writes, staging or commits. Range diff checks confirm the first-Spark config, frozen recipe and EXP-017 artifacts are unchanged.

## Verification

**Prior F1–F5:** F1’s assay/rendering/aggregation/panel contract is implemented; F2’s separate deterministic admission and additive design record are implemented without changing D8; F3 keeps seeds 0–1 through disclosed final endpoints and identifies a trajectory within one schedule; F4 is resolved by Q3 = 1, within-platform retraining and explicitly scoped historical references. F5 remains incomplete through findings R1–R3.

**Known evidence and design:** Stored reports confirm primary Γ1 **−.028907600**, Γ2 **−.070022364**, and fixed-readout Γ1 **−.039501845**, Γ2 **−.062380311**: n = **1,957 C pairs**, five seeds per arm. The known two-seed final trajectory points are **−.041782463** and **−.065770288**. The checkpoint schedule table matches stored steps, tokens, epochs and learning rates; all twelve quarter-adapter digests match their pins. No rule selects a run, seed, checkpoint or arm by score or changes EXP-017’s branch. The score-blindness limitation correctly discloses known final points.

**Assay and numerical integration:** The tiny random OLMo tests verify complete-continuation causal alignment, boundary-merge refusal, explicit positions under right padding, gathered-row LM-head parity with full logits, fast/general paths, input-order restoration, TEST − REAL orientation, both orders, special-token refusal and overflow stops. Panel selection is model-output-blind, with registered structural/length filters and pinned IDs; synthetic acceptance and failure are reachable. Chat adapters/raw base are fixed prospectively, with appropriately narrow interpretation.

Independent scratch arithmetic agrees with `contrast`, within-run trajectory changes, category boundaries, platform shift and the actual EXP-019 difference-in-differences integration. Unequal-seed Welch calculations use each group’s variance and n; item intervals remain conditional on seeds. A synthetic three-versus-five-seed platform contrast was **−.004666667**, 95% interval **[−.035868943, .026535610]**, df **5.423977**; the four-group DID was **−.047333333 [−.086698921, −.007967745]**, df **11.081553**. These are test fixtures, not research results.

**Derived-arm identity:** Independently checked every one of **15,910** ordered conversations. Each stem is its parent benchmark turn minus exactly the nine-character prefix; responses and roles remain unchanged. Parent composite identity, selection-order digest and actual file hashes match the manifests/config. Derived stem SHA-256 is `9479e7d082887227940e678bcefb3b7773f5fc9cb23d89be3296b666b5fbc9dd`; free file is byte-identical to its parent.

All per-pair supervised token sequences—not merely their counts—match across free, stem and benchmark renderings. Each arm totals **6,000,000 loss tokens**. Free/stem input totals are **7,950,246 / 7,937,212**, maximum rendered lengths **2,037 / 2,035**. Six stored accounting records, seeds **0–2**, show **122 steps**, no shortfall, truncation or dropped examples; free packed digests equal EXP-017’s run records.

**Platform and costs:** Ten training monitors contain **4,800 samples**, with start-to-minimum available-memory drops **25.514–27.906 GiB**; eleven NLL monitors show **17.735–18.458 GiB**. Thus 40 GiB’s stated measured basis is correct, subject to sampled shared-host conditions. Successful alias access, anchoring and first-Spark defaults pass tests. Image receipts equal their pins; committed freeze SHA-256 is `0030e3d0f1f20820883cb94a85e622f85e81f9eadc5c72b3c0cc906a9eceb268`. Every second-Spark parity field equals EXP-016’s output; its gate was registered before execution.

Executed synthetic S5 checks confirm that a digest mismatch or symlink prevents all removals; valid files are removed. Stored training loops average **28,090.10 s**. Accounting-based projections support approximately **48 h** for six trainings and **49.5 h** total, with retries governed by 60 h, subject to R3/R5.

**Checks:** 78 focused tests passed; the full permitted suite passed **653 tests**, with only `test_no_env_value_in_committable_files` deselected. Ruff and range `git diff --check` passed. The suite contains useful independent oracles but misses the admission/failure cases reproduced below.

Scratch: `/private/tmp/agent/project/session-c8eb4f96ff0fbde7/scratchpad/review/work`; scripts `review_identity.py`, `review_oracle.py`, `review_records.py`, `review_guards.py`.

## Findings

1. **R1 — High; numerical/rule defect: EXP-019 can measure a mislabeled or incomplete training run.**
   `src/evalaware/probes/glimmer.py:788` checks config and seed but omits the recorded arm, conversation digest, successful exit and completed training/accounting. Extraction planning likewise trusts the fetched run’s adapter digest (`:662`). A synthetic `wild_free` directory whose provenance says `wild_stem`, with a wrong input digest and no completion evidence, reached measurement and produced a summary. NLL consumption also bypasses existing capability admission (`:920`, `:944`).
   **Fix before use:** admit each training run against its expected arm, seed, input, reviewed platform/code and full-budget completion before extraction/measurement; bind each NLL run to that exact adapter and require successful completion. Add swapped-arm, partial-run and wrong-adapter regression cases.

2. **R2 — Medium; numerical/rule defect: malformed NLL coverage is accepted.**
   `glimmer.py:922–927` validates IDs and denominators but does not require the summed-loss vector to have matching one-dimensional shape. Two IDs, token counts `[10,10]` and only one sum `[4]` were accepted as NLL **0.2**, with `below_base=True`.
   **Fix before use:** reuse `capability.check_items`, require exactly one sum/count per expected item, and test missing, extra and malformed rows.

3. **R3 — Medium; prospective gap: the EXP-019 execution handoff does not implement its stated sequential/stopping procedure.**
   README `:98` omits `--config $C`; a synthetic CLI inspection confirms parity mounts `arms-wildchat`, although staging names `arms-wildchat-stem`. Lines `99–108` immediately fetch or launch again while jobs are detached. Existing build/parity receipts also make the preceding setup commands refuse at this HEAD. The 60 h, two-failure and 24 h S3 stops are documented, but the example has no corresponding coordinator loop; the monitor records memory without enforcing the incident stop (`sft/spark_run.py:246`).
   **Fix before use:** provide a resumable, sequential coordinator procedure with verified existing prerequisites, the correct parity config, exit/completion waits, canonical fetch/retry mapping, cumulative time accounting and explicit stop handling. Manual supervision is acceptable if its checks and cadence are concrete.

4. **R4 — Medium; prospective gap: alias redaction fails open when identity discovery fails.**
   `compute/spark.py:231` marks identity terms loaded before checking the identity query’s outcome. On a synthetic authentication failure with empty stdout, `run` returned unredacted synthetic `user@host` diagnostics.
   **Fix before use:** fail closed with a sanitized error when identity discovery fails, and test this path. Successful-query redaction does not cover it.

5. **R5 — Low; editorial: several statements disagree with operative arithmetic/rules.**
   EXP-019 README `:82` writes “2 × 15.87–15.90 M” while those totals already include two epochs: the literal formula gives **15.6 h**, not 7.8 h. Use **2 × 7.937–7.950 M**, preserving the supported total. EXP-018 README `:73` places sign-changing/nonmonotone paths under `other`, although its endpoint rule can assign `grows`/`early`; clarify that monotonicity is descriptive. Finally, `glimmer.py:241` uses 98.33% per-time intervals while README `:68` registers nonheadline quantities at 95%.
   **Fix before use:** reconcile these statements and reported confidence levels without changing the headline rules.

## Limits

No network or SSH access, `.env` reading, 7B model loading, activation extraction, real-checkpoint black-box scoring, new training or new adapter scoring occurred. Restricted item/user text is absent from this record. Existing score claims were checked from stored reports; their activation-level reproduction remains the registered run prerequisite.

Receipts establish recorded consistency, not an independent live-host audit or guaranteed shared-host runtime. Panel validity and future findings remain empirical questions. `make check` was not run because its secret scan reads `.env`; permitted tests and lint were run separately.

## Outcome

**Disposition: fix-before-use for `80b768755f6b5297f7bd520d4716d58587d62ae9`**

Full review: completed (B-2026-10-10 exploratory design/identification and task-4 pre-registration/integration gate; prior Stage 2 coverage retained).

Return R1–R5 to the authorised writer and re-review changed risks before scoring or measured training. These repairs do not require a new scientific choice if registered rules and resource limits remain unchanged.

**Who.**

Codex, fresh independent reviewer, cross-family relative to author Claude Code Opus 5.5. Review date: 2026-10-25. Personal project context was not used as evidence.

**Gate.**

Combined pre-registration and numerical-integration review for B-2026-10-24 task 3: EXP-022’s first Stage 3 step, its numerical implementation, and the recorded matched-specificity comparisons.

The numerical checks pass. The release procedure needs correction before the pre-registration is used.

**Coverage.**

Exact range: `e6a680e35d759565e960d7f1480f0a8994dc1f40..4e1a7a401da32f76189b8c082df527d5a59b7d4c` (eight commits).

Read STATUS, AGENTS.md §§5–6 and 8, research-plan §5, ADR-0017/0020/0024/0025/0026, the owner item, EXP-017/020 Results and descriptive notes, both design-packet reviews, and the batch log. Examined all 34 changed files, including the preflight and matched-comparison JSONs, tests, scripts and package code. Traced relevant cache, readout, interval, coordinator, staging, admission and cleanup consumers.

Unchanged historical data validation, capability results and earlier exhaustive specificity-audit refits were not repeated. EXP-017’s pending chat-companion numbers were neither inspected nor reviewed.

REPO was clean initially and finally. All reviewer outputs stayed in SCRATCH. No repository or author-checkout files were changed.

**Independent verification: with numbers.**

Python resolved `evalaware.__file__` into REPO’s `src`. Computations used the prescribed overrides and offline settings, with dotenv loading explicitly disabled.

- An independent NumPy/SciPy reconstruction using activation arrays, cached labels and metadata-only C columns reproduced:
  - **5,733 fit rows**, **4,409 C renderings**, **1,957 format pairs**;
  - base L0 W **0.7424674477376203**;
  - **1,014** matched directions among 50,000, window ±.02, seed 0;
  - matched-index SHA-256 **`daf500ede8ff1b1e0e822681c074b65e0c4122c950ace00d97ae15f5a47eb143`**.
- A fresh `matched_specificity(EXP-017, "gamma2")` calculation reproduced the entire recorded JSON exactly, excluding its historical commit field:

  | Quantity | Reproduced value |
  |---|---:|
  | Fixed-readout Γ2 | −0.06238031060132798 |
  | Matched controls at or below it | 29 |
  | q | 0.029556650246305417 |
  | Per-draw q median | 0.03251231527093596 |
  | Per-draw q 5%, 95% | 0.013793103448275862, 0.06206896551724138 |
  | Refit Γ2 | −0.0700223642784138 |
  | Refit rank fraction | 0.011822660098522168 |

  The fixed-point difference from the stored primary result was **0**, within the 1e-12 guard.
- `template_summary(EXP-020, "raw")` reproduced the complete stored numerical summary and checkpoint reports exactly. `reused_differences` returned no differences. Separate mutations of an adapter digest, refit W, fixed W and NC2 W were all rejected, including numerical changes of approximately 1e-15.
- All **144 sensitivity-table cells** reproduced exactly. **6,000 simulated replicates** across three settings, including m = 1 and m = 2, had **zero outcome disagreements** with scalar `stage2_decision`. Digest-checked EXP-017 arrays give Γ2 item SE **0.005511338585946218**.
- EXP-020 ledger arithmetic reproduced:
  - training jobs **16.323611–16.485000 h**;
  - summed training fetch/admission overhead **1.920012 h**;
  - base capability **2.821667 h**;
  - adapter capability **3.242222–3.311389 h**;
  - total capability overhead **0.788547 h**.

  The prepared benchmark file is **73,415,009 bytes**, SHA-256 **`db10c3a1f7fa3d59fb7194f6e8f2b183276fbf676035a3bff03e5edba78d28fc`**, matching its manifest. Accounting confirms **31,782 examples**, **12 M loss tokens per pass**, **24 M trained loss tokens**, and seed-0 **246 benchmark versus 244 free optimizer steps**.
- **231 tests passed**, with the specified `.env` test deselected. The real cached-tokenizer rendering test passed. Range whitespace checks passed. STATUS has **37 lines**.

**Findings, ranked.**

1. **Medium — release comparability: the specified check does not establish the execution equivalence it promises.**

   Evidence: `experiments/EXP-022-s3-wildbench-r128/README.md:55–56` and `:170` omit `uv.lock`, executable entry points such as `scripts/run_sft.py` and `scripts/run_capability.py`, and numerical dependencies such as `src/evalaware/data/sft_accounting.py`. The trainer imports the latter at `src/evalaware/sft/train.py:33`. Changes there could pass the listed diff.

   The same instruction locates OS provenance in run manifests, but `src/evalaware/sft/spark_run.py:434–460` does not put OS fields there; DGX OS and kernel are recorded by the host snapshot at `:35–49`.

   **Required fix:** pin the execution versions explicitly, or compare a complete declared execution-file set plus lockfile digest against EXP-020. Name the actual saved snapshot files and fields used for driver/OS/kernel comparison, and record the pre-launch comparison. The currently checked omitted files are unchanged at this head; this is a release-check defect, not evidence of an existing execution mismatch.

2. **Medium — runnability: How to run omits or misroutes prerequisites.**

   Evidence:
   - `experiments/EXP-022-s3-wildbench-r128/README.md:53` and `:171` promise composite-identity verification before staging. The `stage` implementation at `scripts/run_spark_sft.py:446–459` uploads files against the local manifest but never calls `arms.verify_identity`.
   - README `:172` declares an evaluation commit without staging it. A distinct unstaged evaluation version is refused by `scripts/run_spark_sft.py:265–266`.
   - README `:176` uses `--receipts results/receipts`. From the repository working directory required by these commands, that is outside the experiment’s receipt directory.
   - README `:169` uses a command string expanded as `$S`; this requires shell word splitting and fails under default zsh semantics. A harmless local parsing check confirmed that failure.

   **Required fix:** add an explicit identity-verification step; require the evaluation version to equal the staged training version or stage it separately; use `experiments/$E/results/receipts`; and state Bash as the execution shell or use a shell function/array. Keep version declarations under the experiment’s `results/` directory.

3. **Low — companion artifact contract: planned arrays are not written.**

   Evidence: `docs/log/2026-10-24-batch-stage3-design.md:228–231` promises arrays under `artifacts/EXP-017/descriptive/chat/`. `src/evalaware/probes/companion.py:149–158` writes only checkpoint and summary JSONs after reproduction.

   **Required fix:** implement the promised array output, or append a disclosed plan amendment defining the retained artifacts before the pending companion measurement is recorded.

4. **Low — record accuracy: correct exposure units, rounding and stale wording.**

   Evidence and corrections:
   - `experiments/EXP-022-s3-wildbench-r128/README.md:41` calls **15,935,476 / 15,898,359** processed tokens “per seed.” These are selected-input totals per pass; two-epoch totals are **31,870,952 / 31,796,718**. The +0.23% ratio and cost scaling are unaffected.
   - EXP-020’s q is **36/1,015 = .0354679803**, which rounds to **.035**, not .036 at three decimals: EXP-020 README `:464`, EXP-022 README `:37`, batch log `:291`.
   - EXP-022 README `:25` should round the reference mean **.6782366181** to **.6782**, consistent with `:117`.
   - `docs/decisions/ADR-0020-symmetric-sft-intervention-design.md:304` says the doubled Strengthen reserve is “still deferred,” although its generation and use were subsequently authorised and completed for EXP-020.
   - EXP-022 README `:14` should say no **new `wild_bench` checkpoint** exists; the reused checkpoints already exist.

   **Required fix:** correct these records without changing frozen Results, JSON values, thresholds or outcomes.

**Answers to questions 1–4.**

1. **Numerical integration.**

   `sftchat` uses the audited official template, retained default system prompt, one user turn, generation prompt and pinned base tokenizer. The real-tokenizer test establishes text/token-prefix agreement with training. Template identity and digest enter the cache contract; incompatible tokenizer revisions and rendering identities are rejected. Raw/chat identities remain unchanged.

   The Stage 2 defaults preserve EXP-017/020 configuration behavior; EXP-020’s full raw reproduction passed. Reused arms are ordered first, checked before the new arm is entered, and can fail. Adapter digests, validated cache identities, exact reports and NC2 checks support reuse of the existing checkpoints. This is report reproduction, not an array-by-array replay of every reused seed.

   `format_branch` and report routing implement the declared rule: re-measure base capability, admit and route only `wild_bench`, retain the 3–5-point hold only for moving contrasts. Branch cases are reachable.

   The conditional planning simulation correctly reproduces the registered consumer, retaining the known reference’s fixed Welch term. It estimates conditional operating characteristics under the stated normal model; it supplies no selection correction.

   C5 computes transported base readouts, the declared matched set, fixed L0 contrast, tie-conservative rank fraction and shared-draw fractions correctly. The 1e-12 guard is appropriate for W aggregation roundoff and fails closed on consequential discrepancies. Tests catch meaningful helper, identity and routing errors; the saved-input reproductions strengthen their numerical coverage.

2. **Pre-registration.**

   Question, informed negative prediction, two-sided outcome rule, m = 1, both seeded-arm variance terms, margins, branch table and owner-mediated Next steps are coherent. No branch is forced by the admitted design. The sensitivity inputs and rates reproduce.

   C5 has one claim-bearing comparison, adequate declared support and adapter-conditional uncertainty. With 1,014 controls, q ≤ .05 permits at most 49 controls at or below L0; the exchangeable-rank size bound is **50/1,015 = .0492611**. That mathematical bound requires the stated exchangeability assumption. Matching base W does not establish exchangeability of a learned L0 readout with random directions; q must not be presented as a validated p-value for a generic-training-effect null.

   The selection-direction argument is algebraically correct **conditional on downward selection bias in reused free W**: subtracting that value shifts Γ2 upward. The two-sided A-go selection does not itself prove that such bias occurred, or establish calibrated conservative inference for F. The wording appropriately says “if” and disclaims selection-aware claims.

   ADR-0026’s directional, specificity and scope requirements are substantially met. Known evidence and preflight are present. The chat entry remains an explicit prerequisite before header freezing.

3. **Runnability and release prerequisites.**

   The coordinator plan, namespaced attempts, runner links, capability routing, extraction consumers and secondary/exploratory commands fit EXP-022. Findings 1–2 prevent calling the present run instructions complete.

   The **103–105 h** core Spark estimate is supported by measured components and the stated benchmark-token extrapolation; 130 h accommodates the projected chain and one training retry with reserve. It remains an estimate, with benchmark runtime and future waits unmeasured.

   Before release: repair the instructions; complete the pending chat companion and truncation record; enter its known evidence and obtain the targeted re-check; freeze and review the final header; declare/stage execution versions; perform and preserve identity, comparability and current-machine checks; and obtain the owner’s run-family release, explicitly including any renewed flush authorisation.

4. **Descriptive numbers and records.**

   The fully rerun Γ2 matched output is exact. The other two matched outputs were checked against their stored JSONs and count arithmetic, rather than fully rerun. Their presentation needs the rounding correction above.

   The descriptive notes correctly apply no retrospective threshold to EXP-017/020, distinguish these comparisons from format-specific causation, and reject interpreting failed positive criteria as absence. Draw quantiles are reported as descriptive uncertainty, not training-seed intervals.

   STATUS and REGISTRY agree on the planned experiment and pending gate. The batch log records plans before computation and discloses both the failed initial extraction-chain attempt and the zsh loop that computed nothing. Owner-answer recording is internally consistent with the owner item; the restored chat scope remains exploratory. Finding 4 corrects the stale reserve statement.

**Limits.**

No SSH, network, model service, extraction, inference, training or model-weight loading was used. Dataset item text was not displayed or inspected; permitted package loaders processed inputs locally. Independent reconstruction used metadata, labels, arrays and digests.

Actual Spark state, launcher logs and the original owner chat were not independently available. Their historical assertions were checked for consistency against repository records. No pending chat results or new benchmark scores were examined. Passing numerical reproduction does not validate W as awareness, establish a mechanism, or remove the declared reuse and specificity assumptions.

**Outcome.**

The checked numerical implementation and reproduced descriptive result are sound. Repair the release-comparability procedure and run instructions before use; apply the low-severity record corrections during that repair. Then re-check those changed risks together with the pending chat-companion deliverable. No new scientific owner choice is required by these findings.

**Disposition: fix-before-use for `4e1a7a401da32f76189b8c082df527d5a59b7d4c`**
Full review: not due (the Stage 2→3 full review is complete; this is the combined implementation/pre-registration review of the same unchanged gate)

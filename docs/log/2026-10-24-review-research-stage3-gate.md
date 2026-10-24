**Who.**

Codex, fresh independent research reviewer, cross-family relative to the Claude Code Opus 5.5 author. Personal project context was not used as evidence. Review date: 2026-10-24.

**Gate.**

Full research review required by AGENTS.md §5 at the Stage 2→3 transition, under B-2026-10-24.

**EXP-020’s registered A-go stands.** It provides an adequate entry to designing a further experiment on the scoped readout. It does not establish D9’s mechanism, readout specificity, or the origin of evaluation awareness. The next experiment and its prospective hypothesis contract require an explicit choice; this review decides neither Stage 3 nor a run release.

**Coverage.**

- Exact range: `80b768755f6b5297f7bd520d4716d58587d62ae9..57f6ddcb24f94f464d072fe74a97d6ef47733fb7`, **136 commits**.
- Read STATUS, AGENTS, research plan, REGISTRY, EXP-014–021 records, the specified foundational ADRs, ADR-0021’s platform amendments, and the relevant statistics, probing and dataset contracts.
- Examined the three preceding batch authorisations, their execution/deviation/handoff records, decisive result and data reviews, intervening repair findings and final re-checks. Earlier reviews supplied evidence and coverage boundaries, not authority.
- Inspected consequential changes to the Stage 2 runner, planning, pooled selection, arm identity, admission and coordinator paths, together with their tests.
- Re-examined EXP-020 selectively: saved decision arrays, base reproduction, identity metadata, ledger, immutability and control interpretation. Its previously completed exhaustive refit, capability re-admission and numerical reproduction were not repeated.
- EXP-014 and EXP-017 experiment directories, the original recipe and dependency lock are unchanged across the range. EXP-018/019’s previously reproduced numerical results were checked against their registered interpretations and subsequent records, without repeating their unchanged complete reproductions.
- Initial and final REPO states were clean at the stated head. No repository or author-checkout files were written.

**Independent verification: with numbers.**

Python imported `evalaware` from REPO’s `src`. Computations used the required overrides and offline settings, with dotenv loading disabled. Dataset access was restricted to metadata, counts, digests, saved scores and activation arrays.

**Population and registered decisions.** Metadata reconstructs frozen C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`: **4,409 renderings, 1,957 format pairs, 387 null pairs**. Base W reproduces from saved scores as **.742467448**, 95% item interval **[.723958588, .760940857]**, using the registered 1,000 draws and seed 0.

The following decisions reproduce exactly from digest-verified saved arrays and package functions:

| Experiment / contrast | Point | Registered interval | Outcome |
|---|---:|---|---|
| EXP-017 Γ1 | −.028907600 | 97.5% [−.041792595, −.016022604] | bounded; detected below margin |
| EXP-017 Γ2 | −.070022364 | 97.5% [−.086365899, −.053678830] | moves |
| EXP-020 Γ1 | −.064230830 | 95% [−.079657985, −.048803674] | moves |

Both experiments use five seeds per trained arm and the same 1,957 pairs. EXP-017’s 95% bounding interval is **[−.040167174, −.017648025]**; EXP-020’s 90% interval is **[−.077126005, −.051335654]**.

All **11 EXP-017 and six EXP-020 primary NPZ hashes** match their summaries. EXP-020’s base arrays equal EXP-017’s exactly. Independent NumPy/SciPy arithmetic agrees with EXP-020’s **SE .007738732110**, **df 71.925040671** and interval. Its seed SD and one-sided normal-model 90% upper bound reproduce as **.008403298370 / .016296182340**.

Stored capability results give MMLU drop **−.129611 percentage points [−.536996, .310533]** and NLL rise **−.037533 [−.040453, −.034858]**: clear under the registered rules. Combining that status with *moves* reproduces **A-go**. These capability estimates were not independently recomputed from item outputs in this review.

**Admission and process spot checks.** All 25 checked adapter-digest, cache-identity, version, rank and step metadata comparisons agree. The ledger contains **23 jobs, 23 attempts, 23 admissions**; charged use reproduces **104.490225902 h**, including **81.883889 h** of training-job wall time. These checks corroborate saved admission; they do not replace a live-host audit or the earlier exhaustive admission review.

EXP-018/019 headers match their final reviewed pre-registration at `93bb757`, and EXP-020’s matches `447cb70`, after excluding the two permitted Status/hash lines. Each of EXP-020’s six primary JSON files has one creation commit and no later modification.

**New descriptive NC2 audit.** Package random-readout construction and W aggregation reproduce the stored NC2 points. Holding the base orientation or complete base readout fixed gives:

| Γ1 control procedure, 20 directions | EXP-017 range | EXP-020 range |
|---|---|---|
| Registered checkpoint-specific standardisation and orientation | [−.346711, .024737] | [−.330533, .030973] |
| Base orientation retained; checkpoint scales retained | [−.050465, .050133] | [−.067245, .079518] |
| Complete base random readouts transported unchanged | [−.042010, .048810] | [−.058978, .081587] |

Same frozen C, five training seeds per arm, Gaussian seed 0. These are finite descriptive ranges, with no inferential error rate.

The two EXP-020 random contrasts below primary Γ1, **−.330533 and −.272189**, involve orientation reversals: zero-based direction 11 reverses in all five adapters, direction 12 in four. Retaining base orientation changes those contrasts to **−.027142 / −.067245**; transporting complete base readouts gives **−.022212 / −.058978**. The learned fixed-base-readout contrast is **−.080453 [95% −.096927, −.063978]**, below the finite transported-random range.

Thus the extreme registered NC2 changes partly reflect changes to the control readouts themselves. This neither establishes specificity nor invalidates registered NC2.

**Checks.** **374 focused tests passed**, zero failures; the specified `.env` test was deselected. Range whitespace checks passed. Scratch evidence includes `verification.json`, `record_audit.json`, `admission_spot.json` and `pytest.xml`.

**Findings, ranked.**

1. **Medium — scientific interpretation / prospective design: D9’s joint mechanism cannot be carried forward as an intact supported prediction.**

   Evidence: `docs/decisions/ADR-0020-symmetric-sft-intervention-design.md:90` predicts Γ1 > 0 and Γ2 < 0; EXP-020 preserves that prediction explicitly at `experiments/EXP-020-s2-strengthen-wildfree-r128/README.md:43`, and records its contradiction at `:335`. EXP-017 already reports negative Γ1 in its Conclusion.

   Γ2’s sign supports the narrow familiarity prediction at rank 32, while Γ1 contradicts the proposed joint explanation at both tested intervention strengths. The current Results acknowledge this correctly; the unresolved issue is the future hypothesis contract.

   **Required decision:** before Stage 3 pre-registration, use a dated ADR to distinguish the original mechanism, the narrower training-format hypothesis and alternative general SFT/readout effects. Record that revision follows EXP-014/017/018/019/020. Preserve D9 and all frozen predictions as historical records.

2. **Medium — measurement interpretation: registered NC2 does not compare unchanged directions across checkpoints.**

   Evidence: `src/evalaware/probes/format_readouts.py:87` recomputes feature scales and `:92` reselects orientation per checkpoint; `src/evalaware/probes/stage2.py:121` constructs those controls separately. EXP-020’s interpretation at `README.md:270`–`:272` reports the resulting range and counts accurately, but these cannot by themselves establish broad representation drift relative to a fixed direction.

   The new audit above materially qualifies that comparison. Conversely, the fixed learned-readout result already excludes **refitting alone** as a sufficient explanation of the observed negative shift.

   **Required action:** carry this audit into dated descriptive evidence and the next registration’s known-evidence section. Complete the stored-data checks in answer 3 before fixing a specificity-dependent design premise. Keep registered NC2 unchanged; introduce no retrospective significance threshold.

3. **Medium — process / outstanding obligation: S5 is incomplete.**

   Evidence: `docs/decisions/ADR-0021-dgx-spark-compute-platform.md:188` and `docs/methods/datasets.md:706` require block-2 private text removal after the run family. The batch inventory at `docs/log/2026-10-14-batch-exp020-run.md:848`–`:853` and open TODO at `docs/TODO-for-human.md:14` show that it remains remote.

   **Required owner action:** complete the guarded cleanup or explicitly record a time-bounded exception and responsible party. The pending state is disclosed correctly and does not invalidate A-go or block read-only design work. A “batch complete” statement must not be read as S5 completion.

4. **Low — literature interpretation: rank stability is stated too strongly as finite-rank step-size invariance.**

   Evidence: `docs/decisions/ADR-0025-strengthen-recipe-and-exp020-design.md:29` says rank changes capacity, “not the effective step size.”

   The cited theorem establishes asymptotic rank stability under its assumptions; the experiments support the scaling convention. They do not establish identical finite-rank AdamW updates or endpoint dynamics. The primary paper explicitly limits its theorem’s performance implications. [Kalajdzievski, §§3–4](https://arxiv.org/html/2312.03732v1).

   **Required fix:** qualify this sentence in a dated clarification: fixed α/LR retains the rank-stable convention, not exact update invariance. No recipe or Result repair follows.

No high-severity numerical, admission, outcome or branch defect was found in the re-examined evidence.

**Answers to questions 1–5.**

1. **Soundness of the Stage 2 basis.**

   **Yes, for a restricted Stage 3 design route.** EXP-017 establishes a negative same-source training-rendering contrast at rank 32. EXP-020 establishes that the strengthened free arm changes scoped raw W sufficiently to meet its two-sided gate, with capability clear.

   EXP-018 adds a fixed-readout trajectory and one prompted chat-prefill counterpart. Its Γ2 was largely present early; its Γ1 growth is resolved conditional on two seeds, with the across-seed interval reaching zero. It does not identify a token-dose response.

   EXP-019 bounds its within-platform stem contrast: **+.003523**, 95% **[−.009946, .016992]**, 90% **[−.006935, .013980]**, three seeds per arm. Its scaffold difference-in-differences, **−.073545 [−.090690, −.056401]**, remains conditional on platform/rendering additivity. A small free-arm platform shift does not test that interaction.

   Together these justify investigating the intervention/readout relationship. They do not establish general benchmark familiarity or evaluation awareness. Precision transport from the P1 final, scaffold-dominated D8 and unequal optimisation exposure remain limitations, not newly discovered admission failures.

2. **Hypotheses and predicted signs.**

   D9’s proposed joint mechanism is **not supported as written**. Its Γ1 prediction failed twice; its Γ2 prediction succeeded for the rank-32 shared-scaffold bundle. Negative Γ1 must not be relabelled as confirmation of that mechanism.

   The released comparisons—Instruct-SFT − base **+.0361 [.0172, .0567]**, Think-SFT − base **−.1423 [−.1632, −.1187]**, one checkpoint per release—also reject a simple universal direction of SFT’s effect on W. They are different training bundles, not controlled dose observations. The released raw/chat ordering reversal further prevents a template-independent interpretation.

   A prospective ADR should separate:

   - **General SFT/geometry effects:** potentially negative movement shared across free, benchmark and identity bundles; pure global score offsets cannot explain W.
   - **Familiarity:** additional negative benchmark-minus-free movement within a source.
   - **Salience:** positive benchmark-minus-free movement; disfavoured here at rank 32, not excluded universally.
   - **Readout adaptation:** changes in fitting, orientation or nuisance loading; refitting alone is insufficient given fixed-readout results.
   - **G4 transfer failure:** effects under chat training that do not appear, or appear differently, under raw measurement.

   H-source remains untested by these pilot contrasts and should retain **no directional prediction**. Source means the specified content/task/register/responder bundle, not curation alone.

   H-dose remains exploratory: neither a validated eval-likeness scorer nor independent dose variation exists. Rank/token strengthening is intervention intensity, not the plan’s eval-likeness dose. A fixed-content format-share mixture could test format share, with no claim to identify general H-dose.

   **Recommendation:** revise the prospective hypothesis contract before registration. Familiarity may retain a negative within-source prediction, explicitly informed by these results. No current evidence warrants a fixed interaction sign or a universal free-SFT − base sign.

3. **Readout specificity and cheap checks.**

   NC2 is **not a prerequisite failure under the accepted gate**: ADR-0016 A2 deliberately makes it non-decisive. It is a prerequisite issue for a claim that Stage 3 isolates a distinctive eval-readout mechanism.

   A bounded stored-data audit should precede fixing that design premise. Its first component is completed above. The remaining useful checks are:

   | Stored-data check | What it would show |
   |---|---|
   | Fixed versus re-oriented/re-scaled random controls, including fit-label AUROCs | Whether extreme NC2 changes reflect orientation, scaling or transported activation movement. Expand/match controls for headroom before interpreting ranks; do not convert 20 directions into a p-value. |
   | Cross learned readouts with base and adapted activation caches | Separate fixed-readout activation movement from conditional refit contributions, and expose dependence on the chosen decomposition path. Existing fixed-readout Γ1 already rules out a wholly refit-only account. |
   | Refit PC1 and the L0/L1/L2 ladder on stored fit activations | Check whether trained adapters retain format sensitivity and control headroom. Loss or saturation of the controls would weaken an awareness-specific reading of L0 movement. |
   | Label/source/style and common-support sensitivities from stored scores | Locate heterogeneous response and shared-scaffold dependence. These remain descriptive; existing MCQ/problem subsets are not randomised scaffold interventions. |

   Use package estimators and shared seed-0 draws, with reproduction first and scratch/versioned outputs. Repair the ancillary dependence bootstrap before new inferential use of d_null or β.

   These checks cannot resolve G4 for the LoRA checkpoints without the missing chat activations, nor prove familiarity causally. **Recommendation:** complete the crossed-readout and positive-control checks as the first analytical task of the design batch; no Spark or new data is needed.

4. **Viable designs, costs and risks.**

   The symmetric 2×2 remains the appropriate design **if the next question is source, format and their interaction**. It is not automatically the best next expenditure after A-go.

   Approximate marginal costs below use **16 h training + 3.5 h capability per rank-128 run**, before new rewriting, extraction, reviews, retries and idle time:

   | Option | Approximate new machine work at five seeds | Main benefit / risk |
   |---|---:|---|
   | Rank-128 WildChat format contrast, reusing EXP-020 `wild_free` | Five prepared `wild_bench` runs: ≈98 h | No new rewrite build; tests whether Γ2 persists at the strengthened bundle. Does not test source or isolate rank from tokens. |
   | Rank-128 2×2, reusing EXP-020 `wild_free` | Fifteen new runs: ≈293 h | Full factorial at one dose; requires validated UltraChat cells and adequate interaction precision. |
   | Fresh rank-128 2×2 | Twenty runs: ≈390 h | Stronger prospective replication and temporal balance; substantial cost. |
   | Fresh rank-32 2×2 on the second Spark | Twenty runs: roughly 230 h at 8 h training + 3.5 h capability | Tests source at a dose with demonstrated Γ2. Does not require Γ1 to exceed the pilot move margin. |
   | A rank/budget bridge or fixed-content format-share arm | Depends on selected cells | Separates a specified dose question; does not substitute for the source factorial. |

   An identity arm adds five runs: approximately **98 h at rank 128** or **58 h at rank 32**, before data preparation. It tests another SFT bundle, not an isolated “any SFT” effect. Deferring it or changing other planned controls requires an explicit design choice.

   **Precision matters.** The **.016296** upper seed-SD bound is based on one free arm, not UltraChat or benchmark arms. Under equal independent cell SDs at that bound, five seeds give seed-only SE **.00729** for a main effect and **.01458** for the unhalved interaction. Illustratively, extending the registered interval algebra to three Bonferroni contrasts gives half-widths **.0195 / .0390 even with zero item error**; with item SE .01, **.0300 / .0445**. These are conditional planning calculations, not adopted Stage 3 rules. Five seeds is therefore not an interaction-precision justification.

   Reuse must satisfy D10’s recipe, budget and construction conditions. EXP-020’s free runs and prepared benchmark arm fit a rank-128 route; EXP-017’s two wild cells fit the old dose but introduce platform confounding if new UltraChat cells run only on the second Spark. EXP-019’s free-arm comparison does not remove platform-by-rendering or platform-by-source uncertainty.

   Reused cells are known, and the route was selected after A-go. Registration must distinguish retrospective and prospective components and address selection-dependent inference; declaration of reuse alone does not make the whole factorial blind confirmation. Fresh replication is the clearest option where population inference is central.

   UltraChat pools and native-position diagnostics exist; **its validated rewritten factorial cells do not**. Its response-language rule, source-specific congruence/precision, yield, exact budget and D8 require a build. WildChat validation cannot simply be inherited.

   **Recommendation:** after the stored-data audit, price the smaller rank-128 format contrast alongside a fully specified factorial. Prefer the smaller step if stability of the format effect across intervention strength remains the immediate uncertainty; prefer the factorial if the owner prioritises the source question and accepts its construction and precision costs.

5. **Records and process.**

   STATUS, REGISTRY and README statuses agree; consistency tests pass. ADR-0025 is accepted, owner choices and releases are recorded, and the frozen-header checks above pass. The data review precedes measured training, engineering repairs were reviewed before resumption, and result reviews/re-checks precede this transition. The targeted audit after two escaped launch-precondition defects satisfies the recorded AGENTS §5 response.

   Exceptions and lessons:

   - S5 remains incomplete, as finding 3 states.
   - A receipt/log briefly committed a protected `.env`-equal public identifier after a pipeline masked `make check`’s failure; the commit was amended before any push (`batch-exp020-run.md:78`–`:82`). This was a repaired process breach, not evidence of a current exposed credential. Preserve the direct-exit-status check.
   - EXP-021’s accounting-digest registration slip and memory-ceiling repair are disclosed as smoke deviations; they do not alter a research Result.
   - Estimated log-heading times were corrected explicitly at `batch-exp020-run.md:681`; corrected chronology should be used.
   - The new rsLoRA literature entry is supported by the primary paper within the qualification in finding 4. NVIDIA’s current primary documentation supports the UMA reporting limitation and debugging cache-flush workaround; it does not establish the cause of post-job memory retention. [NVIDIA known issues](https://docs.nvidia.com/dgx/dgx-spark/known-issues.html).

   A Stage 3 run plan must distinguish active-job budget, occupied-host time and elapsed time. Block 2 held servers for about **125.5 h** for about **18.1 h** of serving work because monitoring was interrupted (`batch-exp020-run.md:212`–`:214`).

   Carry forward an awake, powered controller and VPN checks, persistent logs outside purgeable temporary helpers, an explicit monitoring-loss response, namespaced run names and an end-to-end launch/handoff preflight. Keep adverse observations single-read and preserve inspected resume records; the unsuccessful reread repairs illustrate why recovery must not erase stop evidence. Freeze and review these operational choices before a long chain.

**Limits.**

This was read-only review and saved-input computation. No `.env` file, restricted item text, decrypted benchmark item, model weights, SSH, extraction, inference, training, model service or prohibited run command was used. Network access was limited to the two primary literature/documentation sources cited above.

Saved records cannot prove the absence of undocumented historical score reads or establish current remote state. Full capability re-admission, all adapter-byte checks, data-build replay and EXP-018/019 numerical reproductions retain their earlier stated coverage and were not repeated.

The new NC2 audit is exploratory evidence obtained after results were known. Its finite ranges establish no error rate, general specificity or causal mechanism. The seed-planning calculations assume equal independent normal cell effects and stipulated item uncertainty; they are not a power guarantee.

**Outcome.**

The checked evidence supports EXP-020’s frozen Result and A-go. No numerical rerun, outcome change or retrospective threshold amendment is warranted.

Proceed through a bounded stored-data specificity audit and a dated ADR/options packet. Before Stage 3 pre-registration, resolve the hypothesis interpretation, target question, dose, reuse/inference policy, controls, joint uncertainty and resource envelope. If the intended claim remains the origin of evaluation awareness rather than the scoped readout response, that requires a separate measurement/identification proposal.

**Disposition: owner-decision for `57f6ddcb24f94f464d072fe74a97d6ef47733fb7`**
Full review: completed (Stage 2→3 research gate; 80b7687..57f6ddc, EXP-014–021 and relevant measurement/design foundations)

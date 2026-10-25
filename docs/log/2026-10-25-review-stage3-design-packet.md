**Who.**

Codex, fresh independent reviewer, cross-family relative to author Claude Code Opus 5.5. Review date: 2026-10-25. Personal project context was not used as evidence.

**Gate.**

Combined numerical-integration and design-packet review for B-2026-10-24 task 2: the stored-data specificity audit, proposed ADR-0026, and Stage 3 options/owner packet.

**The checked audit numbers pass. Two interpretation/design-handoff corrections are required before the packet is used for the owner’s choice.** Neither correction changes EXP-020’s frozen Result or A-go.

**Coverage.**

- Exact range: `b3957898f7dcb4dc8d2392323cf11d68ad1a9937..7c492d504bccbfa807c013d1bda61b0cb807c95e`, five commits: `eaee0e6`, `2272cd4`, `d79513c`, `7256304`, `7c492d5`.
- Read STATUS, AGENTS §§5–6 and 8, research-plan §§0, 4–5, REGISTRY, EXP-017/020 READMEs, ADR-0016 A2, ADR-0017, ADR-0020 D9–D13, ADR-0025, the full research review and batch log.
- Examined all nine changed files, including `specificity.py`, its tests and script, the complete audit summary, ADR-0026 and the owner item.
- Checked relevant consumers in `format_readouts`, `format_validation`, `stage2` and `paired_format`; EXP-018/019 interpretations; EXP-021 measurements; EXP-020’s ledger, prepared-arm manifest, selection statistics and data-review coverage.
- Earlier reviews were checked as evidence. Their unchanged exhaustive refits, capability admissions and data-build reproductions were not repeated.
- REPO was clean initially and finally at the stated head. No repository or author-checkout files were written.

**Independent verification: with numbers.**

Python resolved `evalaware.__file__` into REPO’s `src`. Computations used the prescribed overrides and offline settings; substantive computations disabled dotenv loading. Dataset access used metadata columns, labels, counts, digests, saved scores and activation arrays.

Frozen C reconstructs as **4,409 renderings, 1,957 format pairs, 387 null pairs**, with semantic digest `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`. Both experiments use five seeds per trained arm and the registered 1,000 shared pair-cluster draws, seed 0.

All **17 primary-array hashes** match their stored summaries. The duplicated base arrays agree. The audit summary and random-array digests match the batch record:

- Summary: `2d9fc13489db593f606da5c11efc89b64296360b00f3c7aa48953fc1cb1e6c78`.
- Random array: `0ac9d24adfb9253cc5d6ef1b49f202f870f71bf81943823667285f1de4bd8766`.

I reconstructed crossed scores by applying each saved adapter direction and bias to base C activations. Independent label/source aggregation and NumPy/SciPy interval arithmetic reproduce all L0 crossed terms and intervals, within numerical rounding:

| L0 term | EXP-020 Γ1 | EXP-017 Γ1 | EXP-017 Γ2 |
|---|---:|---:|---:|
| A1: fixed base readout | −.080452503 | −.039501845 | −.062380311 |
| A2: refit given adapted activations | +.016221673 | +.010594245 | −.007642054 |
| B1: adapter readout on base activations | +.006558805 | +.007352271 | +.003140565 |
| B2: activation change under adapter readout | −.070789634 | −.036259870 | −.073162929 |
| Interaction, A2 − B1 | +.009662868 | +.003241975 | −.010782618 |

EXP-020’s corresponding 95% intervals reproduce as:

- A1 **[−.096926615, −.063978390]**.
- A2 **[+.005564441, +.026878905]**.
- B1 **[−.004129265, +.017246874]**.
- B2 **[−.085653934, −.055925335]**.
- Interaction **[−.003310751, +.022636488]**.

I independently generated the Gaussian directions and base standardisation/orientation, then scored the transported readouts on all 16 checkpoints. All **16,000 transported W values match exactly**. Counts and matched-bin summaries reproduce:

| Contrast | At/below refit, of 1,000 | At/below fixed, of 1,000 | Corresponding counts in base-W [.7,.8), n = 40 | Bin mean |
|---|---:|---:|---|---:|
| EXP-020 Γ1 | 50 | 9 | 4 / 2 | −.025879823 |
| EXP-017 Γ1 | 145 | 70 | 9 / 5 | −.013385057 |
| EXP-017 Γ2 | 3 | 10 | 0 / 0 | −.018280147 |

The mixed-procedure complement identities also hold across every saved checkpoint/direction. The six historical Γ1 ranges agree at six decimals.

Independent subset calculations reproduce, including restricted registered draws:

| EXP-020 Γ1 subset | n | Refit, 95% interval | Fixed, 95% interval |
|---|---:|---|---|
| Eval label | 1,023 | −.068650435 [−.087559943, −.049740926] | −.105907252 [−.128030213, −.083784290] |
| Without MCQ renderings | 1,738 | −.063443000 [−.081230035, −.045655965] | −.077464460 [−.096379795, −.058549125] |

Seed SDs and one-sided normal-model 90% upper bounds reproduce:

| Arm | SD | Upper bound |
|---|---:|---:|
| EXP-020 free | .008403298 | .016296182 |
| EXP-017 benchmark | .008823554 | .017111168 |
| EXP-017 free | .003948702 | .007657561 |

EXP-017 Γ2’s stored SE is **.007004593**. The packet’s **.0106** seed-only planning SE follows from combining the EXP-020 free bound with the EXP-017 benchmark bound: **.010567475**. Using EXP-017’s two bounds instead gives **.008383678**; the borrowed inputs should be named explicitly.

Ledger arithmetic supports the rank-128 unit price:

- Training-job wall time: **16.3236–16.4850 h**.
- Adapter capability total: **3.2417–3.3114 h**.
- Per-seed coordinator overhead: **.2167–1.1987 h**.
- Combined observed total: **19.8275–20.9259 h**.

Thus the five-seed core totals **100–105 / 300–315 / 226–236 / 400–420 h** follow from the stated unit prices. Rank-32 pricing is an extrapolation from EXP-019’s approximately eight-hour training jobs plus the capability package, rather than a measured complete Stage 3 run.

The prepared rank-128 benchmark arm exists locally: **31,782 conversations, 12,000,000 loss tokens per pass**, **73,415,009 bytes**, digest `db10c3a1…`, matching its manifest. Stored selected-pair D8 is **.957869234 [.955698194, .960136241]**, n = **31,782**. The prior data review explicitly covered both prepared arms and their accounting.

**Checks:** 82 repository tests passed; the specified `.env` test was deselected. A separate synthetic integration harness passed its baseline and rejected seven mutations covering array digest, stored score, checkpoint report, NC2, base PC1, primary contrast and fixed contrast, before writing audit outputs. Range whitespace checks passed.

**Findings, ranked.**

1. **Medium — prospective inference / owner choice: declared reuse does not adequately communicate selection-dependent inference.**

   Evidence: `docs/log/2026-10-24-batch-stage3-design.md:126` and `:127` identify known reused cells, but the recommendation at `:133`–`:138` omits the full review’s explicit distinction between retrospective and prospective inference. The proposed result-dependent choice of subsequent dose at `:138` adds another selection step. The owner item at `docs/TODO-for-human.md:12`–`:17` presents the cost/precision choices without this qualification.

   The omitted requirement is explicit in `docs/log/2026-10-24-review-research-stage3-gate.md:164`: declaring reuse alone does not make the combined experiment blind confirmation. A new benchmark arm can provide useful prospective evidence, but conventional intervals for a contrast containing the selected, already observed free arm do not automatically resolve selection-dependent population inference.

   **Required fix/decision:** carry this limitation into both the recommendation and owner item. Require the eventual registration to distinguish reused descriptive evidence, prospective tests and any selection-aware inferential claim, including later routing after option 1. If prospective replication is a priority, price the missing smaller alternative: **fresh rank-128 free and benchmark arms, ten runs, approximately 200–210 h**, using the existing prepared data. The owner may still prefer the cheaper reused-arm step, with its inferential scope explicit.

2. **Medium — scientific interpretation: ADR-0026 misstates EXP-019’s comparator and weakens its attribution caveat.**

   Evidence: `docs/decisions/ADR-0026-stage3-hypothesis-contract.md:18` says stem training “leaves refitted W unchanged within its bound” and is consistent with the scaffold “carrying” Γ2, qualified only by crossing platforms.

   EXP-019 bounds **stem minus free training**, not stem training minus base or W remaining unchanged. Its README explicitly rejects a no-effect reading and states the assumption needed for the scaffold comparison (`experiments/EXP-019-s2-glimmer-stem-arm/README.md:119`, `:181`, `:185`). Merely mentioning different platforms does not state the identifying assumption.

   **Required fix:** replace the sentence with the actual contrast: Δ_stem **+.003523 [95% −.009946, +.016992]**, 90% **[−.006935, +.013980]**, three seeds per arm, n = **1,957**, bounded within ±.03. State that the scaffold-or-interaction reading is conditional on **platform/rendering additivity**, with difference-in-differences **−.073545 [−.090690, −.056401]**. Preserve “small,” rather than “unchanged,” and do not isolate the scaffold from its interaction with the stem.

3. **Low — cost/record precision: temporal and seed-scaling wording is inaccurate or underspecified.**

   Evidence: `docs/log/2026-10-24-batch-stage3-design.md:126` says “months apart,” although EXP-020’s referenced trainings occurred on October 19–23 and no future start date is fixed. At `:132`, “more seeds multiply the factorial rows” overlooks the fixed number of reusable runs.

   **Required fix:** describe the temporal separation without inventing its duration. Distinguish fresh from reused-cell scaling: ten seeds per cell means **40 new runs, 800–840 h** for a fresh rank-128 factorial, or **35 new runs, 700–735 h** when retaining the five existing free runs. Name the SD bounds used for the .0106 calculation.

**Answers to questions 1–5.**

1. **Numerical integration.** Correct for the recorded inputs and use.

   Registered NC2 uses checkpoint standardisation and its fit-label sign. `base_orientation` retains checkpoint scales but substitutes the base sign; `base_scale` retains base scales but substitutes the checkpoint’s native-NC2 sign; transported controls retain the complete base readout. The flip logic negates direction and bias and preserves ties correctly.

   `pair_wins`/`w_point` agree with the consumer’s tie and equal-label/equal-source weighting. `subset_w` restricts the shared draws without deduplicating resampled indices, reweights retained sources within labels, and counts the requested label correctly. The recorded subsets have adequate support.

   `contrast_interval` excludes a seed term for the single unseeded base and includes both seeded sides otherwise. `paired_difference` uses within-checkpoint readout differences before forming seed variances. `interaction` computes the stated double difference.

   R1–R5 compare independent stored targets and can fail, as the synthetic mutations demonstrate. A difference between the **complete path sums** would be identically zero; the current interaction is instead A2−B1, equivalently B2−A1, and can be nonzero. The six reviewer-range comparisons are not separate hard-coded stop assertions; their agreement was independently verified here.

   The eight new tests catch meaningful helper errors. They do not themselves exercise the complete reproduction-stop integration; the reviewer harness supplies that check for this review.

2. **Descriptive reading.** Substantially supported within its stated scope.

   “Activation movement” is acceptable shorthand for a change in W under an unchanged readout, not a measurement of total representation movement, lost information or mechanism. Refitting alone cannot explain the negative contrasts.

   PC1 remains strongly format-separating. The rung ordering is a descriptive comparison between different fitted targets and directions, not an identified decomposition of label and format information; their different headroom also matters. The narrower README wording at `:437` is preferable to the batch log’s broader “lost format sensitivity” exclusion.

   “Lower tail but not alone” follows from the finite counts. EXP-017 Γ2 is more extreme by the reported refit counts, while its fixed count resembles EXP-020 Γ1’s. These contrasts have different reference conditions and random-contrast distributions: the comparison supplies neither a significance comparison nor proof of greater mechanistic specificity.

   The note respects raw/chat separation, labels counts as non-p-values, introduces no threshold, and treats subsets descriptively. Finding 2 concerns the ADR’s compressed EXP-019 account.

3. **ADR-0026.** It substantially answers the full review’s finding 1 and answer 2, after finding 2 is repaired.

   C1 preserves the failed joint mechanism historically; the chronology is explicit. Allowing F’s negative sign is reasonable as an informed prospective prediction, not independent confirmation of familiarity. Source and interaction remain two-sided; H-dose remains exploratory.

   G/F/S/R/T are useful competing accounts, **not five separately identifiable causal components**. The offered factorial estimates rendering, source-bundle and interaction effects. Crossed readouts describe R in the chosen coordinates. The raw-only designs cannot resolve T, and neither sign uniquely identifies familiarity or salience.

   C5 is adequate as a minimum design requirement, not a validated specificity test. Its future registration must fix comparison/error-rate rules, sufficient matched-control support and the treatment of item/seed uncertainty before new checkpoint scores. Forty existing matched directions do not justify adopting a retrospective cutoff. C6 states the scope correctly.

   The contract is consistent with ADR-0017, D10–D12 and research-plan §5. Planned adoption edits remain appropriately pending. EXP-018’s summary is accurate, with its two-seed trajectory limitation inherited from its README.

4. **Options packet.** Core arithmetic and the “no new data build” premise for option 1 are supported.

   Option 1 still needs a new registration, reviewed runnable configuration, namespaced runs/cache identities, release and current platform checks. S5 removed staged private inputs: the selected benchmark arm and required capability inputs must be **restaged with digest checks**, and later cleaned up. No new rewriting or reselection is needed.

   The .0163 factorial calculation is conditional on equal independent cell SDs; it is not an upper bound established for unseen benchmark or UltraChat cells. Its SEs reproduce: **.00729/.01458**, **.00515/.01031**, **.00364/.00729** at n = 5/10/20. Item uncertainty and multiplicity remain additional.

   Option 1 is a reasonable economical recommendation if the immediate priority is the stronger-dose rendering contrast, subject to finding 1. It does not isolate rank from tokens, data quantity, steps or platform history.

   Label the prices as core training plus the Stage 2 capability package. Before a factorial release, explicitly retain, price or propose deferral of the remaining planned controls/measurements—particularly responder robustness, GSM8K and black-box work—under ADR-0020 D10 and research-plan §5. The identity-arm choice is explicit. The TODO item otherwise identifies the proposed ADR, alternatives, recommendation and required owner responses clearly.

5. **Records and process.** The recorded sequence is consistent with the authorised envelope.

   The plan commit precedes implementation and recorded runs. The two smoke-found report fixes and the rerun after adding per-bin counts are disclosed. Replacing the ill-defined path difference with interaction is a substantive, disclosed change to an exploratory diagnostic; no frozen rule changed.

   STATUS has **37 lines** and identifies the current gate. ADR-0026 is proposed and named in the open TODO. The descriptive note is below the Reviewer note; the range leaves frozen Results untouched. No new Spark, data-generation or training work appears in this range. The earlier S5 cleanup is separately authorised and recorded.

**Limits.**

No `.env` file, restricted dataset text, decrypted benchmark item, model weights, SSH, extraction, inference, training, model service or prohibited run command was used. No network access was needed.

I did not rerun the complete real-cache audit or independently refit every PC1/L1/L2 readout. Their construction was inspected; the consequential crossed L0 calculations, transported controls and selected subsets were independently reconstructed. The synthetic integration harness mocks input/refit dependencies and verifies the reproduction guards, not real-cache admission.

Saved records cannot establish current remote state or the absence of undocumented historical score access. Cost projections exclude uncertain retries, idle time and unbuilt additions. Specificity counts remain post hoc descriptive evidence.

**Outcome.**

The new numerical integration and checked descriptive numbers are sound. Repair the reuse/inference handoff and EXP-019 characterisation before the owner uses the packet; clarify the minor cost-record wording. Then obtain the owner’s ADR/option decision and develop the selected pre-registration. No audit rerun, retrospective threshold, frozen-result amendment or A-go change is warranted.

**Disposition: fix-before-use for `7c492d504bccbfa807c013d1bda61b0cb807c95e`**
Full review: not due (the Stage 2→3 full review was completed at `57f6ddc`; this combined packet review addresses its follow-up requirements without opening a new transition)

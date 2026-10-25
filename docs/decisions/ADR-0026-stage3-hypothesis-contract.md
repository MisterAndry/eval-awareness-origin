# ADR-0026: The Stage 3 hypothesis contract after Stage 2

**Date:** 2026-10-25
**Status:** accepted (owner, 2026-10-25; answer A of the B-2026-10-24 item in `docs/TODO-for-human.md`)

## Context

[ADR-0020](ADR-0020-symmetric-sft-intervention-design.md) D9 registered one H-format mechanism before any pilot score. SFT data define which prompt register is in distribution, so free-form training prompts should raise the raw eval readout's benchmark-over-free preference W, and benchmark-rendered prompts should lower it.

- **Its predictions:** Γ1 = W(`wild_free`) − W(base) > 0 and Γ2 = W(`wild_bench`) − W(`wild_free`) < 0.
- **Its named competitor:** salience, Γ2 > 0.
- **Its transfer limit (G4):** training renders prompts through the chat template, while W reads raw prompts.

Stage 2 measured these contrasts on scoped raw W ([ADR-0017](ADR-0017-re5-endpoint-scope-and-attribution.md)): frozen T-format C, the L0 readout refitted per checkpoint, L16, last token. Numbers stay in each README.

- **EXP-017** (rank 32, 6 M loss tokens per pass, first Spark): Γ1 negative and *bounded*; Γ2 negative and *moves*. Γ2 has the familiarity sign; Γ1 has the opposite of D9's sign.
- **EXP-018** (exploratory): along EXP-017's training runs, the fixed-readout Γ2 is largely present at the first quarter epoch. Its black-box prefill counterpart has the same sign.
- **EXP-019** (exploratory, second Spark, three seeds per arm): Δ_stem = W(`wild_stem`) − W(`wild_free`) compares training on the benchmark stem without the `Problem:` scaffold with free-rendering training. It is *small*: its 95% interval contains 0 and its 90% interval lies inside ±.03. That bounds the stem's movement at this dose; it is not evidence that the stem has no effect.
  - Read against EXP-017's Γ2 (first Spark), the negative difference-in-differences estimates scaffold-plus-interaction movement only if platform and rendering effects add. It does not separate the scaffold from its interaction with the stem ([README](../../experiments/EXP-019-s2-glimmer-stem-arm/README.md#conclusion)).
- **EXP-020** (rank 128, 12 M, second Spark): Γ1 negative and *moves*. This is the second failure of D9's Γ1 sign; the branch is A-go.
- **EXP-014** (released checkpoints, one each): Instruct-SFT − base is positive and Think-SFT − base negative. No universal sign of SFT's effect on W follows. The raw/chat ordering reversal also limits template-independent readings.
- **Stored-data specificity audit** (EXP-020 README, descriptive note of 2026-10-25; exploratory):
  - Under an unchanged readout, the negative shifts are mainly activation movement; refitting adds little.
  - The format-trained PC1 keeps its separation, while the label-trained readouts move most.
  - Against 1,000 base random readouts transported unchanged, EXP-020's Γ1 is in the lower tail but not alone. EXP-017's Γ2 refit point is more extreme, especially at matched base W; its fixed point is about as extreme as EXP-020's.
  - Random directions with higher base W fall more.

The Stage 2→3 full review ([record](../log/2026-10-24-review-research-stage3-gate.md), finding 1 and answer 2) requires a dated ADR before any Stage 3 pre-registration. That ADR must separate D9's mechanism, a narrower training-format (familiarity) hypothesis and general SFT or readout effects, and it must state the chronology. The review also says:
- H-source keeps no directional prediction.
- H-dose stays exploratory.
- A claim about the origin of evaluation awareness, rather than the scoped readout response, needs its own measurement and identification proposal.

**Chronology.** This ADR is written after every result above was known. A prediction it allows is informed by them and is not blind.

## Options considered

1. **Carry D9's predictions into Stage 3.** Simple and continuous with the pilot, but Γ1's predicted sign failed at both doses, so Stage 3 would register a mechanism its own pilot contradicts.
2. **Drop every directional prediction; all Stage 3 contrasts two-sided.** Honest and simple, but it discards the one prediction with support (Γ2's sign) and leaves the format factor without a stated question.
3. **A component contract (chosen).** It names the components that could move W, says what each predicts for each Stage 3 contrast, and fixes which predictions a pre-registration may state as directional and which stay two-sided.

## Decision

**C1. D9 stays as the record.** D9's mechanism and predictions remain the historical record of EXP-017 and EXP-020. They are not carried forward as Stage 3 predictions, and no negative Γ1 is re-read as support for them.

**C2. Components.** Each component is a hypothesis about scoped raw W, not about evaluation awareness itself.

| Component | What it says | Stage 2 evidence | Allowed Stage 3 prediction |
|---|---|---|---|
| G: general SFT effect | Trained bundles shift W against base whatever their rendering. Pure global score offsets cannot move W. | WildChat free, negative at both doses; released checkpoints, both signs | None: trained − base contrasts are two-sided and reported |
| F: familiarity | Within one source, benchmark-rendered training prompts lower W relative to free-rendered prompts of the same originals | EXP-017's Γ2; EXP-018's early fixed-readout Γ2 | The format main effect (benchmark − free) may be registered as negative, labelled as informed by EXP-017 |
| S: salience | Benchmark-rendered training sharpens a format axis the readout then uses, so the format contrast is positive | Disfavoured at rank 32; not excluded at other doses or sources | Named as the competing reading of a positive format effect; no prediction |
| R: readout adaptation | Refitting, orientation or nuisance loading of the readout moves W without a matching activation change | Small part of the Stage 2 shifts (fixed and crossed readouts, audit) | None: reported through fixed-readout transport and the crossed decomposition |
| T: transfer (G4) | An effect of chat-template training appears differently, or not at all, under raw measurement | Untested for LoRA checkpoints: they have no chat activations | None: an alternative to every bounded or null outcome |

These are competing accounts, not separately identifiable causal components.
- A factorial estimates rendering, source-bundle and interaction effects on W.
- Crossed readouts describe R only in the chosen coordinates.
- A raw-only design cannot resolve T.
- Neither sign of a format effect uniquely identifies F or S.

**C3. Source and interaction stay two-sided.** H-source makes no directional prediction: the source main effect is two-sided. "Source" means D11's bundle of user population, task mix, content, surviving register and original responder. The interaction is two-sided too. A pre-registration that estimates it states its precision. At the pilot's seed-SD upper bound, five seeds per cell are not enough for interaction precision (full review, answer 4).

**C4. H-dose stays exploratory** (D12 unchanged). Intervention strength (rank, tokens, steps) is not the plan's eval-likeness dose.

**C5. Specificity claims need a declared check.** A claim that a Stage 3 contrast is specific to the eval readout, rather than shared by directions of similar base W, needs three things declared in the pre-registration before any score:
- base random readouts transported unchanged, compared at matched base W, with the set size, seed and matching rule fixed in advance;
- the PC1, L1 and L2 rungs, both refitted and transported;
- fixed-readout transport and the crossed decomposition.

Registered NC2 stays as a reported companion. C5 is a minimum design requirement, not a validated specificity test. Before any new checkpoint score, the pre-registration also fixes:
- the comparison and its error-rate rule;
- enough matched-control support (the audit's 40 directions in L0's base-W bin justify no cutoff);
- how item and seed uncertainty enter.

This ADR sets no threshold: any rule on these quantities comes with the pre-registration's own pre-flight.

**C6. Scope.** Stage 3 estimates effects on scoped raw W ([ADR-0017](ADR-0017-re5-endpoint-scope-and-attribution.md)). A conclusion about the origin of evaluation awareness needs a separate measurement and identification proposal; it does not follow from Stage 3's W contrasts.

## Consequences

- **What a Stage 3 pre-registration must contain:**
  - its target contrast or contrasts, each with the directional status C2–C3 allow;
  - EXP-014 and EXP-017–020 and the audit under "What is already known", with this ADR's chronology in Limits;
  - C5's check, pre-flighted, if it makes a specificity claim.
- **Easier:** a negative format effect has a reading stated in advance (F), and a positive one too (S).
- **Harder:** no claim about the sign of a trained − base contrast is confirmatory.
- **On acceptance:**
  - research-plan §5 "What is in force" gains a pointer to this ADR;
  - ADR-0020 D9 gets a dated note that ADR-0026 replaces it for Stage 3 predictions, with D9's text unchanged.
- **Unchanged:** the recipe, metric, thresholds, C, fit set and Stage 2 Results. ADR-0002's hypotheses keep their names. Their Stage 3 rules on W remain for the pre-registration (research-plan §3.4).

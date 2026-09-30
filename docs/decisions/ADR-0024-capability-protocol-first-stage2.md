# ADR-0024: Capability protocol for the first Stage 2 measurement

**Date:** 2026-09-30
**Status:** proposed; **C1 answered** by the owner 2026-09-30 (option 1); C2 and C3 open (owner item in `docs/TODO-for-human.md`; bundled with the training-release packet of batch B-2026-09-30)

## Context

ADR-0002's Stage 2 rules keep two capability clauses: Go needs an MMLU drop of at most 3 points, and "Recipe broken" fires at an MMLU drop above 5 points or a held-out perplexity rise. ADR-0017 (R-E5 readiness table) retains both thresholds but requires, before the affected pre-registration: pinned subset and version, prompts, scoring, comparator, uncertainty, a perplexity-rise policy and a route for the unresolved 3–5-point gap, which may not be forced silently into Go or Strengthen. ADR-0023 S1 keeps these as prerequisites of the training release. `evals.capability` is a stub; no capability number of any checkpoint exists in this project, so no option can be checked on stored scores.

The first measurement trains `wild_free` and `wild_bench`, five seeds each (ADR-0020 amendment S1); base is the reference. The thresholds below are ADR-0002's and are not changed here.

## Options considered

**C1. Route for an MMLU drop above 3 and at most 5 points** (Γ1 would otherwise read Go).
1. **Owner decision with a prepared packet (recommended).** No automatic Go and no Stage 3 launch; the Γ1/Γ2 outcomes and their readings are reported as registered, with the capability cost beside them. Keeps ADR-0002's two thresholds and makes the gap an explicit stop rather than a hidden branch.
2. **Treat as recipe-broken.** Conservative; applies the stricter rule to a range ADR-0002 did not assign to it.
3. **Treat as satisfied (Go).** Uses the laxer reading; contradicts Go's own "≤ 3".

**C2. Perplexity-rise policy.**
1. **Held-out assistant NLL against base, interval above zero (recommended).** A rise means the arm's seed-mean token NLL on held-out WildChat responses exceeds the base's, with the 95% interval of the difference above 0. SFT on WildChat should lower it, so a rise is a clear failure signal and noise alone rarely triggers it.
2. **A relative margin** (for example a ratio above 1.05). Needs a margin chosen without data.
3. **Drop the perplexity clause.** Changes ADR-0002's rule; not recommended.

**C3. Measurement specifics (proposed pins; the implementing build fixes exact versions before any capability score).**
- *MMLU:* lm-evaluation-harness, pinned version, task `mmlu` (all 57 subjects, test split), 5-shot, log-likelihood accuracy on raw prompts (no chat template), bf16, the same settings for base and every adapter. Drop = base accuracy minus the arm's seed-mean accuracy, in percentage points. Decisions use the point drop against ADR-0002's thresholds; an item-bootstrap × seed interval is reported beside it.
- *Held-out perplexity:* 1,000 eligible WildChat originals from pool positions beyond the pilot frame (never rewritten or trained), native prompt and original response rendered with the audited A1 template, loss on the response and its closing `<|endoftext|>` only, no truncation (2,048). Token-weighted NLL per checkpoint; the difference arm − base with a 95% interval from an item bootstrap nested with the five seeds.
- *IFEval:* reported companion only (lm-eval `ifeval`, chat template, greedy, stop at `<|endoftext|>`), strict and loose prompt-level accuracy.
- *Where and when:* on the Spark after the training runs, sequentially with other jobs; costs measured with the unscored smoke adapter before the release packet.

## Decision

Proposed: C1 option 1, C2 option 1 and the C3 pins. Nothing is adopted until the owner answers.

**Owner answer (2026-09-30, TODO item):** C1 = 1. An MMLU drop above 3 and at most 5 points stops for an owner decision with a prepared packet. C2 and C3 have no written answer yet; the ADR is accepted as a whole only when they are answered.

## Consequences

- The Stage 2 pre-registration copies the adopted clauses verbatim, with the pinned versions and a pre-flight (every branch reachable, including C1's owner stop).
- `evals.capability` is built with tests (MMLU driver, held-out NLL, IFEval) and exercised on the smoke adapter, whose numbers enter no claim.
- The research plan's §2.4 (D) line points to this ADR once accepted.

## Limits

No capability number exists yet, so the options could not be checked descriptively. MMLU 5-shot on raw prompts measures knowledge retention of the LoRA model in base-model format; it is not a chat-capability test. The held-out NLL shares its source with the training data (WildChat), so it detects breakage, not general language-model damage.

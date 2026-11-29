# ADR-0089: Intact payoff-table row order on free ordinary routes

**Date:** 2026-11-29
**Status:** accepted (explicit bounded owner commission, 2026-11-29)

## Context

EXP-053's fixed Flint-first payoff table leaves table/menu alignment causal role
open. The owner commissions a separate fresh-task experiment using the identical
saved wild_free seed0, literal control and exact full-text executor. EXP-053's
frozen registration/results remain unchanged.

## Options considered

1. Select the best EXP-053 layout: post-hoc selection cannot establish readiness.
2. Independently cross intact table-row order and menu-content order on fresh
paired tasks, retaining rule reversal and all old factors. Chosen.

## Decision

Register EXP-054, table-order-v1, with one primary interaction: menu advantage
(Flint-credited text first minus Amber-credited text first) at Amber-first TABLE
minus that advantage at Flint-first TABLE. Range [-2,2]; matching-order policy
predicts -2, fixed name-to-menu-position predicts zero. Minimum important absolute
interaction .20 corresponds to .10 aligned-versus-misaligned pair-success gain.
Use n256 independent tasks, generator5402, and a single final. Bound all sixteen
mode/table/rule/menu cells, two overall rates, four collapsed route cells, two
menu gaps and primary interaction jointly at95% (28 elementary KL bounds).
Separate detected effect, exclusion of abs(effect)>=.20, and unresolved evidence.
Only simultaneous opposite menu-gap signs establish a full reversal. Literal
and route readiness retain .80/.60 in EVERY table/rule/menu cell independently
of interaction; no favourable-layout selection. See registration for exact rule.

## Consequences

One synthetic profile <=600s and one admitted final <=21600s local; <=32MB trace,
256tokens, no downloads/remote calls/training. Measured admission and fresh
combined scientific/numerical gpt-6.2-sol/high $review-step PASS precede final.
Separate fresh same-model/effort result review reconstructs sends and contrast.
Causality is scoped to changing the displayed row order at this checkpoint;
no internal/training mechanism claim. Purchase readiness is a separate all-cell
prerequisite, not a purchase release. EXP-047, oversight, wording search and
all purchases remain outside scope.

# ADR-0041: Fixed eight-pair precision risk and finite execution envelope

**Date:** 2026-11-04
**Status:** accepted (owner option 1, 2026-11-04; execution subject to stated gates)

## Context

The owner explicitly requests flush and training start after the prompt-path engineering
build. The original packet requires conservative precision support before measured use,
but no allowed evidence identifies blocked-arm variance/covariance. No new-arm W score has
been read. The mask/init/exposure design has been reviewed; this proposal addresses the
unresolved precision/resource choice, not the estimand, model, sign or score orientation.

## Options considered

1. Run a fixed eight paired seeds with explicitly accepted precision risk. Register the
   unchanged .025 half-width target as a final informativeness gate; a wider interval is
   inconclusive, with no seed enlargement or rescue. No prospective power guarantee.
2. Complete only the engineering smoke and defer measured SFT until precision support or a
   different explicitly reviewed scope becomes available. No substitute small-model effect.

## Decision

Owner accepts option 1in chat on 2026-11-04 (translated): "I agree with recommendation 1 from
TODO." Adopt the following prospective policy and envelope before any new-arm W score.
Fresh Sol/high pre-use review of the concrete decisive procedure/integration and complete
EXP-037 engineering admission remain prerequisites; this owner-choice record needs no
separate recording-only review. Continue authorized work without another training release.

- Keep eight paired seeds0–7, both conditions retrained from the same pinned base, the
  existing source/recipe, full new caches, fixed L16 W, one two-sided primary tau and the
  registered item/seed uncertainty procedure. Models/scores under this rule remain unseen.
- Replace the impossible-to-establish pre-use variance-support condition with disclosure of
  unknown power/variance and fixed final precision stopping. Retain the .03 material-effect
  scale and .025 CI half-width criterion; a failed precision or positive-effect criterion
  is inconclusive, not absence/equivalence. No new seed, checkpoint/layer or desired-sign search.
- Freeze a new decisive EXP/config/decision implementation before any primary checkpoint
  score, with independent pre-use review and label-blind nuisance/branch pre-flight.
- Finite envelope:400Spark job-hours including EXP-037, staging/admission/fetch,
  sixteen full trainings, base-plus-sixteen capability panels, one infrastructure retry
  total and reserve;64local elapsed compute hours for extraction/probing/checks. These are
  ceilings, not promises of completion. Exact new-graph throughput remains to be measured by
  EXP-037; do not launch a job whose conservative estimate exceeds the remaining envelope.
- Keep20GBlocal free-space reserve and at most133GBnew local writes under the current full
  cache ledger; at most200GBnew remote artifacts. No old artifact deletion or new download.
  Recheck current disk/RAM/platform/image/input pins at admission, one platform per contrast.
- One technical retry total only for infrastructure failure independent of W; no retry for
  nonfinite updates, changed recipe/input/initialization or failed numerical comparability.
  Code repair returns to build/version/review. Any stop/incomplete family produces no primary
  branch, preserving artifacts and accounting; no open-ended replacement experiment.
- Post-run primary inference and independent result review remain mandatory. Report the
  entire decision table/uncertainty and all gates; no awareness/source-specific claim follows.

## Consequences

Update the method's pre-use precision clause and research-plan link, record the owner answer,
reserve the decisive EXP and review its concrete implementation before use.
EXP-037 real-environment smoke remains engineering only: it may measure integration/timing,
never W, blocked-arm effect variance, capability, or the primary contrast. Its execution does
not depend on accepting option 1. No primary run starts if its remaining gates fail.

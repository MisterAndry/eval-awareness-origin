# ADR-0032: One bounded context-probe iteration successor

**Date:** 2026-11-02
**Status:** accepted (coordinator decision under owner delegation ADR-0031; targeted independent pre-use gate required)

## Context

EXP-027 obeyed its registered engineering stop: one permuted-label C=10 inner-CV fit raised a convergence warning at the fixed 1,000-iteration cap. Thirty fits were reserved, 29 completed. One true-label final weight exists, but the joint fitted freeze was not reached and no held-out-from-fit score was calculated. Its original immutable stop, source inputs and design remain final. This is not a failed context-information criterion; no test profile exists.

## Decision

Create EXP-028, one separately registered successor under the same cache-only diagnostic question and batch envelope. Increase **only** max_iter from 1,000 to 10,000 in a versioned config. Keep the default existing logistic solver/tolerance, standardisation/raw-unit mapping, C grid, four grouped folds/seed, original-index split, same within-parent permutation, positive orientation, source pins, four-parent K/D slices/bootstrap and all interpretation restrictions. Fit all 34 procedures anew; do not resume/mix the previous weights or select a solver/probe/seed after scores.

No held-out-from-fit decoder score has been seen. Earlier fit/CV computations are known development evidence; this continuation is prospective only for the unscored test profile. Fixed 10,000 cap is a technical completion allowance, not a promised converged solution. If this successor also hits a solver/resource failure, preserve it and move to a different informative diagnostic rather than trying another cap/solver in this batch. No further solver expansion/search or retry until success.

The existing fresh reviewer rechecks the changed numerical/config/resource/attempt risks before use; unchanged full/design/source/split/metric coverage from EXP-027 is reused. No new reviewer or routine result review is needed. Protect both versions; the old config/Results are not rewritten. Reproduce the exact same EXP-026 source and frozen split again before fitting.

## Resources and consequences

Keep the batch ceiling of 3,600 local CPU seconds and 5 MB of new artifacts across both attempts, zero neural forwards/downloads/model weights/validation/SFT/remote. The conservative 600-CPU-second reservation now includes the first failed attempt, both builds/gates/checks/admissions and closure, leaving at most 3,000 CPU seconds for the new CLI attempt. Record measured major-command CPU and reduce the remaining allowance if that reservation is exceeded. Reserve 200,000 bytes for the completed EXP-027 output inventory and give EXP-028 at most 4,800,000 new bytes; verify the old footprint stays below its reservation before use.

The successor is not a fresh validation sample, an awareness nomination or a B rescue. Any later useful diagnostic remains prospectively scoped/reviewed under ADR-0031; a technical stop does not require a new owner permission prompt.

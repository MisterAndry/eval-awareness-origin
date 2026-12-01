# EXP-NNN-sK-slug: <one-line title>

**Status:** planned. Pre-registered YYYY-MM-DD. (After the run: `done, branch N (run YYYY-MM-DD, code <hash>)` or `abandoned (<reason>)`; must match REGISTRY.)
**Stage / research direction:** Stage K, <link to applicable research direction or design>
**Owner / session:** <agent or human>, <date>
**Git commit of the code used:** `<hash>` (fill in when run)

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
One sentence. What will we know after this experiment that we do not know now?

## What is already known
Every existing number that bears on the Question (earlier experiments, reviewer notes, descriptive checks), so the result is not read as a discovery. Write "nothing" if so.

## Hypothesis
What we expect and why (link to the plan or the literature).

## Design
- Models / checkpoints:
- Test set(s) and version:
- Probe / measurement config: `configs/probe/<name>.yaml`
- Conditions and seeds:
- Controls included:

## Metric and decision rule
Specify the primary metric and exact prospective rule here, with thresholds,
uncertainty, multiplicity and branch priority where applicable. Link governing
stage rules or ADRs and carry their binding values into the registration.

Pre-flight (AGENTS.md §6): n per slice, length separability of each compared slice, known ceilings; every branch can fire and none fires by construction.

## Limits (stated before the run)
What a pass or a failure of the rule will not show.

## Cost estimate
Record the applicable compute time, cost and storage estimate. Report actuals
under Results.

## How to run
```bash
make probe EXP=EXP-NNN-sK-slug   # or the exact commands
```

## Results
Tables and figures live in `results/`. The decision table comes first (quantity, value [95% CI], n, rule, outcome); every other quantity is labelled "reported, not decision-bearing" or "exploratory". Every number carries n, seeds, CI and the test-set version.

## Conclusion
One paragraph that answers the Question. State clearly whether the decision rule fired.

## Next
Record the registered branch and its next action or stop. Link a subsequent
registration if it has been authorised and reserved.

## Artifacts
Where heavy outputs are: `artifacts/EXP-NNN/...` or Modal volume `<name>`.

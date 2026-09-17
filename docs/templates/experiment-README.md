# EXP-NNN-sK-slug: <one-line title>

**Status:** planned | running | done | abandoned
**Stage / plan step:** Stage K, step K.n of `docs/research-plan.md`
**Owner / session:** <agent or human>, <date>
**Git commit of the code used:** `<hash>` (fill in when run)

## Question
One sentence. What will we know after this experiment that we do not know now?

## Hypothesis
What we expect and why (link to the plan or the literature).

## Design
- Models / checkpoints:
- Test set(s) and version:
- Probe / measurement config: `configs/probe/<name>.yaml`
- Conditions and seeds:
- Controls included:

## Metric and decision rule
Primary metric. Then, verbatim from the research plan: "if X then branch A; if Y then branch B".

## Cost estimate
Local hours / Modal USD / disk. (Update with actuals after the run.)

## How to run
```bash
make probe EXP=EXP-NNN-sK-slug   # or the exact commands
```

## Results
Tables and figures live in `results/`. Summarise here with n, seeds, CIs.

## Conclusion
One paragraph that answers the Question. State clearly whether the decision rule fired.

## Next
Which branch of the plan we take, and the next experiment ID.

## Artifacts
Where heavy outputs are: `artifacts/EXP-NNN/...` or Modal volume `<name>`.

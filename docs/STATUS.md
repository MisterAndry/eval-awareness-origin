# STATUS: read this first

_Last updated: 2026-09-22 (full retrospective review completed; primary results reproduced, measurement/design repairs proposed in ADR-0012)._

## Where we are

- **Stage 1 in progress; no measured SFT ablation yet.** Read the [full review](log/2026-09-22-review-research-from-start.md) before continuing: recorded primary numbers reproduce, but interpretation, controls, provenance and the future 2×2 need work. Experimental code/results/thresholds were preserved.
- **Primary quantity:** held-out-source probe-minus-baseline AUROC (ADR-0006); fit `devbunova-2x2-clean`, test T-heldout v2. This is comparative predictive performance, not a decomposition of awareness into format and non-format components.
- **Test-set history:** EXP-010 rejected v1; EXP-012 validated v2 under the post-hoc ADR-0008 amendment. Cite its Limit 1; this was instrument development, not independent confirmation. Versions live in `docs/methods/datasets.md`.
- **OLMo:** EXP-013 retains its registered Reframe branch. Its new Reviewer note explains why failure of the transfer/LPO thresholds does not establish absent awareness or identify format as the cause. Cross-set and LPO post-training changes have opposite signs.
- **Heidari replication:** EXP-002's partial-replication branch and decision quantities reproduce. Read its after-run Reviewer notes for sign/template/exposure and public-code-comparison limits.
- **EXP-006** is pre-registered under ADR-0011; its Reviewer notes cover mixed-source arms, the Bonus gate and why an item CI cannot supply training-seed variance. No arm has been scored.

## Blocked / waiting on a human (`docs/TODO-for-human.md`)

1. **ADR-0012 repair order:** option 1 (recommended), plan/build repairs first; or option 2, the already registered EXP-006 first as descriptive instrument characterisation, then repairs. The full review is complete; dependent method/design changes await this choice.
2. **EXP-006 access:** four `nyu-dice-lab` Hub gate clicks listed in TODO; the base-model gate was granted when checked earlier on 2026-09-22. Access was not rechecked in the full review.
3. DGX Spark answer.

## Next step (one task per session)

1. Resolve ADR-0012 and follow the chosen order. A repair plan must specify tests, whether new result versions are needed, and prospective analysis rules; never revise a frozen rule during a run.
2. Under option 2, run EXP-006 How to run only after its access prerequisites; include all Reviewer limitations. Under option 1, complete the agreed repairs before resuming that run.
3. Then EXP-003 → 004 → 005 → 007 → 008 under the resulting plan. Mixed-width cosine reporting must be fixed before a combined EXP-003 run; SAD/Needham and black-box loaders remain prerequisites for secondary evaluations.

## Known gaps

- Full review R1/R2/R7: no causal identification of format from non-transfer; Stage 3 rewrites only off-diagonal cells; LoRA “lower bounds”, seed power and loss-token/step accounting need a prospective repair before measured SFT.
- Full review R3–R6: signed random-direction means hide separation; early in-distribution CV omitted groups; manifest digests omit exact formatting/metadata; cache readers do not validate all inputs; all-pair cosine crashes across widths. Current cross-set CV is grouped, and inspected caches/primary scores agree.
- C sits at the lower grid edge in most OLMo cells (EXP-013); mean-pool attention sinks remain a limitation. Changing the grid/readout requires an ADR and new analysis.
- Stage 2/3 pools must exclude all deploy items of SAD, both T-heldout versions and T-heidari by id/hash (`sft-exclusion-deploy.csv`; `datasets.md`). T-heidari Dolci near overlap remains unchecked; EXP-013 checked v2 against both SFT corpora.
- Rate thresholds learned on T-2x2 do not transfer (EXP-010). Any future recalibration must be specified separately from AUROC.
- Test manifests are local, backed up by the owner; see `datasets.md`. SAD was decrypted locally but its loader is unfinished. Keep restricted data out of git and reports.
- EXP-006's downloads and disk sequencing are recorded in its README and `docs/methods/compute.md`; read them before extraction. No new download/cost estimate was made in this review.

## In progress

- None.

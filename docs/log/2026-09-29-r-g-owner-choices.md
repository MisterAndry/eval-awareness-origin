# 2026-09-29: Record R-G owner choices and reconcile the intervention design

**Who:** Codex (GPT-6).
**Scope:** Plan session, STATUS Next step 1; ADR-0020 Q1–Q4 after the independent R-G step review. No experiment ID or result touched.

## What was done

- Read STATUS first, AGENTS.md, the Stage 2/3 plan, REGISTRY, relevant ADRs, TODO, the [step review](2026-09-29-review-r-g-design.md) and affected methods/code contracts. Consulted the project context skill for language/workflow only; current repository files govern the decisions.
- Applied TODO's **1 / 1 / 1 / 1**, **Strengthen sizing yes** to [ADR-0020](../decisions/ADR-0020-symmetric-sft-intervention-design.md). The initial ticks lacked a model and time cap, so these were clarified before acceptance: the owner asked about reusing the earlier judge, identified its Unsloth NVFP4 Fast variant, pointed to `.env`, and stated that the Spark has no time limit for now. Recorded those clarifications in TODO and D4/D13/Decision. No response-policy or gate redesign was requested or silently accepted.
- Checked the public model card/publisher guide and upstream licence texts; evidence and verification boundaries live in [literature §7](../literature.md#7-templates-for-a-fair-data-composition-ablation). Read `.env` without displaying values: connection fields are configured and the supplied public model matches the served identifier. No server request, generation or DGX access ran. The public documentation revision is explicitly not a pin of the deployed weights. Tracked documents name publisher and model separately and retain the `.env`-value prohibition/check unchanged.
- Reconciled [research plan §§2.2/3.1–3.3](../research-plan.md), [datasets §§4–6](../methods/datasets.md), [SFT recipe accounting](../methods/sft-recipe.md) and [compute route](../methods/compute.md): paired rewritten WildChat pilot arms plus native Dolci; symmetric four-cell Stage 3 construction; shared original first responses; selected full-rendering gate; exact paired fill; source-bundle and optimization-exposure limits; exploratory H-dose. Removed stale active local-rewriter and historical seed/cost assumptions from the selected plan. Only contract docstrings changed in Python; the ADR-0019 link no longer duplicates ADR-0020's status.
- Preserved the review's qualifications: scaffold-only gate success is not wording validation or an attribution of OLMo W; request volume includes conditional length rejection but not all real losses; ratios of ideal-packing step lower bounds are not measured step ratios. Listed every affected stub, missing pin/pool and future protocol/build prerequisite in ADR-0020. Same-model generation/judging needs expanded manual validation, including response congruence; the old judge check does not validate the new role.

## Why

The owner requested the bounded plan session that records the R-G choices, not the following DGX plan or a run. ADR-0012 requires this design decision before Stage 2 pre-registration. Keeping old asymmetric cell tables beside a chosen symmetric design would leave the next build with contradictory instructions.

## Outcome

**Design accepted; implementation and launch prerequisites remain.** The single numerical home for selected arms/seeds, conditional request volumes, Strengthen sizing and the no-finite-time-cap answer is ADR-0020 D13; D8 binds the chosen metric, full-text transform and existing threshold. The source/response/generator choices are coherent with the existing model-free pre-flight and its independent reproduction. No new scientific number, checkpoint score, rule threshold, recipe value, manifest, frozen Result or experiment row was produced or changed. This session did not rerun neural pre-flight metrics or inspect model-under-test score arrays.

Validation: `UV_CACHE_DIR=/private/tmp/evalaware-rg-choice-uv UV_OFFLINE=1 make check` passed: Ruff clean, 126 files formatted, **375 tests passed**. `git diff --check` passed; STATUS is within its line budget. After the final documentation wording and this result entry, repository-consistency checks were rerun before commit. No new tests were needed for documentation/docstring changes. REGISTRY is unchanged because no experiment was touched.

## Open questions / follow-ups

- **Next session:** the separate DGX plan under ADR-0019 B1, with ADR-0020 D13's planning inputs. It was not started here. The completed R-G full-review gate does not itself require another full review for this hand-off; reassess at the first Stage 2 pre-registration or another distinct trigger.
- **Before rewriting:** verify/pin actual served weights, tokenizer/template and inference settings; build the SFT source loaders/exclusions and validate response congruence plus the same-model judge arrangement, with scaffold-preserving gate controls and measured sequential yield. The publisher's UltraChat calibration statement is a source-coupling limitation, not evidence of an effect or a reason to silently redesign cells.
- **Before Stage 2 pre-registration:** the A1 template/trainer smoke and measured costs, capability protocol, pilot statistics/Fieller and prospective ancillary covariance work remain as listed in ADR-0020 and ADR-0017. Any future redesign request remains proposed until checked and explicitly accepted. The archive backup remains an owner action.

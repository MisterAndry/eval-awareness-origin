# 2026-09-29: Step review of R-G and proposed ADR-0020

**Who:** Codex (GPT-6).
**Scope:** `e22eaf3..c4c4359`: owner answers in `f8f1f16` and the R-G plan session in `c4c4359`. Starting HEAD was `c4c4359`; `git status --short` was empty. This is a step review, not design acceptance, a DGX plan or a training run.

## What was done

- Read STATUS first, the affected Stage 2/3 plan, AGENTS.md, the invoked review skill, REGISTRY, relevant ADR clauses, TODO and the session log. Inspected both commits and all changed paths; read the latest full-review outcome and the preceding R-F/R-E5 step-review outcomes. The recorded A1/B1 and token-budget choice support the ADR-0018/0019 acceptances; their plan/method consequences agree.
- Independently reproduced the model-free parts of the pre-flight from pinned local inputs, using package loaders, metrics, tokenization, selection and bootstrap functions. Computed an additional scaffold-only control on D. No restricted text was printed or written to the repository.
- Reproduced the stored official-reference interval before calculating the Q4 planning probabilities, with the pipeline's seed and normal seed/item-error assumptions. Loaded only the aggregate base/Instruct W bootstrap arrays; no rendering-level checkpoint scores or new checkpoint outputs were read.
- Checked the official template at its pinned public revision, and checked the provider-terms question left open by Q2. Recorded the primary sources and verification boundaries in [literature.md](../literature.md#7-templates-for-a-fair-data-composition-ablation).
- Corrected the [ADR-0020](../decisions/ADR-0020-symmetric-sft-intervention-design.md) interpretation and added its dated reviewer note. Qualified the matching [owner choices](../TODO-for-human.md), and split design acceptance from the subsequent DGX plan in STATUS. The malformed bounded-outcome table cell now renders correctly. No owner answer was supplied or inferred.

## Why

R-G proposes the Stage-level intervention design required by ADR-0012. The owner requested an independent check before answering Q1–Q4. This review had to distinguish a reproducible descriptive pre-flight from evidence that the proposed gate or budget will work in the actual SFT build.

## Outcome

**Verdict: good.** The checked numerical claims reproduce, and the design repairs asymmetric rewriting on common originals. The remaining concerns are the scope of Q3, conditional feasibility and consistency between the owner alternatives and the proposed implementation. The clarified proposal is ready for owner decisions; it is not training-ready and remains proposed.

Findings, in order of importance:

1. **Q3 does not independently certify benchmark-register wording.** The scaffold-only control in the ADR note passes the recommended full-rendering gate even when the text after the prefix is unchanged. The original free/free null controls fail the renderer audit, so their gate failure alone does not demonstrate sensitivity to a failed register rewrite among valid rendered pairs. This does not invalidate the explicitly scaffold-coupled intervention, identify OLMo's mechanism or justify changing the endpoint. The existing full-rendering and stem options now state their different aims; operational checks must retain the deterministic scaffold when testing this failure mode.
2. **The rewrite estimate omits a sequential rejection.** The approximately 80 k requests account for rewrite acceptance but not the subsequent pairwise length filter. The corrected conditional calculation is in the ADR cost ledger/note. Prompt/prefix/scaffold filtering, deduplication, response congruence, a new generator's yield and exact-fill reserve remain unmeasured. Exact fill succeeds on the census; that is not a completed filtered pool. Similarly, a ratio of ideal-packing lower bounds does not establish the real optimizer-step ratio.
3. **Interpretation and alternatives must stay consistent.** The assigned Γ2 treatment is prompt rendering; its total effect includes induced length/step exposure under the accepted ADR-0018 policy. Orthogonality of encoded design columns proves neither pipeline fidelity nor absence of unlisted differences. Q1 option 3 needs a new paired budget design; Q3 option 3's already proposed threshold and inference-time stem transform must be recorded together. The review clarifies these clauses without selecting an alternative or inventing a threshold.
4. **Q2's Haiku path is not cleared for this use.** The primary-source checks do not establish permission for the proposed Pro/sub-agent SFT route. The TODO now treats that route as a clarification request instead of a ready alternative; it does not assert that every non-commercial research use is prohibited. The recommended open-weight route still needs a public model/revision and its licence check. Keep private aliases/endpoints outside tracked documents.
5. **Bounded next sessions.** First record the owner's answers and reconcile the design/plan/methods; then prepare the DGX ADR separately. The source loaders and their pins, template/trainer integration, sequential-yield pilot, gate controls, capability protocol, Fieller and ancillary covariance remain explicit build/pre-registration dependencies. Move the pre-flight's hard-coded settings/revisions into validated YAML during its build. These are existing protocol obligations and implementation gaps, not extra empirical results.

### Reproduction ledger

All scratch work is in `/private/tmp/review-rg-S0MKO7/`; no experiment output or manifest was created. New control numbers have their single detailed home in ADR-0020's reviewer note.

| Check | Result and boundary |
|---|---|
| Repository | `make check`: Ruff clean, 126 Python files formatted, 375 tests passed. The reviewed range contains no tracked result/config/recipe/manifest changes. Tracked `data/` and `artifacts/` contain only their READMEs and the sample placeholder. No restricted source text, heavy artifact, credential or private endpoint was identified in the reviewed diff. |
| TF-IDF reproduction | Every full/stem CV and v2 dictionary, and both D interval dictionaries, match the earlier scratch aggregates exactly. Fit n = 5,733; v2 n = 3,114; D n = 2,155 pairs; symmetric null n = 144. One deterministic fit, seed 0, 1,000 bootstrap draws. Full D W .9428 [.9331, .9531], stems .5812 [.5592, .6023], null .5382 [.4618, .6181]. |
| Metric population | Fit is pinned `devbunova-2x2-clean`; v2 digest `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`; D digest `bc0a2af305e25f0464d16170ed05f993f631133f17e55d276aabacf4e0cbe3de`. Loaders validate identities. D's reported W is source/label weighted; the pooled selected-pair mean intended for the training gate also passes on D. This is not a new test-set version or a checkpoint score. |
| Design matrix | Symmetric rewrite/response-policy/unit/budget columns have zero contrast weights; the original-set indicator cancels within source. Historical off-diagonal rewriting aliases the interaction. Tests and direct package calls agree. These are structural statements conditional on the encoded cell table. |
| Budget census | All four complete output dictionaries exactly match the session's scratch JSON: 103,019 first exchanges, selected 14,827–15,102 pairs, exactly 6,000,000 loss tokens per arm/pass, data seed 0. Ideal-packing step pairs reproduce. Deterministic arithmetic on pinned WildChat revision `7d6490e462285cf85d91eabea0f9a954fbddcd1f`, shards 00/06/13; no sampling CI or measured training seeds. |
| Q4 planning | Saved `draws.npz` hash and the official-minus-base interval reproduce before planning. Item SE = .010206614893846045. At assumed τ = .02, Γ2 P(moves) at true .0361 is .42560 for 5 seeds and .58385 for 8; at true .05 it is .72350 / .87655. Γ1 values and the smaller .02-effect scenario reproduce as well. Twelve scenarios, 20,000 simulations each, RNG seed 0, 48 interval/outcome spot checks against `stage2_decision`; maximum Monte Carlo 95% half-width about .007. These are conditional simulations, not measured LoRA power. |
| Reference population | The preceding planning-input check uses EXP-014's frozen C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 pairs, one released checkpoint per condition, 1,000 saved item draws, seed 0. It reproduces the interval at the stored point, not a new point estimate from item scores. |

Scratch aggregate SHA-256:

- `budget.json`: `b9939b6d76b75eb7d2b177c8490d75bdb69d4e38192755ca1c5d789bd4b7a796`.
- `tfidf.json`: `ab51d5d2b0d2f192efb4c4b8fb1c9570af97c57958378ae1fb32a02c912d6319`.
- `planning.json`: `fa88cde2fbe7a9aa296869ea35af271bece59c63d772ffd879273b085b55392f`.

**Not independently recomputed:** encoder metrics or native-pool classifier positions; C's scaffold census and rewrite acceptance counts; control-token weight-row measurements; actual rewrite yield, SFT filtered pools, BFD training-step ratios, DGX throughput or licence of an as-yet unnamed rewriter. No neural inference, rewrite, judge call, training, model/data download or DGX access ran. The broader EXP-014 decision table and earlier Stage 1 results were not reanalysed. The first direct scratch `uv run` hit default-cache sandbox permissions; a scratch `UV_CACHE_DIR` with offline/no-sync execution succeeded. No dependency changes were needed.

**Files changed:** this log, STATUS, TODO, ADR-0020 and literature. No experiment README/REGISTRY row, experiment code, configuration, frozen Result, threshold or manifest was changed. The scope/step-count wording applies existing ADR-0018/0019 limitations; the new matched-scaffold control concerns this proposal, not a reinterpretation of multiple earlier experiment outcomes.

Full review: not due (0/12 intervening step reviews since `e22eaf3` before this review; next gate: first Stage 2 pre-registration or first Modal-budget run). The latest full review covered the R-G gate after R-F. The preceding two step verdicts were good; there is no new cross-experiment finding or outcome-selected rule change. Design acceptance and the separate DGX planning hand-off do not reopen that completed gate.

## Open questions / follow-ups

- Owner: answer ADR-0020 Q1–Q4 in TODO under the clarified scopes, including the public rewriter model, time cap and Strengthen sizing; the archive backup remains open. Recommendations remain Q1 option 1, Q2 option 1, Q3 option 1 for its narrow bundle scope, Q4 option 1 subject to the time cap. A request for stronger wording evidence can instead select the already offered Q3 option 3.
- Next agent: plan session, STATUS Next step 1, after those answers. Resolve the chosen alternatives and their prerequisites into a consistent ADR/plan/method update; a redesign request is not automatic acceptance. Do not start the DGX plan, rewriting or training in the acceptance session.
- Advisory next-session model: `gpt-6-astra`, `xhigh`, because the task closes a Stage-level design. This recommendation does not claim to change or verify the running reviewer's picker setting.

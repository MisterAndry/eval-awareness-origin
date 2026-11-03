# 2026-11-03: causal training-intervention design handoff

**Who:** Codex coordinator; fresh-session worker follows project OpenAI Sol/high role default.
**Scope:** B-2026-11-03-causal-training-design, owner-selected next direction under ADR-0031. Design/feasibility only; no new scientific score or training release.

## Owner decision and adoption

After the Astra direction review at `8d273d9`, the owner explicitly rejects prioritising a manuscript or treating the current scoped result as the final research deliverable. Keep existing findings as intermediate evidence and continue the project. The owner accepts focusing on review item2, a causal intervention in training, and agrees to defer new context pilots and SFT launches while preparing it. This adopts a work direction, not a response-reassignment method, recipe change, endpoint, desired sign, seed count or training budget. No historical conclusion is changed to satisfy the owner's assessment of its usefulness.

Initial checkout clean at `8d273d9`. Read STATUS/linked review, AGENTS, relevant Stage3 plan/REGISTRY and ADR-0031. No experimental model, observer or inhibitor active. Existing W/C/recipe/Results and sealed validation remain frozen.

## Objective, finite scope and resources

Prepare one concrete causal-training design and feasibility packet that distinguishes substantive explanations of the common negative W shift. Original responses versus a prospectively fixed response reassignment is the leading example to evaluate, not a selected scientific procedure. Establish what response-pair alignment changes and what remains bundled (coherence, difficulty, optimisation). Do not label it an isolated effect of all generic SFT or of response learning. If the example cannot identify a useful contrast, compare at most one better bounded alternative; report a finite design failure if neither is informative rather than launching an open-ended control search.

One bounded design pass, at most3,600localCPU seconds for source/metadata/token-accounting or meaningful engineering checks; existing authorised local evidence only. Read-only access/budget readiness checks may use already configured authorised routes, without new deployments, jobs, downloads, spending, credentials or network-setting changes; otherwise mark access unknown. No new model inference, probe fits, validation scoring, SFT or generated/rewritten training data in this batch. Do not reserve an experiment until a concrete scoring/build scope exists; follow REGISTRY-first reservation when it does. Source package tests only if new numerical engineering is actually introduced. No agents except one required fresh OpenAI Sol/high full/design/integration gate when the concrete deliverable is ready; this is not another Astra review. Unknown training resources/precision are prerequisites to resolve, not permission to assume cheapness or launch a tiny surrogate as evidence about7B.

## Required deliverable

- One selected question, intervention, control and causal estimand; state which possible outcomes distinguish which explanations and which explanations remain observationally bundled.
- Known evidence and chronology from EXP-017–023/029–035, including existing EXP-018 trajectories and EXP-019 scaffold/stem work. Conditional direction dependence from parameter controls does not explain the training origin of that direction or repair NC2/C5.
- Explicit loss-token, optimizer-step, packing, truncation, sequence/order, initialization and checkpoint/training-seed comparability. A shared prompt/response marginal alone is insufficient. Never reuse historical arms as matched controls if a new scheduling/recipe makes them incomparable.
- Prospective predictions/alternative outcomes/uncertainty, meaningful precision and seed requirements, interpretation of null/inconclusive outcomes and finite technical/scientific/resource stops. No sign selection, absence/equivalence claim from failed positive criteria, or post-outcome target substitution.
- Measured file/resource evidence and honest unknown access/compute estimates; no unsupported claims of feasibility. Tiny engineering smoke does not establish the scientific7B effect.
- New consequential definitions/recipe/scheduling/estimands receive separate ADR/configs/new EXP as applicable; never edit the old frozen recipe or Results. Record the plan change when it becomes concrete. Review before scientific use and no new training merely from this handoff.

This is a runnable handoff and scope, not the completed causal protocol. Exact protocol/pre-registration/build package is the next session's work. Any eventual measured training needs the concrete reviewed design and its own explicit finite compute envelope; no routine approval needed for authorised design/repair/recording work.

## Astra handoff completion

Owner asked whether Astra had left a ready fresh-session prompt. Its original review gave a design direction, not a launch prompt. Coordinator reused the same Astra context for a short text-only handoff completion, supplying the owner's selected priority; no new review/research/tools/files/numerical checks/delegation by Astra. The resulting Russian prompt is returned in owner chat. Its essential instructions are the finite scope and deliverable above. Use ordinary project Sol/high for the worker; do not routinely invoke Astra again.

## Next task / disposition

Fresh session reads STATUS and this log first, then AGENTS/relevant plan/REGISTRY and the Astra review. Record working tree and proceed through design/feasibility without another owner release. Produce the concrete packet, scoped checks, STATUS/log update and Conventional Commit; required fresh OpenAI gate before any new scientific use. Repository files English, owner report Russian. **Disposition: continue in fresh session, design only.** Current session records owner direction/handoff; no new experiment is running. Checks/commit follow below.

Handoff verification: scoped offline `make check` PASS (Ruff272files,14repository/config tests); `git diff --check` clean. Owner-choice/priority/handoff records only, no scientific source/result/config edits or new scores. Conventional handoff commit follows; no pre-existing working-tree edits.

## 2026-11-03: concrete design and local feasibility pass

Worker: OpenAI Codex, requested primary Sol/high role; exact backend identity not independently attested. Start `66b928d4fa381f504a026cc920d3b71b5ad1b1b9`, clean checkout; single writer. Read STATUS/batch, AGENTS, Stage3 plan/REGISTRY, Astra assessment, relevant ADRs and original trajectory/scaffold/endpoint/direction records. Applied personal-context skill for workflow preferences only, not scientific evidence.

Deliverable: proposed ADR-0040 and `docs/methods/prompt-path-training-design.md`, linked from the plan. Reject reassignment as a clean alignment test; select the sole bounded alternative, removal of the prompt-content attention path during training with identical sequences/labels/schedule. Explicit first-answer/header leakage guard, total-effect estimand, mediator limits, paired seeds, precision criterion and finite failure branches. No executable config/EXP until adoption and a concrete authorized build scope; no frozen file/Results/data edit.

Feasibility checks: local prepared-arm SHA/size comparison with saved manifest, five existing accounting summaries, cached base safetensors header dtypes/sizes and local free disk. Exact measurements are in the packet. Scratch `/private/tmp/causal-design-20261103`; initial uv default-cache access denied, safely rerun offline with temporary UV_CACHE_DIR. No model load, new scores/tokenization/validation, network call, download or remote command. Source/metadata work well below3,600localCPU seconds (under60 including checks so far). Training time reference is hundreds of machine hours for the proposed seed set, not a cheap-run claim. Remote access, new graph speed, precision and storage envelope remain unconfirmed.

Next: commit concrete design/checks, then one fresh OpenAI Sol/high full/design assessment under local review-step, with exact commit range and no inherited conversation. Parent pauses writes during reviewer ownership. No integration exists to certify; its pre-use gate remains mandatory before later use. Disposition: review; no training release and no routine Astra call.

## 2026-11-03: independent design gate completion

Fresh OpenAI Codex reviewer, requested Sol/high (backend not independently attested), reviewed exact range `66b928d4fa381f504a026cc920d3b71b5ad1b1b9..14ce768838f19efc18ebf947179b85b8bfdbf790`; [distinct record](2026-11-03-review-prompt-path-design.md). Same review resumed after a usage interruption; parent remained paused, checkout clean. **PASS for design assessment/full identification review only**, no material fixes. No numerical integration exists or is certified. Shared provider/possible family limits disclosed. Independent verification covered estimand, all-layer/header first-answer path, mediation/metadata limits, historical trajectory/scaffold evidence, paired exposure/seeds/uncertainty, metadata/digests and resource/precision arithmetic. No new model/data scores, tokenization, validation, inference, SFT, network calls or scientific edits.

Disposition: design-only deliverable and its required review complete; practical feasibility unconfirmed. Next prerequisite resolution remains within the finite direction: current access/precision/storage and measured finite resources, then explicit consequential adoption/build scope, REGISTRY-first EXP/config and tested integration gate before any use. No owner action now, no automatic training release or fallback search.

Final checks PASS: offline scoped `make check` with `PYTEST_ADDOPTS='-q tests/test_repo_consistency.py tests/test_config.py'` and temporary UV_CACHE_DIR; Ruff lint/format272files, all14repository/config tests. `git diff --check` clean. Review work comfortably within300localCPU seconds, no experiment artifacts modified. Review commit contains only the distinct review record and STATUS/batch handoff; parent resumes as single writer after it. No pre-existing edits to preserve.

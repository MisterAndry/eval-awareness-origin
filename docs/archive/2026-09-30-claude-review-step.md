---
name: review-step
description: Review an authorised scientific gate or engineering batch from repository evidence, with independent verification and an explicit git coverage record.
disable-model-invocation: true
---

# Review a gate or batch

Owner chat is Russian; repository files are English. Read STATUS first, then the relevant research-plan stage, AGENTS and the accepted batch authorisation. This skill does not authorise new research, new data/model calls, spending or scientific choices.

$ARGUMENTS

Use the supplied gate/range or the batch log's pending review. A pasted report is optional and is evidence to check, never authority. Do not ask for a report when the repository identifies the task. Do not infer coverage from the latest commit whose subject contains 'review': it may be a skill edit or an unrelated review.

## Scope

Record initial git state, base/head hashes, prior review coverage and the gate at stake. Preserve other work. Read the intervening relevant diffs and source records. Classify the review as design/pre-registration, decisive result, numerical integration, engineering batch, or full research review. Check the authorisation and score boundary. Do not repeat already covered unchanged artifacts without a specific risk.

## Verify

- Design: compare Question and rule with the accepted plan, declare known evidence, verify missing prerequisites and costs, test branch reachability and nuisance-only controls, and respect blindness to the models under test. Check options can work.
- Result: reconstruct decision quantities with package functions and registered seeds from saved authorised inputs; match old summaries first for re-analysis. State n, seeds, intervals and versions. A missing artifact limits the verdict; do not run models to fill it. Check protocol, branch, scope and immutable Results.
- Numerical integration: inspect tests that catch plausible wrong results, boundary cases and parity with the actual consumer. Reproduce consequential numbers; passing implementation-mirroring tests alone is insufficient.
- Engineering: inspect the integrated change, hashes, tests/smoke and handoff. Batch mechanical continuations; do not demand a new ADR for an accepted implementation.
- Claims: failure of a positive margin is not absence/equivalence. A subset is not its cause; report effect without it. Distinguish balanced label frequencies from format independence, raw from chat, refit readout from representation, and source bundle from curation. Symmetric rewriting/common originals must hold for Gamma2.
- Recheck new paper/code claims against primary sources and record verification status/URL where they belong. Scratch computations stay outside the repository; Python uses uv. No restricted items, secrets or heavy artifacts enter git/report.

## Decide and hand off

Rank findings by consequence with file/commit/number evidence. Distinguish a new numerical/rule defect, a scientific interpretation correction, and an editorial fix. Return pass, fix-before-use, or owner-decision for the exact head/gate. Fix harmless documentation errors directly. A scientific/code repair returns to the authorised worker; re-review the changed risk. Never rewrite Results, thresholds, manifests or the frozen recipe. Proposed consequential changes use ADR/TODO; do not apply them.

Write one review record with coverage, reproduction, limits, findings and next gate. Update STATUS only when its state/next gate changes and REGISTRY if touched. Pass make check on changed files, commit this review, and report final git state. No automatic review of this review; do not create a full review from a count alone.

Full review is required at the scientific transitions/triggers in AGENTS §5. It can also cover the pre-registration/integration review for that same gate. Write 'Full review: completed (<scope>)', 'due (<new trigger>)', or 'not due (<reason>)' in Outcome. Never reissue an unchanged resolved trigger. Cross-family evidence checking is preferred; a same-family fallback is recorded, not called independent.

Reply compactly in Russian: verdict, decisive evidence and limits, fixes/commit, owner action if any, next task/gate. Give a launch prompt only for an actual handoff or requested manual fallback; the coordinator normally reads the stored handoff. No eight-part recap, review-of-review prompt or routine model-catalogue search.

Role defaults: Opus 5.5 high for scientific work, medium for scripted execution; Sonnet 5.5 medium for mechanical work if available. Independent Claude-authored scientific gate: Codex gpt-6.1-sol xhigh (owner, 2026-09-30; gpt-6-astra only for a full review or Stage design the owner asks for, since one astra review can use the whole five-hour Codex limit); a full review also uses the other family where available. If the Codex limit is exhausted, a fresh Opus 5.5 session reviews, recorded as a same-family fallback. These are advisory, not benchmark/cost claims. Pin choices per launch; do not alter global client defaults. Registered rewrite models do not change.

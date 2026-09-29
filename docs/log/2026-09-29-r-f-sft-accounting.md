# 2026-09-29: R-F SFT loss-token, packing and optimizer-step accounting

**Who:** Codex (GPT-6)
**Scope:** R-F build, ADR-0012 R7(b), ADR-0017 readiness; no experiment run or registry change.

## What was done

- Replaced isolated-response token counting in `data.sft_mixes` with complete-conversation template/mask/prefix-truncation counting. Added `data.sft_accounting` for prepared labels, actual TRL BFD packing and a deterministic single-device epoch/optimizer ledger. Recorded zero-loss exclusions, selection shortfall, packing occupancy, dropped tails and total supervised exposure separately.
- Added validated `SFTAccountingConfig` and the dry-run layout in `configs/sft/accounting.yaml`. Reports bind ordered inputs/renderings/selection/packed rows, template/tokenizer, seed, recipe/layout and package versions with SHA-256. No training data or weights were loaded or persisted.
- Added local tokenizer tests for multiple turns, EOS boundaries, causal shift, missing/invalid masks, partial and complete truncation, BFD map boundaries, collator parity, epoch tails, shortfalls, provenance and conflicting equality constraints. Updated the generic selector test for an explicit seed; updated the trainer stub's implementation contract without implementing or invoking it.
- Fixed the [method contract](../methods/sft-recipe.md#data-budget), linked the hand-off in ADR-0017, and proposed [ADR-0018](../decisions/ADR-0018-sft-loss-token-versus-step-budget.md) with an open owner item. Its deterministic pre-flight is the sole home of the counterexample numbers. Neither policy option has been applied; the research plan and frozen recipe are unchanged.

## Why

STATUS Next step 1 and ADR-0012 require actual labels and steps, not isolated string lengths. BFD capacity includes masked prompt tokens, so loss-token equality cannot imply update-count equality. Whole-example cap selection can also undershoot. The owner explicitly requested a proposal/question instead of resolving that design conflict in code.

## Outcome

- Targeted accounting/data tests pass (22 tests). `UV_CACHE_DIR=/tmp/evalaware-uv-cache make check` passes: ruff lint/format and all 357 tests. `git diff --check` is clean; `configs/sft/recipe.yaml` and `docs/research-plan.md` have no diff. No model score, empirical test-set quantity or training result was produced; engineering census counts have no statistical CI.
- Implementation choices are label/score-blind and explicit: prefix truncation matches local TRL BFD; zero-loss rows are excluded rather than used as artificial training sequences; map batches and one-device tail behavior are in the report. The simulator intentionally rejects distributed accounting until its sampler is audited. The actual trainer must consume/reproduce this schedule rather than inherit implicit defaults.
- The initial multi-turn fixture exposed that trailing whitespace inside a generation span can make this tokenizer's mask extend beyond the intended turn. The test template now ends the span on the EOS token and verifies exact turn masks. This reinforces the documented real-tokenizer/template audit prerequisite; generation markers alone are insufficient. No OLMo template was patched or declared validated.
- Sandbox access to the normal uv cache was unavailable; all checks used `UV_CACHE_DIR=/tmp/evalaware-uv-cache` through `uv run`, with no dependency installation or environment changes. Package APIs were checked in local sources and against official documentation linked in the method.

## Open questions / follow-ups

- Owner: choose option 1 or 2 in the ADR-0018 TODO item. This proposal is a design-gate review trigger. Apply any accepted equality policy to the plan/method in the next authorized session; do not infer acceptance from this build.
- Real SFT pins/loaders/exclusions, R-G paired selection and feasibility, the OLMo template/mask and trainer/Modal integration remain separate prerequisites. A tiny-model engineering smoke must verify labels, attention/position boundaries, normalization, sampler, scheduler and steps before measured training. No training or recipe change occurred, and no task beyond R-F was started.

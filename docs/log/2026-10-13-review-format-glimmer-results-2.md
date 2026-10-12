# B-2026-10-10: targeted result and owner-packet re-review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested `gpt-6.1-sol` at xhigh. Runtime selection was not independently attested. Cross-family review of Claude Code’s work; personal project context was not used as evidence.

## Gate

Targeted re-review of the three wording repairs and the new owner packet. **All three prior findings are resolved. No defect requires correction before the owner reads the packet.** One minor documentation cleanup can follow.

## Coverage

- Exact range: `c9c8a34c9d957c44eab243d8a1c6ad884c17bc46..d9e9d8871ef005ad43ab5519f8db058a02db572d`.
- Sole commit: `d9e9d8871ef005ad43ab5519f8db058a02db572d` — combined result review, wording repairs and owner packet.
- All six changed files covered:
  - `docs/STATUS.md`
  - `docs/TODO-for-human.md`
  - `docs/log/2026-10-10-batch-format-glimmer.md`
  - `docs/log/2026-10-13-review-format-glimmer-results.md`
  - `experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md`
  - `experiments/EXP-019-s2-glimmer-stem-arm/README.md`
- Initial and final `git status --short --branch --untracked-files=all`: `## main`, with no changes or untracked files. Initial and final HEAD: `d9e9d8871ef005ad43ab5519f8db058a02db572d`.
- Prior numerical reproduction retains the coverage recorded in the combined review. Unchanged implementation, Results and artifacts were not re-reviewed.

## Verification

**Immutability and repairs.** Byte comparisons confirm both above-Results headers are unchanged. Removing each newly appended dated erratum leaves the previous Results byte-identical. Numerical outputs and EXP-017’s experiment directory are unchanged; range whitespace checks pass.

1. EXP-019’s Next now explicitly states untested platform/rendering additivity, the cross-platform scope, the within-platform effect with intervals, seeds and n, and unresolved scaffold/interactions/mechanism identification (`experiments/EXP-019-s2-glimmer-stem-arm/README.md:185`). Its rounded values agree with the stored summary and previous review.
2. The outage erratum and batch correction satisfy the requested repair (`experiments/EXP-019-s2-glimmer-stem-arm/README.md:177`; `docs/log/2026-10-10-batch-format-glimmer.md:283`). Independent parsing of `artifacts/EXP-019/coordinator.log` confirms nine groups, 42 failed polls, 14.088889 hours from first failure to next successful poll, and a 4.682222-hour launch delay. Every failure records an unchanged ledger. These spans are correctly distinguished from measured continuous downtime.
3. EXP-018’s erratum correctly describes prefill preference rather than generated-answer frequency (`experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md:214`). Stored chat-adapter means range from .231729 to .361220, agreeing with .232–.361.

**Owner packet.** `docs/TODO-for-human.md:5`–`:20` preserves B-strengthen and makes no decision. The readings retain the fixed-readout/one-schedule scope, fast-saturation possibility, two-seed conditionality, three-seed stem bound, additivity caveat, unresolved interactions and one-question chat-prefill scope. Procedure, rewrite, transfer and inherited evidence limits remain stated or referenced. NLL is not promoted to capability clearance, and scored checkpoints become known evidence.

The three routes are viable: reviewed Strengthen planning, an explicit owner stop before the ladder, or an ADR-backed Stage 3 design departure. Their effects and limits are stated honestly. Training-cost arithmetic is labelled as arithmetic, not measurement: EXP-017’s mean training runtime is 7.802805 hours; doubling gives 15.605611 hours, supporting the rounded 15.6/78/156-hour planning figures before unmeasured rank effects. This is a training-only estimate, not a total release budget. The recommendation leaves the answer blank and releases no training.

STATUS and the new batch handoff correctly retain the targeted review gate and subsequent owner choice.

## Findings

1. **Low — editorial/documentation; cleanup can follow owner use.**
   Evidence: `docs/log/2026-10-10-batch-format-glimmer.md:282` repeats the experiment population, bootstrap count and seed already recorded in the linked review (`docs/log/2026-10-13-review-format-glimmer-results.md:39`). This unnecessary duplication conflicts with AGENTS §8; it does not alter interpretation or the owner’s options.
   **Required fix at the next useful documentation edit:** remove the parenthetical numerical tuple and retain the review link and verification outcome. The outage correction is required history, and the packet’s decision-relevant summaries need not be removed.

## Limits

This review compares changed claims with stored aggregates, registered readings, coordinator records and prior reproduced results; it does not repeat scoring or numerical integration. No repository writes, Python, `.env` access, network/SSH, model loading, extraction, scoring, training or `scripts/` entry point occurred. `make check` was not run because its secret scan reads `.env`. Live-host state was not independently audited.

## Outcome

**Disposition: pass for `d9e9d8871ef005ad43ab5519f8db058a02db572d`**

Full review: not due (targeted wording and packet follow-up; prior design/integration coverage retained; no new stage transition).

The packet may proceed to the owner. Any chosen future design retains its authorisation, ADR, review and resource-release requirements.

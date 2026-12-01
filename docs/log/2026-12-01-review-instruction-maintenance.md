# 2026-12-01: Independent review of the instruction proposals

The coordinator assigned one fresh read-only OpenAI Codex reviewer,
`gpt-6.2-sol` with high reasoning, and filed this English record. The
coordinator and reviewer share the OpenAI provider and GPT-6 family.
The coordinator's exact runtime model identity is unavailable.
The reviewer used scoped files and repository evidence without worker
history or personal memory and formed its findings before consulting
the self-check. It treated both skill versions as artifacts.

## Scope and disposition

The review compared the two frozen originals at clean entry commit
`a7b538586b9a84b0d3ddab3e3a075d3e4708f6e8` with the proposed diffs.
The installed originals and explicit-only invocation metadata matched
their snapshots.

**Initial verdict — FIX-BEFORE-USE.** The first AGENTS.md proposal
(`218d6956040fef82ab3e869aaf81047aa015e06c23c2ef01750cff45a0fa9745`)
introduced a pre-score README location requirement by combining the
pre-score hash record with the README field. It also risked excluding
preparatory quantitative evidence such as length-only AUROC by using
the term “quantitative experimental result.” The reviewer requested
restoring the original hash timing and README field duties separately,
and restoring the quantitative clause verbatim. The experiment
template supported the proposed clarification of the frozen area.

**Changed-risk verdict — PASS.** The same reviewer independently
verified the two repairs and the explicit distinction between a
weekly status check and a full review. It regenerated the patch,
matched it to the supplied diff and ran `git apply --check` against
the base. The skill edit passed in the initial review and its digest
was unchanged on follow-up.

| Artifact | Approved for submission to the owner, SHA-256 |
| --- | --- |
| AGENTS.md | `2bc830bc0fdd6f374d06caebdd2d59bef028789663562723e1a3ac0ddf8eb3c3` |
| Local review-step skill | `5f32d6caf51140ab46af6cd942fc19185685e0e9d321134f6014613cf2118653` |

## Independent evidence checks

| Scenario | Behaviour in the repaired proposal |
| --- | --- |
| Routine engineering fix | Continue within scope, self-check and retain batch review without a separate mechanical gate per continuation. |
| New numerical integration | Use fresh review once before use, combine related checks and re-review changed risks. |
| Decisive pre-registration | Reserve the ID, record known evidence, check nuisance confounds and reachability without deciding-model test scores, then commit and obtain pre-use review. |
| Decisive run | Keep the committed rules and code frozen, verify digests and caches, record the hash before scoring, report the decision and uncertainty, and obtain independent result review. |
| Failed run needing repair | Stop and checkpoint. A failed exact reproduction yields no branch. Return to build, version and review the fix before resuming. |
| Autonomous diagnostic | Record finite scope, resources and rules before scores. Retain fresh review and the existing human-input and consequential-choice boundaries. |
| Owner choice | Use TODO for eligible decisions, check options on saved evidence where possible and pause dependent work pending an explicit answer. |
| Context checkpoint | Stay within the existing authorisation and record STATUS, dated handoff, limits and a runnable next action. |
| Scientific review | Require assigned fresh scope, independent evidence verification, exact coverage and model disclosure. Hand off in English for the coordinator's Russian explanation. |

The reviewer checked the OpenAI-only workflow, registered rewriter
exception, completion rules, template links and repository-consistency
checks. The skill retains the separate design, result, numerical and
scientific checks, including rendering, readout fit, source versus
curation and the common-original Gamma2 test where applicable. The
read-only role returns the complete record and evidence pointers for
coordinator filing. The role with checkout write scope files the
record and performs the existing closeout.

## Limits and next gate

The reviewer made no writes, ran no test suite or experiment, and
opened no scientific test scores. Full research review is not due for
this editorial scope. Neither EXP-061 gate is covered. The reviewer
noted the existing Modal/Spark wording, post-run cost wording in the
experiment template, and ambiguity in assigning a non-passing verdict
when mandatory evidence is missing. A gate requires its mandatory
verification before release. The proposal preserves verdict wording.

Submit the reviewed revisions for explicit owner approval. The
verdict covers this editorial proposal and the cited hashes.

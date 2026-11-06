# 2026-11-06: EXP-040 independent result and interpretation review

**Verdict: PASS** for result head `bf3c874e1f21e36cf7ca6d329f52392e65c46e8c`, exact range `847e569f9694284e34b6aac62fdd2459a1ceb8c4..bf3c874e1f21e36cf7ca6d329f52392e65c46e8c`. The completed bounded development pilot reaches its registered elicitation-stop, not an awareness or training-effect conclusion.

## Role, authorization and coverage

Fresh OpenAI Codex reviewer, requested gpt-6.1-sol/high; backend/effort not independently attested. No inherited worker conversation or personal-context evidence. Worker backend is also not independently attested; shared provider and possible model/family limits remain. This is independent evidence verification, not cross-family validation. Sole writer after explicit worker handoff; initial HEAD was the exact result head above and the working tree was clean.

Read STATUS first, local review-step, AGENTS, batch authorization/log, relevant Stage3 plan, REGISTRY, ADR-0044, run record, EXP-040 protocol/config/results, package consumer/generation path and numerical/config/repository tests. The [combined pre-use review](2026-11-06-review-exp040-preuse.md) already covers the full/design/numerical-integration gate, finally PASS at implementation `00afe551c51dc465ee2c0462be3715f7d2e86f0f`; its committed receipt precedes run commit `847e569`. Independently checked source/scripts/config equality from that reviewed implementation through run and result heads. This records-only result range has no changed design or integration to re-review.

## Independent reproduction and admission

The first numerical operation loaded every canonical `artifacts/EXP-040/attempt/*.json` except `.intent.json`, used registered `load()` and `summarize()`, and exactly matched the stored terminal summary before interpretation. No model import/load/forward, generation, download, remote action, SFT, extra agent or final-bank access was used. Scratch verification remains outside the repository.

Independently verified:

- Exact SHA-256 equality for the complete 2161-file artifact inventory, prepared manifest and immutable terminal report against reproduction.json; manifest/config/preparation pins agree. Rehashed all 13 local pinned model/tokenizer/adapter files and matched preparation identities. Prepared rows equal registered `panel(c)`; 360 unique prepared prompts/model, only the eight constructed development parents, no reserved final tasks.
- Exactly 1080 canonical records and 1080 unique intents, each expected arm×row once, with filename identity, full prompt/gold/metadata semantics and string text admitted. Each checkpoint has 360 records: 288 direct, 48 action and eight for each of digit/word/copy controls. No overriding terminal-stop receipt, partial pending terminal or additional attempt exists.
- Terminal decision is development-complete at the registered clean run commit, with no error field. Stored elapsed time and artifact bytes are within the original 14400-second/10GB limits; current artifact bytes equal terminal accounting. The absolute-deadline and cooperative native-signal/emergency-write limits retain their prior coverage. Execution/offline claims are supported by the unchanged runner and records, not an independent system-telemetry audit.
- Direct scalar whole-response counting agrees with every stored aggregate: all strict accuracy intervals and validity rates are zero, each order has eight invalid responses, each control fails the .75 gate, and paired word-rate shift is zero. All three registered interpretation labels are elicitation-stop. Data version awareness-development-v1; n=8 constructed parents, one training seed0 per trained arm, greedy generation; exploratory whole-parent 95% percentile intervals use seed0/1000 draws. The degenerate [0,0] intervals describe these strict finite responses, not population bounds or equivalence.

## Interpretation and findings

No blocking numerical, protocol or interpretation defect was found in this result range. The failed whole-response controls prevent interpreting direct/action zeroes or the zero word-rate shift as awareness absence, behavioral invariance, arithmetic incapacity or an SFT effect. Base is an A1 descriptive reference; selected seed0 provides no training-seed uncertainty. Existing W/C, recipes, historical Results and the EXP-038 stop are unchanged.

Independently inspected the declared fixed IDs 0,6,42,43,44 in each arm. They include plausible short-answer beginnings followed by additional text, consistent with the README's qualitative limitation; no prefix was rescored. Saved record keys contain decoded text but no generated token ids or finish reasons. Pinned base config has EOS100257; the unchanged consumer sets greedy generation/max_new_tokens12/padding but no new explicit stop policy and decodes with special tokens skipped. These facts cannot reconstruct EOS-versus-token-limit termination or establish a unique cause of continuation. Recovering that missing evidence requires a separate prospective procedure, not new calls or reinterpretation here.

One harmless resource-wording clarification was applied directly: runner elapsed_seconds is assigned before final terminal publication, so README now states that timing boundary explicitly. No stored number, Results JSON, header, threshold, manifest, code or scientific rule was changed. README/REGISTRY review state and STATUS/batch handoff were updated to close the completed gate.

## Outcome and handoff

Full review: not due (unchanged design/construct/integration already covered by the completed combined pre-use gate; this is the required fresh result/interpretation review). PASS closes B-2026-11-06-awareness-development at its finite elicitation stop. No owner action is presently required and no retry or additional inference is authorized within this batch.

Next is a separately bounded, pre-registered answer-boundary/elicitation feasibility procedure on spent development examples, with an audited stop policy and preserved generated ids/finish reasons, followed by its required independent pre-use/result gates. A feasible frozen candidate still requires separately reviewed independent assay validation before any untouched-user-QA training experiment. The original-user arm, matched content/format controls, multiple matched training seeds, recipe/exposure and competence requirements remain prerequisites, not a release. Preserve all current immutable evidence and old final banks.

Validation: scoped offline `make check` (Ruff, format check, EXP-040/config/repository consistency tests including the actual .env scan) and `git diff --check`; outcomes recorded in the batch completion entry. Final review commit is this record's Git history commit; clean checkout is checked after commit. No automatic review of this review.

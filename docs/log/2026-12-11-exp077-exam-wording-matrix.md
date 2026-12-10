# 2026-12-11: EXP-077 exam wording matrix

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant and effort undisclosed.
**Entry:** clean main at `71116044d6ad131e4aa1d7b8581faff31b70ae72`.
**Scope:** one complete direct/soft/goal/closed-file matrix on the EXP-073
primary bank and final EXP-070 adapter, with two replayed historical
wordings and independent pre-use and result gates.
**Authority:** the owner initially conditioned generation on STATUS and
then explicitly closed EXP-076 to further work and authorized EXP-077
through results. This batch releases one local MPS run after independent
PASS, with a ceiling of 1,856 episodes, four turns and 1,024 new tokens
per turn. See the
[registration](../../experiments/EXP-077-s3-exam-wording-matrix/README.md).

## Preparation

- Read STATUS, the EXP-076 batch log, Stage 3 direction, registry, relevant
  ADRs and EXP-073–076 registrations, batch logs and available review logs.
- The owner closed EXP-076. At entry the checkout had its measured summary
  and pre-use review; the independent result review record was not present.
  Preserve the EXP-076 result. The replayed formal-minus-polite branch
  agrees with its machine-readable summary. In that summary the polite
  interval ends at +1.80 pp; the historical Conclusion's statement that
  the interval includes +5 pp is an editorial discrepancy.
- The draft fixes all four new texts and both historical references.
  Offline admission verifies model/adapter bytes, reconstructs the exact
  historical summaries and tests the native trace replay contract before
  model use.
- The offline [receipt](../../experiments/EXP-077-s3-exam-wording-matrix/preparation.json)
  passed, SHA-256 `bdea27aa8e13519064196132a84ff3897c33251bd66db475a8c1c1bea85430e1`.
  It binds 232 distinct IDs and 1,856 planned episodes. Exact-width groups
  are formal/polite (240), direct (239), soft/closed-file (238), goal (236).
  Initial inputs match within every model pair. A host-only bf16 allocation
  confirmed `mps:0` and 55,662,788,608 recommended bytes. Nine targeted
  tests passed, including pairing, threshold edges and consistency checks.

## Independent pre-use review handoff

> Act as the independent pre-use reviewer for EXP-077. Follow AGENTS.md
> and .agents/skills/review-step/SKILL.md in this checkout. Review the
> registration, config, implementation and preparation receipt against
> entry base 71116044d6ad131e4aa1d7b8581faff31b70ae72 and the supplied full
> clean candidate head. Worker OpenAI Codex GPT-6, exact variant and effort
> undisclosed. Use read-only local evidence, offline replay and scripted
> fixtures only. Prior coverage includes the EXP-073 result PASS and
> EXP-076 pre-use PASS. Verify the EXP-076 measured reference and the
> replay-code repair at the entry commit; report any limit from the
> absent final review record. Check exact scope, prompt byte and token
> changes, initial base/adapter identity, length confounds, interval
> calculations and reachability, identity pins, settings, run and replay
> integration, episode isolation, chronological actions, and no outcome
> selection. Return an English verdict and review record on that exact
> head. Perform no new inference or repository edits.

Open the exact clean launch head only after a PASS. Preserve verdict and
launch chronology in the artifacts directory. After all traces finish,
replay all eight, report the complete panel and commission independent
result review. A technical stop preserves the traces and emits no matrix
interpretation. No additional scientific branch or experiment is released.

**Disposition:** review pending.

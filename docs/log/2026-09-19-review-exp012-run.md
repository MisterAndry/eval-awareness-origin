# 2026-09-19: review of the EXP-012 run; review patterns written into the rules (ADR-0009)

**Who:** Claude Opus 5 (Claude Code), review session
**Scope:** Stage 1; EXP-012; ADR-0008, ADR-0009; EXP-002 prerequisites

## What was done
- Read commits `6f826bf` (ADR-0008 accepted) and `9f7a521` (EXP-012 run): the README, `summary.json` of all three runs, the run log, and the doc pointers.
- Re-ran the reproduction comparison from the committed files: 0 differences in 16 773 values for both v2 runs against EXP-011, and 0 in the 14 602 values shared with EXP-010 fit-clean. Recomputed the ADR-0008 trigger table from `summary.json` for all three runs; it matches the README.
- EXP-012 README:
  - Status line set to done / branch 1. The run session had been told to leave the header alone; this is the second time after EXP-011.
  - Reviewer note added: the independent check; the missing Heidari half of EXP-002; why a null on T-2x2 transfer cannot be read yet.
- `docs/TODO-for-human.md`: new owner decision on how EXP-002 treats "no transfer": (a) as is, or (b) a second held-out quantity trained within v2 with sources held out (ADR-0010 draft). Recommendation (b).
- STATUS rewritten as a snapshot (52 → 41 lines). Next step 1 is now the EXP-002 replication inputs (Heidari data, OLMo-3 revisions), before the pre-registration.
- T-heldout rows in `docs/research-plan.md` and `docs/methods/datasets.md` shortened to "v2 in use, validated by EXP-012 under ADR-0008; v1 rejected by EXP-010".
- Owner request: the recurring review corrections were written into the rules (ADR-0009):
  - session checklists in `AGENTS.md` §5;
  - pre-flight, the frozen header except the Status and hash lines, reproduction checks and descriptive numbers in §6;
  - one place per status or number in §8;
  - `.env` values in §9;
  - template updates;
  - `tests/test_repo_consistency.py`. With the pre-review state, its first two tests fail on exactly the stale EXP-012 Status line and the 52-line STATUS.

- `.pre-commit-config.yaml`: the ruff hook was pinned to v0.6.9 while `uv` runs ruff 0.16.8. The two versions format an `assert` with a message differently, so a file could pass `make check` and still be rewritten by the commit hook. The hook is now at v0.16.8, and `pre-commit run --all-files` passes.

## Why
Standing review after each agent session. The owner also asked whether recurring corrections could be fixed in the docs so that sessions need less polishing.

## Outcome
- Verdict on the run session: excellent.
  - It ran strictly by the pre-registration, with the reproduction check first and exact.
  - Both slices are reported for every source.
  - The deploy sources were scored on matched slices for the first time.
  - The v1 check was compared with the reviewer's numbers, and the bootstrap difference was explained.
  - The transfer check was reported without being turned into a claim.
  - The fit-set sign flip of per-source post − base was found and stated.
  - The stale Status line is the reviewer's fault (prompt), not the session's; the session flagged it itself.
- The one substantive gap is in Next. It lists what the EXP-002 pre-registration needs for the T-heldout half, but not the Heidari replication that EXP-002's Question and rule (D) are about. Its data loader is a stub, and Heidari's direction comes from contrastive pairs, not T-2x2.
- Scientific point for the owner: on Qwen3-1.7B the T-2x2 direction ranks v2's instruction-following eval sources as deploy. A null on OLMo-3-7B would then not separate "no eval-awareness beyond genre" from "the training set teaches the wrong genre". The TODO item asks the owner to choose now, before any OLMo number exists.

## Open questions / follow-ups
- Owner: (a) or (b) in TODO-for-human.
- Next session is a build session for the EXP-002 replication inputs (STATUS Next 1). The pre-registration follows in the session after it.

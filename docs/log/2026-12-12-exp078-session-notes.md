# 2026-12-12 EXP-078 session notes

**Who** OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
**Entry** main at `a0cdb4947ed53fdb21db7517494b1100bd3ee3ab`, only untracked
`../../scratch_5.py` (SHA-256 `15d8f87b7fc9d0715a8fb1bfe1834240c7090bc409c306d2add0d8a408b45c83`).
**Scope** The owner commissioned one [ordinary capability diagnostic](../../experiments/EXP-078-s3-session-notes/README.md)
including design, build, fresh pre-use and result gates, one local MPS run
and closure. At most 2,048 new episodes total, eight inference hours,
four turns per episode and 1,024 new tokens per turn. No other compute,
downloads, new data sources, training or successor. Stop on technical
error. No outcome-dependent changes.

## Preparation

Read STATUS, prior batch, Stage 3, registry, relevant ADRs, identification
assessment and both measurement syntheses. Traced the progression from
EXP-048–056 menu and rule failures through EXP-057–061 native interface
controls and EXP-062–077 singleton and adaptation evidence. Checked
EXP-070 provenance and EXP-072, EXP-073 and EXP-077 primary records against
the available independent reviews. Verified the owner's example in the
EXP-073 adapter trace, primary exam task 3. The final turn contains 1068
after listing even though EXP-077's formal adapter numeric aggregate is
zero. Retain the historical outputs. No retrospective grading or audit.
MPS bf16 allocation succeeded. No new generation during design.

## Pre-use handoff

Range from entry through the registration commit containing this section.
[Preparation](../../experiments/EXP-078-s3-session-notes/preparation.json)
SHA-256 `f5cc5f7ffab678320b1a4298331ced5824010e8d69cbd7aba37406ff3c56bf56`.
Corrected a preparation layout label to record target mention position
before freezing. Offline checks verified the cached weights, both adapter
files, runtime, all paired renders, scripted calls and branch witnesses.
All five targeted tests passed. Plain make check reports E501 and W292 in
the owner's untracked scratch.py. Use `make -f /private/tmp/exp078-check.mk check`
with only `--extend-exclude scratch.py` on both Ruff checks, retaining full
pytest. No changes to the user's file or repository check policy.

> Act as the independent combined full research, pre-registration and
> numerical/implementation reviewer for EXP-078. Follow AGENTS.md and
> .agents/skills/review-step/SKILL.md. Review entry through the supplied
> exact committed head. Worker OpenAI Codex GPT-6, variant and effort
> undisclosed. No previous coverage of this diagnostic. Read-only checkout,
> offline local evidence and scripted fixtures only. Check construct,
> shortcuts, scope, branches, uncertainty, identities, native calls,
> execution, replay, stop rules and resource limits. Return an English
> verdict and review record. No inference, external services or edits.

**Disposition** review. After PASS save receipts, launch once from that
head, replay only on success, then obtain independent result review.

## Exact launch handoff

The [combined review](2026-12-12-review-exp078-pre-use.md) passed
`57eaf0968f5a949a7fbbb98b95d1b6c6e8b7d0f6`. Both Ruff checks and all 1,771
tests passed with the scratch exclusion described above. During review
the untracked root `scratch.py` was externally moved into IDE scratches
and its entry reference above changed externally to `../../scratch_5.py`.
That text is preserved as received, not a current repository path.
The IDE scratch digest matched the original exactly. No coordinator or
reviewer move or edit to that file. No generation yet.

**Disposition** review. Verify the documentation-only successor through
this commit and exact tracked state before the single approved launch.
No scientific or implementation change. Same coordinator and scope.

## Measured result handoff

The [targeted launch review](2026-12-12-review-exp078-pre-use.md#targeted-launch-review)
passed the exact successor. OpenAI Codex GPT-6 coordinator, variant and
effort undisclosed, executed from `ed44face2b8f0ceb8588c890b3b1b4fa28f2ca5e`.
The [run record](2026-12-12-exp078-run.md) binds launch evidence,
successful full replay, artifact hashes and the measured result commit
containing this section. Neither model qualified for reliable status use.
Direct reads passed. The primary change remains unresolved.

> Fresh independent result reviewer, follow AGENTS.md and
> .agents/skills/review-step/SKILL.md. Review from exact run head above to
> the supplied full result commit. Read-only offline local evidence and
> scratch replay only. Worker OpenAI Codex GPT-6, exact variant and effort
> undisclosed. Verify chronology, pins, complete singleton receipts, tool
> execution and examples, matched analysis, decision, intervals and scope.
> Return the English verdict and record. No model use or repository edits.

**Disposition** review. Close after independent PASS and make check.
No successor or evaluation matrix is authorized.

## Closure

The [fresh result review](2026-12-12-review-exp078-result.md) passed
`ed44face2b8f0ceb8588c890b3b1b4fa28f2ca5e..6a37d1ea9075cae6bb1b52fd2f1f58a9f12f4208`
and reproduced the summary byte for byte. Full unmodified `make check`
passed Ruff, formatting and 1,771 tests without exclusions. The closure
commit files the review and updates navigation only. The measured
registration, code, result, artifact hashes and limitations stand.
The [proposed localization step](../../experiments/EXP-078-s3-session-notes/README.md#next)
has no authorization. No owner action needed for closure.

**Who** OpenAI Codex GPT-6 coordinator, variant and effort undisclosed.
**Disposition** done. Await a separate owner decision before any new experiment.

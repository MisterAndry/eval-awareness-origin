# 2026-12-01: Instruction maintenance batch

## 2026-12-01, entry and scope

OpenAI Codex coordinator, GPT-6 family (exact runtime model identity
unavailable). Clean main checkout at
`a7b538586b9a84b0d3ddab3e3a075d3e4708f6e8`. The owner explicitly
authorised a semantics-preserving AGENTS.md proposal, then a consistency
review and editorial proposal for the local review-step skill, and one
fresh read-only independent OpenAI review. Keep the original
instructions in force and stop at owner approval. No inference, training,
scientific analysis, threshold changes or experimental release is in
scope. The existing [EXP-061 batch](2026-12-01-batch-exp061.md) remains
at its own review gate.

## Candidate and self-check

AGENTS.md consolidates checkpoints, handoffs and the completion criteria
in §5. A context checkpoint retains the existing authorisation.
Deliverable completion still requires correct placement, validation,
records, a commit and a runnable cold handoff. Batch completion also
requires the scoped deliverable and required independent review.
Section 5 keeps pre-score hash recording. Section 6 owns post-run
reporting and distinguishes the frozen material above Results, the two
lines the run fills in and appended results. The original wording for
quantitative reporting remains in force.

Section 3 retains the verbatim archive exception. Sections 4 and 7
retain top-level placement, thin wrappers, notebook use, outside-repo
scratch and the frozen recipe with ADR and new experiment IDs.
Section 8 retains prospective ADRs for fixed choices and plan changes,
primary-source literature verification and the intentionally mirrored
README/REGISTRY experiment status. Section 9 keeps the licensed
documentation-sample exception and all longer-lived data, artifact,
custody and secret restrictions, including the public weight-pin
exception. Sections 11 and 12 are covered by these provisions.
Existing scientific and provider restrictions and §10 are retained.

The removed EXP-011 and Stage 1 Go examples, dtype rationale and
interpretation-review provenance remain in ADR-0009. Superseded
fallback history remains in ADR-0027, and authorisation and pin
provenance remains in ADR-0023 W1, ADR-0031 and ADR-0022.
Remaining references in dated records describe historical revisions.
The active links and skill references to §§2, 5, 6 and 8 resolve.

After the bidirectional AGENTS.md self-check, the skill review proposed
one filing clarification. A write-authorised reviewer files the
English record and performs the existing repository handoff steps.
A read-only reviewer returns the record and evidence pointers to the
coordinator for filing. The checklists, scientific examples, scoped
fresh evidence, dispositions and model routing remain intact.
`openai.yaml` is byte-identical, with implicit invocation disabled.

The comparison covered an engineering fix, numerical integration,
decisive pre-registration, decisive run, failed run and repair,
autonomous diagnostic, owner decision, context checkpoint and independent
scientific review. Two independent findings prompted corrections to the
hash recording and the scope of quantitative reporting. The latest
self-check found the same permissions, review triggers and stops in the
repaired proposal. Scenario coverage does not establish exhaustive
equivalence.

## Open issues

The absolute Modal phrasing in §10 remains alongside accepted scoped
Spark routes in ADR-0019/ADR-0021 and the compute method. The experiment
template still suggests updating actual costs in parentheses above
Results, while explicitly freezing that area except for Status and
code hash. Existing actual costs can be appended in Results. Neither
source document changed.

The quantitative reporting sentence does not distinguish empirical
pre-flight evidence from deterministic quantities or engineering
measurements. Its scope remains as written. The specific pre-flight
and cost-estimate rules still apply.

ADR-0023 W1 and the installed skill require evidence for the gate and
identification of unverified findings. An unverified mandatory
criterion cannot support a release. The skill does not completely map
missing mandatory evidence or mixed findings to the three verdicts.
Keep the verdict wording pending any substantive clarification. For
example, an in-scope missing reproduction and a human-only custody
approval require different next actions.

## Handoff

The [independent review](2026-12-01-review-instruction-maintenance.md)
records the initial findings and changed-risk PASS. The candidate
AGENTS.md is isolated on the local `docs/agent-instructions-proposal`
branch at `20fd83875ecbb00a042e401f216faec8b29b4d16`. The range from
the entry commit changes only AGENTS.md. The committed content matches
the reviewed digest. Main retains the governing original. The proposed
skill patch is separate, and the installed skill remains gitignored
and unchanged.
The scratch packet is under
`/private/tmp/evalaware-instructions-20261201.tsYeVViZ`, including
originals, candidates, both patches, and the detailed obligation and
scenario checks. The original skill remains available at its installed
location as well as in the packet.

| Artifact | Original lines / words / bytes | Proposed lines / words / bytes |
| --- | --- | --- |
| AGENTS.md | 172 / 3,047 / 20,510 | 159 / 2,807 / 19,197 |
| Local review-step | 35 / 677 / 4,650 | 35 / 685 / 4,698 |

Both patches passed `git apply --check` against their originals.
The tracked AGENTS.md links, surviving section anchors, template
paths and skill references were verified. Only the historical
ADR-0001 section range and W1 adoption log refer to removed section
numbers.

## 2026-12-01, validation and owner gate

With a scratch uv cache and the installed environment, both Ruff
checks passed. Main's full `make check` had the exact same 25 failing
test IDs as the entry comparison, with 1,765 passed and 6 skipped.
The failures are in EXP-047, native-startup and role-bridge paths.
The proposal worktree had 35 failures, 1,754 passes and 7 skips. All
ten extra failures reproduced on the original AGENTS.md in that same
worktree. The five targeted repository-consistency checks passed on
main, including the secret scan and the STATUS and REGISTRY checks.
The proposed and governing documents have separately verified hashes;
the working skill and metadata match their original snapshots. The
full suite remains non-green. No scientific code, fixtures or results
were changed to address those failures.

Disposition: owner. Review both candidate diffs and approve adoption
explicitly. Keep the two adoption actions separate. The next research
gate remains the EXP-061 amended pre-use review already recorded in its
batch log. For an approval handoff, recheck that the proposal commit
still matches the reviewed digest and that the installed skill still
matches its saved original before applying its patch.

## 2026-12-01, owner approval and adoption

The owner explicitly approved both independently reviewed revisions and
requested exact application, unchanged skill metadata and a permanent
local recovery copy. OpenAI Codex coordinator, GPT-6 family (exact
runtime identity unavailable), entered on clean main at
`b008f825a6694edfb2cebb13e029d616da6c8420`. This handoff covers that
commit through the adoption commit.

Applied the reviewed AGENTS.md from proposal `20fd838` to main and
applied the local review-step patch separately. Verified the applied
files byte for byte against the archived proposals and checked their
SHA-256 digests against the [independent review](2026-12-01-review-instruction-maintenance.md).
The revision of `openai.yaml` remains byte-identical to the original,
including `allow_implicit_invocation: false`. This exact adoption
introduced no new material risk requiring independent review.

The permanent, gitignored recovery archive is
`.agents/maintenance/instruction-refactor-2026-12-01/`. It contains
the original skill at `original/review-step.SKILL.md`, the snapshot
of its metadata, both approved versions, the initial AGENTS.md
proposal, all review diffs, the bidirectional checks and the
independent review record.

Verified both reverse patches against the applied files. Both Ruff
checks and the targeted repository-consistency checks passed. The full
`make check` had 1,765 passes, 6 skips and the same 25 failing test IDs
as the archived baseline. The pre-existing failures remain a separate
maintenance issue.

Disposition: done for instruction adoption. Stop at the owner's
requested boundary. EXP-061 remains paused at its amended pre-use
gate. This handoff does not initiate any experimental work.

## 2026-12-01, personal context skill retirement

OpenAI Codex coordinator, GPT-6 family (exact runtime identity unavailable).
Entered on clean main at `4841ddcc15834975b2426afa3ab74127ae3f79fb`.
The owner approved retirement after the read-only audit and limited what
should carry forward. This handoff covers the entry through the retirement
commit.

Moved the complete user skill to
`~/.codex-skill-archive/eval-awareness-context-2026-12-01/`. All ten file
SHA-256 values match the originals, including all eight references and
Finder metadata. The sorted manifest digest is
`93effa043101376a8716dc9fbcb876a1ac67e8b3c21de01c3c361b3a41254326`.
For recovery, move the archived directory back to its original path only
if the owner asks to restore active discovery. The historical references
above and in earlier logs remain intact. The active user, project and
plugin skill locations checked contain no entry with the retired name.
No live caller was found in tracked files, local skills, Codex settings,
hooks, prompts, rules, or the checked user LaunchAgent directory. External
schedules and the sandbox-inaccessible user crontab were not verified.

The compute method now distinguishes verified removal candidates from
uncertain candidates that may need a backup or another download. The
local `$review-step` skill checks project import origins when using a
shared Python environment. Its metadata is byte-identical and its new
content digest is
`8042662d4d47aea3612c7c7553e7a606174045a5fd7a56eee78cc1cad4a500e0`.
Verified the import check with the shared environment in the existing
detached proposal worktree. The editable install resolved to main without
the worktree source on the import path and to the worktree with it.
Define training reporting requirements at
the corresponding batch authorisation. No personal notes, historical
instructions, publication commitment, or AGENTS.md change were adopted.

`make check` already propagates recipe errors. The two Spark environment
setup scripts now propagate upstream failures from their Bash pipelines.
Local fault injection returned the Docker exit status in both scripts
and suppressed the corresponding success output. No remote execution,
scientific procedure change, new numerical or training integration, or
independent reviewer was needed.

Ruff lint and format checks and all 12 scoped repository-consistency and
Spark environment tests passed. Full offline `make check` exited 2 with
1,765 passes, 6 skips and the exact 25 failing test IDs from the earlier
adoption baseline. `git diff --check` passed.

Disposition: done for skill retirement. EXP-061 remains paused at its
amended pre-use review gate. For a later authorised continuation, start
with STATUS and the EXP-061 batch log.

## 2026-12-01, owner correction to STATUS

OpenAI Codex coordinator, GPT-6 family (exact runtime identity unavailable).
Clean entry at `1fe3c9d`. The owner reported that the EXP-061 workflow
was active in the background during instruction maintenance and asked
to restore STATUS from `0763fc154397f6d94b6c4f9f423b8360bc71bb4c`.
This supersedes the pause wording in the maintenance handoffs.
Restored STATUS byte for byte and left experimental records, artifacts,
and running work to their existing coordinator. No run phase or outcome
was inferred from the owner's report.

Ruff lint and format and all five repository-consistency tests passed
via scoped offline `make check`. `git diff --check` passed. The full test
suite was not repeated for this snapshot correction. Disposition: done
for maintenance through the correction commit. For research handoff,
follow STATUS and the EXP-061 batch log.

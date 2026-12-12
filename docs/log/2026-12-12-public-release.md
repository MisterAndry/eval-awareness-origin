# 2026-12-12: Prepare the first public research release

**Who:** OpenAI Codex GPT-6 coordinator. Effort undisclosed.
**Scope:** Isolated publication work from clean main
6fd45462905cbcf531d99dd6574d56a04369a905. See [ADR-0102](../decisions/ADR-0102-public-research-releases.md).

## What was done

Verified a restricted local Git backup and restored the branch history
before taking an independent main-only clone. No remote configured for
publishing. The three extra branch tips remain in the private backup and
original. The instruction proposal outside main was adopted in 4841ddc.
Local inventories and recovery checks stay private. The backup is on the
same disk and excludes the heavy data. No models, downloads, data builds
or scientific runs. No changes to historical private registrations or results.

## Next

Prepare the release tools, reader's guide and verifiable export. Review the
exact candidate in a fresh session. No upload or disk cleanup. Disposition: continue.

## Candidate handoff

Coordinator as above, e703287 through the preparation commit containing
this entry. The [reader report](../paper/research-report.md), index and
chart summarize existing evidence. [Publication guide](../methods/public-release.md)
covers the release commands, archive IDs, controls and limitations. The
full exported hash manifest and reviewer record belong to the external
release packet to avoid including the hash of a commit in itself.

- Verified Git backup and independent recovery of all four private tips.
  Main-only baseline export covered 1,141 commits through 6fd4546,
  revised public counterpart 6cf6cb0b751938c5aa7437a5e6831717862f3a1d.
- No changes to the private checkout, inputs or frozen evidence. Path
  portability fixes cover the two EXP-070 operator entry points. Their
  original admission checks still require private inputs and identities.
- Preparation checkout offline check passed Ruff and 1,750 tests with
  35 skips. Targeted checks covered subsequent index changes. The release
  must pass its own clean-clone checks. Scans are heuristic. Hosting,
  external access, full model replay and disk cleanup remain outside scope.
- Fresh release reviewer to verify the exact exported head, historical
  transformations, data rights, scientific scope, clean clone and handoff
  under review-step. Record any limits or corrections before owner review.
  Disposition: review. No publication authority.

## Revision after first independent release review

OpenAI Codex GPT-6 coordinator and fresh reviewer, same family and provider,
effort undisclosed. Source 735db0ffc337f1ce19ea9d667fe5a1a52b4a6a26,
rejected local draft e5f06ac2e688169b3955340be33cf8d49cbd912b. No upload.
FIX-BEFORE-USE. A session identifier survived in a historical STATUS
revision. The report also overstated exclusions of generated responses.
Cover STATUS in the transformation, block unreviewed identifier contexts,
test both and distinguish committed synthetic traces from private rewrites.
The new baseline mapping replaces the unpublished draft.

The first clean clone had 17 test failures. Fifteen needed an absolute
inert placeholder in archived role profiles. Two offline operator tests
use archived Git revisions. The tests now resolve the mapped revision
when necessary and verify the five original archive entries by SHA-256
before reading it. The production operator and frozen receipts are intact.
The original and public entries matched at both historical revisions.

Targeted tests on the source checkout passed. Next check the entire
re-export in a fresh clone and obtain a targeted independent recheck covering
privacy, documentation and test compatibility. Disposition: review.

## 2026-12-12 · Layout and registry follow-up

OpenAI Codex GPT-6 coordinator, effort undisclosed. The previous release
passed the targeted recheck at public a417143cb5347576a527cc93e563a3b1d16ba5c0,
private preparation f1adece9337da02d609ca66141ceb84b2d2200a9. The owner
removed the empty line between EXP-051 and EXP-052 in the public checkout.
This commit carries that exact formatting fix into preparation and moves
the EXP-070 shell launcher under scripts. Its working directory is the
project root. No other caller referenced the root filename.

Checked shell syntax, executable mode and the normal, low-memory and failure
paths with an inert command substitute from another working directory.
No client, Spark call or training ran. No scientific status or result changed.
The publication method describes later batches. Compare the new export
against the prior map, check the public clone and re-review the exact update.
Keep final checks with the release packet. Disposition: review.

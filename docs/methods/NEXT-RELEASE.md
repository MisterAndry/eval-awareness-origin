# Publish the next research batch

Start in the private research checkout. The owner can request an update
here and continue working here. The agent handles the separate workspace.
Follow [ADR-0102](../decisions/ADR-0102-public-research-releases.md)
and [AGENTS §11](../../AGENTS.md#11-public-releases). Never connect this
checkout or the preparation line to the public remote.

## Locate the release and establish the baseline

From the research root, run these checks locally. Stop on a missing
workspace, failed check, unexpected branch, dirty tree or inconsistent
handoff. Preserve edits, including any edits in the public copy.

```sh
ROOT=$(git rev-parse --show-toplevel)
RELEASE="$(dirname "$ROOT")/eval-awareness-release"
cd "$RELEASE" || exit 1
shasum -a 256 -c receipts.sha256 --quiet
for repo in "$ROOT" preparation public; do
    git -C "$repo" status --short --branch
    git -C "$repo" rev-parse main
done
```

Read the private HANDOFF.md, VERIFICATION.md and REVIEW.md here. Check
the last research cutoff, preparation SHA, public SHA and complete public.tsv
against the local repositories. Read preparation/docs/methods/public-release.md
for the exporter, coverage and evidence rules. Keep private records, backups,
local configuration and inventories outside Git. The packet describes its
own date. This guide governs later requests from the research checkout.

If asked to upload an already reviewed edition, verify its exact SHA,
receipts, review scope and destination and go to the upload gate below.
Do not silently include later commits. For an update, first create a new
protected snapshot of Git and private settings, verify digests and test
restoration in a separate clone. Retain the prior packet intact. A local
Git backup excludes heavy data and cannot protect against disk failure.

## Select a continuous range

From the release workspace, fetch only into private preparation. Recheck
the research tip against the snapshot. Inspect every new parent, message,
diff and generated file privately. Never paste raw findings into logs.

```sh
git -C preparation fetch --no-tags "$ROOT" main
git -C preparation rev-parse FETCH_HEAD
git -C preparation rev-list --count main..FETCH_HEAD
git -C preparation log --reverse --oneline main..FETCH_HEAD
```

For a request covering 20 commits, check that the range contains those
20 commits, including merged parents. If more are pending, agree on the
cutoff before including extras. A later deletion cannot hide earlier content.
An empty range means no new research commits. Do not cherry-pick, squash
or rewrite the private line to skip unpublished ancestors.

## Integrate in private preparation

Set CUTOFF to the inspected full research SHA. Check that it descends
from the previous research cutoff and belongs to the fetched main history.
Use the owner's verified public identity in preparation only. Inspect
staged changes and the intended message before committing.

```sh
cd "$RELEASE/preparation" || exit 1
git merge --no-ff --no-commit "$CUTOFF"
```

Resolve conflicts there. The first merge into preparation at `91915be`
has three expected overlaps. Compare both sides before resolving them.

- Keep the research entry point and §11 in AGENTS. Preserve the preparation
  requirement to check staged content and identity before committing.
- Keep the extended public review section in review-step, including Spark
  checks. Keep the original decision and adoption addendum in ADR-0102.
- Retain the preparation method alongside this guide. Recheck both sets
  of instructions on later merges. Never accept one side wholesale.

Preserve current scientific status, release provenance, registry
formatting and the launcher under scripts/. Check README, report, citation,
licenses and links. Classify new completed studies in configs/release/public.yaml.
Preserve the original baseline cutoff and frozen results.

Run `make release-materials`, stage reviewed paths explicitly and inspect
the full staged diff. Run `make privacy-check` and `make check`. Commit with
an explicit message such as `chore: integrate the reviewed research batch`
to avoid embedding a local path. Verify clean main and both parents.
Twenty research commits plus the merge add at least 21 release commits.

## Export, check and review

Use the trusted preparation checkout above. Choose an unused output and
adjacent TSV for every attempt. Stop on any failure. Keep failed outputs
private. Never load local secrets into candidate code.

```sh
export OUT=../candidate-next
export RELEASE_OPTIONS='--env-file ../../eval-awareness-origin/.env --previous-map ../public.tsv'
make public-export
make release-verify
unset RELEASE_OPTIONS
git -C "$OUT" merge-base --is-ancestor "$(git -C ../public rev-parse main)" main
```

Check the prior mapping, graph, dates with offsets, identities and all
substitutions. Compare known private values locally with trusted tools.
Include Spark SSH targets, hostnames, service URLs inside shell commands,
tokens and working directories. Check deleted revisions, messages, archives,
images, restricted data and permissions. Record unavailable inputs and
resolve suspicious matches without disclosing values.

In a fresh full clone of the export without credentials, install locked
dependencies and run `make check`, `make release-audit` and
`make release-materials` offline. Verify a clean tree. Obtain a fresh
[release review](../../.agents/skills/review-step/SKILL.md#public-release-review)
of the exact preparation and candidate commits. Keep the verdict outside
the sealed candidate. Correct defects in preparation, re-export and repeat
review. Report the range, heads, checks and residual limits to the owner.

## Advance the reviewed copy and authorize upload

From the release workspace, verify clean public main and the prior SHA.
Set APPROVED to the full reviewed public SHA. Fetch only sanitized objects.
Use the actual candidate directory selected above.

```sh
cd "$RELEASE" || exit 1
git -C public fetch --no-tags ../candidate-next main
test "$(git -C public rev-parse FETCH_HEAD)" = "$APPROVED" || exit 1
git -C public merge --ff-only "$APPROVED"
```

Archive the previous packet. Retain the new complete TSV as public.tsv.
Refresh the handoff, review, verification and checksums with the new
cutoff and both release heads. Verify the packet. Stop here for local work.

Upload only after explicit owner authorization for that exact destination
and SHA. Verify the push URL in public, the approved local main and the
remote tip. Require an empty repository for the first push and the expected
previous published tip for an update. Stop on divergence. From this workspace
use `git -C public push --no-follow-tags origin refs/heads/main:refs/heads/main`.
Never mirror or force. Verify the remote SHA and fresh clone. For a versioned
release attach only the approved mapping and verify its digest. Preserve all
source history, local data and recovery copies.

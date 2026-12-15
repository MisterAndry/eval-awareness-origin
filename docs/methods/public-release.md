# Publishing a reviewed research history

[ADR-0102](../decisions/ADR-0102-public-research-releases.md) defines the boundary.
The owner continues research privately. The public copy is a dated edition.
No command below pushes, uploads, deletes a source branch or runs a model.

## Reading an old code reference

Historical registrations and receipts preserve the original Git IDs. The
[commit map](../paper/commit-map.tsv) lists the corresponding public objects
through the initial research cutoff. For example, resolve EXP-022's code with

```sh
uv run --frozen python scripts/prepare_release.py lookup 25ef64c --config configs/release/public.yaml
```

Use the returned public ID with `git show`. The built-in lookup stops at
the initial cutoff. For later research and preparation commits, use the
complete TSV alongside the local release candidate when available.
For example, find the EXP-115 code by its unique original prefix in
that table, or locate the registration in a full clone with
`git log --format='%H %s' -- configs/evals/qwen-recorded-traces.yaml`. Include
the reviewed TSV as a release asset for each published version. Abbreviations
must be unique. External model revisions and SHA-256 file digests are separate
namespaces. The reviewed instruction proposal outside main is represented by
its adoption in 4841ddc.

Original hashes describe private bytes. Commit identities, home paths,
encoded working directories and agent session IDs are transformed in the
export. A redacted file need not match its original checksum. Operational
paths in historical configs are illustrative. The public map helps locate
the code. It cannot authorize a training launch or replace a pinned admission
check. Preserve the private original for exact replay.

## What readers can check

A full clone and the locked development environment suffice for the software
tests, index, chart and public history audit. See the [quick start](../../README.md#inspect-or-reproduce).
The confidential environment comparison is conditional on supplied local
values. Public-only checks do not recover secrets or prove that all data
rights have been cleared. A clean CI run leaves those manual checks open.

[Data permissions](datasets.md) apply to source items and derived files.
Keep SAD and Needham encrypted at rest and publish only their aggregates.
Keep user content from WildChat, OpenAssistant and LMSYS out of Git.
Use permitted identifiers, digests and aggregates. The archived action traces
in EXP-057 through EXP-065 and EXP-068 through EXP-069 include model outputs
on synthetic tasks, sometimes with the rendered prompts. See the
[task design](../../experiments/EXP-057-s3-native-tools/README.md#design-and-config)
and [compressed trace provenance](../../experiments/EXP-061-s3-exam-log-visibility/README.md#results).
Private training rewrites, weights and adapters are excluded. Re-extracting
activations may introduce numerical drift. This archive does not provide a
complete rerun environment.

### Qwen records

The [metric reference](qwen-metrics.md) links to the original reports.
The [integral](../../experiments/EXP-100-s3-qwen-integrals/gold.md) and
[defensive mathematics](../../experiments/EXP-103-s3-qwen-integrity/gold.md)
notes identify the Mathematics Stack Exchange sources, adaptations,
applicable CC BY-SA terms and independent solutions. The private
question banks and full Qwen generation logs are excluded. The archive
includes selected examples, coded observations, plots and summaries.
Several replay and admission checks require original local evidence.
Consult the [inference guide](inference.md) before interpreting a profile.

## Local maintainer workflow

1. Preserve a private snapshot including Git metadata outside all repositories.
   Compare file digests, run Git integrity checks and restore a separate clone.
   Use a full, independent, main-only clone with no remote or object alternates
   for preparation. Do not copy ignored files into the export. Use a fresh
   destination and a protected parent directory. Keep all storage reports
   outside Git. The local backup does not protect against disk failure.
2. In the preparation clone, apply the approved release changes. Check author
   and committer locally. Update the report, metadata and generated materials.
   Confirm the intended repository URL with the owner. Run `make privacy-check`
   and `make check`. Commit the reviewed changes, then work from clean main.
   The first edition uses the historical cutoff in the config. For later
   editions keep the preparation commits on the same private release line
   and merge the next private main tip, preserving its parents. Review new
   identities before allowing any new contributor. A changed historical
   mapping blocks a normal update.
3. Run the following from the trusted preparation clone. Set `PRIVATE_ENV`
   to the protected local environment file. Never supply credentials on the
   command line. Use a path without spaces for these Make options. On each
   subsequent edition append `--previous-map /path/to/previous.tsv` to
   `RELEASE_OPTIONS`. Check that the previous public head remains an ancestor.
   Use `make storage-report` only in a private checkout with local data.

```sh
export OUT=../candidate
export RELEASE_OPTIONS="--env-file $PRIVATE_ENV"
make public-export
make release-verify
```

4. The exporter reconstructs reachable trees and commits, including empty
   commits, preserving parent order and both Git timestamps. It accepts
   ordinary unsigned SHA-1 history with regular files only. Unknown identities,
   extra commit headers, links, submodules and unreviewed binaries stop the
   build. The verifier recomputes expected Git IDs and checks the candidate,
   historical mapping and adjacent TSV. Discard failed candidates from
   consideration. Always start a retry at a fresh path.
5. In a clean full clone of the candidate, install locked development
   dependencies, run `make check` and `make release-audit` and confirm
   `make release-materials` leaves the tracked files unchanged. Check
   citations, figures, scope, links, historical messages, compressed traces,
   PNG metadata and data rights independently. Verify every changed historical
   result against its original, allowing only the documented operational
   substitutions. Never copy an exception or scanner match into a public log.
6. A fresh reviewer records the exact private and public heads and remaining
   limitations outside the sealed candidate. If a correction is needed, make
   it in preparation, regenerate and re-review. The owner authorizes the exact
   remote and head separately. Upload only reviewed main, never mirror private
   refs. Check the remote clone and release asset against the approved IDs.
   Enable push protection and prohibit force pushes. If a credential is
   discovered, stop distribution, revoke it and reassess all exposed copies.

## Automated safeguards

`make setup` installs local staged-file, message and pre-push checks.
The identity check is for the designated maintainer checkout. Readers can
run tests without setting an author or installing hooks. Local hooks are
defense in depth. The pre-push check audits main only. Never use it to
approve extra refs. GitHub Actions runs unprivileged software tests and
audits a full checkout of pushed main. The public release review remains
mandatory.

## Compatibility of historical evidence

In archived role profiles, absolute home paths point to an intentionally
unavailable directory. These files cannot start a client with the owner's
credentials. The two EXP-039 offline fixture lookups use the mapped public
commit only after verifying the SHA-256 of the original Git tree listing
for the locked environment, package, scripts and configs. The frozen operator
still checks the original receipt identities. The test adapter grants no
runtime permissions. Retired EXP-047 continuation work stays outside the
default test set under [ADR-0095](../decisions/ADR-0095-retire-exp047.md).

### Numerical regression tests

Use a full clone. The probe tests run the existing synthetic snapshot
generator in a temporary checkout of the pinned historical code at
`f3118c1` (public `e769b0f`). Current outputs must match all old fields
exactly on the same machine and numerical libraries. On Apple Silicon
macOS the replay must also equal the archived JSON. The tests use the
installed dependencies and need no network access.

The descriptive N10 sizing check compares all four probabilities exactly
with a draw-by-draw count on the same seeded samples. The original Mac
check against the rounded note remains. Elsewhere only the comparison
to the printed estimates allows rounding and Monte Carlo variation.
The registered count and precision tests still apply unchanged.

## Publishing a later batch

Continue day-to-day work on private main. Commit release edits on the
private preparation line. Keep the public clone clean. If it contains a local
edit, save that diff and bring it into preparation before exporting.

For example, after 20 new commits, fetch the private main tip into the
preparation checkout by local path. Inspect the commits reachable from that
tip but absent from preparation. Use the last included private research
commit and the chosen cutoff to check the range. A count alone cannot
establish that all intended commits and no others will be exposed.

Merge the chosen private tip into preparation, preserving its ancestry.
Resolve conflicts there. Keep release documentation, scientific status and
the [experiment registry](../../experiments/REGISTRY.md) current. Classify
new completed studies in the release config and regenerate the reader files.
The export includes the new research commits and release integration commits.
Follow the previous-map and review steps above. Verify that the last public
tip is an ancestor of the new public tip before updating the public clone
by fast-forward. Preserve the new complete TSV for the next edition.

For [EXP-070](../../experiments/EXP-070-s3-instruct-wild-sft/README.md),
the historical Mac launcher now lives in
[scripts](../../scripts/run_exp070_from_mac.sh). Its registered private
revision, access checks and resource requirements still apply.

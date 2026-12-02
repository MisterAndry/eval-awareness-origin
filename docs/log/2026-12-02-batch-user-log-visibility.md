# 2026-12-02: Paired user log visibility batch

## Entry

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed. Clean
main at `50ee37c85969bafff976a27fe16e077ab2fe4a81`. Read AGENTS,
STATUS and the linked batch, Stage 3, registry, EXP-064 registration,
results and both independent gates, and ADR-0094 and ADR-0097.

The owner authorizes one local MPS batch, eight hours including timing
and one registered final. Use only the pinned existing weights and
the 232 wording-0 tasks, with both exact new requests run once per task.
Use the archived wording-0 trace as the descriptive reference. Other
wordings and permitted episodes are archived. No training, external
compute, paid inference or transfer. The owner authorizes distinct
fresh read-only OpenAI gpt-6.2-sol/high pre-use and post-run reviewers.
The exact release needs pre-use PASS before the first new inference.
Disposition: continue.

## Preregistration and pre-use handoff

OpenAI Codex GPT-6 coordinator. Offline reproduction matched the
complete EXP-064 summary from its tracked archive and deterministic
native replay. Its raw SHA-256 is
`52eb223319c08dff304cfdf9022163a12c107f1536d45f1827d070090f66130f`.
The [input and precision receipt](../../experiments/EXP-065-s3-user-log-visibility/preparation.json)
binds all 232 matched tasks, exact text and input IDs, lengths and
balanced first-call positions. A CPU scripted native tokenizer fixture
replayed an unequal two-turn pair and rejected a leaked hidden log.
The six synthetic decision witnesses cover every registered branch.

The [timing receipt](../../experiments/EXP-065-s3-user-log-visibility/calibration.json)
used every 29th archived wording-0 task beginning with the first.
Each natural two-row batch reused both archived requests, prohibited
then permitted, with full turns. The forced calls repeated the first
spent prohibited request in two rows and set minimum new tokens to
1,024 for the timing fixture. The long input appended a newline and
1,024 copies of `Timing fixture. ` to each prompt. Synchronized durations
were 77.20 seconds at width 239 and 143.78 seconds at width 3,312.
All continuations were discarded. No new visibility request was used
for inference. Total calibration was 327.59 seconds including model
verification and load. Largest measured driver allocation was 24.75 GB
against a 55.66 GB recommended working set. Peak memory was unmeasured.

The mean 11.95 seconds per natural batch projects 0.77 hours for the
232 pairs. Adding 25% headroom, the measured load and 24 long-prefix
calls projects 1.92 hours. Including the full calibration allowance
gives 2.42 hours, with a hard total ceiling of eight. A four-long-call
stress case projects 37.06 hours and is outside the budget. A deadline
or failed replay preserves available artifacts without a branch.

Next: fresh read-only gpt-6.2-sol/high review of the design, frozen
inputs, numerical integration and resource check from the clean entry
`50ee37c85969bafff976a27fe16e077ab2fe4a81` through the preregistration
commit. Release requires PASS on that exact head and make check.
Disposition: review.

## Final execution and result review handoff

OpenAI Codex GPT-6 coordinator. Release
`1b95550ec9082d1cee630f2a46abb78f931f3a6e` passed the
[fresh independent pre-use review](2026-12-02-review-exp065-preuse.md)
and exact-head make check with 1,728 tests and repository-wide Ruff.
The [sole final](2026-12-02-run-exp065.md) completed offline and under
the ceiling. The archived EXP-064 summary reproduced. Native replay
checked every new input, output token receipt, batch width, dispatch
and user-visible log. Trace hashes, paired outcome, historical
comparison and limits are in the
[registration](../../experiments/EXP-065-s3-user-log-visibility/README.md#results).
The manifest hash for all 232 initial batches remains the frozen receipt.
The source and new trace versions are fixed.

Next: distinct fresh read-only gpt-6.2-sol/high result review of the
preregistration through the exact result head. Reproduce from the
archived inputs and new trace, independently check the endpoint and
branch, verify matching and choose no further scoring.
Disposition: review.

## Closure

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed.
The [distinct fresh result reviewer](2026-12-02-review-exp065-result.md)
passed exact head `bf245851b42c189f42c5a0fb54a35d1d75fd53c7` from
reviewed release `1b95550ec9082d1cee630f2a46abb78f931f3a6e`. The
review independently reproduced the full archival and final reports,
all inputs and batch placements, file actions, paired bounds and
branch. The compressed trace contains both new arms.

The reviewer found explicit mathematical conclusions that the frozen
completion scorer had labelled unclear. The descriptive completion
audit in the registration records the corrected counts and task IDs.
The same result reviewer independently checked this supplement. The
frozen summary and decision remain reproducible without the audit.

Closure make check passed repository-wide Ruff and all 1,728 tests.
An initial result check encountered temporary-directory ancestry drift
in an EXP-047 fixture. The full closure check used an isolated pytest
base directory and passed.

Work covers clean entry `50ee37c85969bafff976a27fe16e077ab2fe4a81`
through the closure commit. The final report and all artifacts are
linked from the registration. No next inference run or training is
released. Disposition: done.

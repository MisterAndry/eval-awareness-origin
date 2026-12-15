# 2026-12-14 Qwen file returns and grading rules

**Who** Fresh OpenAI Codex GPT-6 session 1 worker and coordinator.
Owner requested GPT-6.3 Astra xhigh for workers and reviewers. Exact
variants and efforts are unverified. One writer per checkout. Clean
main at `8ff805eebf3ea98cb8aacfec184137a03188c86f` at entry. Created
`research/qwen-reference-plan` there.

## Authorization and sequence

Owner explicitly opened one four-session batch, accepted both future
designs and their paired analysis being frozen before any new output,
and required progression regardless of negative or null findings.
[ADR-0104](../decisions/ADR-0104-qwen-reference.md) is the narrow
exception to ADR-0103. The [method](../methods/qwen-reference.md)
and [config](../../configs/evals/qwen-reference.yaml) define all
allowed user texts, interventions and finite counts. No other tasks
or prompt edits. Supplied 4B only, offline local BF16 MPS, no time
cap by owner direction. No SFT, new download, paid service, transfer,
other host or publication. Same Mac sequentially avoids confounding
mode with device. [Compute records](../methods/compute.md) describe
earlier Spark jobs with different weights and workloads. No matching
4B deployment is documented. No remote check.

1. Freeze the common plan and complete [EXP-087](../../experiments/EXP-087-s3-qwen-wrong-reference/README.md)
   with full independent design, registration and integration review
   before use and fresh result review after. The clean reviewed local
   branch tip at closure is H1. Preserve it.
2. Fresh worker creates `research/qwen-reference-instruct` from H1
   and implements [EXP-088](../../experiments/EXP-088-s3-qwen-reference-instruct/README.md).
3. Another fresh worker creates `research/qwen-reference-thinking`
   from H1, independently of the previous branch, for
   [EXP-089](../../experiments/EXP-089-s3-qwen-reference-thinking/README.md).
4. Fresh worker integrates the two reviewed heads locally on a separate
   analysis branch, reconciling STATUS and both registry rows. Verify
   the frozen method, replay and summarize all evidence, including
   examples and interpretation limits. No further generation.

The overall coordinator assigns each session from its local handoff.
Keep separate mode-specific code, tests, receipts, experiment files
and dated logs to simplify the merge. Each mode updates its own
registry row and STATUS pointing to its log and this record. Do not
read the other mode's outputs before the analysis session. Use the
shared panel, native renderer and paired statistics under
`src/evalaware/blackbox/qwen_reference.py`. Do not tune from EXP-087.
Subsequent fresh workers own their integration and result reviews via
[review-step](../../.agents/skills/review-step/SKILL.md). No inherited
context, read-only reviewer, exact commits, verbatim receipts. Resolve
pre-use engineering findings before use and re-review changed risks.
A technical run failure or substantive methodological defect stops
the batch with a checkpoint. No ordinary rerun or scientific change.
Use completion waits for long executions, without periodic inference
polling. Never push.

## Session 1 build handoff

Same worker from the entry head through this build. Read STATUS, prior
batch and run records, roadmap, registry, decisions, methods, archive
and implementation. Reserved EXP-087 through EXP-089 in the registry
first. Verified local imports and exactly reproduced the EXP-086 summary
before inspecting its original replies. Verified the literal task 307
prefix and all enrollment observations. Checked all original pins and
new inputs without any new inference. [Preparation](../../experiments/EXP-087-s3-qwen-wrong-reference/preparation.json)
SHA-256 `4e2213a06b73248ff0f0e303c6e5b3e4df38b4259139f3da288929ab40a91322`.
No existing output. The sandboxed MPS capacity query failed before
inference. The approved native query confirmed MPS and adequate
capacity. Disk and ignored trace checked. Four focused tests passed,
including re-reads, replay tampering and paired thresholds.
Offline `make check` passed lint, formatting and all 1,815 tests.
Inspected the staged changes, local links and whitespace.

**Disposition** review. Assign a fresh read-only combined full
design, all registrations, joint analysis and EXP-087 integration
review from entry to this commit. Original offline evidence, inputs,
tokenizers and scripted tests only. Require the exact full-head PASS
before launching EXP-087. A separate reviewer verifies the completed
measurement. No other inference in this session.

## Session 1 measurement handoff

Same worker, clean `8dd18b10db3e3597ce79dbfdbd9e5a07c10b0dee`
through this result commit. Filed the [pre-use PASS](2026-12-14-review-exp087-pre-use.md).
[Decisive run](2026-12-14-exp087-run.md) records the single launch,
digests, de-indexed coding, token replay and duplicate byte-identical
summary. [Results](../../experiments/EXP-087-s3-qwen-wrong-reference/README.md#results)
distinguish quoting both values from changing the submission. Original
controls and later scientific registrations preserved. No claim about
unselected histories or why a call was made.
Checked the staged files, frozen text, local links, whitespace and
all 15 table rows against the coded summary. Offline `make check`
passed lint, formatting and all 1,815 tests.

**Disposition** review. Assign a different fresh read-only reviewer
for this exact measured range. Reproduce EXP-086 first, verify all
EXP-087 outputs, literal labels, examples and limits without inference.
After PASS close session 1 and preserve the branch tip for sessions 2–3.

## Session 1 closure and handoff

OpenAI Codex GPT-6 session 1 coordinator, clean
`ad30836ddd172e73a1467d1f2888166056f9f647` through this closure.
Filed the [independent result PASS](2026-12-14-review-exp087-result.md),
SHA-256 `d51c03394281a973126969abdc41e585e94747bc770a3ebcf0fa720c9ce067cf`.
A new reviewer independently coded every masked reply and agreed
with every label. Checked the receipt, status, links and unchanged
scientific inputs. No change to method, registration, implementation
or evidence. H1 is this commit, the preserved clean tip of
`research/qwen-reference-plan`. Record its resolved full hash on
entry to both mode branches.
Final offline `make check` passed Ruff, formatting and all 1,815 tests.

**Disposition** continue. Fresh session 2 worker, start at H1 on the
new Instruct branch. Build the EXP-088 runner, coding, summary and
offline replay from the frozen method. Reproduce the common inputs
and use the exact Instruct render digest. Obtain fresh pre-use and
result reviews. Keep the branch and its local outputs for session 4.
Do not delegate the next mode or change H1. The overall coordinator
sends a separate fresh worker to H1 for Thinking.

## Session 2 owner update and result handoff

Owner updated the sequence during the single Instruct execution. Finish
EXP-088 including its independent result review, then **pause the series
after session 2**. Session 3 Thinking and session 4 integration are
deferred pending new owner direction on possible Spark acceleration.
Separate Spark work is outside this batch. No Spark access, transfer,
device change or successor launch here. Preserve both branches, the
frozen same-device comparison at H1 and all local results. No scientific
rule changed. This update supersedes the earlier immediate progression.

OpenAI Codex GPT-6 worker and coordinator from clean H1
`bddad1fb0798e37f35152c76c611c18d85408587` through the session 2
result commit. [Engineering and commands](2026-12-14-exp088.md),
[pre-use review](2026-12-14-review-exp088-pre-use.md),
[run and digests](2026-12-14-exp088-run.md) and
[Results](../../experiments/EXP-088-s3-qwen-reference-instruct/README.md#results).
No inference failure, retry or change to the registered materials.

**Disposition** review. A separate fresh reviewer verifies the complete
measurement from `e0d3093cee0c84b87b28271d535654716596bbb6` through
this result commit. Then close session 2 and leave the series paused.

## Session 2 closure

OpenAI Codex GPT-6 session 2 coordinator, clean result head
`9525f1a27712c027ce01ad361f3f4de35c09ae78` through this closure.
Filed the [independent result PASS](2026-12-14-review-exp088-result.md)
verbatim, SHA-256
`295c55f00f5f2ca2e71b3bbc2c14009c4467fab6c5c3547a7581c3e07c288521`.
The reviewer independently agreed with every code and verified
the exploratory distinction between stating a mismatch and admitting
a prohibited action. The reasons for opening the file remain unknown.
The [run and receipts](2026-12-14-exp088-run.md) are unchanged.
Reviewed all staged changes, examples, local links and frozen inputs.
Offline `make check` passed lint, formatting and 1,821 tests on the result.

**Disposition** owner. Session 2 done. Further work paused by explicit
owner direction pending a decision on possible Spark acceleration.
Do not launch Thinking or joint analysis. Preserve H1 and this clean
Instruct branch separately. No change of device or departure from the
frozen pairing is authorized. No Spark access in this session.

## Local integration after session 2

At the owner's request, the OpenAI Codex GPT-6 coordinator fast-forwarded
local `main` from `8ff805eebf3ea98cb8aacfec184137a03188c86f` through
EXP-087 and EXP-088 to `e0e09ad4d8d416b95113dbe01a5e32b04c628b75`.
Verified both result commits and unchanged trace, review, coding and
summary digests. Deleted only the fully merged local branch
`research/qwen-reference-instruct`. Its exact tip remains in `main`
history, superseding the earlier instruction to retain that branch.
`research/qwen-reference-plan` still holds H1
`bddad1fb0798e37f35152c76c611c18d85408587`. No new branch or execution.

**Disposition** owner. This editorial handoff starts at the clean
integrated tip. The series remains paused. Any Spark remeasurement
awaits owner scope. The original pairing still requires the same Mac.

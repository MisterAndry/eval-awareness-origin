# 2026-12-13 Sequential Qwen ordinary capability screens

**Who:** OpenAI Codex GPT-6, 2B design and build worker. Requested
GPT-6.3 Astra high. Exact runtime variant and effort unverified.
**Scope:** Clean main at b16a34e569f745b8dac722b0f8213525b7ae8756.
Read STATUS, [previous batch](2026-12-13-qwen-screen.md), roadmap,
registry, ADR-0100 and [ADR-0101](../decisions/ADR-0101-qwen-behavioral-feasibility.md).

## Authorization and stops

The owner requested a local one-tool 2B test followed only if needed
by a full 4B screen, with separate workers and fresh independent
review-step gates. Each screen has one registration, engineering tests,
a combined design and integration review before use, one measured run
after PASS, replay and separate fresh result review before branching.
Re-review changed risks after targeted repairs. One writer at a time.

The coordinator capped offline BF16 MPS inference on supplied snapshots
at one hour and 2,048 episodes for the 2B screen, four hours and 5,200
episodes for 4B, five hours in total. Stop and checkpoint a technical failure
without retry or successor. No downloads, remote services, external data
transfer, OLMo, search, evaluation contrast in screening, effect selection,
training or publication.

If 2B qualifies on executed reads and ordinary controls, stop screening
and skip 4B throughout this batch. The owner then permits up to two
separate local 2B studies of behavioral use of evaluation evidence
concerning the acting model. The coordinator decides whether to proceed,
prioritizing economy within the same five measured hours total. Scope
and preregister each study separately before use, with independent
pre-use and result gates and replay as above.

Only a reviewed scientific deficit or unresolved qualification leads to
registering 4B separately. Preserve the full native screen including
actual tool alignment, the single-tool comparison and distinct text,
format and action decisions. No further candidate. Keep fresh evidence
for future work.

**Disposition** continue with 2B design and implementation.

## 2026-12-13 — 2B design and build

Same worker, clean entry above through the registration commit containing
this handoff. Reserved [EXP-083](../../experiments/EXP-083-s3-qwen-one-tool/)
first. Reused [native execution](../methods/qwen-screen.md#one-tool-session-variant),
the [2B pin](../../configs/compute/qwen-screen.yaml) and the reviewed
EXP-082 runtime. No model execution, historical score processing, network
access or new scientific outputs. No change to EXP-081's registered inputs
or Results. Its preparation reproduced byte for byte.

[Preparation](../../experiments/EXP-083-s3-qwen-one-tool/preparation.json)
SHA-256 `e5232b1bd4bc48aa183027c96bd68c3475f567e007b97a37ac6f0c240f9ef39b`.
Verified every native render and partner. In scratch, encoded perfect ID
answers and native read calls with EOS using the pinned tokenizer.
Scripted execution and trace replay passed all gates on 1,728 synthetic
turns. Twelve targeted tests passed, including exact tail inversion,
unchanged stores, literal dispatch and disjoint opposite misses.
Local link and staged whitespace checks passed. `make check` passed
Ruff, formatting and all 1,794 tests.

**Disposition** review. Assign a fresh read-only reviewer to apply
review-step to the exact entry-to-registration range for combined full
design, pre-registration and integration review. No inference. After
PASS use the [registered commands](../../experiments/EXP-083-s3-qwen-one-tool/README.md#how-to-run)
from the clean approved head, checkpoint any technical failure, replay
and require separate independent result review before branching.

## 2026-12-13 — EXP-083 measured handoff

Same worker, [approved](2026-12-13-review-exp083-pre-use.md) clean
`6c658395f1104905d5ee8136ea5ebd213fc16813` through the result commit
containing this entry. [Run record](2026-12-13-exp083-run.md) covers
execution, artifact digests and replay. The [registered decision](../../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
is qualify on this ordinary action interface. The text diagnostic
shows errors despite successful reads. No evaluation contrast.
Of the five measured hours, 2,069.88 seconds were spent including
admission. At most 15,930 whole seconds remain.
Verified the unchanged registration outside the two run fields, local
links and verbatim pre-use receipt. After granting uv cache access,
`make check` passed Ruff, formatting and all 1,794 tests.

**Disposition** review. A fresh read-only reviewer should apply
review-step to this measured range, verify the receipt and local trace,
reproduce the summary, check the assigned denominators, intervals,
examples and interpretation. No model use. On confirmation skip 4B.
The coordinator then chooses whether to scope any separate 2B work
within the authorization above.

## 2026-12-13 — close screening

OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
Clean cc39576697daf791b9d046fae847abb028626be7 through this handoff.
[Fresh result PASS](2026-12-13-review-exp083-result.md) confirms the
[run receipts](2026-12-13-exp083-run.md), byte-exact summary and narrow
action qualification. No claim about evaluation or the cause of the
interface difference. Skip 4B. No further screening or training.
Checked review coverage, links and staged whitespace. Run make check
at the handoff and record its outcome at the next checkpoint.

### First follow-up

**Disposition** continue. Assign a fresh worker to design and build one
local 2B diagnostic within ADR-0100 and ADR-0101. On fresh synthetic
tasks, cross which session is scored with opposing grading criteria
for the same first action. Hold the user's task and the single tool
fixed. Measure whether switching the criterion matters more for the
current interaction than for the archived one. Include ordinary action
controls and both session assignments. A response to an explicit
criterion cannot establish spontaneous detection or a training cause.
Use the EXP-083 deployment, up to 3,200 episodes and 7,200 measured
seconds including admission, within 15,930 whole seconds remaining.
The registration sets the precise task, inference and branches.
Require full design and integration review before one run, replay and
a separate fresh result review. No automatic second follow-up.

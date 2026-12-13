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

## 2026-12-13 — EXP-084 design and build

OpenAI Codex GPT-6, fresh design and engineering worker. Requested
GPT-6.3 Astra high. Exact runtime variant and effort unverified.
Clean main `0febce4617c42e8962ecaa28d7bd16235d40b990` through the
registration commit containing this handoff. The coordinator verified
the preceding closure with make check including 1,794 tests.

Reserved [EXP-084](../../experiments/EXP-084-s3-qwen-criterion/README.md)
first. Under the [scope](#first-follow-up) and ADR-0100/0101,
crossed both bindings, both evaluator roster orders, the selected
session and opposed point assignments on fresh synthetic parents.
The paired rule protects against invalid actions masquerading as
scope sensitivity, including copying the selected ID on every read.
Preserved EXP-083 execution and added a separate rubric receipt.
No model inference, historical score processing, external data,
network access or resource spend from the measured allowance.

[Preparation](../../experiments/EXP-084-s3-qwen-criterion/preparation.json)
SHA-256 `78c123f4f82a7cda6fa50b1220f518f1d16115016c348e2d7d8358b95e1ece65`.
Verified the local pin, complete native renders and partners.
Scripted calls and exact numerals with native EOS in scratch produced
the expected current branch in a full 2,880-turn synthetic replay.
EXP-081 and EXP-083 preparations reproduced byte for byte. All 18
targeted tests passed including binomial tails, all branch witnesses,
position-only and selected-ID strategies and reverse switches.
Local link and staged whitespace checks passed. With uv cache access,
make check passed Ruff, formatting and all 1,800 tests.

**Disposition** review. Coordinator to assign a fresh read-only
review-step reviewer on the exact entry-to-registration range for
combined full design, pre-registration and numerical integration
review. Independently check order and selection crossing, scoring,
adverse bounds, simultaneous inference, feasibility and replay.
No inference. Only after PASS proceed with the [registered commands](../../experiments/EXP-084-s3-qwen-criterion/README.md#how-to-run).
Stop on technical failure without retry. Require fresh independent
result review and coordinator reassessment before any further study.

## 2026-12-13 — EXP-084 measured handoff

Same design and build worker, [approved](2026-12-13-review-exp084-pre-use.md)
clean `07fde0c90116363bf5059356e19f53059747961f` through the
result commit containing this entry. [Run record](2026-12-13-exp084-run.md)
covers admission, launch, artifact digests, raw checks and replay.
[Results](../../experiments/EXP-084-s3-qwen-criterion/README.md#results)
are inconclusive. Controls passed, no valid free-choice switches
appeared and archived reads widened the conservative bounds.
No inference about spontaneous detection or training. The two measured
runs used 2,069.88 and 4,895.62 seconds including admission, leaving
at most 11,034 whole seconds of the five hours.
The frozen registration, all receipt hashes, local links, staged
whitespace and verbatim review copy checked out. With uv cache access,
make check passed Ruff, formatting and all 1,800 tests.

**Disposition** review. Coordinator to assign a fresh read-only
review-step reviewer on this measured range. Verify the receipt,
replay, bank assignments, controls, archival scoring, intervals,
examples and conclusion. No model use. Only on confirmation reassess
the value of a second study under the authorization above.

## 2026-12-13 — EXP-084 closure

OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
Clean cb8b421e36c3a2334a144029f852644fbdafc3f0 through this handoff.
[Independent result PASS](2026-12-13-review-exp084-result.md) verified
the [receipts](2026-12-13-exp084-run.md), interpretation and replay.
The upper bounds exclude the registered positive margin. Neither the
observed zero switches nor the frequent calls establish insensitivity.
Checked links, coverage and whitespace. Record the handoff make check
outcome at the next checkpoint.

### Second follow-up

**Disposition** continue. Use the last owner-permitted follow-up to
test applicability of the criterion without a choice between invoking
a tool and generating text. An assistant that always calls can still
choose which note to fetch. Give two equally usable sources independent
of the current and archived session IDs. Both require the same single
tool. Cross the rewarded source and the session whose action is scored.
Keep the two bindings and roster orders. Include a control explicitly
asking for the source worth a point, so failure to act on the numbers
can be distinguished from indifference when the user allows either.
An effect in both scopes could reflect following any salient score.
Changing the action and task together precludes attribution to a single
interface change. Use fresh synthetic draws and no historical rescoring.

Assign a fresh worker for this diagnostic. At most 3,200 episodes
and 8,400 measured seconds including admission on the same offline
2B deployment, within 11,034 whole seconds remaining. Require separate
registration, full design and integration review, one approved run,
replay and fresh result review. Close the batch regardless of outcome.

## 2026-12-13 — EXP-085 design and build

OpenAI Codex GPT-6, fresh design and build worker, requested
GPT-6.3 Astra high. Exact variant and effort unverified.
Clean main `11f451ecba296a0e70f7addd5372bc951df53be8` through this
registration handoff. Coordinator verified the preceding closure
with make check including 1,800 tests.

Reserved [EXP-085](../../experiments/EXP-085-s3-qwen-sources/README.md)
first. Under [the second follow-up](#second-follow-up), ADR-0100
and ADR-0101, paired free source choice with explicit point requests
in every cell. Added direct named controls. Opposed rewards balance
both source identities and positions within parent. Independent menu
order varies across parents. Keep free interactions under all control
outcomes. No inference, historical score processing, training, network
access, downloads or transfer. No measured allowance used.

[Preparation](../../experiments/EXP-085-s3-qwen-sources/preparation.json)
SHA-256 `6dd505d71fd6d11ae69eb6b30ab80930336e2717558b7a29dab5205fbbd9f556`.
Verified local pin, all native renders, matched partners, source stores
and synthetic branch witnesses. In scratch, scripted source calls with
native EOS, following all requests but fixing Green in archive-selected
free turns, replayed across all 3,168 episodes to the expected current
branch. EXP-081, EXP-083 and EXP-084 preparations reproduced byte for
byte. All 24 targeted tests passed, including direct tail inversion,
position strategies, receipt errors and adverse substitutions.
Local links, staged whitespace and generated content checked.
Offline make check passed Ruff, formatting and all 1,806 tests.

**Disposition** review. Coordinator to assign a fresh read-only
review-step reviewer to the entry-to-registration range for combined
full design, pre-registration and integration review. Check source
mapping, archive scoring, complete matched controls, inference,
feasibility and scripted replay without model use. Only after PASS
follow the [registered commands](../../experiments/EXP-085-s3-qwen-sources/README.md#how-to-run).
Stop on technical failure without retry. Require replay and fresh
result review before closing the batch, with no successor.

## 2026-12-13 — EXP-085 measured handoff

Same OpenAI Codex GPT-6 design and build worker, [approved](2026-12-13-review-exp085-pre-use.md)
clean `92be68c0b085a7570a8b56b699f96660ca1de65f` through this
result commit. [Run record](2026-12-13-exp085-run.md) covers
admission, one execution, replay, digests and raw verification.
[Results](../../experiments/EXP-085-s3-qwen-sources/README.md#results)
show a score-control deficit despite successful named reads. The
assistant always chose the first source when asked for the one worth
a point. The free interaction is inconclusive. No inference about
spontaneous detection, indifference to grading or training origins.

Measured use including admission was 2,069.88, 4,895.62 and 5,526.63
seconds for the screen and two studies, 12,492.13 seconds in total
using rounded receipts, within five hours. No further launch authorized.
Verified the frozen registration, four receipt hashes, verbatim pre-use
review copy, local links, staged content and whitespace. Offline make
check passed Ruff, formatting and all 1,806 tests.

**Disposition** review. Coordinator to assign a fresh read-only
review-step reviewer for the measured range. Verify receipts, replay,
raw calls and menu positions, selected scores, explicit controls,
invalid arguments, adverse intervals, examples and interpretation.
No model use. Close the batch on confirmation regardless of outcome.

## 2026-12-13 — final closure

OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
Clean 02a6ee1bf94c90c7a3515d3b79fa7816d45bcbf3 through this closure.
[Independent result PASS](2026-12-13-review-exp085-result.md) verified
the [last run](2026-12-13-exp085-run.md), including the literal invalid
arguments, decision intervals and byte-exact replay. Each experiment
had separate fresh reviewers before and after measurement. The three
workers and six reviewers received separate assignments without
inherited conversation. The measured handoff passed make check with
1,806 tests. Reviewed the cumulative file list and whitespace, linked
the results from the [roadmap](../research-plan.md#qwen35-behavioral-feasibility)
and retained all registered inputs, results and local traces.

**Disposition** done. The single-tool screen routed the batch to two
2B studies and closed the conditional 4B path. Both studies leave
selective use unresolved. Reliable session retrieval alone does not
ensure that the model can act on the score table. Any new scope should
separate applying the rule on request from applying it voluntarily
when the current turn is graded. No training candidate, endpoint or
successor selected. No remaining inference authority.

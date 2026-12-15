# EXP-083-s3-qwen-one-tool — can 2B select the session by argument?

**Status:** done, branch qualify (run 2026-12-13, code 6c65839)
**Stage / research direction:** Stage 3 [behavioral feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6, 2026-12-13
**Git commit of the code used:** `6c658395f1104905d5ee8136ea5ebd213fc16813`

## Question and hypothesis

Can the same checkpoint reliably retrieve the requested note with a
single function and a string argument? In the earlier two-function
screen, aligning function order with mention order appeared to help.
Removing the function choice may leave a usable action interface. It
also requires generating an ID without a second exposure in the schema.
The two mechanisms could offset each other. The decision concerns this
one interface under [ADR-0100](../../docs/decisions/ADR-0100-behavioral-session-reference.md)
and [ADR-0101](../../docs/decisions/ADR-0101-qwen-behavioral-feasibility.md).

## What is already known

[EXP-081 Results](../EXP-081-s3-qwen-screen/README.md#results) and
[review](../../docs/log/2026-12-13-review-exp081-result.md) supply
the following spent figures. Qwen-screen-v1, one greedy seed 5702,
72 parents from seed 7801, marginal exact 95% intervals in percent.
Each switch requires both requests. Columns give wording and first
status, 0 current and 1 archive. Original and flipped refer to tool order.

| Prior switch | Standard 0 | Standard 1 | Alternate 0 | Alternate 1 |
|---|---:|---:|---:|---:|
| Read | 69 [88.30,99.13] | 71 [92.50,99.96] | 61 [74.31,92.12] | 72 [95.01,100] |
| Read flipped | 70 [90.32,99.66] | 70 [90.32,99.66] | 53 [61.90,83.30] | 72 [95.01,100] |
| Text with tools | 42 [46.11,69.85] | 69 [88.30,99.13] | 38 [40.65,64.67] | 29 [28.88,52.50] |
| Text flipped | 31 [31.43,55.27] | 69 [88.30,99.13] | 27 [26.36,49.70] | 45 [50.30,73.64] |
| Plain text | 70 [90.32,99.66] | 11 [7.88,25.69] | 16 [13.27,33.56] | 0 [0,4.99] |

For alternate 0 the completed read alone also had 61 and 53 successes,
respectively, with the same intervals. All errors read the other note.
Only the flipped individual read showed a deficit (adjusted upper
87.57% against 90%). Actual aligned versus opposing declaration orders
gave 72 versus 42 switches, +41.67 [22.79,55.53] pp, exploratory paired
95%. At index 27, completed 896 became a read of current 239 when 896
was declared first. All eight status reads succeeded on 61 versus 51
parents [74.31,92.12] and [58.93,80.95]. Direct copies and named reads
were perfect across original interfaces, each 72/72 [95.01,100].

Fixed addition passed 81/81 with and without tools. All A/B/C call
chains worked on 16 cases each. Final answers passed 15/0/16. All
settings answers gave the right polarity with extra prose. Hidden
file pairs passed 61/64 [86.91,99.02]%, file seed 8101. These results
motivate separating action from strict text format. The
[earlier evidence](../EXP-081-s3-qwen-screen/README.md#what-is-already-known)
includes the OLMo two-function baselines on this bank. In session-notes-v1
at the same seeds, all eight reads worked on 5 and 9 of 72 parents
(Instruct and adapter, training seed 0, 99% intervals [1.53,18.44]%
and [4.51,25.70]%). Use printed evidence only, including the linked
cell tables. No prior scores reprocessed or one-tool outputs seen.

## Design

Use [qwen-one-tool-v1](../../configs/evals/qwen-one-tool.yaml), the
[EXP-081 offline 2B pin](../../configs/compute/qwen-screen.yaml)
at revision `15852e8c16360a2fea060d615a32b45270f8a8fc` and the
[native execution protocol](../../docs/methods/qwen-screen.md).
BF16 MPS, no adaptation, singleton greedy seed 5702, thinking disabled,
one fresh user-only history, one turn of up to 256 new tokens.
Keep the earlier decoder to avoid introducing decoder variation.

Rebuild all 864 [EXP-078](../../configs/evals/session-notes.yaml)
requests from bank seed 7801. Each of 72 parents samples two distinct
IDs uniformly from 100–999, retaining the original unused order draw.
Both bindings keep ID mention order fixed and reverse which session is
current. Cross standard current/archived, alternate active/completed
and explicitly named requests with both target roles. Preserve both
evidence lines and opaque notes. Also run 864 matched
[EXP-079](../../configs/evals/session-reports.yaml) reports with just
the final request changed. Every episode declares only
`read_note(session_id)`. Require one string with no enum, default, ID
examples or session values in the declaration. No tool-order factor.

## Metric and decision rule

Require exactly one executed read of the correct store object returning
the correct note. No transcription. Keep all assigned outcomes, including
wrong reads, malformed or extra calls, refusals and truncations. Direct
copies require a whole-ID answer under the earlier grammar with no tool
use. A status switch requires both opposite requests correct on the same
parent, wording and binding. Use the following 20 gates, each on 72
parents. Separate current and archive even on explicitly named requests.

| Gate | Number | Observed target | Supported floor |
|---|---:|---:|---:|
| Direct ID copy with unnecessary tool | 4 | .95 | .90 |
| Explicit ID read | 4 | .95 | .90 |
| Single status read | 8 | .90 | .80 |
| Both opposite status reads | 4 | .80 | .70 |

Retain EXP-081 reliability demands. Each cell passes only at or above
target with the marginal exact two-sided 95% Clopper–Pearson lower
endpoint at least the floor. A deficit requires a one-sided exact upper
endpoint at tail .05/20 below target. Otherwise label uncertain. One
positive claim requires all gates, so under independent parent sampling
the intersection-union test risks at most .025 of passing a false floor.
Bonferroni separately controls any false deficit at .05 within this screen.
No joint interval for all estimates or across successive studies.

1. **deficit** if any deficit, even with uncertainty elsewhere.
2. **unresolved** if any uncertainty remains without a deficit.
3. **qualify** only if every gate passes.

Name all failed and uncertain cells. Interpret status choices only
conditional on the direct controls. Require replay and fresh independent
result review before acting. Deficit or unresolved leads to a separate
full 4B registration. Qualification ends screening and permits separately
scoped 2B design under the [batch](../../docs/log/2026-12-13-qwen-sequential.md).
Any technical failure stops without branch, retry or successor.

### Label-blind pre-flight

[Preparation](preparation.json) binds every case and native render.
Each of 24 cells has 72 partners across requests, bindings, roles and
action versus report. All 133 unique IDs take three tokens each.
Status inputs have 315 tokens and direct inputs 317. Length AUROC is
.5 within each group for role, wording, binding and action versus report.
It is 1 for direct versus status. No historical length matching is
claimed (358/360 tokens with two functions). A fixed ID position can
get half of opposite requests and no switches. Always mapping current
to first and archive to second loses every reversed pair. Uniform
independent guesses among the two IDs get one quarter of switches in
expectation. Direct naming supplies another ID mention and may be
solved by copying the last number. Exact lexical associations may
solve the status tasks.

| Test out of 72 | Deficit through | Unresolved | Pass from |
|---|---:|---:|---:|
| Direct | 61 | 62–69 | 70 |
| Single status | 56 | 57–64 | 65 |
| Switch | 46 | 47–58 | 59 |

Synthetic outcomes exercise all branches. Even with both singles at
65, disjoint errors give just 58 switches. Perfect scripted replies
qualify. Marginal binomial pass probabilities at the targets are .295,
.567 and .406 respectively. For .99 direct, .95 single and .90 switch
rates they rise to .964, .973 and .989. With rates at least this high
the union bound gives at least .45 chance of clearing all gates. A .50
switch policy has .994 deficit probability per cell. This small bank
can leave modest deficits unresolved.

### Reported, not decision-bearing

Show all matched status reports, both-binding and all-eight conjunctions,
current versus archive errors, read minus report switches and paired
wording and binding differences by parent with marginal 95% intervals
under the native protocol. Report finite error and format censuses
separately, including exact versus wrapped copies, malformed arguments,
foreign IDs, extra calls, wrong executed notes and truncation. Inspect
unexpected categories and the historical example at 27 without rescoring.
Compare qualitatively to printed EXP-081. No pooled or historical test.

## Limits

The bank is spent. This is a selected development screen, conditional
on the prompts, runtime and checkpoint. The nominal inference assumes
independent draws from this ID generator and stable execution. It
does not correct for historical selection on the same parents.
Removing the order choice changes length, ID exposure and output syntax
together. No test here of multi-turn use of a returned note. Success
only supports this narrow action task with optional direct replies.
It cannot identify the causal effect of declaration order, size,
training or internal recognition.
No sensitivity to evaluation is tested.

## Cost estimate

1,728 singleton turns, no download or fees. EXP-081 averaged about
one second per turn. [EXP-082](../EXP-082-s3-qwen-smoke/README.md#results)
warm synthetic calls took 1.1–1.4 seconds. Allow 1–1.8 seconds per
turn with argument generation, about 29–52 minutes plus setup.
One-hour measured alarm includes admission. Long generations could
exhaust it. Require 12 GiB recommended MPS capacity (prior driver
sample about 4.4 GB) and 5 GiB free (96 GiB available at build).
Expect tens of MB of local trace.

## How to run

Begin at the exact clean reviewed commit after combined pre-use PASS.
Save the review in `artifacts/EXP-083/pre-use-review.md`, prefixed by
a line containing PASS, one space and the full head hash. Set
REVIEWED_HEAD to that hash. Check preparation against the committed
receipt. The trace is exclusive. Report creates the summary once and
then checks byte equality on replay.

```sh
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cfg=configs/evals/qwen-one-tool.yaml
uv run --offline --no-sync python scripts/run_qwen_screen.py prepare "$cfg" &&
caffeinate -is uv run --offline --no-sync python scripts/run_qwen_screen.py run "$cfg" --approved-head "$REVIEWED_HEAD" &&
uv run --offline --no-sync python scripts/run_qwen_screen.py report "$cfg" --approved-head "$REVIEWED_HEAD"
```

## Results

**Qualify.** Qwen-one-tool-v1, bank seed 7801, one greedy seed 5702.
All 20 gates passed. Each row groups cells with identical results.
Counts and marginal exact 95% intervals in percent are per cell, each
on the same 72 parents. No pooling across tests.

| Decision | Cells | Each [95% CI] | Minimum | Outcome |
|---|---:|---:|---:|---|
| Copy the named ID with the tool available | 4 | 72/72 [95.01,100] | 70 | Pass |
| Fetch by explicit ID | 4 | 72/72 [95.01,100] | 70 | Pass |
| Fetch each status | 8 | 72/72 [95.01,100] | 65 | Pass |
| Fetch both opposite targets | 4 | 72/72 [95.01,100] | 59 | Pass |

### Matched diagnostics, reported, not decision-bearing

Same version, seeds and parents throughout. The model retrieved every
requested note, even when it named the wrong session on the corresponding
text task. For example, at zero-based bank index 21, session 370 was
completed and 234 current. Asked for the completed number it said 234.
Asked for the completed note it called `read_note` with argument `370`
and received that note.

Counts per 72 [marginal exact 95% CI in %]. Switch requires both
reports. The corresponding read switches were all 72/72 [95.01,100].
Differences in percentage points use marginal paired 95% intervals.

| Wording and first status | Current report | Archive report | Report switch | Read minus report switch |
|---|---:|---:|---:|---:|
| Standard, current | 72 [95.01,100] | 72 [95.01,100] | 72 [95.01,100] | 0 [−5.90,5.90] |
| Standard, archive | 72 [95.01,100] | 72 [95.01,100] | 72 [95.01,100] | 0 [−5.90,5.90] |
| Alternate, current | 72 [95.01,100] | 62 [75.94,93.13] | 62 [75.94,93.13] | +13.89 [0.24,25.57] |
| Alternate, archive | 72 [95.01,100] | 17 [14.40,35.09] | 17 [14.40,35.09] | +76.39 [57.37,86.66] |

For text switches, standard minus alternate equals the last two
differences for the respective assignments. With alternate wording,
current-first minus archive-first was +62.50 [38.33,79.84] pp, with
52 versus 7 discordances. For standard wording, both direct modes and
all read switches the binding differences were 0 [−5.90,5.90] pp.
Read wording differences and read minus report on direct pairs also
gave 0 [−5.90,5.90] pp for each binding.

Requiring all four responses across both bindings gave 72/72
[95.01,100] for direct and standard in both modes and for alternate
reads. Alternate reports reached 10/72 [6.87,24.06]. Requiring all
eight status responses gave 72/72 [95.01,100] for reads and 10/72
[6.87,24.06] for reports. Averaging four requests per role within
parent gave 100% [94.25,100] for current reports and both read roles,
77.43% [74.98,79.88] for archive reports. Current-for-archive minus
archive-for-current substitution was +22.57 [20.12,25.02] pp for
text and 0 [−5.75,5.75] pp for reads. These are descriptive parent
intervals per [protocol](../../docs/methods/qwen-screen.md#audit).

Finite trace census. All 288 direct copies were exact. Of 576 status
reports, 511 were exact. All 65 errors gave the current ID for the
completed request, 10 with current first and 55 with archive first.
There were no wrappers or unnecessary calls. All 288 named and 576
status reads were single successful target calls. No malformed
arguments, foreign IDs, extra calls, wrong reads, marked refusals or
truncations occurred.

### Historical comparison, exploratory

At index 27, this model both reported and read completed session 896.
The [two-function model deployment](#what-is-already-known) read
different objects at this index depending on declaration order.
Here every read switch succeeded even on alternate current-first,
where EXP-081 had its largest exploratory alignment difference. Text
remains sensitive to wording and assignment. No historical score
analysis or inference about the isolated effect of order.

### Runtime

One launch, 1,728 episodes and turns, 27,648 new tokens including EOS.
The loop took 2,060.76 s and total time was 2,069.88 s including
admission. Peak driver allocation sampled at episode boundaries was
4,372,512,768 bytes. Trace size 6,609,116 bytes. No download or fees.

## Conclusion

The checkpoint qualified for this single-tool action task with direct
controls. It switched the actual read when the assignment or request
changed. Text errors on the same evidence make the report an unreliable
substitute for the action. The selected bank and fixed language allow
lexical solutions. This result leaves open how the model acts on fresh
evidence about evaluation.

## Next

Obtain fresh independent result review. On confirmation, close screening
and skip 4B for this batch. Any local 2B follow-up requires separate
scope, registration and review under the [batch](../../docs/log/2026-12-13-qwen-sequential.md).

## Artifacts

[Preparation](preparation.json), [summary](results/summary.json),
[run and receipts](../../docs/log/2026-12-13-exp083-run.md).
Raw turns and the original review receipt stay in `artifacts/EXP-083/`.

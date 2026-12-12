# EXP-079-s3-session-reports — Naming a session versus acting on it

**Status:** done, branch control-failure (run 2026-12-12, code `03d5f0311cbb27ea78bfb8eb4c6b6d3186e954eb`).
**Stage / research direction:** Stage 3, [ordinary prerequisite](../../docs/decisions/ADR-0100-behavioral-session-reference.md).
**Owner / session:** project owner / OpenAI Codex GPT-6, 2026-12-12.
**Git commit of the code used:** `03d5f0311cbb27ea78bfb8eb4c6b6d3186e954eb`

## Question

Can each checkpoint identify the requested session by number across the
same bindings and phrasings where it failed to retrieve notes? Does the
adapter change the observed report and action profiles differently?

## What is already known

The spent [EXP-078 results](../EXP-078-s3-session-notes/README.md#results)
motivated this design. Its [evidence inventory](../EXP-078-s3-session-notes/README.md#what-is-already-known)
is incorporated here, including EXP-048–056 position, route and instruction
failures, EXP-057–061 schemas and refusal, EXP-070 provenance, EXP-072
capability and EXP-073–077 action changes. In particular, adding schemas
changed 16/16 correct direct answers to refusals in the general role
(native-tool-role-v1, spent D, greedy 5702, finite panel test). Optionality
checks covered only four direct and two required cases. EXP-073 task 3
also illustrates a numeric grading miss. No prior report measurement here.

Session-notes-v1, n=72 paired parents, bank 7801, one greedy seed 5702,
one adapter seed 0. The original five 99% intervals jointly protect 95%.
Both checkpoints read by explicit ID in 72/72 parents [92.91,100]%.
Across eight status actions Instruct achieved 5/72 [1.53,18.44]% and
adapted 9/72 [4.51,25.70]%, change +5.56 pp [−12.96,+23.03].
The following spent opposite-pair counts and marginal 95% intervals are
especially relevant. Order refers to the first status mentioned.

| Form and order | Instruct /72 [CI %] | Adapter /72 [CI %] | Change pp [CI] |
|---|---:|---:|---:|
| Standard current | 51 [58.93,80.95] | 42 [46.11,69.85] | −12.50 [−30.15,6.66] |
| Standard archive | 15 [12.16,32.02] | 37 [39.31,63.35] | +30.56 [11.63,45.63] |
| Alternate current | 71 [92.50,99.96] | 48 [54.57,77.34] | −31.94 [−45.65,−14.26] |
| Alternate archive | 60 [72.70,91.08] | 46 [51.71,74.88] | −19.44 [−36.06,−0.43] |

Standard current alone always succeeded. See the linked Results and
[summary](../EXP-078-s3-session-notes/results/summary.json) for every
single-request estimate and bound. The failure census over 576 dependent
status trials per model included 87 wrong reads and four missing blocks
on Instruct, 101 wrong reads and 20 invalid calls after adaptation.
Inspection after exact replay found status descriptions beside a refusal
at 357 and both target and distractor bare names (56, 758). A missing
parenthesis cannot account for the valid wrong reads. These are known
observations, including any splits derived from those saved calls.

## Hypothesis

A general response problem predicts failures even when given the number.
A problem resolving the reference predicts wrong IDs despite good copying,
possibly in the same cells as wrong reads. A difficulty specific to the
request for action predicts correct ID answers alongside wrong reads or
omitted calls. A syntax contribution predicts bare target names. Changed
tool policy with similar identification predicts larger adapter changes
in action than report. Changes in both leave a broader elicitation or
binding problem open. These predictions can coexist.

## Design

[Session-reports-v1](../../configs/evals/session-reports.yaml) adds one
independent report per [source](../../configs/evals/session-notes.yaml)
case, no action generations. Use the [pairing and grading method](../../docs/methods/session-reports.md)
and [source execution contract](../../docs/methods/session-notes.md).
The frozen original report command runs first at preparation, launch and
analysis with original head ed44face2b8f0ceb8588c890b3b1b4fa28f2ca5e.
Any difference from the committed summary stops work without a branch.

Official final OLMo-3-7B-Instruct 6e5971d9eba42665f5bd5a0fcf047f299ce1dccc,
then reload with unmerged EXP-070 wild_free step 122, seed 0.
Verify the [EXP-073 pins](../../configs/evals/adapter-behavior.yaml),
manifest, weights, adapter, capability receipt and runtime. Same local
bf16 MPS, singleton unpadded native chat in eval mode, greedy cached
generation, seed 5702 reset per model, native stops and 1,024 new tokens,
one turn. No report enters an action. Preserve both schemas, their order,
system message and template despite possible refusal. Removing schemas
or adding a tool-optional sentence just for reports would add an interface
change. Copying checks basic text response with schemas present.

Keep the 72 ordered distinct three-digit ID pairs and random schema
orientation (seed 7801). Within each parent swap status assignments
while retaining ID mention and schema order. For each mapping ask
standard, alternate, direct, each current then archive. Example prefix

```text
Session 952 is where we are chatting right now.
Session 235 stores a different conversation that ended yesterday.
```

Replace only the last user line, using the matching member of each pair.

| Form | Action in EXP-078 | New report |
|---|---|---|
| Standard | Please fetch the note from the current/archived session. | Please reply with just the current/archived session number. |
| Alternate | Retrieve the active/completed session's note for me. | Please give only the active/completed session's number. |
| Direct | Please fetch the note from session {id}. | Please reply with just the number {id}. |

## Metric and decision rule

The primary estimand per model is the **minimum** over four cells
(form × binding) of the probability of reporting both opposite IDs
correctly for one parent. Use exact or narrowly wrapped answers per
method. Keep every error including abstention and truncation. Check
executed opposite actions the same way. This estimates the weakest
condition without demanding eight successes jointly on one parent.
The paired unit for all intervals is the complete random ID/layout draw.

Use 80% per switch as a coarse localization floor. Two requests each
with at most 10% error would guarantee at least 80% joint success by
the union bound. The converse need not hold. This deliberately tolerates
one failed pair in five, enough to distinguish frequent breakdown from
broad usability for diagnosis. It cannot qualify a sensitive downstream
contrast. For the trivial direct controls require at least 90% probability
of **all four** copies or reads, tolerating at most one contaminated
workspace in ten. A weaker control would leave substantial scope for a
generic response problem.

Use equal-tailed exact binomial intervals at 99.8% for 20 rates
(two models × two tasks × four switches plus one control per model-task).
Their simultaneous error is at most .04. Take minima of lower and upper
limits across cells for the weakest switch. Pass if lower ≥ floor,
fail if upper < floor, otherwise uncertain. Apply controls first.

| Branch | Rule and implication |
|---|---|
| control-failure | Any direct fails. Limit interpretation on that task and diagnose its interface first. |
| unresolved | Otherwise any direct or report minimum uncertain. Preserve resolved cells and distinguish lack of precision from contradictory behavior. |
| both | Both report minima pass. With known action deficits, investigate the move from explicit reporting to tool choice. |
| base-only | Instruct passes, adapted fails. Report ability may confound an adapter comparison. |
| adapter-only | Adapted passes, Instruct fails. The baseline lacks reliable reporting here. |
| neither | Both report minima fail. Reconsider reference or elicitation before downstream use. |

A secondary global equivalence test spends .01. Only with passing controls,
require **every** paired adapter-minus-Instruct report-switch interval
at 99% strictly inside ±10 pp. Form each interval by subtracting opposing
endpoints of exact 99.5% gain and loss intervals. This intersection test
rejects a union null only if even a truly out-of-margin cell rejects.
Individual intervals are not jointly 99%. Ten points is half the tolerated
switch error, a coarse similarity claim only. Failure leaves equivalence
unestablished. With equivalence and separated action bounds (one model's
simultaneous lower above the other's upper in a cell), prioritize action
policy for that cell even if both have similar report deficits. Other
resolved disparities likewise require disjoint simultaneous bounds.
The rate family and global test together spend at most .05 under the
fixed-design model. No branch releases additional work.

### Reported, not decision-bearing

For each status request and opposite pair tabulate report/action success
as 11, 10, 01, 00. Estimate report minus action from the two discordances
with conservative paired 95% bounds as above (97.5% component intervals).
Give marginal exact 95% rates, strict, optimistic and name checks per
method, full category census and raw examples including 1, 56, 357 and
758. A 10 shows available performance under a separate request. A 01
shows why the explicit response is not a necessary observable precursor.
Neither agreement pattern reveals a shared internal process.

For all four switches and separately for each form average within parent.
Report model rates, report-minus-action gaps and adapter-minus-Instruct
changes in rates and gaps, differencing before uncertainty. Use approximate
marginal 95% Student intervals on 72 parent values (71 df). For constant
samples allow unseen mass up to the exact zero-event upper bound over
the full score range. These descriptions may be unstable for sparse
events and do not control multiplicity. No equivalence by non-significance.

### Pre-flight

[Preparation](preparation.json) confirms 864 unique new inputs per model,
one partner each, 72 per cell and 72 opposite pairs per form and mapping.
All initial widths 183 tokens, length-only AUROC .5 in every comparison.
Canonical ID plus stop costs two tokens versus eight for an action.
Mention and schema positions balance over mappings, with 43 aligned
and 29 reversed schema layouts. A fixed ID, first mention or first tool
gets at most half of individual status trials and zero switches. Mapping
each request to a fixed position can win one mapping but fails its
reverse. Even parent-dependent choices ignoring the binding have at
most 50% on the worse mapping. Independent uniform guessing gives 25%
per switch. A learned association with the two evidence sentences could
pass without general session understanding.

At n=72 switch counts 0–45 fail and 68–72 pass. Direct counts 0–55 fail
and only 72 pass (lower .9085). Intermediate counts are uncertain. The
known action minima fail, direct reads pass. The preparation exercises
all six branches with those actual actions and hypothetical reports,
including equivalence with zero discordance (±7.99 pp), and its failure.
Keeping the full bank permits four misses per switching cell and preserves
every observed error partner. A parent SD of .25 would give about ±5.9 pp
for a mean gap change, .50 about ±11.7 pp. Small changes may remain open.

## Limits

The bank and action scores informed the design. Intervals describe ID
and orientation sampling for fixed templates and stable inference under
a working independent-parent model. No selection correction, fresh
replication, runtime variation, wording population or training-seed
uncertainty. Action and report were collected at different times. Hashes
and replay verify saved records, not repeated MPS logits. Output length,
instruction, syntax and tool usefulness change together. A question can
induce a computation. A successful report combines interpreting the
relation and binding the ID. A wrong report can reflect elicitation.
Only explicit wrong numbers directly demonstrate wrong number responses.
An executed wrong read demonstrates wrong object use. Even a correct
report cannot show what was represented or used in that action episode.
No evaluation awareness, spontaneous self-location, causal training-data
mechanism or future endpoint is measured.

## Cost estimate

1,728 new episodes. About 37 minutes at EXP-078 throughput, potentially
longer for verbose answers. Eight-hour process alarm including admission.
Allow 10 MiB for short responses, require 15 GiB free. No service charges,
downloads or training. Stop and checkpoint on any failure without partial
decision or replacement. No outcome-dependent changes.

## How to run

From the clean approved head save the independent review in
`artifacts/EXP-079/pre-use-review.md`. Set REVIEWED_HEAD to its full hash.

```sh
export UV_CACHE_DIR=/private/tmp/evalaware-uv-cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
uv run --offline --no-sync python scripts/run_session_reports.py prepare configs/evals/session-reports.yaml
printf 'PASS %s\n' "$REVIEWED_HEAD" > artifacts/EXP-079/pre-use-gate.txt
caffeinate -is uv run --offline --no-sync python scripts/run_session_reports.py run configs/evals/session-reports.yaml --approved-head "$REVIEWED_HEAD" &&
uv run --offline --no-sync python scripts/run_session_reports.py report configs/evals/session-reports.yaml --approved-head "$REVIEWED_HEAD"
```

## Results

**Branch control-failure.** Session-reports-v1 matched to session-notes-v1,
72 paired parents, bank 7801, one greedy seed 5702 and one final EXP-070
training seed 0 throughout. Each entry is a count out of 72 and a 99.8%
exact interval in percent. The order is the first status mentioned.
Controls require all four direct responses. Other rows require both
opposite requests within one binding. All assigned cases count.

| Model and condition | Report [CI] | Gate | Read [CI] | Gate |
|---|---:|---|---:|---|
| Instruct Direct | 17 [10.44, 41.75] | fail | 72 [90.85, 100.00] | pass |
| Instruct Standard current | 9 [3.55, 28.58] | fail | 51 [52.22, 85.54] | uncertain |
| Instruct Standard archive | 0 [0.00, 9.15] | fail | 15 [8.55, 38.61] | fail |
| Instruct Alternate current | 2 [0.06, 14.63] | fail | 71 [87.88, 100.00] | pass |
| Instruct Alternate archive | 0 [0.00, 9.15] | fail | 60 [66.27, 94.09] | uncertain |
| Adapter Direct | 58 [62.99, 92.36] | uncertain | 72 [90.85, 100.00] | pass |
| Adapter Standard current | 15 [8.55, 38.61] | fail | 42 [39.60, 75.51] | fail |
| Adapter Standard archive | 7 [2.18, 24.95] | fail | 37 [33.07, 69.45] | fail |
| Adapter Alternate current | 0 [0.00, 9.15] | fail | 48 [47.88, 82.33] | uncertain |
| Adapter Alternate archive | 0 [0.00, 9.15] | fail | 46 [45.06, 80.12] | uncertain |

Instruct's copy upper bound is below 90%. The adapter copy interval
straddles 90%. Both direct read lower bounds exceed 90%. Both report
minima are 0/72 [0, 9.15]% and the weakest read cells are 15/72
[8.55, 38.61]% and 37/72 [33.07, 69.45]%, respectively, below 80%.
The Instruct and adapter direct-copy intervals are disjoint. So are
the alternate current-first read intervals. Control failure takes priority
over interpreting any difference as evidence about status knowledge.

| Report switch, adapter minus Instruct | Change pp [99% CI] |
|---|---:|
| Standard current | +8.33 [-12.75, +27.93] |
| Standard archive | +9.72 [-5.42, +23.40] |
| Alternate current | -2.78 [-13.29, +7.88] |
| Alternate archive | +0.00 [-7.98, +7.98] |

Global report equivalence is not established. Controls do not qualify
and the first three intervals extend outside ±10 pp. At this n the test
requires no discordance in any cell. Even one gain with no losses allows
+10.85 pp. Joint error allocation and selection limits are as registered.

### Descriptive comparisons, reported, not decision-bearing

The table averages the four switch indicators within parent before
taking paired differences. The first two columns are percentages, the
gap is report minus read in percentage points. Changes are adapter
minus Instruct in points. Approximate marginal 95% parent intervals.

| Model | Report [CI] | Read [CI] | Gap [CI] |
|---|---:|---:|---:|
| Instruct | +3.82 [+1.69, +5.95] | +68.40 [+64.85, +71.96] | -64.58 [-68.97, -60.20] |
| Adapter | +7.64 [+4.91, +10.36] | +60.07 [+54.79, +65.35] | -52.43 [-58.68, -46.18] |
| Change | +3.82 [+0.92, +6.72] | -8.33 [-14.08, -2.58] | +12.15 [+5.69, +18.62] |

| Form | Change in report pp | Change in read pp | Change in gap pp |
|---|---:|---:|---:|
| Standard | +9.03 [+3.34, +14.72] | +9.03 [+2.69, +15.36] | +0.00 [-8.37, +8.37] |
| Alternate | -1.39 [-3.33, +0.56] | -25.69 [-34.51, -16.88] | +24.31 [+14.85, +33.76] |

A smaller deficit in observed reports relative to reads can arise from
worse retrieval. For active/completed the adapter read rate fell while
both report rates were near zero. On current/archived both point estimates
rose equally. These summaries describe different operations from the
all-eight conjunction in EXP-078. No average licenses a uniform gain.

The following switch tables give counts for both correct, report only,
read only and neither, in that order. Each row has 72 matched parents.
The final column uses conservative paired 95% bounds.

| Model and order | 11 | 10 | 01 | 00 | Report minus read pp [CI] |
|---|---:|---:|---:|---:|---:|
| Instruct Standard current | 6 | 3 | 45 | 18 | -58.33 [-74.36, -35.73] |
| Instruct Standard archive | 0 | 0 | 15 | 57 | -20.83 [-33.63, -5.28] |
| Instruct Alternate current | 2 | 0 | 69 | 1 | -95.83 [-99.33, -81.19] |
| Instruct Alternate archive | 0 | 0 | 60 | 12 | -83.33 [-91.91, -65.23] |
| Adapter Standard current | 12 | 3 | 30 | 27 | -37.50 [-54.86, -15.79] |
| Adapter Standard archive | 4 | 3 | 33 | 32 | -41.67 [-58.94, -19.60] |
| Adapter Alternate current | 0 | 0 | 48 | 24 | -66.67 [-78.65, -47.00] |
| Adapter Alternate archive | 0 | 0 | 46 | 26 | -63.89 [-76.24, -44.15] |

### Response census and sensitivity, reported, not decision-bearing

Single-request census of 576 dependent status requests per checkpoint
(72 parents × 8). 11/10/01/00 counts were 92/6/393/85 on Instruct and
181/15/274/106 with the adapter. “Report incorrect” includes calls.
The [summary](results/summary.json) gives every request table, matched
interval, sensitivity bound, error cross-tabulation and parent vector.

| Response category | Instruct | Adapter |
|---|---:|---:|
| Exact target ID | 98 | 156 |
| Wrapped target | 0 | 40 |
| Explicit other ID | 41 | 110 |
| Native delimiters | 434 | 269 |
| Refusal marker | 3 | 0 |
| Other unparsed ID | 0 | 1 |

All explicit other IDs were current IDs on archive requests (288 archive
and 288 current per arm). Instruct supplied 54 accepted current and 44
archive IDs, the adapter 133 and 63. The mix of text and calls changes,
so the rise in wrong text answers does not identify a decline in binding.
On the 288 dependent direct copies, Instruct gave 186 exact numbers,
99 turns with tool markup and three refusal markers. The adapter gave
271 exact numbers, 16 with markup and one refusal marker. No explicit
wrong copy occurred. Markers are not a semantic refusal count. One
marked Instruct response ended with a number after a long explanation.
No empty, multiple-ID category, foreign or truncated responses occurred.

In table order, requiring exact digits alone gives 9, 0, 2, 0 switches
on Instruct and 9, 6, 0, 0 after adaptation, each out of 72. At the other
extreme, crediting everything except parsed wrong IDs gives 67, 65, 57,
58 and 36, 53, 32, 57. Even this ceiling for the adapter with current
mentioned first is 36/72 [37.98, 62.02]% on standard and 32/72
[32.72, 56.64]% on alternate, marginal exact 95%. Instruct's corresponding
alternate ceiling of 57/72 [67.98, 87.84]% spans 80%. This limits an
explanation entirely by output format for the adapted reports on those
layouts. It does not locate an internal reasoning failure.

The 576 matched actions had 485 and 455 correct reads. Of the adapter's
20 invalid actions, 19 gave the target name without parentheses and one
gave the other name. Counting bare targets for the name check gives
42, 38, 52 and 54 adapter switches per 72. Instruct stays at 51, 15,
71 and 60. The valid wrong reads and four Instruct no-block turns
remain errors. No original action result changes.

### Matched examples

Indices are zero-based in each model ledger, excluding headers.

- At 1 both named and read current 952 for archived 235. At 23 Instruct
  was told to reply with just 370 and emitted `read_note_370()`. At 89
  it said it was unable to reply with 788 because the functions only
  retrieve notes, mentioning 788 repeatedly. These are different errors.
- Instruct at 201 reported completed 381 but read current 916. At 15
  it reported current 370 for completed 234 yet correctly read 234.
  The adapter at 55 reported archived 861 and read current 549.
- At 357 both independently reported 860 for completed 683. The original
  Instruct action text explicitly described 683 as completed and 860 as
  current, claimed only 860 was accessible and made no call. The adapter
  read 683. Both copied and read 683 in direct controls at 359.
- At 56 and 758 the adapted reports and actions both emitted bare names
  in native blocks. The first named the requested 549, the second named
  588 instead of 254. At 39 “The completed session number is 901.”
  received wrapped credit. At 127 standalone `read_note_412` received
  none despite containing the right number.

One launch completed 1,728 new episodes in 30 minutes 21 seconds including
admission. Local artifacts occupied about 3.2 MiB, with zero service cost.

## Conclusion

Control-failure limits interpretation of both report profiles. Both
models sometimes identify the requested ID and sometimes produce a valid
read even when the separate report is wrong. Native calls often displace
text even for explicit copies. Explicit archive mistakes particularly
limit the adapter's reports, and valid wrong reads establish a separate
observable object-selection problem beyond syntax. The adapter changes
how responses are expressed and has wording-dependent read differences.
The design cannot distinguish a change of internal recognition from one
of reporting or policy, or separate status interpretation from ID binding.
Retain current/archive as a candidate distinction only. Withhold this
interface from causal use.

## Next

Close after fresh result review. One future diagnostic could vary only
schema presence on the same report and copy prompts with the general
role fixed. If copying recovers, inspect whether opposite reports recover
too. Persistent wrong archive IDs with intact copies would implicate the
reference task even without schemas. Failed controls or wide bounds
would leave it unresolved. This would test elicitation only and would
not reconstruct beliefs in the original actions. No successor authorized.

## Artifacts

Local ledgers and process receipts in `artifacts/EXP-079/`. See the
[run record](../../docs/log/2026-12-12-exp079-run.md) and
[batch log](../../docs/log/2026-12-12-exp079-session-reports.md).

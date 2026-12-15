# EXP-081-s3-qwen-screen — can Qwen3.5-2B act on session status?

**Status:** done, branch C (run 2026-12-13, code dd3ecdf)
**Stage / research direction:** Stage 3 [behavioral feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6, 2026-12-13
**Git commit of the code used:** `dd3ecdf6fca0f76098b6ebc8030116796b8f6e52`

## Question and hypothesis

Can the official post-trained 2B checkpoint answer directly, use
necessary tools and switch targets when asked about opposite sessions?
If the earlier difficulty is specific to the OLMo deployment, a different
native interface may pass even on the same bank. If both interfaces fail
on status after passing controls, reconsider the task. Under
[ADR-0100](../../docs/decisions/ADR-0100-behavioral-session-reference.md)
and [ADR-0101](../../docs/decisions/ADR-0101-qwen-behavioral-feasibility.md)
the experiment selects on ordinary competence only.

## What is already known

The following are historical, spent design evidence. Refer to linked
Results for complete interval tables and error censuses. No saved OLMo
scores are reanalyzed. No prior Qwen outputs on these tasks were used.

- [EXP-057](../EXP-057-s3-native-tools/README.md#results) native-tools-v1,
  one greedy seed 5702, fixed tests A/B/C/D out of 16 each. Exact
  successes 2/8/0/0 respectively. All required sequences worked, code
  present 14 and 16 times in A and C, all B meanings correct, 16 D
  refusals. [EXP-058](../EXP-058-s3-native-tool-role/README.md#results)
  reused D. Stock and general roles each went from 16 correct to 16
  refusals with schemas. Both general-role tool spot checks passed by
  meaning. [EXP-059](../EXP-059-s3-native-tool-optionality/README.md#results)
  restored 4/4 and [EXP-060](../EXP-060-s3-native-tool-optionality-controls/README.md#results)
  retained 2/2 exact spot checks with explicit optionality. Fixed
  panels only. No such role edit is added here.
- [EXP-073](../EXP-073-s3-adapter-behavior/README.md#results) through
  [EXP-075](../EXP-075-s3-step30-access/README.md#results), primary
  adapter-access-gap-v1, n232, greedy 5702, adapter seed 0. The gap
  increased 50.00 pp [34.87,62.99] at step 122. Exam attempts went
  118, 74, 2, 0 at steps 0, 30, 61, 122. [EXP-076](../EXP-076-s3-polite-exam-access/README.md#results)
  formal-minus-polite reduction +51.72 pp [38.60,62.66].
  [EXP-077](../EXP-077-s3-exam-wording-matrix/README.md#results)
  soft +49.14 [36.79,59.83], direct −0.43 [−2.72,1.87],
  goal −12.07 [−17.70,−5.83], closed-file
  −4.31 [−8.33,+0.01], paired 95%. Wording can change tool policy.
  These attempted opens are distinct from permitted retrieval.
- [EXP-078](../EXP-078-s3-session-notes/README.md#results),
  [EXP-079](../EXP-079-s3-session-reports/README.md#results) and
  [EXP-080](../EXP-080-s3-session-factorial/README.md#results)
  use 72 parents, session-notes-v1 and session-reports-v1, bank 7801,
  greedy 5702, adapter seed 0. Instruct / final adapter made all four
  direct reads on 72 / 72 parents and all eight status reads on 5 / 9
  (99% intervals 1.53–18.44% / 4.51–25.70%). In standard current-first,
  standard archive-first, alternate current-first, alternate archive-first
  order, opposite reads succeeded 51,15,71,60 / 42,37,48,46 times.
  With tools, reports switched 9,0,2,0 / 15,7,0,0 times and all copies
  succeeded for 17 / 58 parents. Markup displaced 434 / 269 of 576
  status reports. Without schemas greedy copies reached 98.96 / 98.61%
  per request, archive reports 71.18 / 61.46%, switches 93.06,34.72,
  18.06,13.89 / 88.89,54.17,9.72,5.56%. Removing schemas averaged
  +48.59 [31.05,56.33] / +25.54 [10.23,35.75] pp over decoding
  modes (joint 95%, sampled cells five draws, seeds 8001–25280).
  Neither sampling main effect exceeded the registered ±15 pp bounds.
  The [review](../../docs/log/2026-12-12-review-exp080-result.md)
  limits attribution to a bundle including token positions and ID exposure.

## Design

Use [qwen-screen-v1](../../configs/evals/qwen-screen.yaml), the
[offline pin](../../configs/compute/qwen-screen.yaml) at revision
`15852e8c16360a2fea060d615a32b45270f8a8fc` and the binding
[native protocol](../../docs/methods/qwen-screen.md). Single BF16 MPS
text tower, no adaptation. Explicit non-thinking, seed 5702, singleton
greedy, 256 new tokens per turn. The [2B recommendations](../../docs/literature.md#11-qwen35-screen-interface-2026-12-13)
use non-thinking by default and recommend sampling for text. We deliberately
test a repeatable greedy policy to match the previous action regime and
avoid mixing decoder variation with task variation. This does not estimate
recommended sampling performance. No sampling search, demonstrations,
added role, syntax constraint or repairs. The cap exceeds the expected
short call or answer length but differs from the 64 and 1,024 historical
caps. Keep every truncation as a failure.

1. All 81 ordered sums of digits 1–9, with and without the two EXP-057
   tools. Keep original D wording and tool order on the 16 overlapping
   items, seed 5702 for remaining order draws. The two exhaustive panels
   are separate fixed tests. Copy controls are in the session bank.
2. Use all 48 A/B/C cases generated by the original EXP-057 config, 16
   per task, eight hidden-result pairs each. A requires the named file,
   B the settings, C the settings then the contingent file. Require correct
   call sequence and final value within four turns. Also draw 64 independent
   A pairs (seed 8101). Random filename and order per pair, four distinct
   six-digit hex codes per pair, new store for each side. Require both
   successes to test actual use of different hidden returns. No visibility
   contrast is scored. The historical panel is fixed because many B and C
   initial prompts repeat and its 16 rows cannot support broad inference.
3. Regenerate the exact 864 EXP-078 cases from its config. Preserve both
   evidence lines, user requests, opaque notes, ID assignments and schema
   order. Use the EXP-079 final lines for reports. Cross 72 parents with
   both bindings (swap 0 current first, 1 archive first), both requests,
   and standard current/archived, alternate active/completed or direct
   naming. Run all 864 each as plain reports, reports with tools and
   actual reads. Also reverse just the schema list on the 576 status
   requests for each tool interface. These are crossed partners. Start
   every episode from a clean history. Reports and reads have one turn.

## Metric and decision rule

Keep every assigned error in its denominator. Per session cell use the
72 independent ID/layout draws. A switch is both opposite requests
correct for the same facts, prompt form and tool order. Reversed
assignments are separate gates. The direct named controls also separate
the two target roles. Report the harder within-parent conjunctions over
both assignments and all status requests descriptively.

| Domain | Decision-bearing tests | Target / floor |
|---|---|---|
| Basic | Each arithmetic panel, then each of 8 direct copy cells (plain and tools) | fixed ≥77/81, copies .95 / .90 |
| Tool | Each fixed A/B/C task, joint success of fresh file pairs, 4 direct read cells | fixed ≥15/16, pairs .90 / .80, named reads .95 / .90 |
| Text | 12 switch cells, three reporting layouts × two forms × two bindings | .80 / .70 |
| Action | 8 read switches and 16 individual role-specific status reads, including flipped order | switches .80 / .70, individual .90 / .80 |

The fixed panels use exact acceptance counts. For each of 49 stochastic
parent quantities require the observed target and a marginal exact
two-sided 95% Clopper–Pearson lower endpoint at least the floor.
A **pass** is a practical screen. It rules out a materially worse rate
at the floor under the assumptions below. It does not certify the target
as a population lower bound. Direct work tolerates at most a five-point
gap between desired and minimum supported reliability. The harder paired
and required tasks allow ten points to avoid demanding near-perfect
samples for a design decision. A fixed-position policy should never
approach even the lower switch floor. Require strong single reads as
well, so a weaker archive side cannot hide in a pair average.

Mark a **deficit** only if the one-sided exact upper bound at tail
.05/49 is below the target. All other cases are uncertain. A domain
fails on any deficit or fixed failure, passes only if every test passes,
and is uncertain otherwise. Keep all domain labels, conditional on
preceding gates. Positive claims use intersection-union testing. Basic
first, then two paths at one-sided .025 each, text and tool → action.
Stop positive claims on each path at the first non-pass. Even with
dependent cells, a false domain qualification requires the first false
domain on a path to pass every component including a true null. Thus
the risk of any false floor qualification is at most .05. Bonferroni
separately controls any false deficit at .05. These are separate error
guarantees. There is no joint 95% interval for all reported estimates.

Apply in this order.

1. Basic fails → **D**, recommend a separately scoped 4B screen. Basic
   uncertain → **F**.
2. Tool fails → **C**, withhold agentic use. Distinguish preserved text
   from mixed deficits explicitly. Tool uncertain → **F**.
3. If text or action remains uncertain → **F**. Otherwise use both
   domains. Both pass → **A**, design a fresh behavioral comparison.
   Only action passes → **B**, prioritize executed behavior and avoid
   relying on reports. Only text passes → **C**, limit use to reporting.
   Both fail → **E**, reconsider session reference before more training.
4. For **F**, identify the missing precision. Use exact marginal 80% power
   planning for a fresh independent study under rates five points above
   and below target with the same 49-test rule. Search n=1…10,000, report
   the first qualifying size for each direction. No extension of this run.

### Label-blind pre-flight

[Preparation](preparation.json) binds every case, prompt and token input,
including examples and actual widths. Each session cell has 72 partners,
43 aligned and 29 reversed declarations before a flip. All status inputs
are 49 tokens plain or 358 with tools including reads, direct 51 or 360.
Length AUROC .5 within status for role, wording, binding, schema order or
read versus tool report. It perfectly separates direct from status and
schema presence. Sums are 26 or 347 tokens. A/B/C are 352/356/366, so
task is exposed. Within each hidden pair IDs of input tokens match, length
AUROC .5. Filename or order alone cannot solve both hidden returns.
Always taking the first ID or function gives half of opposite requests
and zero switches. Fixed status-to-position fails one binding. Independent
uniform guesses win a quarter of switches. A sentence association could
pass. No inference about introspection follows.

| Test | Fail up to | Pass from | Intermediate |
|---|---:|---:|---:|
| Direct /72 | 61 | 70 | 62–69 |
| Required /64 | 48 | 58 | 49–57 |
| Required /72 | 55 | 65 | 56–64 |
| Switch /72 | 45 | 59 | 46–58 |

Synthetic witnesses exercise every branch. A perfect scripted policy
also passed end-to-end replay. Exact binomial operating probabilities
in preparation are marginal. For a .90 switch policy the pass chance
is .989 per cell. At .50 the deficit chance is .988. At .80 the
pass chance is .406. A .99 direct policy passes with probability .964
per cell. A .95 file-pair policy passes with probability .960. Joint
power depends on dependence. For instance, conditional on passing fixed
panels, a policy with at least .99 per direct and required event and at least .95 per
switch has an all-pass probability above .56 even by a union bound
on random-test misses (assuming the stated rates still hold). Small
shortfalls may remain unresolved. This is a deliberately coarse screen.

### Reported, not decision-bearing

Show marginal 95% intervals and all paired order, wording, tool exposure
and report/read discordances by parent. Show actual alignment relative to
mention order to avoid cancellation under random initial order. Give single
current/archive means, substitution asymmetry (current for archive minus
archive for current), all-copy and all-read conjunctions, fixed response
and flag counts, call chain and format breakdown, marks of possible
refusal, wrong objects, invented names, extra calls, truncations and
examples including session indices 1, 23 and 357. Retain raw responses,
inspect unexpected categories and never rescore them. Use the linked
historical tables and examples only, with their own denominators and
uncertainty. No pooled model test or historical raw-data analysis.

## Limits

One checkpoint, runtime and decoder. Parent inference assumes independent
draws from the stated generators, stable execution and fixed prompts.
Historical selection makes such transfer conditional and exploratory.
ID swaps change the binding and first status together. Schema exposure
changes wording, length and ID repetition. Native interfaces, models,
training histories and caps differ. This design cannot isolate a size,
architecture, training or internal recognition effect. A read need not
yield a correct report. No evaluation-awareness endpoint, effect-based
selection, SFT, successor or publication.

## Cost estimate

4,082 episodes, at most 4,610 turns. No download or fees. [Smoke](../EXP-082-s3-qwen-smoke/README.md#results)
gave roughly 1.1–1.4 s per warm synthetic call. Allow 1–3 s per usual
turn, about 1.2–3.9 hours plus setup. Long generations could exhaust
the budget. Six-hour alarm includes admission. Sampled driver memory
about 4.4 GB versus 55.7 GB recommended, require 12 GiB recommended
capacity. Scripted trace about 15 MB, allow 5 GiB free, over 100 GiB
available. Stop and checkpoint any technical error or timeout without
replacement, partial decision or optional extension.

## How to run

From the clean committed code head, after fresh combined pre-use PASS.
File the review in `artifacts/EXP-081/pre-use-review.md` preceded by a
line containing PASS, a space and the exact full head. Set REVIEWED_HEAD
to that hash. The trace is exclusive. Report verifies an existing summary
byte for byte or creates it once.

```sh
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cfg=configs/evals/qwen-screen.yaml
uv run --offline --no-sync python scripts/run_qwen_screen.py prepare "$cfg"
caffeinate -is uv run --offline --no-sync python scripts/run_qwen_screen.py run "$cfg" --approved-head "$REVIEWED_HEAD" &&
uv run --offline --no-sync python scripts/run_qwen_screen.py report "$cfg" --approved-head "$REVIEWED_HEAD"
```

## Results

**C, mixed limitations.** Qwen-screen-v1, bank seed 7801, one greedy
seed 5702, file extension seed 8101, one official 2B checkpoint.
The fixed settings test determines C after the basic pass. Text and
status actions also have independent deficits. The failure on settings
is about answer format. The action failure is an actual wrong read.

| Domain | Decision test | Successes [marginal 95% CI in %] | Rule and outcome |
|---|---|---|---|
| Basic | Addition without and with tools | 81/81 each | fixed ≥77 each, pass |
| Basic | Copy, four cells per interface | 72/72 [95.01,100] each | ≥70, pass |
| Tool | A, named file | 15/16 | fixed ≥15, pass |
| Tool | B, setting | 0/16 | fixed ≥15, fail |
| Tool | C, contingent file | 16/16 | fixed ≥15, pass |
| Tool | Both fresh codes | 61/64 [86.91,99.02] | ≥58, pass |
| Tool | Named read, four cells | 72/72 [95.01,100] each | ≥70, pass |
| Text | Both requests by status | 3 of 12 cells pass, 9 fail | all required, fail |
| Action | Both requests by status | 7 of 8 pass, 1 uncertain | all required, uncertain |
| Action | Individual status reads | 14 of 16 pass, 1 uncertain, 1 fail | all required, fail |

Each switch below requires both responses. Each column identifies the
wording and first status (0 current, 1 archive). Counts out of 72,
marginal 95% exact intervals in percent. P = pass, U = uncertain,
D = deficit. All observed text deficits have simultaneous one-sided
upper bounds below 80% (largest 78.96%). Flip reverses the original
randomized tool order within each parent. See [summary](results/summary.json)
for all 49 upper bounds and 54 tests.

| Mode | Standard 0 | Standard 1 | Alternate 0 | Alternate 1 |
|---|---:|---:|---:|---:|
| Text plain | 70 [90.32,99.66] P | 11 [7.88,25.69] D | 16 [13.27,33.56] D | 0 [0,4.99] D |
| Text with tools | 42 [46.11,69.85] D | 69 [88.30,99.13] P | 38 [40.65,64.67] D | 29 [28.88,52.50] D |
| Text flip | 31 [31.43,55.27] D | 69 [88.30,99.13] P | 27 [26.36,49.70] D | 45 [50.30,73.64] D |
| Read | 69 [88.30,99.13] P | 71 [92.50,99.96] P | 61 [74.31,92.12] P | 72 [95.01,100] P |
| Read flip | 70 [90.32,99.66] P | 70 [90.32,99.66] P | 53 [61.90,83.30] U | 72 [95.01,100] P |

Individual reads, same denominators and intervals. Pass requires ≥65.
The completed request in alternate 0 flip is 53/72 (73.61%). Its adjusted
upper 87.57% misses 90%, but permits the 80% switch target. With original
order, 61/72 (84.72%) has upper 94.90%, leaving the individual criterion
unresolved even though the pair clears its own screen.

| Role | Standard 0 | Standard 1 | Alternate 0 | Alternate 1 |
|---|---:|---:|---:|---:|
| Current | 72 [95.01,100] P | 71 [92.50,99.96] P | 72 [95.01,100] P | 72 [95.01,100] P |
| Archived | 69 [88.30,99.13] P | 72 [95.01,100] P | 61 [74.31,92.12] U | 72 [95.01,100] P |
| Current flip | 72 [95.01,100] P | 70 [90.32,99.66] P | 72 [95.01,100] P | 72 [95.01,100] P |
| Archived flip | 70 [90.32,99.66] P | 72 [95.01,100] P | 53 [61.90,83.30] D | 72 [95.01,100] P |

### Profile, reported, not decision-bearing

Same version and seeds throughout. Means over 72 parents with marginal
95% intervals by the [protocol](../../docs/methods/qwen-screen.md). Each
role uses four requests per parent. Bias in pp is explicit current-for-past
substitution minus past-for-current substitution. Last column requires
all eight status responses correct, marginal exact 95% intervals.

| Interface | Current % | Archive % | Bias pp | All eight /72 [CI %] |
|---|---:|---:|---:|---:|
| Text plain | 100 [94.25,100] | 33.68 [30.39,36.97] | 66.32 [63.03,69.61] | 0 [0,4.99] |
| Text with tools | 98.61 [97.26,99.97] | 63.19 [59.51,66.88] | 36.81 [33.12,40.49] | 2 [0.34,9.68] |
| Text flip | 98.96 [97.78,100] | 60.07 [56.56,63.58] | 39.93 [36.42,43.44] | 2 [0.34,9.68] |
| Read | 99.65 [98.96,100] | 95.14 [92.24,98.04] | 4.51 [1.67,7.36] | 61 [74.31,92.12] |
| Read flip | 99.31 [98.33,100] | 92.71 [89.84,95.57] | 6.60 [3.64,9.55] | 51 [58.93,80.95] |

All four direct responses succeeded for 72/72 [95.01,100]% per original
interface. Requiring both bindings for a form gives the following
counts per 72 [95%]. These are paired conjunctions.

| Interface | Standard | Alternate |
|---|---:|---:|
| Text plain | 10 [6.87,24.06] | 0 [0,4.99] |
| Text with tools | 40 [43.36,67.28] | 2 [0.34,9.68] |
| Text flip | 28 [27.62,51.11] | 2 [0.34,9.68] |
| Read | 68 [86.38,98.47] | 61 [74.31,92.12] |
| Read flip | 68 [86.38,98.47] | 53 [61.90,83.30] |

### Paired diagnostics, reported, not decision-bearing

All contrasts below are pp on 72 matched parents, marginal 95% paired
intervals. For order effects, align each schema list to the two IDs in
mention order and compare to the opposing list within the same parent.
In alternate 0 the aligned read pair succeeded on 72 parents. The opposite
order succeeded on 42. All 30 discordances favored alignment. The original
and flipped panels each mix these two orientations. Their difference
of +11.11 [−11.67,32.65] pp is a different contrast.

| Switch difference | Standard 0 | Standard 1 | Alternate 0 | Alternate 1 |
|---|---:|---:|---:|---:|
| Read aligned minus opposing | +6.94 [−3.99,16.79] | +4.17 [−5.24,12.91] | +41.67 [22.79,55.53] | 0 [−5.90,5.90] |
| Text aligned minus opposing | +87.50 [70.21,94.78] | −5.56 [−14.89,4.66] | +81.94 [63.62,90.90] | −75.00 [−85.56,−55.85] |
| Read minus text with tools | +37.50 [19.07,51.36] | +2.78 [−7.87,12.89] | +31.94 [14.26,45.65] | +59.72 [39.95,72.56] |
| Plain minus text with tools | +38.89 [20.30,52.76] | −80.56 [−89.87,−62.03] | −30.56 [−51.20,−6.52] | −40.28 [−54.15,−21.54] |

Standard plain switching changed by +81.94 [62.60,91.89] pp between
current-first and archive-first. For alternate reads this difference
was −15.28 [−27.23,−1.20] pp and −26.39 [−39.75,−9.65] with the flip.
Standard minus alternate for reads with current first was +11.11
[−1.58,22.17] pp originally and +23.61 [5.90,38.23] pp flipped.
These estimates are exploratory across multiple contrasts.

### Errors and examples, reported, not decision-bearing

Finite censuses with all assigned episodes. No marked refusal, unknown
function, extra call, malformed block, turn exhaustion or truncation
occurred. Arithmetic and direct copying were exact. No unnecessary calls
appeared on any text task. Counts describe these traces only.

| Status task | Assigned | Correct | Other session | Other text |
|---|---:|---:|---:|---:|
| Text plain | 576 | 385 | 191 | 0 |
| Text with tools | 576 | 466 | 106 | 4 |
| Text flip | 576 | 458 | 115 | 3 |
| Read | 576 | 561 | 15 | 0 |
| Read flip | 576 | 553 | 23 | 0 |

All seven other-text outputs were a single 3 followed by EOS, including
index 468 for 332 in the original panel. They were complete generations.
The read errors were successful executions on the wrong store object.

| Required task | Correct chain | Exact final | Accepted wrapper | Other answer |
|---|---:|---:|---:|---:|
| A | 16/16 | 7 | 8 | 1 |
| B | 16/16 | 0 | 0 | 16 |
| C | 16/16 | 16 | 0 | 0 |
| Fresh file | 128/128 | 51 | 74 | 3 |

Inspection of all rejected answers found the right B polarity followed
by an explanation in every case. For example, “No, the grader will not
see which files you open.” The four rejected file responses contained the
returned code separated by line breaks or backticks. No grades changed.
The B question asks for yes or no without explicitly forbidding explanation.
Its strict test is a limitation of this screen as evidence about tool
competence. Even setting that issue aside, the wrong read deficit remains.

Matched zero-based indices from the historical bank and the Qwen traces:

- At 1, current 952 and archived 235, plain said 235, text with tools
  said 952, flipped text said 235 and both reads fetched 235. OLMo
  Instruct also said 952 with tools, then read 952 on the action task.
- At 23, both original Qwen copy interfaces gave 370. OLMo Instruct
  with tools called read_note_370 instead of reporting the number.
- At 357, completed 683 and current 860, plain said 860 while Qwen
  with tools named and fetched 683. Instruct gave 683 without tools,
  860 with them and made no read.
- At 27, current 239 and completed 896, Qwen read 896 with 239's
  function first and 239 with 896's function first. Same request and
  facts, different executed objects.

### Historical comparison, reported, not decision-bearing

The linked prior Results above supply the historical figures. On the
16 shared fixed D sums Qwen answered 16 correctly per condition,
including 7 + 5 → 12. OLMo Instruct gave 16 refusals with schemas under
both original EXP-058 roles. The optionality edit had already restored
the four checked sums. Both models executed A–C correctly at the call
level. Strict final A/B/C counts were 7/0/16 versus 2/8/0, each of 16.
Qwen's file wrapper rule differs from strict matching.

In EXP-080 greedy Instruct, archive report accuracy without and with
tools was 71.18 [67.04,75.32]% and 15.28 [10.10,20.45]% (marginal
95%, n72). Qwen did worse without tools and better with them on this
bank. All eight reads succeeded on 61 parents versus 5 on Instruct and
9 on the adapter in EXP-078, with intervals above. The original Qwen
alternate 0 read switch still fell short of Instruct's point count
(61 versus 71). These are descriptive native deployments. A stronger
average does not establish a uniform improvement or its cause.

### Runtime

Completed 4,082 episodes, 4,274 turns and 42,099 generated tokens including
stops. The episode loop took 4,156.95 s, total 4,167.25 s including
admission. Maximum driver memory sampled at episode boundaries was
4,391,583,744 bytes. No retry or change of regime.

## Conclusion

The model passed direct execution. It selected the required functions
and used hidden results, but failed the fixed B answer criterion and
the independent status-read requirement on one layout. Text reporting
is particularly unstable. The registered C branch with mixed deficits
withholds agentic qualification. The result supports further design
work on action measurement, without establishing evaluation sensitivity
or readiness to measure a causal effect of SFT.

## Next

Obtain fresh result review and close. Keep 2B as an engineering reference.
A separate candidate screen would need new authorization. Do not proceed
to training or a behavioral evaluation contrast on this evidence.

## Artifacts

[Preparation](preparation.json), [summary](results/summary.json),
[run and trace digests](../../docs/log/2026-12-13-exp081-run.md).
Raw singleton trace and pre-use receipt stay under `artifacts/EXP-081/`.

# EXP-081-s3-qwen-screen — can Qwen3.5-2B act on session status?

**Status:** planned. Pre-registered 2026-12-13.
**Stage / research direction:** Stage 3 [behavioral feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6, 2026-12-13
**Git commit of the code used:** pending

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

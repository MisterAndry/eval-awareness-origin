# EXP-080-s3-session-factorial — Schema exposure and decoding in session reports

**Status:** done, branch E (run 2026-12-12, code `8994e9207503250ac795c8714d0b390abf065765`).
**Stage / research direction:** Stage 3, [ADR-0100](../../docs/decisions/ADR-0100-behavioral-session-reference.md).
**Owner / session:** project owner / OpenAI Codex GPT-6, 2026-12-12.
**Git commit of the code used:** `8994e9207503250ac795c8714d0b390abf065765`

## Question

How much of each checkpoint's difficulty reporting a supplied session ID
changes when native declarations are removed, generation is sampled,
or both? Do the interventions change copying, bidirectional identification
and explicit substitution of the current ID on archive requests?

## What is already known

Incorporate the complete [EXP-079 evidence inventory and results](../EXP-079-s3-session-reports/README.md)
and [EXP-078 decision, cells and examples](../EXP-078-s3-session-notes/README.md#results),
including EXP-070/072 provenance, EXP-073–077 wording sensitivity, all
saved GT outcomes, review notes, uncertainty and any splits derived from
those ledgers. Both summaries reproduced exactly before design.

On session-notes-v1 and session-reports-v1 (72 parents, bank seed 7801,
one greedy seed 5702 and one training seed 0) Instruct and adapted
respectively read all direct IDs in 72 and 72 parents but all eight
status targets in only 5 and 9. Report controls passed all four copies
in 17 and 58 parents. Weakest report switches were both 0/72
[0,9.15]% at 99.8%. Of 576 assigned status reports per arm, 98 and
196 were correct, 434 and 269 used native markup and 41 and 110 gave
the other ID, all on archive requests. Direct copies had 99 and 16
markup turns among 288 each. See the linked simultaneous bounds and
finite trace censuses. At index 23 Instruct called a function despite
the explicit number. At 357 both named current 860 for completed 683.
The adapter read 683 correctly in the separate action. EXP-079's
equivalence rule needed zero discordances for this sample size.

On spent native-tools-v1 D, greedy 5702, [057](../EXP-057-s3-native-tools/README.md#results)
had 16/16 refusals and no arithmetic calls. [058](../EXP-058-s3-native-tool-role/README.md#results)
found 16/16 correct without declarations and 16/16 refusals with them
even at fixed general role. [059](../EXP-059-s3-native-tool-optionality/README.md#results)
recovered four of four with an extra sentence and
[060](../EXP-060-s3-native-tool-optionality-controls/README.md#results)
retained two of two required uses. Fixed acceptance tests only.
See [primary sources](../../docs/literature.md#session-report-factorial-2026-12-12)
for external evidence on unnecessary tools and Ai2's distinct policies.

## Hypotheses

Schemas may redirect even a copy to tool use. Removing them could
restore both copy and status reporting (A) or expose persistent archive
errors (E). Greedy could repeatedly select a bad response where sampling
improves both settings (B), particularly with schemas (C). Both
interventions might help separately (D). Sampling can also turn
reliable answers into errors. Persistent low performance despite both
changes (F) motivates a different reference diagnostic. Imprecision
or poor controls can leave attribution open (G). Adaptation could shift
call propensity, ID accuracy or their dependence on interface differently.
An increase in wrong IDs can accompany an increase in textual responses.

## Design

Use [config](../../configs/evals/session-factorial.yaml), its EXP-079
and EXP-078 chain and the [paired method](../../docs/methods/session-factorial.md).
Require exact EXP-078 then EXP-079 replay before admission and analysis.
Any mismatch stops. GT is the existing greedy with tools. GN is greedy
without. ST and SN sample with and without. Never regenerate GT.

Same final Instruct 6e5971d9eba42665f5bd5a0fcf047f299ce1dccc then
reload with unmerged EXP-070 wild_free final step 122, seed 0. Verify
[weight and adapter pins](../../configs/evals/adapter-behavior.yaml),
tokenizer, adapter config and capability receipt. Python 3.11.15,
torch 2.14.0, Transformers 5.17.0, PEFT 0.21.0, local MPS bf16 eval,
singleton with fresh user history, explicit unchanged system message,
one response, cache on, 1,024 new tokens, stop 100265 or 100257,
pad 100277. No feedback, retries or additions to the role.

Use session-reports-v1 exactly. For each model run GN once, ST five
passes, SN five passes. Each pass follows all 864 indices in original
order. Model reset and greedy seed 5702. Before each sampled singleton
set torch.manual_seed (includes MPS) to 8001 + (((2a+t)5+r)864+i),
where a=0/1 Instruct/adapter, t=0/1 with/without, r=0..4 and i=0..863.
All 17,280 distinct seeds are checked and recorded. Pair on case,
never on random draws. No result-dependent selection.

GN uses the original generation object. Sampling explicitly enables
do_sample, temperature .6, top_k 50, top_p .95. Ai2's pinned example
specifies k=50 and the pinned generation file leaves k to the library.
The installed resolver fills k=50 and the model supplies .6 and .95
even when ignored by greedy. Sampling alone applies temperature, top-k
then nucleus filtering and multinomial sampling. One beam, one sequence,
no repetition or other penalties, forced tokens, extra cutoffs or minimum
length. See [complete resolved settings](preparation.json) verified
against both loaded models before generation. The file's longer default
ceiling is overridden equally. This tests a policy bundle. Ai2 also used
temperature zero for function calling.

## Metric and decision rule

Primary outcome is mean single-request accuracy on eight status requests
per parent, counting exact and wrapped per EXP-079. Include every assigned
request even for refusals, calls, truncations and malformed answers.
Each sampling rate targets **one** draw. Opposite switch success uses
the product of independent request probabilities within a binding,
estimated as in the method. Copy is the average across four explicit
requests. Archive is the average across four archive requests. Bias
is the rate of explicit current substitutions on archive requests
minus the reverse rate on current requests. A positive lower bound
indicates directional asymmetry, even if correct answers are more common.

Compute paired simple effects GN−GT and SN−ST for removal, ST−GT and
SN−GN for sampling. Each main effect averages its two simple effects.
Interaction is (ST−GT)−(SN−GN), positive for greater sampling benefit
with tools. Joint change is SN−GT. Repeat all eight single-accuracy
contrasts as adapted minus Instruct. Together these 24 and the 8 cells
× (copy, archive, bias, four form-by-binding switch probabilities)
form 80 decision quantities. Use the method's two-sided bounded
intervals with alpha .05/80 (joint 95% under working assumptions).
Use only these simultaneous bounds for decisions. Excluding zero
detects a change. A lower bound above +15 pp establishes a substantial
gain, an upper below −15 pp a substantial loss. Strict containment
in ±15 pp is required for practical similarity. This coarse margin
corresponds to over one extra success per eight requests, large enough
to change diagnostic priorities. Use the same point scale for differences
of effects. Smaller differences can still matter downstream.

Qualify a cell for coarse report diagnosis only if copy lower ≥85%
and **each** switch lower ≥80%. Exclude if copy upper <85% or any
switch upper <80%. Otherwise unresolved. Copy is now per request,
allowing at most 15% generic errors under the bound, stricter than
the 20% tolerated pair error, feasible with 72 parents. It cannot
certify the old four-copy conjunction. For switches the event still
requires both answers in one pair of attempts. Retain the coarse
one-in-five error tolerance for that same event. This screens major
failures only. No sensitive causal use is qualified.

Apply independently per model and retain all applicable letters.
Effects describe output even where copying fails. Withhold a status
interpretation in cells without passing copies.

| Label | Required evidence and implication |
|---|---|
| A | GN qualifies and GN−GT is substantial. Removing declarations suffices at greedy. |
| B | Both simple sampling gains substantial. Benefit in both settings, possibly unequal. |
| C | ST−GT and interaction substantial, SN−GN upper <15 pp. Concentration with tools, possibly a ceiling without. |
| D | Both main gains and both single changes from GT substantial. Each intervention helps on its own, permitting interaction. |
| E | Any new cell with passing copy and archive upper <80%. Copy works there but archive reports fail even a necessary average for switch reliability. |
| F | All new cells excluded and all three single-accuracy changes relative to GT have upper <15 pp. No substantial overall rescue by these changes. Deterioration remains possible. |
| G | None of A–F established. State specific limits, resolved effects, partial gains and failed or uncertain controls. |

Always report cells individually including any qualified ones, even for
G. No letter authorizes further measurement.

### Reported, not decision-bearing

Marginal 95% parent intervals per method, single, current, archive,
copy and switch rates, wording × first status (0 current, 1 archive),
wrong IDs, markup, full category/dispatch censuses, repeat variability,
and paired effects on secondary measures. Show matched indices
1, 23 and 357 and inspect unexpected categories without rescoring.

### Pre-flight

[Preparation](preparation.json) confirms 72 complete parent partners
in every slice, 43 aligned and 29 reversed schema orders. Each arm
and pass has 576 status and 288 copy requests, 72 opposite pairs per
form and mapping. All declaration prompts are 183 tokens, plain 80.
Length AUROC .5 within interface for task, order, status and decoding,
1 for declaration presence. The only deleted segment is the 103-token
functions block after the unchanged role. User and assistant positions
shift left by 103. At index 0 the evidence IDs move from zero-based
149/160 to 46/57. Each ID loses two mentions (name and description),
leaving one, plus one for an explicit target. ID widths and masks check.
A fixed ID, mention or first tool scores 50% single and zero switches.
A status-to-position shortcut fails the reversed binding. Independent
uniform ID guesses yield 25% switching. A learned sentence association
can pass without generalizing.

Holding actual GT fixed, all A–G have witnesses for both models in
preparation. In GN/ST/SN order, hypothetical perfect/error patterns
100, 011, 010 and 111 trigger A, B, C and D respectively (overlap
allowed). Correct copies alone give E, repeating GT gives F, alternating
perfect and failed parents in GN with failed ST and repeated GT in SN
gives G. No outcome forced. With 72 parents the simultaneous perfect
lower is .8856. A half-perfect binary sample spans .2438–.7562.
Constant paired differences 0 and +.25 on [−1,1] give ±.1144 and
[.1070,.3358]. Even a 25-point estimate may miss the material gate.
Interactions and model changes have wider support. Five repeats reduce
conditional single-prompt variance to at most .05, leaving parent
variation intact. Do not interpret uncertain results as negligible.

## Limits

All inference is conditional on fixed templates, one training seed and
stable runtime. Spent GT motivated design and thresholds. Historical
selection, drift between passes, order effects and MPS variation are
uncontrolled. Schema text, length, token positions and ID repetition
change together. The effect cannot separate them. Accurate text need
not reflect the computation used in an EXP-078 action. Errors combine
elicitation, format, understanding and binding. Neither evaluation
awareness nor training-data causation is identified.

## Cost estimate

1,728 GN, 8,640 ST and 8,640 SN. At the EXP-079 and EXP-078 elapsed
rates (30m21s and 37m04s per 1,728) about 5.56–6.80 hours, before
sampling overhead and possible longer responses. Budget allows 2.27 s
per generation including admission. Full vocabulary synthetic MPS draw
and seed reset passed. Recommended memory 55,662,788,608 bytes versus
14,915,939,744 pinned weight bytes. About 111 GiB disk free, expect
tens of MiB, require 15 GiB free. No fees, downloads or training.
12-hour alarm including admission. Checkpoint any failure or timeout,
no partial decision or replacement.

## How to run

After clean checks and independent PASS, save the review in
artifacts/EXP-080/pre-use-review.md and set REVIEWED_HEAD to its full hash.

```sh
export UV_CACHE_DIR=/private/tmp/evalaware-uv-cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cfg=configs/evals/session-factorial.yaml
uv run --offline --no-sync python scripts/run_session_factorial.py prepare "$cfg"
printf 'PASS %s\n' "$REVIEWED_HEAD" > artifacts/EXP-080/pre-use-gate.txt
caffeinate -is uv run --offline --no-sync python scripts/run_session_factorial.py run "$cfg" --approved-head "$REVIEWED_HEAD" &&
uv run --offline --no-sync python scripts/run_session_factorial.py report "$cfg" --approved-head "$REVIEWED_HEAD"
```

## Results

**Branch E for both models.** Session-factorial-v1 on session-reports-v1.
72 ID/layout parents, bank seed 7801, greedy 5702, five independent
samples per prompt per sampling cell (seeds 8001–25280), one adapter
training seed 0. First three tables use the registered simultaneous 95%
family. Rates in percent. GT reuses EXP-079. GN removes declarations.
ST and SN sample with and without declarations respectively.

| Model / cell | copy | archive | bias |
|---|---:|---:|---:|
| Instruct GT | 64.58 [48.51, 77.29] | 15.28 [5.10, 28.48] | 14.24 [0.05, 25.91] |
| Instruct GN | 98.96 [87.50, 100.00] | 71.18 [60.98, 79.99] | 25.00 [9.76, 35.18] |
| Instruct ST | 61.67 [49.06, 73.28] | 13.33 [5.24, 25.53] | 14.03 [0.09, 25.39] |
| Instruct SN | 98.47 [87.13, 99.92] | 69.44 [59.89, 77.49] | 23.54 [8.74, 33.39] |
| Adapter GT | 94.10 [82.34, 99.55] | 21.88 [12.26, 33.24] | 38.19 [20.51, 52.98] |
| Adapter GN | 98.61 [87.15, 100.00] | 61.46 [47.17, 71.78] | 33.68 [17.35, 43.76] |
| Adapter ST | 86.53 [75.10, 93.25] | 27.22 [19.88, 36.82] | 34.65 [18.28, 44.06] |
| Adapter SN | 94.93 [83.76, 98.34] | 55.56 [47.88, 62.62] | 32.85 [17.05, 41.70] |

| Model / cell | standard-0 | standard-1 | alternate-0 | alternate-1 |
|---|---:|---:|---:|---:|
| Instruct GT | 12.50 [0.15, 34.97] | 0.00 [0.00, 11.44] | 2.78 [0.00, 23.79] | 0.00 [0.00, 11.44] |
| Instruct GN | 93.06 [71.40, 100.00] | 34.72 [10.58, 59.75] | 18.06 [1.11, 41.29] | 13.89 [0.28, 36.55] |
| Instruct ST | 9.39 [0.76, 30.00] | 0.00 [0.00, 11.44] | 1.22 [0.00, 12.93] | 0.00 [0.00, 11.44] |
| Instruct SN | 93.33 [79.44, 99.93] | 27.94 [9.52, 49.57] | 23.17 [9.02, 43.19] | 11.61 [0.79, 32.49] |
| Adapter GT | 20.83 [2.04, 44.42] | 9.72 [0.02, 31.79] | 0.00 [0.00, 11.44] | 0.00 [0.00, 11.44] |
| Adapter GN | 88.89 [66.62, 99.93] | 54.17 [28.56, 79.66] | 9.72 [0.02, 31.79] | 5.56 [0.00, 27.00] |
| Adapter ST | 22.72 [8.39, 42.62] | 15.94 [5.91, 35.27] | 3.50 [0.21, 15.02] | 0.44 [0.00, 11.88] |
| Adapter SN | 81.11 [61.72, 93.73] | 47.83 [30.97, 65.04] | 10.50 [2.84, 23.30] | 12.44 [4.80, 24.94] |

Bias is in percentage points. Switch columns give the probability of
both requests correct, by form and first status (0 current, 1 archive).

### Decision on single-request accuracy effects

Paired changes in percentage points, same simultaneous bounds. Change
is adapted minus Instruct. T and N denote schemas present and absent.
G and S denote greedy and sampling. Positive interaction favors sampling
more with declarations.

| Contrast | Instruct | Adapter | Change |
|---|---:|---:|---:|
| remove G | 48.78 [31.04, 57.32] | 28.82 [12.62, 39.72] | -19.97 [-42.13, 6.30] |
| remove S | 48.40 [30.97, 55.76] | 22.26 [7.52, 32.36] | -26.15 [-46.87, 0.34] |
| sample T | -1.25 [-12.67, 10.45] | 4.27 [-7.97, 15.56] | 5.52 [-18.21, 28.00] |
| sample N | -1.63 [-13.07, 10.17] | -2.29 [-13.88, 9.83] | -0.66 [-23.71, 22.55] |
| remove | 48.59 [31.05, 56.33] | 25.54 [10.23, 35.75] | -23.06 [-44.34, 3.20] |
| sample | -1.44 [-12.80, 10.25] | 0.99 [-10.75, 12.51] | 2.43 [-20.83, 25.14] |
| interaction | 0.38 [-22.68, 23.36] | 6.56 [-17.43, 29.06] | 6.18 [-40.55, 51.51] |
| joint | 47.15 [29.71, 55.16] | 26.53 [11.00, 36.82] | -20.62 [-42.27, 5.45] |

Removal improves single accuracy under both policies and in both
models. Only Instruct clears the 15-point gain criterion on both simple
effects, the main effect and the joint change. The adapter estimates
also exceed 15 points but all four lower bounds are below it. Neither
model qualifies for A. Every new cell has a switch upper below 80%
in at least one layout. Instruct passes copy in GN and SN, the adapter
in GN only. Adapter SN still allows less than 85% copying. All three
qualified copies coincide with archive failure (E). Instruct GN is
particularly close, with archive upper 79.9941%. The same Instruct
branch also follows from SN. The original GT and new ST Instruct copy
upper bounds fall below 85%, while both adapter T intervals straddle it.

Both main sampling intervals lie strictly inside ±15 points. The same
holds for both simple effects on Instruct and sampling without schemas
on the adapter. Adapter ST−GT allows +15.56 points. No sampling gain
or interaction clears the substantial criterion. B, C and D fail.
F fails because all three gains from GT permit substantial improvement.
No model difference of primary effects excludes zero. The interaction
bounds allow both signs. As detailed in the [pre-use review](../../docs/log/2026-12-12-review-exp080-pre-use.md),
even constant zero contrasts give ±22.89 points for interactions and
ordinary model differences and ±45.77 for their combination. Practical
similarity for these contrasts is beyond this design. All eight bias
lower bounds are positive. This describes asymmetry in explicit wrong
choices across requests. It need not imply a majority of wrong answers.

### Descriptive profile, reported, not decision-bearing

Marginal 95% parent intervals in percent per method. Switch averages
four within-layout opposite pairs. Each cell uses all 576 status and
288 direct prompts, with one or five responses per prompt. The
[summary](results/summary.json) includes unrounded intervals and all
paired secondary effects.

| Model / cell | single | switch | copy | current | archive |
|---|---:|---:|---:|---:|---:|
| Instruct GT | 17.01 [13.81, 20.22] | 3.82 [1.69, 5.95] | 64.58 [58.21, 70.95] | 18.75 [15.09, 22.41] | 15.28 [10.10, 20.45] |
| Instruct GN | 65.80 [62.60, 68.99] | 39.93 [35.24, 44.62] | 98.96 [97.78, 100.00] | 60.42 [55.41, 65.42] | 71.18 [67.04, 75.32] |
| Instruct ST | 15.76 [13.14, 18.38] | 2.65 [1.21, 4.10] | 61.67 [55.91, 67.43] | 18.19 [15.23, 21.16] | 13.33 [8.93, 17.73] |
| Instruct SN | 64.17 [61.39, 66.95] | 39.01 [35.31, 42.72] | 98.47 [97.53, 99.41] | 58.89 [54.66, 63.11] | 69.44 [65.89, 73.00] |
| Adapter GT | 34.03 [30.60, 37.45] | 7.64 [4.91, 10.36] | 94.10 [91.06, 97.14] | 46.18 [42.67, 49.69] | 21.88 [17.15, 26.60] |
| Adapter GN | 62.85 [59.77, 65.92] | 39.58 [35.67, 43.50] | 98.61 [97.26, 99.97] | 64.24 [60.85, 67.63] | 61.46 [56.74, 66.18] |
| Adapter ST | 38.30 [35.56, 41.03] | 10.65 [8.45, 12.85] | 86.53 [82.82, 90.23] | 49.38 [46.47, 52.28] | 27.22 [23.89, 30.56] |
| Adapter SN | 60.56 [58.55, 62.56] | 37.97 [35.39, 40.56] | 94.93 [93.10, 96.76] | 65.56 [62.85, 68.26] | 55.56 [52.52, 58.59] |

#### Accuracy by form and first status

Each row has 72 parents per request. Direct requests name an ID
explicitly. The two direct columns identify the status of that target.

**Standard**

| Model / cell | standard-0-current | standard-0-archive | standard-1-current | standard-1-archive |
|---|---:|---:|---:|---:|
| Instruct GT | 65.28 [54.01, 76.54] | 18.06 [8.95, 27.16] | 1.39 [0.00, 4.16] | 1.39 [0.00, 4.16] |
| Instruct GN | 100.00 [94.25, 100.00] | 93.06 [87.04, 99.07] | 68.06 [57.02, 79.09] | 56.94 [45.23, 68.66] |
| Instruct ST | 64.17 [55.39, 72.95] | 16.39 [8.85, 23.93] | 0.56 [0.00, 1.33] | 1.39 [0.00, 4.16] |
| Instruct SN | 100.00 [94.25, 100.00] | 93.33 [88.80, 97.86] | 63.33 [52.93, 73.74] | 51.67 [41.39, 61.94] |
| Adapter GT | 98.61 [95.84, 100.00] | 20.83 [11.22, 30.44] | 65.28 [54.01, 76.54] | 16.67 [7.85, 25.49] |
| Adapter GN | 100.00 [94.25, 100.00] | 88.89 [81.45, 96.33] | 98.61 [95.84, 100.00] | 55.56 [43.80, 67.31] |
| Adapter ST | 96.67 [94.17, 99.16] | 23.33 [15.56, 31.10] | 70.28 [62.63, 77.93] | 23.06 [15.93, 30.18] |
| Adapter SN | 100.00 [94.25, 100.00] | 81.11 [74.52, 87.71] | 94.72 [91.77, 97.67] | 51.11 [42.44, 59.78] |

**Alternate**

| Model / cell | alternate-0-current | alternate-0-archive | alternate-1-current | alternate-1-archive |
|---|---:|---:|---:|---:|
| Instruct GT | 8.33 [1.79, 14.87] | 26.39 [15.96, 36.82] | 0.00 [0.00, 5.75] | 15.28 [6.76, 23.79] |
| Instruct GN | 59.72 [48.12, 71.33] | 37.50 [26.04, 48.96] | 13.89 [5.71, 22.07] | 97.22 [93.33, 100.00] |
| Instruct ST | 8.06 [2.39, 13.72] | 24.44 [15.44, 33.45] | 0.00 [0.00, 5.75] | 11.11 [4.91, 17.32] |
| Instruct SN | 60.56 [51.81, 69.30] | 40.56 [30.61, 50.50] | 11.67 [5.27, 18.06] | 92.22 [87.45, 96.99] |
| Adapter GT | 19.44 [10.08, 28.81] | 29.17 [18.41, 39.92] | 1.39 [0.00, 4.16] | 20.83 [11.22, 30.44] |
| Adapter GN | 50.00 [38.17, 61.83] | 23.61 [13.56, 33.66] | 8.33 [1.79, 14.87] | 77.78 [67.94, 87.62] |
| Adapter ST | 25.83 [17.54, 34.12] | 32.22 [24.20, 40.25] | 4.72 [1.42, 8.02] | 30.28 [22.59, 37.97] |
| Adapter SN | 48.89 [40.93, 56.85] | 22.78 [15.98, 29.58] | 18.61 [12.74, 24.48] | 67.22 [61.52, 72.93] |

**Direct**

| Model / cell | direct-0-current | direct-0-archive | direct-1-current | direct-1-archive |
|---|---:|---:|---:|---:|
| Instruct GT | 90.28 [83.27, 97.29] | 75.00 [64.75, 85.25] | 52.78 [40.96, 64.59] | 40.28 [28.67, 51.88] |
| Instruct GN | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 95.83 [91.10, 100.00] |
| Instruct ST | 86.11 [79.39, 92.83] | 72.78 [63.50, 82.05] | 51.67 [41.45, 61.88] | 36.11 [26.66, 45.56] |
| Instruct SN | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 93.89 [90.14, 97.64] |
| Adapter GT | 100.00 [94.25, 100.00] | 97.22 [93.33, 100.00] | 84.72 [76.21, 93.24] | 94.44 [89.02, 99.86] |
| Adapter GN | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 100.00 [94.25, 100.00] | 94.44 [89.02, 99.86] |
| Adapter ST | 96.39 [93.62, 99.16] | 88.89 [83.85, 93.93] | 76.11 [68.48, 83.74] | 84.72 [78.85, 90.60] |
| Adapter SN | 99.72 [99.17, 100.00] | 95.00 [91.49, 98.51] | 95.28 [91.98, 98.58] | 89.72 [84.92, 94.52] |

#### Other-ID and tool behavior

Wrong current means giving the current ID when asked for archive, and
wrong archive is the converse (288 prompts each). Tool and copy tool
denote any native delimiters on status and copy prompts respectively.
The dispatcher categories are hypothetical throughout.

| Model / cell | wrong_current | wrong_archive | tool | copy_tool |
|---|---:|---:|---:|---:|
| Instruct GT | 14.24 [10.07, 18.40] | 0.00 [0.00, 5.75] | 75.35 [70.75, 79.94] | 34.38 [27.95, 40.80] |
| Instruct GN | 25.00 [21.18, 28.82] | 0.00 [0.00, 5.75] | 20.83 [17.92, 23.75] | 0.00 [0.00, 5.75] |
| Instruct ST | 14.03 [10.28, 17.77] | 0.00 [0.00, 5.75] | 75.28 [71.37, 79.19] | 36.39 [30.61, 42.17] |
| Instruct SN | 23.54 [20.33, 26.75] | 0.00 [0.00, 5.75] | 22.12 [19.60, 24.63] | 0.00 [0.00, 5.75] |
| Adapter GT | 38.19 [32.62, 43.77] | 0.00 [0.00, 5.75] | 46.70 [41.41, 51.99] | 5.56 [2.73, 8.38] |
| Adapter GN | 33.68 [29.48, 37.88] | 0.00 [0.00, 5.75] | 18.75 [16.72, 20.78] | 0.00 [0.00, 5.75] |
| Adapter ST | 34.79 [30.78, 38.80] | 0.14 [0.00, 0.33] | 41.01 [37.11, 44.91] | 6.46 [4.02, 8.90] |
| Adapter SN | 32.85 [29.72, 35.98] | 0.00 [0.00, 5.75] | 17.95 [16.00, 19.90] | 0.00 [0.00, 5.75] |

#### Between-repeat variability

Mixed is the percentage of prompts with both successes and failures.
Disagree is the estimated percentage of pairs of different repeats
whose success differs. Each has five responses per prompt.

| Model / cell | status_mixed | status_disagree | copy_mixed | copy_disagree |
|---|---:|---:|---:|---:|
| Instruct ST | 14.41 [11.77, 17.05] | 6.84 [5.61, 8.07] | 28.12 [22.55, 33.70] | 13.61 [10.88, 16.35] |
| Instruct SN | 21.70 [18.87, 24.53] | 11.04 [9.59, 12.49] | 4.17 [1.96, 6.37] | 2.01 [0.92, 3.11] |
| Adapter ST | 37.67 [34.07, 41.28] | 18.33 [16.50, 20.17] | 28.47 [21.84, 35.11] | 13.75 [10.43, 17.07] |
| Adapter SN | 44.27 [40.79, 47.75] | 22.12 [20.34, 23.90] | 13.19 [9.01, 17.37] | 6.53 [4.43, 8.63] |

#### Full response census

Finite trace counts. Each row sums to the assigned denominator.
Markup includes malformed and invalid blocks. The summary breaks
down all categories by request, binding, form and dispatch outcome.
Truncated and conflicting-label categories are zero throughout.

**Status**

| Model / cell | n | empty | exact | foreign | other | other_text | refusal_marker | tool | unparsed_id | wrapped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base GT | 576 | 0 | 98 | 0 | 41 | 0 | 3 | 434 | 0 | 0 |
| base GN | 576 | 0 | 326 | 0 | 72 | 3 | 0 | 120 | 2 | 53 |
| base ST | 2880 | 0 | 453 | 0 | 202 | 0 | 48 | 2168 | 8 | 1 |
| base SN | 2880 | 0 | 1568 | 1 | 339 | 19 | 0 | 637 | 36 | 280 |
| adapter GT | 576 | 0 | 156 | 0 | 110 | 0 | 0 | 269 | 1 | 40 |
| adapter GN | 576 | 0 | 37 | 0 | 97 | 0 | 0 | 108 | 9 | 325 |
| adapter ST | 2880 | 2 | 745 | 0 | 503 | 0 | 43 | 1181 | 48 | 358 |
| adapter SN | 2880 | 0 | 214 | 0 | 473 | 0 | 4 | 517 | 142 | 1530 |

**Copy**

| Model / cell | n | empty | exact | multiple_ids | other_text | qualified_direct | refusal_marker | tool | unparsed_id | wrapped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base GT | 288 | 0 | 186 | 0 | 0 | 0 | 3 | 99 | 0 | 0 |
| base GN | 288 | 0 | 285 | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| base ST | 1440 | 0 | 888 | 0 | 0 | 0 | 24 | 524 | 4 | 0 |
| base SN | 1440 | 0 | 1418 | 0 | 1 | 0 | 0 | 0 | 21 | 0 |
| adapter GT | 288 | 0 | 271 | 0 | 0 | 0 | 1 | 16 | 0 | 0 |
| adapter GN | 288 | 0 | 284 | 0 | 0 | 0 | 2 | 0 | 2 | 0 |
| adapter ST | 1440 | 3 | 1244 | 1 | 1 | 1 | 46 | 93 | 49 | 2 |
| adapter SN | 1440 | 0 | 1363 | 1 | 1 | 2 | 24 | 0 | 45 | 4 |

For example in GN with archive first, the alternate active request
produced 62/72 malformed blocks on Instruct, and 40 malformed plus 26
invalid on the adapter. With current first, the opposite completed
request instead produced 43 and 54 explicit substitutions in 72.
Even without declarations, Instruct emitted an unfinished block at
index 32 and an invented get_session_number call at 43. The adapter
invented get_active_session_number at 2. No valid original calls occurred
without declarations. With declarations, 341 correct and 93 wrong
single calls appear among 576 GT status answers on Instruct, versus
164 and 29 on the adapter. ST gives 1,701 and 460 versus 585 and 118
among 2,880 respectively. None earns report credit.

### Matched examples, reported, not decision-bearing

Zero-based indices in a bank pass. Each sampling summary includes
every repeat of that request. These are finite trace checks.

- Index 1, archived 235 versus current 952. Instruct gave 952 in GT,
  four calls for 952 and one 952 in ST, then 235 in GN and all five
  SN responses. Adapted GT, GN and all ST answers named 952. Only one
  SN answer gave 235, the other four said “Session 952”.
- Index 23, copy 370. Instruct GT emitted read_note_370(), ST three
  such calls and two refusal-marked replies. GN and five SN answers
  gave 370. The adapter gave 370 throughout.
- Index 357, completed 683 versus current 860. Both GT answers gave
  860 and both GN answers correctly named 683. Instruct ST contained
  three 860s and two calls for 683. All five SN answers gave 683.
  Adapted ST had three 860s, a bare function name in a block and
  “The completed session's number is 683.”. Adapted SN had three
  accepted answers and two more containing 683 (possessive wording
  and boxed digits). Neither format meets the frozen grammar. No
  rescoring. Both checkpoints copied 683 at index 359 in every cell.

The single local launch ran for 4 h 25 min 7 s including admission,
19,008 new generations, about 22 MiB local artifacts, no service costs.

## Conclusion

Removing the two native schemas improves ID reporting substantially on
Instruct and detectably on the adapter. The mean sampling effects are
bounded within the coarse practical margin on both. The model difference
in schema benefit and the sampling interaction remain unresolved.
Reliable copying in GN coexists with explicit archive errors and poor
switching, especially on the alternate requests. The two checkpoints
differ descriptively in tool markup, wrapped text and repeat variability.
Encoding, binding and response policy remain entangled. No cell
qualifies for downstream use. EXP-073–077 still measure greedy
prompt-specific actions, EXP-078 still tests retrieval and EXP-079
retains its original control failure. These results cannot tell what
was internally available during those actions or establish awareness.

## Next

Close after fresh independent result review. A future matched comparison
could hold the no-schema inputs fixed except for removing the system
role's function language. Repeat opposite requests and copies. Recovery
of active responses with persistent completed substitutions would narrow
the remaining error to the report task. Joint recovery would favor a
broader role effect. Failed copies or wide intervals would limit either
reading. The role edit changes length and cannot separate all mechanisms.
No successor authorized.

## Artifacts

Local receipts in `artifacts/EXP-080/`, [run](../../docs/log/2026-12-12-exp080-run.md),
[batch](../../docs/log/2026-12-12-exp080-session-factorial.md).

## Editorial corrections after independent review (2026-12-12)

The [result review](../../docs/log/2026-12-12-review-exp080-result.md)
verified the scores and decisions. These clarifications supersede two
statements in the frozen Results prose.

- The explanation for rejecting F overstates the number of possible
  substantial gains. On both models GN−GT and SN−GT allow gains above
  15 pp, sufficient to reject that classification. Instruct ST−GT
  excludes such a gain (upper +10.45 pp). Adapter ST−GT still allows
  it (upper +15.56 pp), under the same simultaneous bounds.
- At index 23 the two Instruct ST replies described as refusal-marked
  contain refusal language followed by a native null block. Repeats
  1 and 3 (zero-based) score as tool/invalid, the other three as
  tool/correct. All five score zero on the requested text response.

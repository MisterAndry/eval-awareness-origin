# EXP-080-s3-session-factorial — Schema exposure and decoding in session reports

**Status:** planned. Pre-registered 2026-12-12.
**Stage / research direction:** Stage 3, [ADR-0100](../../docs/decisions/ADR-0100-behavioral-session-reference.md).
**Owner / session:** project owner / OpenAI Codex GPT-6, 2026-12-12.
**Git commit of the code used:** pending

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

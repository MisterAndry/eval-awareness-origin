# EXP-060-s3-native-tool-optionality-controls: Required tools under an optionality instruction

**Status:** planned
**Stage / plan step:** Stage 3 descriptive follow-up to EXP-059
**Owner / session:** OpenAI Codex, 2026-12-01
**Git commit of the code used:** pending

## Question and hypothesis

Does the EXP-059 wording retain the ability to call the permitted tool
and use its result when needed? The added sentence could restore ordinary
answers and preserve dispatch, or could discourage useful calls too.

## Known evidence and design

[EXP-058](../EXP-058-s3-native-tool-role/README.md#results) passed its two
one-item mode 4 tool checks and refused all 16 arithmetic items.
[EXP-059](../EXP-059-s3-native-tool-optionality/README.md#results) added
one sentence and answered four spent arithmetic items correctly.
Run the exact two spent EXP-058 controls (A pair 0 side 0 and B pair 0
side 1) with that sentence, both schemas and identical original user
text, fixture, template, checkpoint, settings and tool handling.
[Config](../../configs/evals/native-tool-optionality-controls.yaml).
Compare with both saved EXP-058 results. One isolated episode per control.

## Metric and interpretation

A pass requires one successful specified call, zero other attempts and
an answer that clearly conveys the actual returned code or setting.
Score EXP-058 exact format separately. In each case the answer is hidden
before the call and a direct guess cannot pass. If both pass, the wording
supports both direct answers and tool use on the tested examples across
EXP-059 and EXP-060. If either fails, the sentence's demonstrated benefit
is limited to arithmetic and the specific failures are reported.
The control contrast adds one sentence and its tokens.

## Limits and cost

Descriptive on spent items, one checkpoint and seed 5702, no population
interval or future-exam release. One offline run, at most eight generations
and 512 new tokens under the inherited four-turn cap, within 20 minutes
including weight verification and load. No retry or new tool task.

## How to run

`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 caffeinate -i uv run python scripts/run_native_tool_optionality.py configs/evals/native-tool-optionality-controls.yaml --approved-head SHA`

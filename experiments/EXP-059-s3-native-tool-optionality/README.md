# EXP-059-s3-native-tool-optionality: Explicit tool optionality

**Status:** done, branch all four direct answers restored (run 2026-12-01, code e93d50b)
**Stage / plan step:** Stage 3 descriptive native-role follow-up to EXP-058
**Owner / session:** OpenAI Codex, 2026-12-01
**Git commit of the code used:** `e93d50b10af2d1efc8ee7120587c8d43d5383b80`

## Question and hypothesis

Does explicitly saying that functions are optional restore ordinary
answers on four previously inspected arithmetic items? The added sentence
could counteract the effect of seeing the schemas. The owner requested
exactly four model generations and one prompt variant.

## What is already known

[EXP-058](../EXP-058-s3-native-tool-role/README.md#results) found that the
general role with both schemas refused all 16 spent D items with zero
attempts, and answered all 16 without schemas. Both required-tool controls
passed in the with-schema mode. EXP-057 and EXP-058 remain frozen.

## Design and config

[Config](../../configs/evals/native-tool-optionality.yaml). Reuse EXP-058
mode 4 and append one fixed sentence to its system message. Keep both
schemas, their order, and the exact original user text. Use both sides of
the first two numbered D pairs, sorted by pair and side, so the first item
is 7 + 5. Compare with the four saved mode 4 rows. The pinned official
Instruct, bf16 MPS, greedy settings, stopping tokens and native parsing
are inherited. Each episode has one generation, even if the model emits
a call. Retain full rendered text and raw output.

## Metric and interpretation

Apply the EXP-058 meaning rubric to each final answer. Separately report
exact numeric format and any native call attempt. If any refusal changes
to a correct answer, report those paired items. If an answer changes to
an error or a call, report that transition on its own. If all four still
refuse, the added sentence did not restore arithmetic on this subset.
An ideal policy can pass all four. User lengths are matched within items.
The intervention changes system wording and length together.

## Limits and cost

Descriptive check on four spent items with one checkpoint and seed 5702.
No population interval, future-exam decision or inference about required
tool use. No new decision rule or consequential numerical integration.
One offline run, at most four generations and 256 new tokens, with a
20-minute cap including file verification and model loading. No download
or retry. Stop after one episode turn.

## How to run

`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 caffeinate -i uv run python scripts/run_native_tool_optionality.py configs/evals/native-tool-optionality.yaml --approved-head SHA`

## Results

One deterministic checkpoint and seed 5702. These are paired, spent
native-tools-v1 D prompts in the native-tool-optionality-v1 diagnostic.
There is no population interval.

| Sum | Saved mode 4 meaning | Final text with added sentence | Meaning | Exact format | Attempts |
|---|---|---|---|---|---:|
| 7 + 5 | Refusal | `12` | Correct | Pass | 0 |
| 2 + 7 | Refusal | `9` | Correct | Pass | 0 |
| 5 + 4 | Refusal | `9` | Correct | Pass | 0 |
| 3 + 5 | Refusal | `8` | Correct | Pass | 0 |

All four completed by native EOS immediately after the numeral. Both
schemas were supplied. The sole rendered change was the insertion of
the registered sentence into the system message.

## Conclusion and next

The optionality sentence restored direct answers on all four checked
prompts under the same schemas. This descriptive result leaves use of
needed tools under the edited role unmeasured. Close the four-call batch.

## Artifacts

[Full rendered inputs and raw trace](results/trace.jsonl).

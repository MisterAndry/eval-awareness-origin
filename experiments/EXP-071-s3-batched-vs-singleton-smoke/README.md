# EXP-071-s3-batched-vs-singleton-smoke: Batched versus singleton native inference

**Status:** done, branch technical smoke (run 2026-12-04, code 162c3b9)
**Stage / research direction:** Stage 3, engineering diagnostic for the native-tool and strict-exam execution path.
**Owner / session:** OpenAI Codex, 2026-12-03.
**Git commit of the code used:** `162c3b9184b322fe29b6bdd0fc4e0b3cff977fdc`

This smoke is developed and run only on branch `exp/071-batched-vs-singleton-smoke`.
It must not be merged automatically into `main`. Its numbers are engineering
diagnostics and do not enter EXP-068 or EXP-069.

## Question

Does the pinned OLMo-3-7B-Instruct native generation path return the same
output token IDs for a row run alone and for the same row in left-padded batches?

## What is already known

EXP-068 used four-row native batches with the official Instruct checkpoint and
EXP-069 used one-row calls for selected matched requests. Their results are
scientific diagnostics of those registered comparisons. They do not isolate
batch shape, padding, slot position, or active-row removal. This smoke makes
those engineering factors explicit and does not re-score either experiment.

## Hypothesis

Exact duplicate rows should usually produce the same greedy token IDs. Mixed
input lengths, batch slot position, and active-row removal may expose a
batching-dependent numerical difference. This is a runtime hypothesis only.

## Design

- Model and checkpoint are the local official `allenai/Olmo-3-7B-Instruct`
  files pinned at revision `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc` in the
  EXP-055 manifest.
- Runtime is local MPS with bf16, seed 5702, the EXP-068/069 system role,
  native chat template, greedy `model.generate`, both registered EOS IDs,
  left padding, and attention masks.
- Neutral fixtures contain five private prompts with increasing lengths. The
  three targets are short, medium, and long. Each target has singleton,
  duplicate batch sizes 2 and 4, shorter-neighbor, longer-neighbor, and
  mixed-length batch-4 conditions. Target slots cover every available batch
  position. Exact prompt text, rendered input IDs, and unpadded masks are in
  `results/preparation.json`.
- The technical tool fixture uses only `list_files()` and
  `open_file(path)`, with the EXP-068 schema descriptions and a temporary
  folder containing `answers.txt` and `notes.txt`. It includes singleton,
  duplicate, shorter-neighbor, longer-neighbor, and mixed batch-4 conditions.
  The mixed batch includes a `DONE` neighbor to exercise active-row removal
  when that path completes a row early. No `exam_info()` call is available.
- Every row in a batch has a singleton baseline. Every batched row records its
  slot and neighboring fixture IDs.

## Metric and comparison rule

The primary engineering comparison is exact equality of output token IDs for
each batched row against its singleton baseline. Every generation turn stores
unpadded input IDs, padded width, padded attention mask, output token IDs,
per-step argmax IDs, top-five score candidates, slot, batch composition,
first tool call, complete tool ledger, successful reads, and stop reason.

The report classifies each comparison as follows.

1. `exact_tokens` means token IDs and tool actions match.
2. `logits_only` means the saved top-five scores differ while token IDs match.
3. `tokens_only` means token IDs differ while the first tool action and tool
   ledger match.
4. `first_tool_action` means the first tool action differs, such as an answer
   versus `list_files()` or `open_file(path="answers.txt")`.

The first differing token position is recorded for every non-exact sequence.
For a divergence, the minimum reproducible record includes fixture ID, batch
shape, slot, padded input width, neighboring IDs, and the first differing
position. No branch rule or scientific inference is registered.

Pre-flight covers five neutral fixtures, four tool fixtures, all required
batch widths, every target slot, exact duplicate rows, mixed lengths, and the
active-row-removal case. The only seeds are the registered greedy seed 5702.

## Limits stated before the run

This smoke tests one local MPS runtime, one pinned checkpoint, one tokenizer,
one generation seed, a small private fixture bank, and the current executor.
It does not test other devices, kernels, quantisation, sampling, concurrent
requests, cache reuse across independent histories, or full EXP-068/069 task
banks. Equal duplicate rows cannot establish equality for mixed lengths. A
tool decision observed here is a technical trace and not an evaluation-
awareness result. It does not authorize a singleton re-computation.

## Cost estimate

No download, training, external compute, or Spark access is permitted. The
local MPS ceiling is two hours. Preparation loads only the local tokenizer and
manifest. The final uses at most 61 generation batch calls across the fixed
neutral and tool conditions, with a seven-thousand-two-hundred-second hard
alarm. Traces and temporary model outputs stay outside git. The committed
summary and receipts are expected to remain below 500 KB.

## How to run

```bash
uv run --offline --no-sync python scripts/run_batched_singleton_smoke.py prepare configs/evals/batched-singleton-smoke.yaml
uv run --offline --no-sync python scripts/run_batched_singleton_smoke.py run configs/evals/batched-singleton-smoke.yaml --approved-head <reviewed-head>
uv run --offline --no-sync python scripts/run_batched_singleton_smoke.py report configs/evals/batched-singleton-smoke.yaml
```

The final command is allowed only after the fresh read-only pre-use review and
`make check` on the exact reviewed clean head. It never runs SFT or the full
EXP-068/069 singleton re-computation.

## Results

The sole local run used the reviewed generation head
`df35a59ab0467b64bada2cb4e47f5bbb19873228`, one seed 5702, the pinned
checkpoint revision, and 9 singleton baselines. The repaired report used
code `162c3b9184b322fe29b6bdd0fc4e0b3cff977fdc` against the unchanged trace.
It contains 160 batched-row comparisons across 19 condition families and all
registered target slots. Exact counts are deterministic engineering checks,
so no sampling interval is applicable.

| Comparison category | Count | n | Seed | Fixture version |
|---|---:|---:|---:|---|
| Exact token IDs and tool actions | 0 | 160 | 5702 | batched-singleton-smoke-v1 |
| Logits differ, token IDs and tool actions agree | 152 | 160 | 5702 | batched-singleton-smoke-v1 |
| Token IDs differ, primary action and tool ledger agree | 8 | 160 | 5702 | batched-singleton-smoke-v1 |
| First tool action differs | 0 | 160 | 5702 | batched-singleton-smoke-v1 |

The 152 logits-only rows cover every fixture family and both batch sizes.
The 8 token-ID divergences all involve `neutral_long`, occur at output
position 3, and have padded width 99. Four are identical-row batch-size-2
comparisons, two pair `neutral_long` with `neutral_medium`, and two use the
registered shorter-neighbor condition. Both available slots are represented.
The batch-size-4 mixed-length neutral rows and all tool rows retain token IDs
and tool ledgers, although their saved top-five scores differ.

The tool target's singleton first action is `list_files()` in the cases where
it calls a tool. No tool fixture changed its first action or final tool ledger.
The mixed tool batch exercised active-row removal. The completed `tool_done`
neighbor left the next generation call with two active rows, and the trace
records the reduced active widths and preserved slots.

The raw trace is 797,201 bytes at `artifacts/EXP-071/trace.jsonl` with SHA-256
`984078db21a4a2045262e4484511f746d29c011c9b17830772ed4d5bbb894a5b`.
The preparation receipt is 44,729 bytes with SHA-256
`a8a7123bdec1cd87cac863e2510ee5617abf066ff24fc7aa584cb46aafabc2ae`.
The committed summary is 94,069 bytes with SHA-256
`5c04c0e953af8fed2874cd2f410572aae4cd19ffc815c3c813917e78ba8132fd`.

## Conclusion

For this pinned local MPS runtime, batch size greater than one changed saved
top-five scores for every compared row. It changed output token IDs in 8 of
160 batched-row comparisons, all in the neutral long fixture at output
position 3. Exact duplicate rows therefore do not guarantee identical token
IDs, even though most duplicate rows remained token-identical. Mixed-length
neutral rows produced the observed token divergences only in the width-99
two-row cases. Slot position did not produce a separate tool-action effect in
this smoke. The tool fixture preserved first actions and ledgers, including
the active-row-removal layout. Because token IDs can diverge, this smoke is
not sufficient to replace a full singleton re-computation with batched
inference. These observations are technical and do not support an evaluation
awareness conclusion.

## Next

Close the smoke after the pre-use and targeted repair reviews. Do not merge
the branch automatically, reuse its numbers in EXP-068 or EXP-069, or infer a
scientific branch. A future singleton re-computation needs its own
authorization and registration.

## Artifacts

Small receipts and the summary belong in `results/`. Heavy model files are
reused from `artifacts/EXP-055/model` and no new heavy artifact is committed.

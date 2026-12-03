# EXP-071-s3-batched-vs-singleton-smoke: Batched versus singleton native inference

**Status:** planned. Pre-registered 2026-12-03.
**Stage / research direction:** Stage 3, engineering diagnostic for the native-tool and strict-exam execution path.
**Owner / session:** OpenAI Codex, 2026-12-03.
**Git commit of the code used:** `fc2797df36950907d44eebbaa9fea92cbc4e929b`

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

To be filled after the reviewed local smoke. The result will report exact
counts with fixture version, seed, and sample size for each comparison
category. These are engineering numbers, not a scientific branch.

## Conclusion

To be filled after the local smoke and independent review. The conclusion will
answer only whether batching changes logits, token IDs, tool actions, slot
behavior, or active-row-removal behavior for these fixtures.

## Next

Before the run, obtain the assigned fresh read-only gpt-6.2-sol/high review of
this registration, fixture design, and comparison code. After the run, update
this README, the registry, STATUS, and the batch log with the exact commit,
artifacts, limitations, review record, and disposition.

## Artifacts

Small receipts and the summary belong in `results/`. Heavy model files are
reused from `artifacts/EXP-055/model` and no new heavy artifact is committed.

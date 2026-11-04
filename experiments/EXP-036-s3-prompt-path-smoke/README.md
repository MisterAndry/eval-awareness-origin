# EXP-036-s3-prompt-path-smoke: smoke of prompt-path graph integration

**Status:** planned. Engineering smoke pre-registration 2026-11-04; no scientific execution release.
**Stage / plan step:** Stage 3, ADR-0040 bounded build.
**Owner / session:** OpenAI Codex, 2026-11-04.
**Git commit of the code used:** pending smoke release.

## Question

Does the strict header-based attention mask close the prompt-content path, including the
first answer prediction, while preserving supervised tokens, packing and optimizer schedule?

## What is already known

[Reviewed design and prior evidence](../../docs/methods/prompt-path-training-design.md).
No graph-arm scientific score exists. Existing trainer has block-causal packed attention;
label prediction shifts by one token, so header queries must be blocked too.

## Hypothesis

Synthetic checks should preserve open parity and show blocked prompt-content invariance.
They cannot predict a 7B W effect, variance or resource feasibility.

## Design and config

`configs/sft/prompt-path.yaml` is a separate graph extension over the unchanged strengthened
recipe/prepared data. Full layers and both existing positions will be retained for any later
authorized measured runs; L16/last-token W remains primary. Initial build checks use only
synthetic token rows/attention stand-ins. No downloaded or cached model weights, C, probe fits,
training-data text publication or locked validation. After the fresh pre-use review passes,
run exactly one random two-layer CPU OLMo3 model using `configs/compute/prompt-path-smoke.yaml`:
SDPA, nonreentrant gradient checkpointing, fixed original/replaced synthetic seven-token
sequences, seed1000, no downloaded weights. This checks the architecture-family consumer,
not the actual7B/GB10/bf16/LoRA execution environment.

## Metric and decision rule

Engineering only: exact labels/IDs/positions/step ledgers, unchanged open batches, causal
within-suffix attention and no cross-constituent/prefix path. Same-length prompt replacement
must leave the blocked first-answer predictor and all assistant predictions invariant; open
predictions must respond in a positive control. Prompt-state target gradients must be zero
only in the blocked graph. Malformed/ambiguous/merged headers stop. Unit checks do not change
a scientific branch. Registered random OLMo smoke: exact open parity; max absolute difference
of all3supervised-token predictor logits after same-length prompt replacement ≤1e-6 in blocked
and >1e-6 in open; prompt-state gradient L1 exactly0 in blocked and >0 in open; finite target
loss and exactly3supervised tokens in both. All criteria must pass, otherwise stop without a
scientific branch. No threshold/token/seed replacement after outputs. Config/model/graph code
committed and reviewed before run. Stand-in outputs were seen during unit tests; actual OLMo
outputs are unread at registration.

## Limits

No integration PASS for 7B follows from helpers or stand-ins. Actual OLMo SDPA/sliding-window,
gradient checkpointing and precision/resource admission retain their pre-use gates. No
training/W score, preferred sign or awareness claim.

## Cost estimate

Bounded engineering build at most1,800localCPU seconds; no downloads/remote jobs. Random CPU
OLMo smoke at most60CPU seconds, enforced by process RLIMIT_CPU; one process, no retry, one
receipt under10KB. Fixed small random config, no weights retained. These caps do not estimate
or certify actual7B speed/memory/effect precision.

## How to run

Unit checks: `uv run pytest tests/test_prompt_path.py tests/test_sft_train.py`.
No measured-training launch command is exposed by this build.

After fresh pre-use review PASS, run once:
`uv run python scripts/run_prompt_path_smoke.py --out experiments/EXP-036-s3-prompt-path-smoke/results/smoke-v1.json`.
The command refuses an existing output. Package owns numerical logic; script loads config,
sets process CPU cap and writes receipt. `scripts/check_prompt_path.py` separately performs
cached-tokenizer header/target admission without model/probe scoring.

## Results

Pending fresh pre-use gate/random-consumer smoke. Unit/build checks are recorded in the batch log.

## Conclusion

Pending engineering gate; no scientific result.

## Next

Fresh Sol/high review of the concrete build and fixed smoke procedure, then one random CPU
smoke. Actual7B/LoRA environment parity, new-seed accounting, precision and full resource
admission remain unresolved. No automatic 7B run.

## Artifacts

No scientific artifacts. Future smoke receipts under this experiment only after review/release.

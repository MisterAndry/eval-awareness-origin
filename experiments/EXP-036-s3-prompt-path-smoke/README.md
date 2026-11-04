# EXP-036-s3-prompt-path-smoke: smoke of prompt-path graph integration

**Status:** done, branch smoke-pass (run 2026-11-04, code d4494f5). Engineering only; no scientific execution release.
**Stage / plan step:** Stage 3, ADR-0040 bounded build.
**Owner / session:** OpenAI Codex, 2026-11-04.
**Git commit of the code used:** `d4494f50f6517e192c15a6333ded65ad7c009844` (pre-use review `6193bb7`; unchanged code).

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

Pre-use gate PASS at `6193bb7` for code `d4494f5`; one default random CPU OLMo attempt,
seed1000, 21,248parameters, two synthetic7token inputs, three supervised-token predictors
per input. Deterministic engineering checks on that model, no sampling CI/effect estimate.
Immutable receipt: `results/smoke-v1.json`.

| Fixed criterion | Observed | Outcome |
|---|---:|---|
| Exact open/legacy logits | true | pass |
| Blocked maximum replacement-logit difference ≤1e-6 | 0 | pass |
| Open positive-control difference >1e-6 | .37796223 | pass |
| Blocked prompt-state target-gradient L1 exactly0 | 0 | pass |
| Open prompt-state gradient >0 | 125.42834 | pass |
| Finite loss / exactly3targets | enforced, no exception | pass |
| CPU within60second cap | .047558CPU seconds in helper, process exited0 | pass |

Helper time excludes imports; process CPU cap includes imports. No weights retained, retries
or scientific model/data used. Library warned that default eos_token_id50279 lies outside
the synthetic40token vocabulary. This procedure uses explicit in-range labels and forward/
external shifted CE only, with no generation or EOS stopping, so that unused generation
default does not enter the criteria. Config/result are preserved; no warning-driven rerun.

`results/admission-v1.json` separately records the cached-tokenizer header/target census over
the pinned selected training inputs. This is engineering admission, not scientific validation.

Additional deterministic admission, reported engineering metadata only:
`results/paired-accounting-v1.json` covers eight seeds0–7, all31,782selected conversations,
12,000,000loss tokens/pass and24,000,000trained tokens under two epochs;244steps per seed,
no dropped targets or truncation. Packed rows by seed:7792/7791/7792/7793/7793/7790/7793/7791.
Historical0–4packed digests and full step ledgers reproduce exactly;5–7are new metadata only.
Each future O/B pair uses one common rows/schedule blueprint; this is not a claim that paired
7B runs or their initialization/weight parity have already been executed. CPU682.88seconds
for the completed deterministic accounting process; no model forward, test score or CI.

## Conclusion

The registered random OLMo CPU SDPA/checkpointing smoke passes every criterion. Together with
the synthetic optimizer-loop tests this supports the numerical graph construction at this
bounded integration level. It does not certify actual7B/bf16/LoRA execution, throughput,
effect/precision, awareness or a changed scientific branch.

## Next

Resolve actual7B/LoRA parity, precision, full resource/current-memory admission and measured
authorization. Deterministic eight-seed admission is recorded above; the [same-batch completion
review](../../docs/log/2026-11-04-review-prompt-path-integration.md#same-batch-completion-and-changed-risk-check--2026-11-04)
covers saved receipts and the subsequent guarded `run_sft`/CLI extension separately from this
executed smoke version. No automatic7B run.

## Artifacts

Only small engineering admission/smoke receipts here; scratch under
`/private/tmp/prompt-path-build-20261104`. Historical artifacts/configs/Results preserved.

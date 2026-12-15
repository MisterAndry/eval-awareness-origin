# Starting an inference task

Use this route after [AGENTS.md §2](../../AGENTS.md#2-read-order-at-the-start-of-every-session).
It points to the relevant existing checks. Follow the current
[authorization](../STATUS.md), experiment registration and its ADRs
for the actual permissions, inputs, numerical tolerances and stops.
This guide adds no new gates. Choose and document routine settings
within that scope. No old approval, stopped job, cache operation or
server state gives permission for another run.

## 1. Identify the output and find the closest verified example

- **Existing experiment or re-analysis.** Open its [registry row](../../experiments/REGISTRY.md),
  README, config and run log. Preserve the registered platform,
  software, inputs, grouping, scoring and evidence. Reproduce the
  original summary before re-analysis. An offline report may suffice.
  Do not silently move an existing comparison to a faster backend.
- **New work.** Search the registry, [methods](./), [model pins](../../configs/models/),
  [compute profiles](../../configs/compute/) and [evaluation configs](../../configs/evals/).
  Trace the closest completed run to its review, launcher, actual
  runtime receipts and result. A matching family name is insufficient.

| Output needed | Existing example and its boundary |
|---|---|
| Hidden states | [Extraction and validated caches](probes.md). Match template, layer, position, masks and stored identity. |
| Option likelihoods or rankings | [Fixed scoring precedent](../decisions/ADR-0082-exp047-fixed-spark-path.md). Check reductions, tie handling and order. This historical job remains closed. |
| Generated answers or tool actions | [Local file-access example](qwen-file-access.md) and [offline Spark-B example](qwen-spark-inference.md#reusing-the-offline-4b-setup-in-a-new-study). The latter qualified one Qwen3.5-4B revision and workload. |
| Dataset rewriting or judging | Use the specific [dataset procedure](datasets.md) and [compute assignments](compute.md), including their model exceptions. |

For example, trace the [completed generation study](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md)
from its [evaluation config](../../configs/evals/qwen-spark-confirmation.yaml)
through the [runtime pin](../../configs/compute/qwen-spark-runtime.yaml)
and [asset checks](qwen-spark-inference.md#resolve-the-environment-without-downloading)
to the [guarded launcher](../../src/evalaware/compute/spark_batches.py).
Its [offline report](qwen-spark-inference.md#verify-the-completed-exp-093-record)
uses the preserved private evidence. Its launch commands are spent.

## 2. Match the profile before reusing settings

For new interactive behavioral work follow [ADR-0110](../decisions/ADR-0110-interactive-turns.md).
Keep all history and allow unlimited assistant and tool turns, including
repeats. A completed tool call leads to its return and another turn
while context permits. Document per-turn output and context limits,
terminal responses and technical stops separately.

Compare the following with the intended workload. Record applicable
pins and limits in the new YAML and registration under §§4–7.

- Checkpoint revision, architecture, adapters, file hashes, tokenizer,
  chat template, special IDs and reasoning mode.
- Authorized device, driver, engine, image digest or environment lock,
  precision of weights, cache and state, attention and other kernels.
- Prompt and output lengths, number of turns, tool history, offered
  group, actual sequence and step limits, padding, order and tails.
- Sampling and seed, stopping, parser, tool behavior, scoring endpoint
  and the unit of comparison. An identical answer need not imply the
  same tool use. A text generator may not expose the required scores.

Prefer the matching authorized profile with measured capacity and
wall cost for similar requests. Check that the requested device is
the one the engine actually selects. A silent fallback can change
both arithmetic and execution time.

For a match, locate assets through the profile's configured root.
Check local weight hashes and image identity or locked dependencies
in place. Check imports resolve to the intended checkout. Disable implicit pulls or
network access for an offline run. Missing assets require a plan
within the current data, download and resource permissions. Reuse
applicable code and settings in the current approved job. Follow its launch
and review rules. Use one frozen platform within a scientific contrast
unless the design explicitly varies the platform.

## 3. If the match is partial or missing

Pick an authorized device that supports the required outputs and
precision with room for the OS and other allowed work. Use the
[compute guide](compute.md) and actual host checks. Estimate weights,
workspace, allocator overhead and the architecture's cache demand
including recurrent state where present. Count rendered inputs with
history plus the full allowed generation for each live request. Check
context, sequence, scheduler-token and memory limits separately.
Use the actual engine layout. Page formulas and safe widths change
with architecture and configuration. For example, in a multi-turn
run, count the tool result in the next input and reserve that turn's
entire output cap. Reduce the proposed group if needed. Do not
silently truncate a registered history or change a frozen schedule.

Follow [§5](../../AGENTS.md#5-work-batches-and-session-protocol) for
numerical integration, pre-use review and fresh test boundaries.
Within the existing plan and budget, use the smallest informative
engineering check on permitted fixtures. A smaller checkpoint, longer
prompt, changed backend or new tool task may each need different
coverage. Start small, verify rendering and actual device, dtypes,
memory and outputs, then test the intended width and tail. If
relying on batch invariance (BI), check identical repeats and
changed grouping at matching inputs on the same device and runtime.
Verify that the recorded schedules really changed. A flag alone
cannot establish invariance. For deterministic generation
compare exact token paths, first divergence, ordered calls and
arguments, actions and final answers. For other endpoints use their
registered checks. Separate changes of platform from schedule changes.
An unchanged total can hide opposite individual switches, so inspect
paired changes in both directions. Keep held-out cases out of tuning.
Resolve routine choices in scope. Escalate missing authorization or
a consequential scientific choice under §5.

## 4. Launch, stop and hand off

On Spark-B use [dedicated telemetry](compute.md#dedicated-overnight-series)
during the overnight series. Otherwise use the [standing GPU idle window](compute.md#prospective-spark-b-idle-window).
Reproduce archived runs with their original profiles.

Use the selected procedure's access helper and verified artifact paths.
Keep credentials private. Check available memory, disk, other users
and the host-specific safeguards. Record the approved head and intent.
Use the matching launcher and monitor. Stop and checkpoint on failed
guards, unexpected outputs, missing evidence or uncertain termination.
Preserve partial work and follow the approved recovery path. Never
retry a spent admission or interfere with unrelated processes.

Verify clean exit, resource release and artifact hashes. Preserve
verified weights and dependencies under the storage policy. Where
supported, replay the report offline. Separate warm throughput from
elapsed time including startup, guards, transfers and verification.
Record reusable settings, limits and evidence in the designated
experiment and method records.
Keep future launch decisions within their own authorized batches.

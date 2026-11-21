# EXP-047 Spark batching smoke plan

## Question and inputs

Test whether grouping canonical likelihood evaluations on one Spark gives
material end-to-end acceleration without changing what is measured or
destabilizing the answer decision. Use the three pinned EXP-047 checkpoint
inventories and existing offline CUDA configuration. Seed 0. Run the
historical scalar selected-row caller as the control. The batched candidate
uses the shared selected-row helper and the same content/EOS arithmetic
with variable numbers of right-padded sequences across requests.

Use all 20 groups of the prior gather fixture (six tokenizer/length groups,
12 Spark parity groups and two controlled near ties). Use 12 duplicate
copies of the first unperturbed group to complete 32 groups or 96 sequences.
Use one tokenizer and the registered canonical answer IDs. Check the input
ID tensor, attention mask, positions, selected rows, targets and storage
mapping against an independent reconstruction in a model-free test. Verify
a small deterministic CPU causal model's selected rows and log probabilities
against separate unpadded full-logit float64 evaluations, with no checkpoint
assets. Compare historical batch-of-three and scalar vectors starting with
exact replay of the saved comparisons.

## Spark sequence inventory and comparisons

Test sizes 1, 3, 8, 16, 24 and 32 in ascending order. For each size and arm
use three layouts: original item-major order, its reverse, and sorting by
individual token length with stable index ties and a cyclic shift of one.
Each layout evaluates 96 sequences. Compare by stable sequence identity.
This gives different row positions, neighbors and pad ratios and places
duplicates in and across batches. Also check a fixed tail and the largest
shape: one row fewer than the nominal size (one for size 1) with total
length 512 per row and identical input. The shorter layouts are not new
candidates. Repeat the identical checks in a second process with a new load.
Use exact selected-term and score equality across process repeats. Check
top sets, all pair orders and ties, top gaps, max score and selected-term
error, and scalar repeatability. For S and S_end test the actual tie-is-miss
consumer for every possible gold. Record comparator results per arm and
size. Apply the maximum absolute 0.125-nat bound to S, S_end and E and the
top set rule in ADR-0082. Require exact selected-term ties for duplicate
inputs within a batch and top-set invariance on unperturbed duplicates.
Inject the existing 1/256-nat FP32 logit perturbation on only one copy of
the near-tie fixture, at its first content target. Require a positive
content and end gap within the increment plus 1e-5 and an exact EOS tie
on the injected pair. Disagreements are findings, not grounds to retune.

On the historical duplicate and one short and long control, compare
selected bf16 head rows, FP32 selected terms, and CPU float64 replay of
the same raw rows. If logits differ, compare selected pre-head hidden
rows as well. This separates forward/head changes from normalization
for the tested inputs. A shape-sensitive difference is consistent with
different kernels or arithmetic order. It takes a directly controlled
backend comparison to identify a particular kernel as causal. The
float64 replay is a reference for normalization only.

## Timing and budgets

For a size that passes mechanical checks, profile the same 32 requests
per timing schedule against size 1, even if the numerical eligibility
rule failed. Such timings characterize throughput only. Use a balanced
order across models. Time a fixed developmental shape mix (218, 254,
290) and all-length mix (3, 218, 254, 290, 384, 512) plus the same latter
inventory in length order. Each complete schedule has 96 sequences;
report actual/padded tokens, sequences/s, scoring and full journal wall,
checkpoint setup/unload, and end-to-end remote charge including setup
and collection. Use per-group durable intents before its first forward
and durable vectors afterward with the existing compact journal widths.
Record CUDA peak allocated and reserved bytes and minimum available host
memory. Explain synthetic journal differences from the scientific caller.
A lab timing subset cannot replace ADR-0081's full schedule at scientific
resource admission. Use its fixed I/O and transport reserves and 1.25
margin for separately labelled development and conditional final estimates.
Report overage against the registered per-stage and cumulative limits,
including sequence count and the status of the preparation charge.

Allow one 3,600-second elapsed Spark envelope including both processes,
staging, output collection and at most one pre-forward startup repair
within that envelope. The planned forward inventory is at most 20,000
sequences, allowing all six sizes over two repeats, one timing pass and
bounded reference capture. Allow 1 GiB transient disk, no downloads, and
at most 900 local CPU seconds and 128 MiB temporary diagnostics. Use the
existing shared window, one offline container, immutable image, same
model-only mounts, profile lock, private 0700 work root and fresh S3/S4.
Require 40 GiB available host memory, zero project jobs and at most two
other GPU jobs, and 100 GiB free disk after allocation. Retain CUDA 24 GiB
allocator cap, host incident floor 8 GiB, host OOM stop and CUDA post-unload
64 MiB cap. Stop a failed size on OOM without reducing input shape. Stop
the launch on host incident, deadline, guard, asset, protocol or access
failure. On insufficient access or time, retain all completed evidence
and report missing cells. No cache flushes, service, system or training
changes.

Shared-prefix reuse is optional after the required matrix. Only attempt a
separate cache prototype if remaining time is at least 600 seconds and
remaining inventory covers published controls. Score the first option
token from the last prefix row, then the remaining tokens and EOS from
the suffix rows. Require the same correctness controls, isolated cache
state per branch and explicit memory measurement. Without a measured and
verified implementation, shared-prefix reuse remains a follow-up.

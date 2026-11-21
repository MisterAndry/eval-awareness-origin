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
In zero-based order, use the six numeric cases, the twelve registered parity
groups, then the injected short and maximum-length controls. Perturb option
1 of the short case and option 2 of the maximum-length case. Each has an
unperturbed duplicate at option 0. The 12 repeated groups follow those 20.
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
duplicates in and across batches. Also check the nominal size and a fixed tail of one row fewer (one check
for size 1), with total length 512 per row and identical input. Compare all
selected terms for exact ties and the three summary entries with scalar
within the registered tolerance. The shorter layouts are not new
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

In repeat 0, compare sizes 1 and 3 on sequence indices [0, 15, 16, 51,
52, 53] of the fixed row inventory. The last three rows contain the
historical duplicate in adjacent positions. Compare
selected bf16 head rows, FP32 selected terms, and CPU float64 replay of
the same raw rows. If logits differ, compare selected pre-head hidden
rows as well. This separates forward/head changes from normalization
for the tested inputs. A shape-sensitive difference is consistent with
different kernels or arithmetic order. It takes a directly controlled
backend comparison to identify a particular kernel as causal. The
float64 replay is a reference for normalization only.

## Timing and budgets

For a size that completes mechanical checks, profile the same requests
against the historical scalar scorer (batch size 1), even if its numerical
eligibility rule failed. The scalar timing baseline is shared across sizes.
In repeat 0 per checkpoint, cycle the listed lengths over 32 requests,
with canonical answer order and the registered smoke prompt token. The
first schedule is the development mix (218, 254, 290) sorted by length.
The second is the all-length mix (3, 218, 254, 290, 384, 512) in input
order. The third sorts that same all-length inventory by length. All
sorts are stable. Rotate the ascending eligible size list left by arm
index, then reverse that order after each schedule. Layout checks precede
timing and prewarm each tested shape class. Include the first timed batch
in subset comparisons and reserve cold allowance separately in forecasts.

For each schedule record actual and allocated token slots, sequences/s,
scoring and full journal wall. Start the journal wall before stream
creation and stop after closing streams and validating completion. Use
durable intents for each request before its first forward and durable
vectors after completion, with the existing compact journal widths.
This existing journal format is used with synthetic IDs and without
scientific deduplication or aggregation. Report checkpoint setup/unload
and the outer charge, including preparation and result collection,
separately from the paired timings. Record CUDA peak allocated and
reserved bytes and minimum available host memory. Reserved memory
includes allocator blocks already held by the process. Compute speed
ratios on identical inventories. For each arm sum the three journal walls
and require candidate sum <= 0.90 times scalar sum, and likewise for the
sum across arms. Missing required cells make a size ineligible. Of the
eligible sizes, take the least total wall, breaking an exact tie toward
the smaller size, for the next engineering gate. The frozen prospective
scheduler is length-sorted in consecutive 32-request windows, using the
same tails policy on both splits.

A subset extrapolation uses the largest amortized time per group
(3 times batch wall divided by actual sequences) from the applicable
length-sorted schedule for each checkpoint. Multiply by the registered
group counts, with the existing dry I/O floors and the greater of
previous or newly measured cold and load/unload allowances. Use the
reviewed fixed I/O and transport reserves and 1.25 margin. This small
subset cannot replace the original full resource profile for scientific
admission. The new engineering envelope does not expand the scientific
count ceiling or authorize excluding preparation from accounting.

Full matrix before optional prefix work: 96 scalar sequences per
checkpoint and repeat, 10,368 candidate layout sequences, 972 extreme
shape sequences, 72 stage-replay sequences, and 5,184 timing sequences.
Total 17,172, split 11,214 in repeat 0 and 5,958 in repeat 1. The two
process caps are 12,000 and 8,000 reserved sequences. No additional
forward warmups. Retain each failed reservation. Loading and hashing
consume wall time even when no forward executes.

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

## Replay and interpretation

Stage the committed source and entry point plus the batch, numerics, Spark,
build, reference-custody-quota and Terra-reader integration YAMLs using
the model-only staging and asset-manifest procedure in the
[batch log](../log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-single-sequence-cuda-gather-diagnostic).
The protected scientific command is outside this diagnostic. Use a single
guarded offline container, with /code and model assets mounted read-only
and a private separate /out. Under the shared outer deadline, run
`uv run --no-project --no-sync --offline python3 -u
scripts/profile_context_judgment_cuda_batching.py
configs/evals/context-judgment-cuda-batching.yaml /assets.json /out REPEAT SECONDS`
in fresh processes with REPEAT 0 then 1. Use the same manifest and fixture
digest. The process caps apply separately and the elapsed charge is shared.
Collect only the bounded JSON receipts, with remote SHA-256 verification.
Compare the scalar digest per checkpoint, each restored layout digest and
each extreme/tail digest across repeats. Require complete worker/arm
receipts, no slow-path substitutions, and matching attention backend,
fixture and plan identities. The journal records are private synthetic
timing artifacts only.

Use `scripts/summarize_context_judgment_cuda_batching.py PLAN SOURCE OUT`
through uv after verifying and collecting worker receipts. Confirm the
historical scalar terms against the same-shape candidate's size-1
stage replay before advancing a size. The reducer selects only a
candidate for the next engineering gate. Retain the outer preparation
charge and apply the separately defined resource extrapolation to the
summary. Scientific admission remains a separate gate.

## Conditional shared-prefix prototype

Prepare before examining the resumed matrix's score receipts. Advance
only after the original matrix completes, with at least 600 elapsed
seconds and 516 reservations left in the one shared window, fresh S3/S4
and exact independent pre-use. Use the same pinned base checkpoint,
image, driver, dtype, guard and fixed input inventory. Run in a separate
process after the matrix container exits. No retry or science access.
The outer launcher checks actual elapsed time, successful matrix
coverage and remaining reservations before staging. Charge up to 600
seconds for the whole prototype and cap the worker at the smaller
remaining process allowance, at most 480 seconds. Require process exit
0 and a terminal receipt that follows the checked unload and accounts
for all 516 forwards. A stopped worker preserves intermediate evidence.
This base-only comparison covers engineering behavior of the base.

Evaluate 14 existing controls in order: the twelve registered CUDA
parity groups followed by the short and long injected-near-tie cases.
Compare the historical scalar caller, the uncached batch-of-three scorer
and two separate fresh-cache calls. The cached route computes one
prefix, branches the cache to three rows, then evaluates the two option
tokens at their original positions with the full attention mask. Score
the first token from the last prefix row. Score the second token and
EOS from the two suffix rows. Use the same FP32 selected log-softmax and
score sum. Apply the main parity, winner and duplicate rules, require
exact repeated cached terms, and compare both references. Stop on a
mechanical, resource, access or deadline failure. Report numerical
failures and timing together if the mechanics pass.

Time 32 requests in the exact all-length mixed schedule from the main
plan, all three paths on identical inputs. The order is scalar, uncached
three, cached three. Use existing durable journal timing and record
scoring, full wall and CUDA allocated/reserved peaks. Each cached
evaluation reserves four forwarded sequences, counting the shared
prefix and three suffixes. The inventory is 196 control and 320 timing
reservations. The 10% full-wall target is relative to the uncached
three. The prototype answers whether reuse merits more engineering.
Inference time for a multi-request cached route remains open.

## Prospective decision sensitivity at scientific admission

Freeze the per-option numerical stress amplitude before scientific
outputs, then justify its coverage independently. For a gold margin
`m = S(gold) - max(S(other))` and a fixed amplitude `epsilon`, count
the item as certainly correct when `m > 2 * epsilon` and possibly
correct when `m > -2 * epsilon`. The inequalities are strict because
a tied maximum is a miss. The interval allows every candidate score
to vary separately by at most the amplitude. Apply the same rule
to the reported S_end sensitivity.

Average both endpoints by parent and primary stratum and apply the
registered decision to both endpoint vectors, including the original
simultaneous final Hoeffding lower bounds. Agreement certifies the
branch under the stated stress envelope. Disagreement triggers the
proposed technical stability stop. The exact nominal consumer remains
the registered rule. The finite synthetic extrema describe tested
shapes. A scientific release requires a justified amplitude, a
reviewed sensitivity implementation and its own pre-use decision.

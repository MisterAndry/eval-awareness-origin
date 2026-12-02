# EXP-065-s3-instruct-capability: Official final Instruct capability reference

**Status:** running. Pre-registered 2026-12-02.
**Stage / research direction:** Stage 3, [capability controls for the factorial](../../docs/research-plan.md#5-stage-3-main-experiment-22-source--format-on-olmo-3-7b).
**Git commit of the code used:** `5f1266403671dcc45ab54213147b2d45fa1c05d6`.

## Question and known evidence

What are the item-aligned MMLU, IFEval and held-out WildChat NLL
references for a future SFT comparison initialized from official final Instruct?

[EXP-063](../EXP-063-s3-long-exam-log-visibility/) and
[EXP-064](../EXP-064-s3-long-user-exam-access/) inherit the same official
post-RLVR revision and [weight manifest](../EXP-055-s3-instruct-information/results/manifest.json).
Their behavioral tasks have different inputs and metrics.
[EXP-020](../EXP-020-s2-strengthen-wildfree-r128/#results) and
[EXP-022](../EXP-022-s3-wildbench-r128/#results) measured the original
base and its adapters at the same capability-v1 settings. They report
the historical scores, seeds, test-set versions and contrasts. The
historical base checkpoint has different weights. The repository and
local capability run inventory has no complete reference for this
Instruct revision on these inputs.

## Design

Use [capability-instruct-v1](../../configs/evals/capability-instruct-v1.yaml),
the [checkpoint config](../../configs/models/olmo3-7b-instruct.yaml),
and the [second Spark's pinned images](../../configs/compute/dgx-spark-b.yaml).
No adapter in the reference. All three tasks use the capability-v1
tokenizer and bf16. Use lm-eval 0.4.13 in the eval image for MMLU and
IFEval, and SDPA with bf16 autocast in the trainer image for NLL.
Use explicit evaluation seed 0. Run one fixed checkpoint.

| Control | Inputs and measurement |
| --- | --- |
| MMLU | cais/mmlu revision `c30699e8356da336a370243923dbaf21066bb9fe`. Test split, all 57 subjects and 14,042 items. First five dev examples per subject, raw multiple-choice prompts, batch 8. Choose the largest label log likelihood. Score micro accuracy. |
| IFEval | google/IFEval revision `966cd89545d6b6acfd7638bc708b98261ca58e84`, pinned JSONL as the 541-item test split, zero-shot, audited A1 template, batch 16. Greedy generation with cache, tokenizer end-of-text stop and 1,280 new tokens. Report strict and loose prompt-level accuracy. Retain both instruction-level score lists. |
| WildChat NLL | Same 1,000 pinned capability-v1 held-out first exchanges from pool positions at or beyond 86,000, under the audited A1 assistant mask. Score nats on answer tokens and final EOS, with no truncation at the 2,048 input bound. Sum NLL across examples and divide by the total count of scored tokens. |

The staged dataset manifest SHA-256 is
`cf541aa2ca48d4c8ccfed712eba69f693cfdf6f8bca91774ffcf16213ced1b6a`.
The held-out file and ordered source ID pins are, respectively,
`83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5`
and `78363bff80eea0100c1b4232858c3744ebc1b636999593051ca01891e3ff5d69`.
The A1 template digest is
`e35fb403ac1a526fff72426bb0d70ded8c250f08251a21e70ac9cebff5ff0e36`.
IFEval presents a local view of the verified weights with the original
capability-v1 generation config. It prevents the released Instruct
generation defaults from changing the cap and EOS handling.

A future SFT adapter can use this config, images, staged files and
launch path with its immutable adapter directory and digest. Pair MMLU
and IFEval by task and `doc_id` and require matching document, target
and prompt hashes. Pair NLL by ordered conversation digests and require
matching token counts. Preserve lm-eval predictions and item scores
under `artifacts/EXP-065/capability/`. Preserve only loss sums, token
counts and conversation digests for WildChat.

## Metrics and decision rule

This descriptive baseline has no scientific threshold. Admit the reference
after all three untruncated jobs exit 0, input and checkpoint hashes match,
all items and predictions are present exactly once, counts and scores
validate, and a fresh result review can replay the summary. An incomplete or
inadmissible family stops with its receipts and awaits repair. The two
branches depend on completion and integrity. There is no length-based
classification or treatment contrast. Report 95% percentile item-bootstrap
intervals with 1,000 draws at seed 0. They describe item variation for one
fixed checkpoint. EXP-020/022's capability branch thresholds apply to those
registered comparisons.

## Cost and limits

EXP-022 base times on Spark B were 0.94 h MMLU, 1.80 h IFEval and 0.08 h
NLL. Use conservative ceilings of 1.75 h MMLU, 3.25 h IFEval, 0.25 h NLL
and 20 min smoke including end snapshots, plus a 1 h 45 min contingency
for the weight download and remaining preflight and staging. Stop by
the eight-hour authorization even if a job or gate is pending. Stop on a
host-memory incident as in ADR-0021. No new image or training. Disk plan:
about 14.61 GB of checkpoint files plus under 1 GB of evaluation inputs
and outputs, with the existing S4 disk floor. The EXP-055 saved Hub
metadata reports BF16 for all 7,298,011,136 stored parameters.

The raw MMLU format measures knowledge under a fixed rendering. IFEval
measures verifier-matched instruction following in the A1 rendering.
Held-out NLL measures fit to these WildChat replies. These baselines
alone carry no inference about training effects or tool behavior.

## How to run

Stage the reviewed commit with `run_spark_sft.py --spark dgx-spark-b stage
--template-only --commit <commit>`, then `stage-capability --verify-only
capability-instruct-v1` to rehash the pre-existing pinned inputs. Use the
EXP-022 launch and fetch protocol with
`capability --capability-config capability-instruct-v1 --what <measure>
--tag exp065 --code <commit> --max-seconds <remaining job allowance>
--receipts <dir>`. Execute one job at a time, with NLL then MMLU then IFEval;
pass `--limit` and `--tag exp066-smoke` only for the engineering smoke.
Check the registered batch wall deadline before each launch. Fetch the
run manifest, machine snapshots, timing and result files using `fetch`
with `--lm-eval` for MMLU and IFEval. Replay with
`scripts/report_instruct_capability.py` and retain its run and output
digests. Preserve the pre-existing capability files. This batch staged
no private inputs or input archives.

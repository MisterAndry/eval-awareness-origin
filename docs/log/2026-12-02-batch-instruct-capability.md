# 2026-12-02: Official Instruct capability reference batch

## Entry and authority

OpenAI Codex GPT-6 coordinator, precise serving variant undisclosed.
Clean main at `d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018`; isolated branch
`exp/instruct-capability-baseline` in a writable worktree. Read AGENTS.md,
STATUS and its linked EXP-063/064 log, the applicable roadmap stage,
the registry, EXP-020/022 and ADRs 0021 and 0024. Active main batch uses
the local MPS checkout. EXP-065 and engineering smoke EXP-066 are the
next free IDs after EXP-063/064. One writer; fresh read-only OpenAI
gpt-6.2-sol/high independent reviewers authorized for the required gates.

Owner authorized eight hours on the second Spark for checks, smoke and
the three reference measures. The 09:26:31Z host check passed NLL
admission. The 09:27:27Z MMLU check failed on 41.9 GiB available against
56 GiB required. The pinned trainer and eval images were present.
The authorized work directory had no exact or model-family snapshot
and no matching config among six local checkpoint candidates.
Owner then explicitly authorized one guarded flush. The
[receipt](../../experiments/EXP-065-s3-instruct-capability/results/receipts/flush-2026-12-02T09-28-58Z-fbccaa3c.json)
shows 41.79 to 66.95 GiB, one other GPU process and HTTP 200 from
the shared service before and after. Owner explicitly authorized
downloading the same revision directly from Hugging Face on the Spark.
The 12 file pins come from EXP-055's fixed manifest and saved Hub
metadata. The three shards are 4,969,984,976, 4,981,161,496 and
4,644,917,240 bytes. All files total 14,605,767,559 bytes. EXP-055
took 31.4 minutes on the Mac. At the second Spark's prior measured
OLMo base transfer rate a comparable payload would take about 39 s.
The estimate leaves a 1 h 45 min envelope for download, staging and
other preflight. The transfer runs with the existing pinned trainer
image, a disk guard, an explicit revision and allowlist, and
post-transfer verification against every EXP-055 SHA-256.

Disposition: continue. Verify the download, exercise the offline
adapter and input paths, then submit the exact commit for pre-use
review. No model scores have been obtained for this reference.

## Verified weights and inputs

The [download receipt](../../experiments/EXP-065-s3-instruct-capability/results/receipts/download.json)
verifies all 12 files against EXP-055 and records 333 s on the existing
trainer image. The exact command used `huggingface_hub.snapshot_download`
with the pinned revision and the 12 manifest basenames as allow_patterns,
inside the pinned trainer image with the Spark's HF cache mounted.
The [input receipts](../../experiments/EXP-065-s3-instruct-capability/results/receipts/)
verify the two datasets and held-out file digests, MMLU and IFEval
cardinalities, and exact historical WildChat IDs and A1 token counts.
All 174 staged files already matched. No new copy of WildChat text was
sent or created for this batch. Historical capability run manifests
contain no complete result family for the Instruct revision.

The official Instruct native generation config requests both turn and
text EOS and has a default 32,768-new-token cap. The IFEval weight view
uses the archived capability-v1 generation config to preserve the
historical harness cap and tokenizer stop. MMLU and IFEval use the
same tokenizer pin as the historical runner. The WildChat mask and
ordered token counts reproduce EXP-022 exactly. The new launcher
mounts immutable inputs and runs on the pinned images with networking
disabled and the existing guarded wall-clock control.

The host ceiling starts at 09:26:31Z and expires at 17:26:31Z.
The next gate is an independent pre-use review on the exact
registration head, followed by the EXP-066 Spark smoke. Disposition:
review.

## Pre-use repair

The [fresh review](2026-12-02-review-instruct-capability-preuse-initial.md)
returned FIX-BEFORE-USE on `30f05a50cd83a63072ac0f376337aba995769c93`.
The successor opens each required cache file offline and verifies its
digest, including all three original tokenizer files. It preserves and
requires the generation smoke audit, verifies only the existing Spark
inputs, explicitly disables Docker pulls, and admits full runs only with
the bounded supervisor, S3 and recorded runtime evidence. No Spark
inference preceded the repair. Next is targeted exact successor review.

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
[receipt](../../experiments/EXP-067-s3-instruct-capability/results/receipts/flush-2026-12-02T09-28-58Z-fbccaa3c.json)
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

The [download receipt](../../experiments/EXP-067-s3-instruct-capability/results/receipts/download.json)
verifies all 12 files against EXP-055 and records 333 s on the existing
trainer image. The exact command used `huggingface_hub.snapshot_download`
with the pinned revision and the 12 manifest basenames as allow_patterns,
inside the pinned trainer image with the Spark's HF cache mounted.
The [input receipts](../../experiments/EXP-067-s3-instruct-capability/results/receipts/)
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

The [exact successor pre-use review](2026-12-02-review-instruct-capability-preuse-pass.md)
passed on `5f1266403671dcc45ab54213147b2d45fa1c05d6`. The exact
archive and A1 template were staged. The new verify-only launcher
rehashed 174 files on Spark and transferred none. The original
tokenizer's synthetic stopping check continued past 100265 and
stopped at 100257 using the installed lm-eval criterion.
Disposition: continue to EXP-066. No full job can start before the
complete smoke passes and the host admits the next job.

The first guarded smoke NLL launch admitted at 66.8 GiB. It wrote
four rows after 136.4 s of runner time, but the 120 s job allocation
caused the host controller to return 124. The attempt is retained in
`artifacts/EXP-066/capability/cap-nll-base-exp066-smoke` and excluded
from smoke admission. Retry once with a larger NLL job allocation,
a fresh tag and the same exact reviewed code, inputs and seed.
The original 20-minute smoke deadline still applies.
Test suite on the reviewed code passed (`make check`, 1,722 tests).

The owner authorized one guarded flush per pending job when its
admission fails on memory alone. Perform the normal health and
ownership checks and require a fresh passed S3/S4 receipt after
the flush. Take no action with a running project container.

The NLL smoke retry exited 0 in 129.4 s. Its four conversation
digests, four denominators and finite loss sums passed admission.
MMLU at 09:56:20Z failed its read-only S3 check at 52.2 GiB. No
container started for that attempt. Continue the two lm-eval smoke
jobs with the guarded flush authorization and a fresh tag
`exp066-smoke-r3`. The local batch artifacts are under the worktree's
`artifacts/EXP-066/capability`; the registered smoke window still ends
at 10:09:20Z. Disposition: continue.

## Resumption after smoke handoff

MMLU smoke on the reviewed head exited 0 after 165.7 s, and all 57
document, prompt and target hashes matched EXP-022. The local
post-fetch comparison initially split a historical JSON string on a
Unicode line separator. Replayed the saved output with newline-only
JSONL parsing and verified predictions and exact coverage. No MMLU
rerun was needed. The failed comparison interrupted the smoke sequence
before IFEval. The last Spark smoke container exited at 10:00:21Z.

The owner requested resumption at 12:10Z. Continue the pending IFEval
smoke only, within the remaining active smoke allowance, with a fresh
`exp066-smoke-r4` tag and a 12:18:45Z deadline. The idle interval used
no batch container time. The full 17:26:31Z batch deadline and measured
inputs are unchanged. Run all three full jobs only after the saved
IFEval audit and all historical input-identity comparisons pass.

The IFEval admission recovered from 44.57 to 66.97 GiB using the
authorized guarded flush. The resumed smoke exited 0 in 169.1 s.
All four prompt, document and target hashes matched EXP-022. The
runtime audit observed a 1,280-new-token budget, EOS ID 100257 in
all four rows and returned batch width 458. No host OOM event.
[EXP-066 admission](../../experiments/EXP-066-s3-instruct-capability-smoke/results/admission.json)
collects the three eligible smoke artifact identities, all at
reviewed code `5f1266403671dcc45ab54213147b2d45fa1c05d6`.
The full run launched NLL at 12:15Z after passing S3/S4 at 51.7 GiB.
The local coordinator runs NLL, MMLU and IFEval one at a time, stops
on failed admission or host incident, saves verified per-file copies,
checks all historical item identities, and replays the summary.
Next: fetch, evaluate the integrity rule and commission fresh
result review. Disposition: continue.

The full NLL run completed at 12:20:53Z. All 1,000 item digests and
token counts matched EXP-022 and the loss sums passed the validity
check. Runner time 290.0 s. The result file is retained in
`artifacts/EXP-067/capability/cap-nll-base-exp065/result/nll.json`
with SHA-256 `7266fcf7adb335ba5ee547af3a997580fbb357d5c504383ed9502c6e3034be0c`.
The MMLU preflight at 12:21Z found 51.0 GiB. The guarded flush's
read-only checks lost SSH and exited 10 before writing an intent,
so no flush was attempted. After the transport recovered, resume
the remaining MMLU and IFEval under the same exact code and original
deadline. Preserve the completed NLL result. Disposition: continue.

The NLL guarded launcher, actual launch body, pinned image, S3/S4,
revision, code and runtime receipt all passed full-run admission.
MMLU admission recovered by the permitted guarded flush at 12:23:10Z
(50.92 to 66.98 GiB, shared service HTTP 200 before and after). The
full MMLU job started under `cap-mmlu-base-exp065` from the same
staged head. Monitor it to exit, compare all saved IDs and prompt
hashes, then run IFEval only on fresh admission. Next: replay all
three from the saved outputs and obtain independent result review.

The full MMLU job exited 0 at 13:21:44Z after 3,484.2 s of runner
time. Fetched 57 checked sample files. All 14,042 document, prompt
and target hashes agree with EXP-022 and every item includes its
choice likelihoods and valid accuracy. Replayed the full launch,
image, S3/S4, timing and revision admission. IFEval's fresh health-
guarded flush restored 38.73 to 66.98 GiB before its full launch at
13:23Z. No follow-up inference outside the three frozen full runs.
Disposition: continue to IFEval completion and result admission.

## Full result and registration reconciliation

IFEval exited 0 at 14:52:29Z after 5,328.1 s of runner time. All 541
document, prompt and target hashes match EXP-022. All full item
records, launch identities, S3/S4 and runtime provenance were admitted.
No host OOM event. Repeated the reporter from scratch and reproduced
the full output byte for byte. Its SHA-256 is
`a45c7e2cd5fdf82a2b9a494fe6e32a7fa4716ac16249a047aa71f2654a56de8b`.
The compact pairing files reproduced the same point estimates.
See [results](../../experiments/EXP-067-s3-instruct-capability/README.md#results),
[execution](../../experiments/EXP-067-s3-instruct-capability/results/execution.json)
and [artifact identities](../../experiments/EXP-067-s3-instruct-capability/results/pairing.json).

Main advanced from `d5bc15a` to `1b95550` while the measured jobs
were active. Its new user log visibility batch reserved EXP-065.
Moved only the capability registration and local artifact folder to
EXP-067; smoke remains EXP-066. The archival pre-use review records
refer to the provisional ID used at their exact heads. The frozen
checkpoint, input and scoring configuration, reviewed run commit,
original Spark run names and output bytes are preserved. Reconcile
STATUS and REGISTRY with main in the worktree, then commission the
fresh independent result review. Disposition: review.

## Independent review and handoff

OpenAI Codex GPT-6 coordinator, precise serving variant undisclosed.
Run head `5f1266403671dcc45ab54213147b2d45fa1c05d6`, integrated result
head `8ab7c677711146904441fd6ccdbf784070f0fdb9`. The first fresh
result reviewer reproduced the report and reached a service usage
limit before issuing a verdict. After the owner resumed, a distinct
fresh [gpt-6.2-sol/high result review](2026-12-02-review-instruct-capability-result.md)
returned PASS on the exact integrated result head. No model job or
remote access followed the full run.

All three item-aligned capability controls are usable on the exact
checkpoint with the frozen settings. Replay SHA-256
`a45c7e2cd5fdf82a2b9a494fe6e32a7fa4716ac16249a047aa71f2654a56de8b`
agrees in the worker and review checks. The integrated `make check`
passed all 1,732 tests. Final STATUS and registry consistency checks
passed after closure. The outcome is a fixed-checkpoint reference for
future paired comparisons. It establishes no training effect.

The reviewed result integrated main `1b95550ec9082d1cee630f2a46abb78f931f3a6e`.
The final handoff incorporates main result commit
`bf245851b42c189f42c5a0fb54a35d1d75fd53c7`.
Only STATUS and REGISTRY are shared coordination files. The diff
contains no edits to EXP-063/064 or the new EXP-065 task and code.
The active main batch is preserved in STATUS. The owner can merge
`exp/instruct-capability-baseline` after the active batch closes.
A future session can use the EXP-067 reproduction command and checked
artifact manifest. No subsequent run is released. Disposition: done.

## 2026-12-02 main integration

OpenAI Codex GPT-6 coordinator. At owner request, merged
`exp/instruct-capability-baseline` at
`c6687b3e71f59f56952779ea270a7266cc5d5a08` into clean main at
`b1a659095124a532042b3370cd1ccaf9ddb14a0c` after EXP-065 closure.
The merge preserved the EXP-063 through EXP-065 records and the
EXP-067 summary at SHA-256
`a45c7e2cd5fdf82a2b9a494fe6e32a7fa4716ac16249a047aa71f2654a56de8b`.
The merged tree passed `make check` with 1,732 tests and Ruff.
The item predictions and raw run artifacts stay in the isolated
worktree, with locations and hashes pinned in the EXP-067 pairing
manifest. The completed reference is available for future authorized
paired work. Disposition: done.

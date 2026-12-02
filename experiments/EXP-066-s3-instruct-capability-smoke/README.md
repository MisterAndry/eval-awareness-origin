# EXP-066-s3-instruct-capability-smoke: Instruct capability smoke

**Status:** done, branch smoke-pass (run 2026-12-02, code 5f12664).
**Stage:** 3, engineering smoke for [EXP-065](../EXP-065-s3-instruct-capability/).
**Git commit of the code used:** `5f1266403671dcc45ab54213147b2d45fa1c05d6`.

## Question and design

Does the exact Instruct checkpoint enter the existing capability harness
offline on the second Spark? Use EXP-065's checkpoint, config, images,
prompts, scoring, batches and seed 0. Limit MMLU to the first item of
each of 57 subjects, IFEval to the first four prompts and NLL to the
first four eligible conversations. The smoke is capped at 20 minutes
across all three jobs, including startup and teardown, within EXP-065's
eight-hour budget. Preserve fresh attempt folders and timing.

## Admission

Require all pinned file SHA-256s, a passed S3/S4 check before each
launch, the exact command and image, exit status 0, and finite item
outputs with the exact expected subset IDs and positive NLL token
counts. Inspect MMLU prompts for all five dev examples, IFEval for the
A1 user and assistant-generation boundaries and the legacy generation
cap and stop, and NLL for agreement with the historical A1 mask
counts and hashed identities. Keep engineering checks and timing in
Results. The subset has no scientific scoring role.

## Results

Engineering admission passed at code `5f1266403671dcc45ab54213147b2d45fa1c05d6`.
The [admission receipt](results/admission.json) records all three
accepted runs, elapsed time and checked artifact digests. The second NLL
attempt had four finite rows matching EXP-022's loss-token counts and
ordered IDs. All 57 MMLU and four IFEval task, prompt and target hashes
matched EXP-022. IFEval stopped before the 1,280-token cap with the
archived EOS, token 100257, observed in all four rows. The one returned
batch had width 458. These are engineering observations.

The first NLL attempt timed out and was excluded. A read-only MMLU
admission failed on memory, then the guarded flush restored admission.
The eligible MMLU output was replayed unchanged after a local reader
was repaired. Work paused before the IFEval smoke. On the owner's
resumption the remaining IFEval smoke completed within the active
allowance. The [batch log](../../docs/log/2026-12-02-batch-instruct-capability.md)
records timings and bounds. Raw artifacts are in
`artifacts/EXP-066/capability/`. EXP-065 was released to the bounded full run.

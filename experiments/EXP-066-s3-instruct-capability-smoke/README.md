# EXP-066-s3-instruct-capability-smoke: Instruct capability smoke

**Status:** planned.
**Stage:** 3, engineering smoke for [EXP-065](../EXP-065-s3-instruct-capability/).
**Git commit of the code used:** Pending.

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

# EXP-047 independent assembly-recovery correction review

**FIX-BEFORE-USE** at `8de678d813a96c51f37feff101029f566b32fc84`.
Actual review release commit `81fc30e`. Fresh Sol 6.2/high with the same
requested model as the author, different effort and isolated context. The
auth-ready client preview matched its exact normalized pin. One polled
command completed with 13 passed and exit 0. Reported usage 29948 input,
2322 output and 11.052901 local CPU seconds.

The review accepts the exact plan binding and startup-error completion.
The original release Git path still derives from a resolved path. The fixed
repository-relative `material.json` lookup and symlink refusal are required
for any future admissible recovery. The actual frozen file is regular and
passed the existing exact author replay. The finding is a pre-use guard
defect, with no observed substitution or experiment outcome.

## Original accepted correction review receipt

```json
{
  "context": "session-165fd0f5fb08ed17",
  "input_tokens": 29948,
  "output_tokens": 2322,
  "process": "25067/1794989386275973000",
  "started_ns": 1794989386275973000,
  "ended_ns": 1794989484338421000,
  "input_sha256": "70accfc12c4354fa32ddb8aaca78d1e91d2b41c1ce514a31103fed94c984a8e2",
  "output_sha256": "cc30dd59e59a3110db29960e8dc9eff75b8ffccb09679a03c2f993566510783f",
  "journal_sha256": "71bf41bad0b05c132a7d7a9592c70e8cad8d165c7f2e295c8d9223fbdf7832a7",
  "answer": {
    "verdict": "FIX-BEFORE-USE",
    "review_head": "8de678d813a96c51f37feff101029f566b32fc84",
    "findings": [
      {
        "status": "blocking",
        "finding": "The original release check derives the Git lookup path from original.resolve(). If the release directory's material.json is a symlink to another file whose bytes match at both commits, load_plan can accept that file without comparing the authorized material.json blobs. The Git lookup must use the fixed repository-relative material.json path."
      },
      {
        "status": "resolved",
        "finding": "The plan bytes are compared with the plan blob at review_head. The accepted ADR is authenticated at the same commit."
      },
      {
        "status": "resolved",
        "finding": "A detached worker that encounters an OSError starting its command writes the startup diagnostic and publishes exit.json with code 127 and timestamps. The launcher also publishes a receipt if it cannot spawn the worker."
      }
    ],
    "evidence": [
      "The supplied tests cover regular-file plan and release mismatches and worker completion after successful and failed command startup.",
      "The supplied detached probes reported separate completion receipts with exit codes 0 and 127 after the launcher closed.",
      "The reported local replay recorded exact_git_objects=true, selection=0, input_tokens=10938, output_tokens=539, partial_bytes=455562583, and original_intent_ns=1794954816830052000. The separately reported scoped make check covered 29 selected tests and lint."
    ],
    "received_test": {
      "stdout": ".............                                                            [100%]\n13 passed in 0.25s\n",
      "exit_code": 0
    },
    "limits": [
      "The specified test ran once. Its output contains no Git HEAD identity, so the source assessment uses the supplied correction packet.",
      "The symlink finding comes from static inspection of load_plan. The authorized test command did not exercise that case or the subsequent custody checks with a substituted path.",
      "The replay, detached probes, and scoped make check were supplied observations. No material, author, reader, bank, secret, or score was inspected."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 11.052900999999999
}

```

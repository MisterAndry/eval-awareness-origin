# EXP-047 independent assembly-recovery pre-use review

**FIX-BEFORE-USE** at `bf26e841c0cf01a49c7df1bf70428dc3f030f8b8`.
Actual review release commit `dec3ea4`. Fresh OpenAI gpt-6.2-sol/high, same
requested model as the author with different effort and independent context.
The actual auth-ready preview matched its normalized pin. The original command
was polled to its completion, with 7 passed and exit 0. Reported usage 34876
input, 2884 output and 15.784249 local CPU seconds. The only independent scope
was pre-reader recovery. Two findings block the material release. The plan
and original release require Git-object binding, and the detached supervisor
must persist a result when its command fails to start. No rebuild was invoked.

## Original accepted pre-use receipt

```json
{
  "context": "session-508cda77eaebf3f1",
  "input_tokens": 34876,
  "output_tokens": 2884,
  "process": "24349/1794988808109784000",
  "started_ns": 1794988808109784000,
  "ended_ns": 1794988945673222000,
  "input_sha256": "d057ae50a99045b4857e90c130fe0f902fd37bcc52d4888bdc624b672da2682b",
  "output_sha256": "1c4dbffcfc5ea0b6a3442178612a90eca9acd999a8f75323853175e183c2675c",
  "journal_sha256": "7e296688b311190f3a8965dba3bef1f83e808453f302a04ca36ea355b9119256",
  "answer": {
    "verdict": "FIX-BEFORE-USE",
    "review_head": "bf26e841c0cf01a49c7df1bf70428dc3f030f8b8",
    "scope": "ADR-0059 pre-reader assembly recovery only. The review covered original release and author identity, context and journal replay, refusal on reader exposure or stop, archive staging, author and row reuse, original resource limits, retained client resolution, and detached local supervision. Scientific and semantic admission remain required.",
    "findings": [
      {
        "severity": "blocking",
        "location": "src/evalaware/blackbox/context_material_recovery.py, load_plan and reproduce_author",
        "finding": "The recovery plan is checked against current HEAD, while only the ADR is checked against review_head. The original material.json is hashed against the intent selected by that plan. The supplied gate therefore leaves the exact reviewed plan and the original committed release unbound to trusted Git objects. A later commit could substitute a plan that selects a different intent and release while preserving the reviewed ADR.",
        "required_fix": "Bind the exact plan bytes to the reviewed head or a digest authenticated by the reviewed release. Verify the original material release against its authorized committed bytes as well as the retained intent digest."
      },
      {
        "severity": "blocking",
        "location": "Supplied detached local supervisor, worker branch",
        "finding": "The probe exercised successful completion through /usr/bin/true. If the real command fails to start and subprocess.run raises, the worker exits before publishing exit.json. The promised completion status is then unavailable for that failure path.",
        "required_fix": "Publish a terminal failure status if the command cannot start, and demonstrate that the detached supervisor records that status locally."
      }
    ],
    "evidence": [
      "The packet reports successful replay of selected author trial 0 with 10,938 input tokens and 539 output tokens, and a retained partial stream of 455,562,583 bytes.",
      "The recovery branch initializes usage with one author call and the replayed token counts, charges 600 prior CPU seconds, derives the remaining wall allowance from the original intent, and counts bytes in both active and archived custody. The staging code carries forward the author evidence and selection and leaves the partial stream in the archive.",
      "The selected tests exercise refusal on an added reader, an added context, a stop marker, changed response bytes, and changed partial size. They also exercise archive retention and retained binary lookup after an alias upgrade.",
      "The packet reports detached probe PID 23911 and exit code 0."
    ],
    "received_test": {
      "initial_session": 90023,
      "exit_code": 0,
      "stdout": ".......                                                                  [100%]\n7 passed in 0.19s\n"
    },
    "limits": [
      "The supplied offline test command ran once. It did not independently identify the checkout commit.",
      "The recovery tests mock context verification and journal replay. The actual author replay and detached probe are packet evidence.",
      "The packet does not show the originating tool session ending before the detached probe completed. Full material admission and downstream gates were not exercised.",
      "Backend identity and hidden context remain unknown. No material recovery or paid model call was initiated, and no experimental result was produced."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 15.784249
}

```

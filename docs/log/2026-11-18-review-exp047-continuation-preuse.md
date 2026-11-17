# EXP-047 continuation independent pre-use review

**PASS** for the changed context/allocation and verification boundary at
`8b7fb22631b26310b69714bbd0b3af376b099371`. Observed execution HEAD
`9398be49980d9dd2ebb31e4b1de92a3fa9c10337`. Full range and scoped findings
appear in the unchanged independent return below. Reviewer requested OpenAI
GPT-6.1 Sol/high in one fresh context, with no worker history or personal memory.
Worker repository writes were paused. Full review not due (unchanged scientific
design and rules).

The declared command's sole started/completed event and the fresh session's
actual tool response agree with the independent return. The reviewer polled the
original command in the same code-mode cell and received stdout and exit 0.
The launch and exact available pre-call inputs are pinned by the committed
[release](../../experiments/EXP-047-s3-context-judgment-design/releases-v5/review-continuation-preuse.json).
The transport admitted the fresh review inside its reserved limits, with 53871
reported input tokens (30080 cached included), 2622 output (1300 reasoning
reported separately), and 10.731368 local CPU seconds. Raw evidence stays
external. The prior pre-use and result FIX verdicts retain their original scope.

## Original accepted continuation review receipt

```json
{
  "context": "session-d61926b3d6fc268d",
  "input_tokens": 53871,
  "output_tokens": 2622,
  "process": "87777/1794947723462187000",
  "started_ns": 1794947723462187000,
  "ended_ns": 1794947810890718000,
  "input_sha256": "85fefa2c700cbb60f3fb2dd151b52898fcfa4ae2e62987b65d1836f0488286cc",
  "output_sha256": "4e70339168baffc4b9c8e66de1a9905d9ddba93d6445898e454ad6080c02986e",
  "journal_sha256": "5568b1883f9e60c17a534587ee81e1db676d3dfefeb5ea116768226d37f9c981",
  "answer": {
    "verdict": "PASS",
    "scope": {
      "range": "3245603046544cf26bf8247ea43bd11cf8bd7a3e..8b7fb22631b26310b69714bbd0b3af376b099371",
      "gate": "EXP-047 v5 clean launch/allocation and narrow verification-completion repair",
      "authorization": "Pre-use only. The unused ADR-0054 material attempt remains subject to its separate material gate.",
      "full_scientific_review": "Not due for the unchanged scientific rules and construct."
    },
    "review_head": "8b7fb22631b26310b69714bbd0b3af376b099371",
    "findings": [
      {
        "severity": "informational",
        "finding": "No blocking defect identified in the scoped repair.",
        "evidence": "The continuation profile restricts launches to reviewers, rejects preuse-repair, reserves 64000/8000 tokens and 300 CPU seconds/20MB, and requires the pinned installed verification host. The original authorized verification completed successfully and its result reached this reviewer before PASS."
      },
      {
        "severity": "informational",
        "finding": "Residual client tool schemas remain compatible with procedural blindness, but do not provide technical isolation.",
        "evidence": "Material instructions prohibit tool use; material execution retains validate_journal enforcement. Reviewer journal validation rejects undeclared commands and unapproved tool-event types. The continuation introduces a reviewer verification capability, without authorizing new blind-role tools or input sources.",
        "qualification": "Journal rejection detects violations after execution; it cannot undo a tool's effects."
      },
      {
        "severity": "informational",
        "finding": "The material allocation and separate admission boundary are preserved.",
        "evidence": "Material roles continue to use the existing v5 configuration, including the 24000/16000 author ceiling, at most 41 contexts, separate audit/context byte allocations and no retry. The review-only profile cannot launch material roles. The committed material release still requires the exact independent review, reviewed head, role configuration and implementation identities."
      }
    ],
    "verification": {
      "executions": 1,
      "initial_session": 97792,
      "completion": "Received by polling the original process within the supplied JavaScript cell.",
      "exit_code": 0,
      "stdout": "..........                                                               [100%]\n10 passed in 1.13s\n",
      "status": "Successful completion received before deciding PASS; no rerun."
    },
    "evidence": [
      "STATUS and the supplied scoped source, configuration, procedure, allocation and test excerpts were reviewed.",
      "The profile disables project instructions, skills, memories, history, hooks, plugins and integrations; capture uses fresh session directories and pinned normalized startup context.",
      "Capture and replay bind packet, profile, startup inventory, CLI and context receipt. The continuation host SHA-256 is 10feae2abe764bcf2273e241ace67aecc360eb8c28a82a2988bf1d8498a9bacf.",
      "require_verification rejects unfinished, failed, duplicated, late, empty-output and mismatched-process command records before accepting a continuation PASS.",
      "All 10 selected tests passed with no reported skips, including profile/host admission, completion defects, retained context replay and reviewer command/usage restrictions.",
      "Historical FIX verdicts remain historical FIX verdicts; neither the inert probe nor journal retention was substituted for this reviewer's received command completion."
    ],
    "limits": [
      "Review used only the supplied evidence packet and the single authorized command. Git identities and the declared unchanged scientific scope were not independently checked with additional commands.",
      "Some unchanged test and material-gate source was supplied only as excerpts; this is not a renewed full review of those implementations.",
      "Residual tool descriptions remain visible. Blindness is procedural and journal-enforced, not established by removal of every client capability.",
      "The available preview is not a full wire request. Hidden service-side context, actual backend and actual effort remain unattested; shared OpenAI provider and possible model-family overlap remain disclosed.",
      "No bank, rejected author response, credentials or .env was inspected. No numerical tests, material generation or scientific evaluation was performed. No scientific result exists.",
      "This PASS does not admit material, certify future token fit, or replace custody, audit, seal, resource admission and the distinct actual-result review."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 10.731367999999998
}
```

# EXP-047 assembly recovery actual-stop review attempt

**Result review unadmitted.** Exact assigned stop record `215886b84637eacc78b7c6d7250f3f849ec8acb0`.
Actual launch commit `765c8b5`. A different fresh gpt-6.2-sol/high context gave
an explicit PASS for the stop classification. Its model-visible packet called
the verification command optional, although the committed acceptance gate
requires one successful verification for any PASS. The reviewer skipped the
command. The original journal has a completed model turn and zero command
execution events. The local result-review runner returned exit1 and rejected
admission. No accepted-review record was published. Preserve the candidate
response below and the two existing pre-use FIX verdicts.

The attempt reported 14848 input and1381 output tokens. The journal SHA-256 is
`b89fbf43f8957c5fc0c2cd8bd8f1241e308f6b210d70574dc79c151d46227335`.
The response SHA-256 is
`2d67597b782d39a36907cf0a873e60c46c4db8f2bab86bca3dacefb978838d11`.
The available actual preview, messages/base/tools, argv/environment and
process artifacts remain in the pinned local context. Hidden service state
and effective model/effort stay unattested. No retry. The technical pre-use
stop and original untouched material custody stand. Measurement is incomplete.

## Original unadmitted candidate response

```json
{
  "verdict": "PASS",
  "review_head": "215886b84637eacc78b7c6d7250f3f849ec8acb0",
  "findings": [
    {
      "finding": "Record a terminal pre-use technical stop for the ADR-0059 restart. The original and correction reviews both returned FIX-BEFORE-USE, and the single authorized correction confirmation was spent. The reported state supports stopping before any recovery, material processing, or measurement under ADR-0059."
    },
    {
      "finding": "The correction review resolved reviewed-plan binding and supervisor startup-failure completion. The remaining guard defect is that the original release Git lookup derives its path from a symlink-resolved working-tree path. The fixed repository-relative lookup and explicit symlink refusal remain requirements for any future admissible recovery. The packet reports a regular original material.json and no observed substitution."
    },
    {
      "finding": "Preserve the frozen custody state, historical records, and both FIX-BEFORE-USE verdicts. This PASS applies only to the stop classification. Material and scientific admission remain closed, and the packet supports no scientific estimate."
    }
  ],
  "evidence": [
    "The packet reports that the original final.jsonl remained at 455562583 bytes with mtime 1794955065, matching the interruption. Only author-0 was present in custody and clean client contexts.",
    "The packet reports no recovery release, archive sibling, staging directory, or supervisor job. No second author call, reader, audit, seal, or measurement began.",
    "The packet reports that the exact reviewed plan still pins the original custody intent digest, the original root remains closed, and the model-free replay reproduced the original intent, author, and plan identity without writes.",
    "The prior pre-use receipts report 7 and 13 passing tests, respectively. The packet separately reports 29 passing scoped checks and successful lint. Those checks support the engineering record. The stop classification rests on the blocked gate and the reported post-review state."
  ],
  "received_test": {
    "ran": false,
    "stdout": null,
    "exit_code": null,
    "reason": "The packet supplies the evidence needed for the stop classification. The optional test command would not verify the observed custody state or whether recovery ran."
  },
  "limits": [
    "The supplied packet is the basis for this assessment. Repository HEAD, filesystem state, and process history were not independently verified.",
    "The symlink issue was assessed from the supplied code and correction receipt. The packet supports no conclusion of actual substitution or bank compromise.",
    "The earlier transport counts describe the retained author and synthetic stress coverage. No raw custody contents or scientific outcomes were examined."
  ]
}

```

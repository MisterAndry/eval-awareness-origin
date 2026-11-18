# EXP-047 independent fixed-path recovery pre-use

**PASS** at `5bc7203244885b5ec384323cce72e0ac56249eb7` for the exact lexical
release-path correction and bounded review allocation. Actual review launch
`43cea6d`. Fresh Sol 6.2/high, same requested model as the author with
different effort and isolated context. The actual auth-ready preview
matched its pin. The one mandatory command completed with 15 passed and
exit0. Reported usage 28574 input, 863 output and4.811301 local CPU seconds.
This gate admits the original unspent rebuild, subject to the remaining
original deadline and exact source/custody verification. Prior FIX and
unadmitted actual-stop records are preserved. No science has started.

## Original admitted response

```json
{
  "context": "session-409d6e2289d09b14",
  "input_tokens": 28574,
  "output_tokens": 863,
  "process": "26132/1794990336237837000",
  "started_ns": 1794990336237837000,
  "ended_ns": 1794990378039288000,
  "input_sha256": "56c90994cb5df75895e0a3c53aa09f703cd0f11074a37684108a4da3ff858a4e",
  "output_sha256": "51acaf0b0ee2697721fe130c0d0bc020946e1a977848a4406a4989e32da3eb01",
  "journal_sha256": "593a54e4a25478a0107905d094546e16c03c3e600c1ece06ae2fa9b65b29828c",
  "answer": {
    "verdict": "PASS",
    "review_head": "5bc7203244885b5ec384323cce72e0ac56249eb7",
    "findings": [],
    "evidence": [
      "Recovery derives the Git path from the lexical sibling material.json, rejects symlinks and non-regular files, and checks the working-tree bytes against the same Git path at the review and original heads.",
      "The regression cases supply matching Git objects at the alternate symlink targets and confirm that recovery rejects both the plan link and the material release link.",
      "The committed ADR continuation authorizes one fresh pre-use review and one distinct actual-outcome review through the existing recovery profile. It retains both prior FIX verdicts, the per-review caps, the 40 MB aggregate storage ceiling, and the original rebuild charges and deadline. The preparation code checks the profile and the committed continuation marker.",
      "The mandatory recovery test command completed successfully with all 15 tests passing."
    ],
    "received_test": {
      "stdout": "...............                                                          [100%]\n15 passed in 0.30s\n",
      "exit_code": 0
    },
    "limits": [
      "This verdict covers the lexical path correction, symlink refusal, and bounded review allocation in the supplied diff. The prescribed test command did not independently resolve the checkout HEAD.",
      "The reported replay was supplied as evidence. This review did not rerun it, launch a model, or evaluate the rebuild, audit, or downstream gates."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 4.811300999999999
}

```

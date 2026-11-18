# EXP-047 initial Terra checkpoint pre-use

**FIX-BEFORE-USE** at `f6723821de72606391807439b9c4b1bdaf6287ae`, launch
`64ff58d`. Fresh Sol 6.2/high review with pinned client preview. The one
mandatory command reported11 passed and exit0. Reported usage56249 input,
4206 output and14.623362 local CPU seconds. The blocking findings concern
continuous clock identity, author budget recheck on replacement replay,
and independent procedure bindings for saved seals. No live route started.

## Original independent verdict

```json
{
  "context": "session-ef5b46afd581c5ca",
  "input_tokens": 56249,
  "output_tokens": 4206,
  "process": "38272/1794999529049319000",
  "started_ns": 1794999529049319000,
  "ended_ns": 1794999700955918000,
  "input_sha256": "cdb6cee5e73fa9171440f5502c9e398ab6882da124a3ba09b70c9ef78373b483",
  "output_sha256": "27c7abe5f0eaf2d77d91e2199140185388bd7b92af3ce62b911a1c60cc63898e",
  "journal_sha256": "759c7d067bd8c531e2226c5817824a0adf8ceabd3c2420aa2d70ce909ca2c3e9",
  "answer": {
    "verdict": "FIX-BEFORE-USE",
    "review_head": "f6723821de72606391807439b9c4b1bdaf6287ae",
    "findings": [
      {
        "severity": "blocking",
        "location": "context_roles_v5._run_material and context_material_checkpoints.CpuAccounting",
        "finding": "Resume computes both the original elapsed time and the unobserved CPU interval from the adjustable wall clock. A backward clock adjustment can leave both differences positive while undercounting elapsed time. That can extend the original deadline and invalidate the conservative CPU bound. Use a persisted monotonic clock tied to the same boot and stop if clock continuity cannot be verified."
      },
      {
        "severity": "blocking",
        "location": "context_roles_v5.read_packet and context_material_checkpoints.verify_replacement",
        "finding": "The two-author-trial limit is checked when preparing a new replacement. Resuming from an existing replacement marker and verifying a sealed replacement both omit that check. The 43-context ceiling still leaves room for three author trials and a replacement when fewer fallback calls are needed. Recheck the trial limit against the verified author selection during both resume and seal verification."
      },
      {
        "severity": "blocking",
        "location": "context_material_checkpoints.sealed",
        "finding": "Seal reuse passes the saved seal's own bindings to the audit verifier as the expected bindings. It independently checks the review digest and the intent's release digest, but omits the independent implementation-binding comparison used by measured admission. A matching change to an implementation digest in the envelope and audit can pass this reuse check. Verify the seal against bindings derived from the exact release and runtime before returning it as reused."
      }
    ],
    "evidence": [
      "The supplied role configuration and launch preview identify Terra 6.1/medium for the reader, Sol 6.2/low for the author, Sol 6.2/medium for fallback, Luna/high for custody, and Sol 6.2/high for review. The two reader tracks use distinct per-packet context paths, and the seal and measured paths receive the pinned reader identity.",
      "The replacement code replays both role journals against the assigned packet digest, checks ordered coverage, and requires a distinct later context. Historical audit consumers still require the no-retries check by default.",
      "The dry reuse path checks the host, integration digest, and resource evidence. Measured reuse calls admission and terminal receipt verification and compares the terminal receipt with the admitted release before returning its digest."
    ],
    "received_test": {
      "stdout": "...........                                                              [100%]\n11 passed, 9 deselected in 1.97s\n",
      "exit_code": 0
    },
    "limits": [
      "The assigned packet identifies the review head. The required test command reports test results without identifying the checkout commit, so the tested commit is independently unverified.",
      "The previews establish requested identities and client-side context checks. Effective service model, effort, and hidden context remain unattested.",
      "This review and the test output cover pre-use mechanics only. No live inference or scientific measurement was observed."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 14.623362
}

```

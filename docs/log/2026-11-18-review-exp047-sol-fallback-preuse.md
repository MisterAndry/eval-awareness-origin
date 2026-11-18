# EXP-047 independent Sol fallback pre-use

**PASS** at `462ee24d5dc8d2872e50ec38486b7c9724f49da3`; original launch
`55275fd`. Sol 6.2/high shares the requested model with author and fallback
at different efforts and in isolated contexts. The initial tool command
completed with6 passed and exit0. The subsequent provider connection failed
before an initial verdict. Preserve this original failed turn and its tool
completion. Using official `exec resume`, the same retained context gave
its final answer without a second verification command or a new reviewer.

Initial reported usage from the original private rollout was21179/232.
The follow-up journal reported42723/1151. Conservative combined usage
63902/1383 fits64000/8000. The follow-up completed within the original600s
wall allowance. Count the original active wall time conservatively toward
CPU and verify remaining storage. Actual auth-ready startup and tool preview
matched and the exact available prior own-session rollout, messages, base,
new prompt, argv/environment and both unmodified journals were retained.
No full wire request or backend/effective effort attestation. This PASS
covers one fresh route. Prior exposed bank and stops remain terminal.

## Original same-context accepted response and accounting

```json
{
  "context": "session-3cc70bc6044250c0",
  "input_tokens": 42723,
  "output_tokens": 1151,
  "answer": {
    "verdict": "PASS",
    "review_head": "462ee24d5dc8d2872e50ec38486b7c9724f49da3",
    "findings": [],
    "evidence": [
      "The new route pins gpt-6.2-sol/medium to the existing blind fallback role under the terra receipt key. The author stays at Sol/low, both reader tracks and the custodian stay at Luna/high, and the reviewer uses Sol/high. The retained previews replayed successfully in separate role sessions with matching client context and zero provider inference calls during preview.",
      "The route preserves the fallback token and call ceilings, frozen fallback union, per-item attempt count, evidence and label checks, custodian review, and stop rules. Request and stream retries are both configured to zero, and the fallback profile disables host tools.",
      "The route supplies the pinned fallback identity at seal creation, custody publication, development seal consumption, and final replay. The selected regressions accepted the configured identities for both the historical and new routes and rejected Terra/medium and Sol/low for the new route.",
      "The fresh route has distinct material, custody, release, attempt, and resource paths. The launcher requires a new job directory, and the material gate binds the route to ADR-0060 and the fixed role configuration. The selected regressions confirmed that role and resource caps, the build contract, and downstream smoke, dry, development, and final settings are preserved."
    ],
    "received_test": {
      "stdout": "......                                                                   [100%]\n6 passed, 3 deselected in 1.70s\n",
      "exit_code": 0
    },
    "limits": [
      "PASS admits one registered fresh route subject to its remaining gates and a separate actual-outcome review. The prior audit-exposed candidate remains terminal.",
      "The preview verifies client-side configuration. Actual service context, backend, and effective reasoning effort remain unattested, and the shared requested Sol model limits model diversity across the independent role contexts.",
      "The review used the assigned exact-head packet and the mandatory targeted test. The test command did not independently report the checkout HEAD, and no live audit or downstream science run was part of this review."
    ]
  },
  "prior_reported_input_tokens": 21179,
  "prior_reported_output_tokens": 232,
  "original_journal_sha256": "aba82fe40ede60ebc0332daa6073563ecd5d69754465e9bb2ddda2f09a08a885",
  "followup_journal_sha256": "f7df23952dd52381c002cf164bc4c2c297948650863d606705c76b156bcd1ad5",
  "local_wall_seconds": 44.14230990409851
}

```

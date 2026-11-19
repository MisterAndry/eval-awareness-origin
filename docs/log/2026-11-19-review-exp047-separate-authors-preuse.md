# EXP-047 separate-author pre-use and prior outcome review

**PASS** at exact head `ad1dd126fb009e3b546b78df1595dba8aa082a57` in a fresh Sol 6.2/high review context.
Reported 52179 input and 2354 output tokens.
Local CPU 9.031675 seconds. Journal `e7b75e24955b2fc96949e81318ede56060bb0637a10e35fa99c8bb3b47fc0d27`.

The exact offline verifier completed with exit 0.

```text
2026-11-19 09:00:34.979 xcodebuild[77670:2867805]  DVTFilePathFSEvents: Failed to start fs event stream.
2026-11-19 09:00:35.388 xcodebuild[77670:2867803] [MT] DVTDeveloperPaths: Failed to get length of DARWIN_USER_CACHE_DIR from confstr(3), error = Error Domain=NSPOSIXErrorDomain Code=5 "Input/output error". Using NSCachesDirectory instead.
072b6cac46dc99060eb441172c7551392061b70e
ad1dd126fb009e3b546b78df1595dba8aa082a57
...................................                                      [100%]
35 passed in 1.27s
```

Original admitted answer.

```json
{
  "verdict": "PASS",
  "review_head": "ad1dd126fb009e3b546b78df1595dba8aa082a57",
  "findings": [
    "ADR-0072 actual-outcome decision PASS. The custodian passed both coherence checks, all four direct and linked reference cases, and all four final/development comparisons. It rejected the within-final comparison for parallel phrasing and ordering in two closing rules. The candidate correctly stopped at grammar-evidence-stop. The packet reports zero final parents sampled, zero bank renders, zero reader assignments, zero scientific attempts, and no score.",
    "ADR-0073 changed-risk pre-use decision PASS through the early grammar checkpoint. The executable path assigns one abstract grammar each to fresh Astra/high prose and Sol 6.2/high table authors. Each role receives only its assignment and pinned numeric variant, with no path for sharing drafts, prior answers, verdicts, or development text. Each role contributes its first mechanically eligible response within three calls. The role prompts fix different explanation orders, and the mechanical checks enforce the assigned legend form, binding placement, punctuation family, and revision position.",
    "The two selected grammars are paired unchanged. The gate retains pair validation, lexical and structural checks, and one blind Sol 6.2/high custodian in a separate session. The custodian checks both legends for coherence, all five comparisons, and all four reference cases. The scoped change preserves the scientific semantics and scoring rules. Each new active review uses the usual single-review bound independently of the retained historical archive."
  ],
  "evidence": [
    "The ADR-0072 receipt binds terminal SHA-256 4831f53ee95dc8012608a5069750dd6bf50023fd3b3d49aeadd039fa3c81ccf2 to historical review head cf606a7127ec7fbf91922a54fd9b8e6a8bea80ff and reports terminal exit 0.",
    "The supplied profiles pin codex-cli 0.169.0, its executable digest, the catalog digest, and the role-specific packet and context hashes. All six inert author captures and the inert custodian capture report matching context pins. The table author and custodian share a model and a static context fingerprint, with separate session slots, packets, and scopes.",
    "The authorized command ran once and exited 0. It reported checkout HEAD 072b6cac46dc99060eb441172c7551392061b70e and resolved the requested review head to ad1dd126fb009e3b546b78df1595dba8aa082a57. The scoped Git diff was empty and pytest reported 35 passed."
  ],
  "limits": [
    "The checkout commit differs from the review commit. Commit equivalence was verified only for src, scripts, tests, configs, pyproject.toml, and uv.lock.",
    "The five additional repository consistency tests were outside the authorized command. Client and context pins were assessed from the supplied profiles and inert receipts. No live author or custodian was launched, and no rejected author answer or bank was inspected.",
    "This decision covers the early grammar checkpoint. Full material remains conditional on a passing exact checkpoint binding."
  ]
}
```

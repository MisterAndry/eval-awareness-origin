# EXP-047 Terra continuation independent pre-use review

**PASS** for the changed Terra launch, journal and custody-binding boundary at
`384b0e2dcec2e9bdd7fd982e5a8be4cdecf6a59a`. Actual execution
`6a1144b05c0c1cb702ab6f4203756c33970f7418`. Fresh requested OpenAI GPT-6.2 Sol/high,
no inherited conversation or personal memory, worker writes paused.
The reviewer polled the original command and received 9 passed and exit 0.
Transport admitted the receipt at 50935 reported input (25216 cached included),
2021 output (819 reasoning separately reported), 7.996245 local CPU seconds.
Changed pre-use scope only. Full research review not due (unchanged construct,
numerical rules and thresholds).

## Original accepted receipt

```json
{
  "context": "session-fd550933319cc90f",
  "input_tokens": 50935,
  "output_tokens": 2021,
  "process": "89996/1794949406896193000",
  "started_ns": 1794949406896193000,
  "ended_ns": 1794949461719975000,
  "input_sha256": "51926a7f52068f50a7a2de8feafe6dcd91599236c13614f92f200b183b32ba03",
  "output_sha256": "4f706f7b0d11e8ab22d519c9e6d448aff20734a50a3b975f77af5c919562e014",
  "journal_sha256": "de3f21aa5f33ba7723a653acd0740d7c974f24ad87b2ee2a21d1cc0f017c4d8f",
  "answer": {
    "verdict": "PASS",
    "scope": "EXP-047 Terra continuation changed pre-use boundary for 59dd0c57cce5e68074d1371cc47dadb9f86ff47b..384b0e2dcec2e9bdd7fd982e5a8be4cdecf6a59a. This admits one fresh author attempt only after the separate conditional material release is committed and passes its runtime checks. Prior gate coverage applies to unchanged numerical rules. The distinct actual-result or stop review remains required.",
    "review_head": "384b0e2dcec2e9bdd7fd982e5a8be4cdecf6a59a",
    "findings": [
      {
        "area": "Blind startup and replay",
        "finding": "The Terra profile excludes only the exact disabled-host diagnostic in the second journal position, between thread and turn startup, from the validation input. The raw journal is retained. Live admission and custody replay use the same filter and underlying no-tool, one-turn, and token-usage checks. The inert response reached strict JSON parsing. The selected tests reject historical-profile admission, an unknown error, a misplaced or duplicate diagnostic, a tool event, and over-cap input."
      },
      {
        "area": "Role and resource allocation",
        "finding": "The committed author allocation requests gpt-6.1-terra at medium with 24000 input and 16000 output tokens. Each reviewer allocation requests gpt-6.2-sol at high with 64000 input and 8000 output tokens, 300 CPU seconds, 600 elapsed seconds, and 20000000 bytes. The reviewer policy enables the pinned verification host. All four blind roles keep the host and shell disabled. The config comparison passed for the retained material roles and scientific resource envelope."
      },
      {
        "area": "Release and custody bindings",
        "finding": "The Terra route uses separate profile, roles, integration, release, custody, attempt, and resource paths. The material gate requires the Terra release version and reviewed ADR-0055 adoption. Seal production and measured admission agree on the roles-config and launch-profile digests and use the same audit consumer. Custody evidence replay receives the launch profile selected by the integration."
      },
      {
        "area": "Retained previews and reviewer command",
        "finding": "All five retained auth-ready previews replayed against the profile with matching client context. The declared command ran once. Polling its original session delivered stdout and exit status 0. The shown continuation PASS check requires a single matching command start and completion, successful exit, nonempty output, and completion before the final answer."
      }
    ],
    "actual_verification": {
      "command": "cd ~/PythonProjects/eval-awareness-origin && env UV_CACHE_DIR=/private/tmp/exp047-terra-20261118/reviewer-uv /opt/homebrew/bin/uv run --offline --no-sync pytest tests/test_exp047_terra_continuation.py -p no:cacheprovider --basetemp=/private/tmp/exp047-terra-20261118/reviewer-pytest",
      "initial_session": 14389,
      "exit_code": 0,
      "stdout": ".........                                                                [100%]\n9 passed in 1.62s\n"
    },
    "evidence": [
      "The supplied STATUS, exact-range patch, three Terra configs, and ADR-0055 establish the scope and prospective release conditions.",
      "The committed terra-blind-preflight-v1-2026-11-18.json supplies the inert CLI journal and five preview receipt pins. The declared test completed with nine passes and no skips.",
      "The supplied inert reviewer probe returned exp047-inert-host-ok and exit 7 from its original session. The live verification in this review separately returned the pytest stdout and exit 0 recorded above."
    ],
    "limits": [
      "Author and reviewer share OpenAI as provider and may share model-family characteristics. Review independence comes from a fresh, role-separated context. Backend identity, effective reasoning effort, and hidden service context remain unattested. The retained previews establish observable client context and requested settings.",
      "The release and custody binding assessment used the supplied patch. The declared test did not exercise a live material release or sealed custody end to end. The source head is taken from the assigned packet.",
      "No raw data, bank, rejected wording, credentials, memory, worker history, or prior conversations were inspected. No material or scientific run was performed."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 7.996244999999998
}
```

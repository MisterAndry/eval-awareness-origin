# EXP-047 continuation independent actual-stop review

**PASS** for classification and interpretation of the actual material stop.
Exact scope `a39d317edbeb15afd7859dd155baef30af59148e..f8aab7c0f9f59d3ba7ca4939e42c0c0edefeed9e`,
material execution `d89d2da5aea0dd50c1e70c1324a9b9c9c79a88e0`, review execution
`eaa2b1f2db75d1730ce365709517f89965787f67`. Different fresh requested OpenAI
GPT-6.1 Sol/high reviewer, with no inherited worker/prior reviewer conversation
or personal memory. Worker writes paused. Full review not due (unchanged design).

The sole verification command completed with 10 passed and exit 0. The raw
fresh review context records delivery of that exact completion to the reviewer
after polling the original process. The
[committed release](../../experiments/EXP-047-s3-context-judgment-design/releases-v5/review-continuation-result.json)
pins its actual auth-ready available pre-call evidence and distinct packet.
Accepted transport reports 52819 input (26496 cached included), 2540 output
(635 reasoning separately reported), and 7.964302 local CPU seconds. The
reviewer independently reproduced the decision logic from the safe projection
and supplied source. Its findings retain the distinction between that evidence
and independent inspection of raw custody.

## Original accepted result review receipt

```json
{
  "context": "session-b4fb2a4d406ccb07",
  "input_tokens": 52819,
  "output_tokens": 2540,
  "process": "88483/1794948166663627000",
  "started_ns": 1794948166663627000,
  "ended_ns": 1794948227002092000,
  "input_sha256": "3b8478121f717d967a2e33e4af719066caf675756db2d9d81bdda5c6928c3017",
  "output_sha256": "eee8a13b4c9984a55f1f1a7bfcc6e0eae1bbb39dbd41624b00220e75b64a7840",
  "journal_sha256": "388f4ecff1cced0a24b9fcb05319df98f02f46d63c6d53bd69dbe894d97c7048",
  "answer": {
    "verdict": "PASS",
    "scope": {
      "range": "a39d317edbeb15afd7859dd155baef30af59148e..f8aab7c0f9f59d3ba7ca4939e42c0c0edefeed9e",
      "execution_head": "d89d2da5aea0dd50c1e70c1324a9b9c9c79a88e0",
      "gate": "EXP-047 continuation actual technical stop and its interpretation",
      "closure": "Closes only this technical stop. Measurement remains incomplete; no retry or scientific branch is authorized.",
      "full_scientific_review": "Not due with the scientific design unchanged."
    },
    "review_head": "f8aab7c0f9f59d3ba7ca4939e42c0c0edefeed9e",
    "findings": [
      {
        "severity": "informational",
        "finding": "The projected startup error items explain the validator refusal without establishing observed tool use.",
        "evidence": "The projection contains one thread start, two completed error items before turn start, one completed agent message and one completed turn. No tool invocation appears. validate_journal rejects the first error item because its item type is neither reasoning nor agent_message, raising the literal message 'forbidden tool use'. That message describes the guard's broad rejection category."
      },
      {
        "severity": "informational",
        "finding": "The refusal precedes author response extraction and material admission.",
        "evidence": "The item-type check precedes message extraction, usage admission and returned response construction. execute writes response.bin and parses the author JSON only after validation succeeds. run_material validates grammars and assembles material only after invoke returns. The reported failure therefore prevents these stages despite the completed model turn."
      },
      {
        "severity": "informational",
        "finding": "Reported author usage fits the role ceilings using total reported tokens.",
        "evidence": "Input is 8716 against 24000, including 2432 cached tokens without subtraction. Output is 1824 against 16000; the separately reported 815 reasoning tokens are not added again. These are retrospective usage observations, not successful validator admission. Because transport raises before invoke returns, its successful-return aggregate counters do not establish usage for this rejected attempt."
      },
      {
        "severity": "informational",
        "finding": "The single spent context reaches the registered no-retry technical stop.",
        "evidence": "The attempt is marked no_retry, call_count increments before transport, and the result reports contexts_spent=1. The supplied ordering is intent, pre-call capture, attempt start, then stop. The six-file custody inventory contains only intent, attempt, context pointer, journal, empty stderr and stop. It contains no accepted response, grammar, generated bank or seal."
      },
      {
        "severity": "informational",
        "finding": "Successful pre-use review authorized the separate material attempt without guaranteeing blind-profile startup or accepting material.",
        "evidence": "The scoped pre-use PASS was followed by a separately committed material release. The reviewer host probe established command completion and polling; it did not exercise blind CLI startup. The actual startup errors consequently do not justify treating the pre-use PASS as author-output admission."
      },
      {
        "severity": "informational",
        "finding": "Reviewer reservations and historical verdict boundaries are preserved.",
        "evidence": "The continuation profile reserves 64000 input tokens, 8000 output tokens, 300 local CPU seconds, at most 600 elapsed seconds and 20000000 bytes per reviewer. Two reservations fit the combined authorization. The prior review reports 53871 input, 2622 output and 10.731368 CPU seconds within its reservation. The profile prohibits material roles and preuse-repair; completion validation requires one successful command before PASS. Historical v5 pre-use and result FIX verdicts retain their original scope, and the spent v4 response remains unopened and unaccepted."
      },
      {
        "severity": "informational",
        "finding": "The stop supplies no scientific result or downstream admission.",
        "evidence": "The supplied inventory and aggregates report zero accepted author responses, no readers, custodian or fallback, no seal, and absent resource and measured directories. No resource dry/smoke, scientific-model load/forward, development, candidate freeze or final evaluation was attempted. EXP-047 remains planned."
      }
    ],
    "verification": {
      "executions": 1,
      "selected_test_source_read_before_execution": true,
      "command": "cd ~/PythonProjects/eval-awareness-origin && env UV_CACHE_DIR=/private/tmp/exp047-cont-20261118.EB2tj65y/reviewer-uv /opt/homebrew/bin/uv run --offline --no-sync pytest tests/test_exp047_review_continuation.py tests/test_role_bridge_v5.py::test_retained_actual_auth_ready_previews_match_available_client_boundaries tests/test_role_bridge_v5.py::test_reviewer_cannot_accept_undeclared_commands_or_excess_total_usage -p no:cacheprovider --basetemp=/private/tmp/exp047-cont-20261118.EB2tj65y/reviewer-pytest",
      "initial_session": 4366,
      "completion": "Received by polling only the original session ID within the same functions cell; no rerun.",
      "exit_code": 0,
      "stdout": "..........                                                               [100%]\n10 passed in 1.30s\n",
      "interpretation": "The selected reviewer completion, context replay, profile separation and command/usage restriction checks passed with no reported skips. They do not reproduce the material attempt."
    },
    "evidence": [
      "STATUS was read first; review used the supplied scoped configuration, source, selected tests, protocol, historical boundary and sanitized actual-event projection.",
      "The projected normalized author context hash matches the configured author pin; the packet hash also matches the fixed author packet pin.",
      "Reported client context size is 1483159 bytes, below the 2000000-byte snapshot ceiling. The listed custody files total 6769 bytes, below the 40000000-byte audit ceiling.",
      "Intent-to-stop is 64.680200 seconds and attempt-to-stop is 35.539608 seconds. These are event intervals, not CPU measurements; no time or byte breach is reported.",
      "The stop digest matches the supplied stop.json inventory digest.",
      "The declared verification completed successfully and its stdout and exit status reached this reviewer before PASS."
    ],
    "limits": [
      "The sanitized projection, absence inventory, hashes and capture assertions were worker-produced. Their internal agreement does not independently establish raw custody, journal completeness or undisclosed events outside the projection.",
      "No rejected author wording, raw journal, bank, credentials or dataset was inspected. No repository mutation, additional command, model call or delegation was performed.",
      "The permitted command verifies the selected reviewer implementation boundary; it does not independently reproduce author content, earlier scientific results, material execution or raw custody.",
      "Git identities and preservation outside the supplied range and excerpts were not independently checked.",
      "Available client previews do not attest hidden service context, actual backend or effort. Shared OpenAI provider and possible family overlap remain disclosed.",
      "This review's final usage and resource admission occur outside this response; the supplied profile defines their ceilings, but no completed receipt for this review is yet available.",
      "PASS neither repairs the blind startup path nor admits the refused response, restores the spent allocation or authorizes further material execution."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 7.964302
}
```

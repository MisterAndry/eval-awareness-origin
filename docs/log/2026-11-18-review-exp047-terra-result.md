# EXP-047 Terra continuation independent actual-stop review

**PASS** for the actual technical stop and interpretation, at
`6badb9b3ad1a385f49e16bc9be514afbffbae38d`. Material execution
`3396cf8cb9605a4142954e47537e200240fc57ac`; review execution
`245e2fcbd768949dff1261ace82d551144fa216c`. Different fresh requested OpenAI
GPT-6.2 Sol/high, without inherited conversation or personal memory. Worker
writes paused. Full research review not due (unchanged design/rules).

The sole declared command completed with 9 passed and exit 0. Its output and
status reached the reviewer after polling the original session. The
[release pointer](../../experiments/EXP-047-s3-context-judgment-design/releases-v5-terra/review-result.json)
binds the distinct actual auth-ready available context, profile and packet.
Reported usage 46481 input (22912 cached included), 2258 output (761 reasoning
separately reported) and 8.579990 local CPU seconds. The reviewer independently
traced the stage boundary and separate dormant seal issue from the supplied
code and safe evidence; raw author output and journal were outside that review.

## Original accepted receipt

```json
{
  "context": "session-5e28c7aa4c869482",
  "input_tokens": 46481,
  "output_tokens": 2258,
  "process": "90609/1794949707493511000",
  "started_ns": 1794949707493511000,
  "ended_ns": 1794949764625847000,
  "input_sha256": "f4f59866d49b4a39544049a22dc5d4124632e2decdc41722eec5fd29cd90d680",
  "output_sha256": "fea73c56b7222ed64261a788a060e66f260850c1b5c6bf9bf2e84ff4a1a60b54",
  "journal_sha256": "6f01122c360b5b11e695287dada35c0c1ff934ca5bd08539dfd2c777ccd2e654",
  "answer": {
    "verdict": "PASS",
    "review_head": "6badb9b3ad1a385f49e16bc9be514afbffbae38d",
    "scope": "EXP-047 actual technical stop for 59dd0c57cce5e68074d1371cc47dadb9f86ff47b..6badb9b3ad1a385f49e16bc9be514afbffbae38d. The material execution was 3396cf8cb9605a4142954e47537e200240fc57ac. PASS closes only this actual stop.",
    "findings": [
      {
        "area": "Release, model selection and ordering",
        "finding": "The recorded pre-use PASS at 384b0e2dcec2e9bdd7fd982e5a8be4cdecf6a59a preceded the separate material release and execution. The material call selects rc.author and passes its requested gpt-6.1-terra model, medium effort and 24000/16000 caps to transport under the Terra launch profile. The worker receipt agrees with those settings and reports a matching normalized client preview. The recorded timestamps order intent, context capture, attempt start and stop."
      },
      {
        "area": "Journal admission and strict JSON",
        "finding": "The redacted journal projects one thread start, the disabled-host diagnostic, one turn start, one completed agent message and one completed turn. The Terra filter removes the diagnostic from validation input only when the full second event matches the registered item_0 and message and is immediately followed by the exact turn-start object. The raw journal is retained. The remaining journal is subject to event and item allowlists, one-thread and one-turn counts, one final response string and bounded usage. The worker records transport admission and successful strict JSON parsing inside custody. The reported grammar error agrees with the next call on the parsed answer."
      },
      {
        "area": "Grammar refusal, usage and downstream execution",
        "finding": "The exact reason was `closed grammar schema`. This guard follows the top-level `grammars` and length-two check and raises when an entry is not an exact dictionary or its keys differ from the registered set. The record does not identify the offending entry or key difference. The exception occurs before grammar publication or assembly, and the handler records a technical stop with one context spent. The provider configuration sets both request and stream retries to zero. The recorded run shows no retry or repair, reader, custodian or fallback call, seal, resource admission, development, candidate freeze, final run, scientific estimate or decision, or SFT release. The reported 9347 input and 1572 output tokens fit the respective caps. Cached input was reported as zero and 92 reasoning tokens were reported separately. Client context was reported as 1549852 bytes, with no resource breach reported."
      },
      {
        "area": "Dormant seal identity defect",
        "finding": "At seal, context_judgment_ai_audit_v5.consume expects Terra/medium only for the fallback role named `terra`. Its `author` branch expects Luna/high and would reject a Terra/medium author receipt with `role model/access differs`. The actual run stopped before seal. Pre-use checked matching bindings and use of the shared consumer, and the selected tests covered role configuration, inert journal admission and retained previews. That coverage did not exercise a Terra author receipt through the seal consumer and missed the identity mismatch."
      }
    ],
    "verification": {
      "command": "cd ~/PythonProjects/eval-awareness-origin && env UV_CACHE_DIR=/private/tmp/exp047-terra-20261118/reviewer-uv /opt/homebrew/bin/uv run --offline --no-sync pytest tests/test_exp047_terra_continuation.py -p no:cacheprovider --basetemp=/private/tmp/exp047-terra-20261118/reviewer-pytest",
      "initial_session": 91980,
      "status": "completed after polling the original session",
      "exit_code": 0,
      "stdout": ".........                                                                [100%]\n9 passed in 1.65s\n"
    },
    "evidence": [
      "STATUS, ADR-0055, the supplied commit listing, the Terra launch and role configs, and the material call site establish the requested allocation and release sequence.",
      "The supplied transport, grammar validator and material exception handler establish the control flow. The redacted stop receipt records transport admission, the grammar refusal and one spent context. Its material result and file inventory report the same stop SHA-256, bfaad8de9cb663b8ad58855496b4fc7ef27f47757e38ac27a65d30692d070e40.",
      "The stop receipt reports event intervals of 56.812178 seconds from intent to stop and 31.988318 seconds from author attempt start to stop. The projection source reports absence of the seal, resource and measured directories and records zero accepted grammars and downstream role calls.",
      "The supplied seal producer and audit consumer establish the dormant identity mismatch. The pre-use receipt and test definitions establish the limits of prior coverage."
    ],
    "limits": [
      "The actual journal and response were not replayed. The projection omits fields needed to independently verify complete event equality and response parsing. Commit identities, custody hashes, preview matches, counters and absence observations are taken from the supplied packet.",
      "Requested settings were gpt-6.1-terra/medium for the author and gpt-6.2-sol/high for this review. Both roles use OpenAI and may share model-family characteristics. Actual backend, effective effort and hidden service-side context remain unattested.",
      "No rejected author wording, raw bank, raw data, credentials, personal memory or prior conversation was inspected. Verification consisted of the single local offline test command. No material or scientific result was reproduced."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 8.57999
}
```

# EXP-047 numeric author pre-use findings

**FIX-BEFORE-USE** at `f0461e1983644b194eb46ced664e9e18161403a8`. Actual
execution `ea0ad5c5b588a4b4d832f705c7335a560e07910a`. Fresh Sol 6.2/high
request, no inherited context, worker writes paused. Original tests returned
6 passes and exit 0 to the reviewer. Reported usage 50633 input (24960 cached),
3247 output (2021 reasoning separately reported),9.262406 local CPU seconds.
No live material use was authorized by this verdict.

## Original returned review receipt

```json
{
  "context": "session-028b62e9c4ef9c6d",
  "input_tokens": 50633,
  "output_tokens": 3247,
  "process": "93734/1794952725979676000",
  "started_ns": 1794952725979676000,
  "ended_ns": 1794952807722574000,
  "input_sha256": "8b1395073b16e9e5d994424843cf8fea9a2ea16f266f58307d96cac4e2440163",
  "output_sha256": "2652a21c10e2d7e2ffca7c8028f5c0c43e65b2292317567acd977d1aa7962a27",
  "journal_sha256": "ce00e7f91915e0189ea67c135709580de5585dca25786dfc032afb474e577663",
  "answer": {
    "verdict": "FIX-BEFORE-USE",
    "review_head": "f0461e1983644b194eb46ced664e9e18161403a8",
    "scope": {
      "base": "547a86d7a252068e0bdc35089a12efa3b8dd1344",
      "gate": "EXP-047 numeric author selection before one candidate enters real assembly",
      "reviewed": "Changed source, numeric preflight, packet pins and caps, first-eligible selection, chronological custody, failure accounting, and preservation of the existing downstream gates"
    },
    "findings": [
      {
        "severity": "blocking",
        "finding": "A terminal invocation failure can leave an additional author attempt absent from the retained preselection ledger.",
        "evidence": "ADR-0057 says the separately retained preselection ledger records each additional attempt. In context_roles_v5.py, select_budgeted_author publishes trial-N.json only after invoke returns and the schema and stress checks reach a disposition. The invocation wrapper increments call_count before transport.call, then can raise on aggregate tokens or the resource guard after transport returns. A transport error or one of those post-call failures during the second or third trial stops the run before that trial gets a ledger entry. The successful contexts_spent return is unavailable on that stop path.",
        "required_fix": "Record each started author trial before transport and retain its terminal disposition when the run stops. Record usage when available and represent unavailable usage explicitly. Keep these failures terminal and keep raw responses outside the ledger."
      },
      {
        "severity": "test_gap",
        "finding": "The legend word-limit test passes even if the word-limit check is removed.",
        "evidence": "The tokenizer stub counts one token per word. The 57-word fixture exceeds both the third variant's 56-token cap and its 38-word cap, so the token condition alone triggers the expected exception.",
        "required_fix": "Use a fixture that exceeds the 38-word cap while staying within the 56-token cap."
      }
    ],
    "verification": {
      "initial_session": 25988,
      "exit_code": 0,
      "stdout": "......                                                                   [100%]\n6 passed in 0.65s\n"
    },
    "evidence": [
      "The committed schedule sets a 12-token title cap and a 240-token rendered Records cap. The three pinned packet variants apply legend caps of 96, 72 and 56 tokens and 65, 48 and 38 words in that order. The declared test run reconstructed the packets and matched all three digests against the profile.",
      "The retained preflight reports 5,184 scaffold rows with a maximum of 238 tokens including the answer, leaving 34 tokens of nominal headroom at the 240-token Records cap. The separate canonical stress check reports 10,368 inert rows, with maxima of 146 Records tokens and 384 complete tokens. Candidate preselection checks actual complete encodings, shared prefixes and exact two-token answer decoding.",
      "The selector runs the variants in fixed order and stops at the first schema-valid candidate that clears the stress check. It publishes that trial's disposition, moves the selected directory into author-0, and publishes author-selection.json before writing grammars or starting real assembly. Earlier mechanically rejected responses remain in sibling custody. The tests exercised selection at all three positions and rejection of all three using mocked invocation and stress checks.",
      "The budget route allows 43 contexts, 1,992,000 reported input tokens, 1,008,000 reported output tokens and 86,000,000 context snapshot bytes. Rejected trial files count toward the 40,000,000-byte audit cap. The invocation wrapper charges returned usage before mechanical eligibility is decided.",
      "The changed route feeds one selected grammar pair into the existing exhaustive assembly and downstream reader, semantic and audit path. The supplied diff preserves the 512-token complete-prompt ceiling, the role-level token limits and the existing scientific decision rules. The separate exact committed live release remains required."
    ],
    "limits": [
      "The declared offline test ran once and completed through the original process session. It checked retained numeric evidence and packet pins. It did not recompute the pinned-tokenizer preflight or exercise live transport, selected-session relocation after a real invocation, or final sealing.",
      "The reviewer and authors share the requested GPT-6.2 Sol model and use fresh, procedurally distinct contexts with requested high and low effort respectively. Effective effort, backend identity and hidden service context remain unattested.",
      "No credentials, live author answers, rejected responses, bank material or scientific scores were inspected. The unchanged scientific and resource gates retain their prior reviews."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 9.262406000000002
}
```

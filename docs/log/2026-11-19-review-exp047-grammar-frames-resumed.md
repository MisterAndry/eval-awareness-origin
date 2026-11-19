# EXP-047 resumed symbolic-frame pre-use and prior result

**PASS** at exact head `cf606a7127ec7fbf91922a54fd9b8e6a8bea80ff` in the same independent Sol 6.2/high thread.
It confirmed the actual ADR-0071 stop, exact ADR-0072 pre-use, and startup recovery.
The verifier printed both heads, confirmed no implementation differences and exited 0 with 34 tests.

Reported 61297 input and 2480 output tokens.
Journal SHA-256 `06624d6ef46433ae487d48fd6fbd2f9f5b0876d93248b624929545590643ebf6`.

```json
{
  "verdict": "PASS",
  "review_head": "cf606a7127ec7fbf91922a54fd9b8e6a8bea80ff",
  "findings": [
    {
      "gate": "ADR-0071 stopped outcome",
      "verdict": "PASS",
      "detail": "The terminal receipt and safe result agree on one selected author attempt and a grammar-evidence-stop. Both coherence checks, all four reference cases, the within-final comparison, and three cross-split comparisons passed. The remaining cross-split comparison refused a shared record and binding frame. The run recorded zero bank renders, reader assignments, and scientific attempts."
    },
    {
      "gate": "ADR-0072 symbolic-frame pre-use",
      "verdict": "PASS",
      "detail": "Mechanical preselection permits spaces and ASCII punctuation except pipe in literal template segments. It requires nonempty punctuation signatures and compares records and bindings separately after removing spaces. The independent custodian retains both legend coherence checks, four reference cases, and all five semantic comparisons. The displayed author assignment adds symbolic-frame instructions and contains no spent wording or verdicts. The gate reaches only the early grammar checkpoint."
    },
    {
      "gate": "Same-context review recovery",
      "verdict": "PASS",
      "detail": "The recovery code requires an initial journal containing only thread.started and turn.started, an absent accepted review, and a matching initial packet hash. It pins the initial journal digest and checks the resumed thread against the initial thread while requiring a PASS for the reviewed head."
    }
  ],
  "evidence": {
    "historical_terminal_sha256": "938d8d006e224418aa042dfaba72d1760eaf963e4e0b1be85b892082f474c23f",
    "historical_terminal_exit": 0,
    "verification": {
      "checkout_head": "0c2726258f5ce0a81853e05e8603e41a2b1f56f1",
      "scoped_diff": "Empty across src, scripts, tests, configs, pyproject.toml, and uv.lock",
      "command_runs": 1,
      "tests_passed": 34,
      "exit_code": 0
    },
    "pins": "The three author previews match the configured variant hashes and author context hash. The inert auditor preview matches the configured custodian context hash. The profile pins the CLI, catalog, and code-mode host, and the inert verifier reported delayed stdout and terminal exit 7."
  },
  "limits": [
    "The safe packet supplied the historical result, recovery diff, and preview receipts. I did not independently rehash historical artifacts or host binaries, inspect private role output or the bank, or verify checkout differences outside the commanded paths.",
    "The five additional repository consistency tests in the separately reported 39-test run were outside this verification."
  ]
}
```

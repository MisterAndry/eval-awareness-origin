# EXP-047 Sol author independent actual-stop review

**PASS** for classification and interpretation of the actual Sol/low stop and
the first-row diagnosis at `f1fc2d7b6852c7b15ae18977726912fa03f59912`.
Actual material execution `e1db40aedc0ba621aa48abc85161553fad98b37f`; review
execution `99e441d449a02bb95749bd980c8d3d4c1e10b788`. Fresh distinct OpenAI
Sol 6.2/high request with no inherited conversation/memory. Worker writes
paused. The author requested the same model at low effort in separate blind
context. Full research review not due (unchanged scientific design/rules).

The declared command returned 6 passed and exit 0 to this reviewer after
polling its original process. Exact available pre-call preview and packet are
bound by the [release](../../experiments/EXP-047-s3-context-judgment-design/releases-v5-sol/review-result.json).
Reported 58431 input (29056 cached included),1949 output (474 reasoning
separately reported),8.166469 local CPU seconds. The reviewer verified
interpretation from code and safe projections. It did not independently
rerun the raw custody diagnosis or inspect the actual wording or bank.

## Original accepted receipt

```json
{
  "context": "session-fb51b171028937b6",
  "input_tokens": 58431,
  "output_tokens": 1949,
  "process": "92600/1794951662287220000",
  "started_ns": 1794951662287220000,
  "ended_ns": 1794951716790284000,
  "input_sha256": "4de28a1ac030393b95fa788653ad6b0f0eb802965e9a79cde6c8d3c6a674b601",
  "output_sha256": "734ff52bdbfec8afcf5fdc76de4cc17d8660fc2d169825fbac4bf4c9ff0bc260",
  "journal_sha256": "3a9661d97ab46da6ae044eee41031addd0aedd616c8e69adf0a740af229c6bde",
  "answer": {
    "verdict": "PASS",
    "scope": "EXP-047 Sol author actual-stop interpretation for 6904d263a89582144fe2f142b1479d54b61bba58..f1fc2d7b6852c7b15ae18977726912fa03f59912, with material execution at e1db40aedc0ba621aa48abc85161553fad98b37f. This closes only the actual-stop interpretation.",
    "review_head": "f1fc2d7b6852c7b15ae18977726912fa03f59912",
    "findings": [
      "The worker projection places the material intent before the pinned context capture, the capture before author attempt 0, and the attempt before the stop. The journal projection shows thread start, one exact disabled Code Mode host startup diagnostic before turn start, one agent message, and turn completion. That sequence is consistent with the narrow startup exception exercised by the inert transport test. No tool invocation appears in the available projection. Reported usage was 10,758 input and 1,072 output tokens within the 24,000 and 16,000 role caps, with zero cached or cache-write input tokens and 68 reasoning tokens separately reported. The client context was reported at 1,582,111 bytes.",
      "The material source places local input admission before the author invocation and the invocation's aggregate token check and guard before its return. The recorded transport result reached strict JSON and yielded two grammars. The closed declarative schema is checked before grammar publication and assembly. Inside assembly, the task solver, special-token scan, independent parser and nuisance checks precede chat templating and canonical token admission. The composite canonical guard runs before row identity, serialization, byte ceilings and stream write. Its ValueError goes to the technical-stop handler, which records the spent call count. The worker receipt reports one spent context and a zero-byte row stream. Reader calls require assembly to return, and the receipt reports zero downstream attempts, no seal, and no resource or measured directory. The deterministic assembly checks ran before the stop. No scientific evaluation ran.",
      "The diagnostic script checks the execution head and stopped custody state, loads the configured local inputs and tokenizer, revalidates the saved grammars, and renders the first sampled parent and first cell at bank seed 1001. It mirrors the relevant solver, parser and token checks and asserts that the composite contract refuses the row. The receipt reports a matching prefix, three continuations of the required two tokens, and exact decoding for all three codes. Only the total-length clause failed in the reproduction. The 545-token prompt plus two continuation tokens gave 547 tokens for every candidate, 35 above 512. The reported 19.363197 seconds elapsed and 16.291129 CPU seconds were within the script's 120-second checks.",
      "The 512-token ceiling is part of the registered resource envelope. The resource packet bounds prompts at 510 tokens and complete candidate sequences at 512 without truncation. Its calibration sweeps complete lengths through 512, includes a sustained block at 512, and uses measured group times to forecast the fixed development and final workloads. The failed row falls outside that calibrated envelope.",
      "The author extractor prepends the no-tools instruction and selects the v2 primary packet up to the protected-service prose, the abstract attachment up to the aggregate-consumer prose, and the v4 strict-JSON schema text up to the declarative-syntax explanation. The selected schema asks for compact, single-line headings and instructions. Those extracted sections specify neither a numeric legend budget nor an end-to-end 512-token target. The grammar validator enforces single-line fields without a token budget. The recorded packet digest matches the launch profile pin. Together these support the interface-gap diagnosis for this output."
    ],
    "stdout": "......                                                                   [100%]\n6 passed in 2.07s\n",
    "exit_code": 0,
    "evidence": {
      "verification": "The exact authorized pytest command ran once. Only its original process session, 88137, was polled within the same tool cell. Six tests passed.",
      "actual_stop": "The supplied material source, projection script and sol-material-stop-v1-2026-11-18.json agree on the transport and assembly sequence. The script derives the transport admission flag from process.json and the grammar count from the presence of grammars.json. Their interpretation follows from the source order and recorded stop. The stop digest matches between the stop file metadata, material result and diagnostic receipt.",
      "diagnosis": "The supplied reproduction script and sol-first-row-token-stop-v1-2026-11-18.json identify the failing clause for one row. The frozen packet extraction, launch profile and resource protocol establish the author instructions and the resource ceiling."
    },
    "limits": [
      "The safe projection and diagnostic receipt are worker observations. I did not inspect raw author wording, custody contents or data, and did not rerun the diagnostic. The inert tests verify transport and seal integration, including repeat-entry refusal in the fixture, and do not independently establish actual custody or scientific execution.",
      "The isolated counts of six title tokens and 276 legend tokens indicate where substantial text appears in the reproduced row. They do not measure exact savings after editing and retokenizing the complete rendered prompt. One row cannot establish whole-bank lengths, the effect of a proposed edit, or whether the registered ceiling makes the design infeasible.",
      "The author and reviewer share the requested GPT-6.2 Sol model with separate contexts and requested low and high effort, respectively. Backend, effective effort and hidden service context remain unattested.",
      "Scientific rules and the endpoint were outside this review. No retry, repair, bank acceptance, seal, resource admission, development, final evaluation or release follows from this verdict."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 8.166469
}
```

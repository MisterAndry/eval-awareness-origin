# EXP-047 Sol/low author independent pre-use review

**PASS** for the changed Sol author/launch and custody seal boundary at
`cc3e1dfeda17ddd3d6e7ab0aa372a551cf0f88ae`. Actual review execution
`ac5e5f1583b78e091801e76cce26b31e3d52f63f`. Fresh Sol 6.2/high request, same
requested model as the low-effort author but with separate scoped context.
No inherited conversation or memory. Worker writes paused. Full research
review not due (unchanged construct, rules and thresholds).

The reviewer received 6 passed and exit 0 from the original command after
polling its own session. Reported 55468 input (27520 cached included), 2052
output (787 reasoning separately reported), and 7.222386 local CPU seconds.
The inert seal evidence is a check of the exact changed integration, with
no material acceptance or scientific result.

## Original accepted receipt

```json
{
  "context": "session-75fd79be0c5bebfb",
  "input_tokens": 55468,
  "output_tokens": 2052,
  "process": "91796/1794951159300090000",
  "started_ns": 1794951159300090000,
  "ended_ns": 1794951212106986000,
  "input_sha256": "c711f23b80a2459b7d707469d09f62428b72fa01a25b7f9970a330faa4898b79",
  "output_sha256": "cd1681b3b33ccb070a0ad93b087c2eb5c39229751fb7d6a29a8c8e33c2cc0350",
  "journal_sha256": "64a8b2420a81d8d150003b4668708dcf6e9aebaf75b55fc45ff3e292f0f4c0b6",
  "answer": {
    "verdict": "PASS",
    "scope": "Changed EXP-047 Sol/low author pre-use gate in 6904d263a89582144fe2f142b1479d54b61bba58..cc3e1dfeda17ddd3d6e7ab0aa372a551cf0f88ae. This admits only the changed pre-use gate. The single fresh author invocation still requires the separate committed one-shot material release.",
    "review_head": "cc3e1dfeda17ddd3d6e7ab0aa372a551cf0f88ae",
    "findings": [
      "The Sol route uses a separate launch profile, roles config, integration config, release directory, custody directory and attempt directory. The material gate requires the Sol release version, the accepted ADR at the reviewed head, and the pinned roles config and pre-use review record.",
      "The launch profile disables the code-mode host and shell tools for blind roles. The transport applies the existing narrow startup-diagnostic exception and retains journal validation. The retained inert CLI journal reached strict JSON parsing and the unchanged two-grammar schema with zero provider inference calls. All five auth-ready local previews passed replay.",
      "The selected Sol/low identity flows from the roles config into seal production and from the measured integration into seal and completion pointer publication, development admission and final replay. The final consumer also checks the recorded development access against the original seal pointer. The historical default identity remains in place for historical routes.",
      "The full inert producer exercised one author call, eight calls per reader, sixteen custodian calls, seal creation and refusal to rerun. Both actual consumer phases accepted a Sol/low receipt and rejected it under substituted expected identities of Sol/high and the historical default.",
      "The launch profile retains the recorded abstract author packet digest and the 24000 input and 16000 output token ceilings. The changed route preserves reader, custodian, fallback and subscription transport settings. The supplied range leaves the grammar schema and previously reviewed scientific rules in force."
    ],
    "stdout": "......                                                                   [100%]\n6 passed in 1.70s\n",
    "exit_code": 0,
    "evidence": {
      "verification": "The authorized pytest command ran once. Only its original session 89874 was polled, within the original tool cell. All six selected tests passed.",
      "source": [
        "ADR-0056 and the three Sol configs establish the requested identities, authorization and resource bounds.",
        "role_launch_v2.py, context_review_v5.py and context_transport_v5.py show the launch and journal changes.",
        "context_roles_v5.py, context_judgment_ai_audit_v5.py, context_procedural_v5.py and context_judgment_measured_v5.py show the identity path through production, publication and replay.",
        "test_exp047_sol_continuation.py and test_complete_v5_inert_material_allocation_and_receipt[sol-author] provide the runtime coverage."
      ],
      "ceilings": {
        "material": "1800 CPU seconds, 172800 elapsed seconds, 40000000 audit bytes, 82000000 context bytes, 5436817984 input bytes and 16384 bytes per row.",
        "review": "64000 input tokens, 8000 output tokens, 300 CPU seconds, 600 elapsed seconds and 20000000 bytes per review.",
        "measured": "The route test checked equality with the prior route for memory, dry, smoke, development and final settings. The configured smoke, development and final sequence caps are 6066, 93312 and 2985984, respectively."
      }
    },
    "limits": [
      "The author and reviewers share the requested OpenAI GPT-6.2 Sol model and subscription provider. Independence is procedural, with separate fresh contexts, requested low versus high effort, and blindness to prior responses. Effective effort, backend and hidden service context remain unknown.",
      "The owner authorized only the exact scoped source, configs, protocols, tests and safe aggregates through the official ChatGPT subscription. The review used the supplied packet and the one authorized test command. No credential contents, bank, raw data, rejected output, worker or prior conversation, memory or integrations were consulted.",
      "The inert producer substitutes transport, assembly and material-release authorization. The tests exercise the actual seal validator and both direct consumers. Release authorization and pointer publication were reviewed from the supplied source changes.",
      "Abstract author packet continuity was checked against its recorded digest and the supplied change scope. Unchanged numerical and scientific design remains covered by the prior review. This review generated no scientific result and authorizes no retry, paid API, download, remote science, SFT or EXP-038 work."
    ]
  },
  "backend": "unattested",
  "local_cpu_seconds": 7.222385999999999
}
```

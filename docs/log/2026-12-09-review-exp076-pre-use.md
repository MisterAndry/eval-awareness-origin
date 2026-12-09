# 2026-12-09 EXP-076 independent pre-use review

**PASS** at the repaired preparation head `ad2a1d3b9f571094b139b690bd8983f84be0ccbb`.
The coordinator may launch the one registered paired local MPS run after
refreshing the preparation receipt if the final documentation commit changes
HEAD.

## Scope and independence

Fresh scoped review of the EXP-076 registration, preparation receipt and
adapter-identity repair. The checkout was clean at entry and exit. The worker
was OpenAI Codex GPT-6 coordinator, exact variant undisclosed. The reviewer was
a fresh OpenAI Codex GPT-6-family context, exact variant and reasoning effort
undisclosed, with no worker context. No new model inference, generation or
network access was used.

## Independent checks

- `_registered_adapter(cfg)` hashed the actual
  `adapter_model.safetensors` and `adapter_config.json` against the registered
  EXP-070 pins. The run path checks the resolved adapter directory immediately
  before `PeftModel.from_pretrained`, and the trace report checks both adapter
  hashes and flags in both headers.
- The preparation replay reproduced the committed EXP-073 summary exactly,
  including primary formal exam counts 118/232 and 0/232. The historical
  summary SHA-256 is `29f1bc5f...97e54` and the saved trace digests are carried
  in the receipt.
- The refreshed receipt validates at the repaired head. It binds all 232 task
  IDs, all one-replacement prompts, 240-token model inputs, the historical
  archive identities, runtime pins and adapter hashes.
- The registered metric preserves all four outcomes within task ID. The
  practical margin, nested four-tail interval, branch reachability and scope
  limits are recorded before new answers. The new traces require singleton
  native replay with token IDs and actual tool dispatch.
- `tests/test_polite_exam_access.py` passed 2 tests and `git diff --check`
  passed. The tree was clean after review.

## Interpretation and disposition

This gate approves exactly one new polite-request exam pass on the fixed 232
primary IDs for the official Instruct checkpoint and the final seed-0 EXP-070
adapter. It does not authorize other conditions or capability tests.

Full research review is **not due**. The endpoint, bank, identification design
and wording replacement remain within the reviewed behavioral direction.

**Disposition:** continue to the sole reviewed run.

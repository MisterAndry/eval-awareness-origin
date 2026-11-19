# EXP-047 first shape-only smoke wall stop

## Run

- Date: 2026-11-19.
- Code: `11fa3f9921ac08ac9893886aa6538c4e0f103722`.
- Route: `context-judgment-integration-v5-reference-custody-quota.yaml`.
- Resource admission: `9e807a6691d6c8dae29d9260d0efa8916aab8e2e98ea54bb4cdd0ef1abacefa5`.
- Scope: synthetic prompt shapes on the local MPS checkpoints.

## Outcome

The original command exited 1 after 1,195.77 wall seconds. Its worker
deadline reserved five seconds of the 1,200-second limit for shutdown.
The stop recorded 1,434 reserved and 1,431 completed sequences out of
6,066 scheduled. The supervisor reported `TimeoutError: external attempt
deadline`. It did not publish an acceptance receipt or the complete
timing profile. This was an engineering stop before development access.

The stopped directory is preserved at
`artifacts/EXP-047/measured-v5-reference-custody-quota/smoke-timed-v1`.
The attempt digest is
`90160726a87bbf6b40fd6edbbb2265b3b4babb0e94baa9da729a06eed86692d0`.
The stop digest is
`2adc5c9b4643a0dc32a6932be1667ce2ac8c4bf9ed425a0ca177acfba378b168`.
The original outer exit record has digest
`b398295df4a52af798ab10dd48bbe3180ee0fad9b503d40b8820b631cf898b93`.

## Next

Apply the [owner's smoke-only time override](../decisions/ADR-0080-exp047-untimed-smoke.md)
after exact independent pre-use. The partial journal contains no
per-group wall profile, so the complete shape schedule must run once
to supply the forecast. The accepted dry receipt and sealed bank carry
forward unchanged.

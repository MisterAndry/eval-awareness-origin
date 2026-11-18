# EXP-047 ADR-0066 stopped after the third accepted fallback packet

Exact material launch `ee67d13bf7a4fcb9b9e5bc866a433ce5191c66f8` used the
same-context pre-use PASS at `0f6d531`. The worker exited 0 after recording
`technical-stop` with `role transport failed; attempt spent`. Both previously
accepted packets were replayed locally. New packet three passed all 59 items
under the registered guard, giving 177 accepted items across three packets.

Packet four ended in `turn.failed` with a Codex subscription usage limit.
No completed role receipt, final answer or token usage was reported for it.
The refusal concerns service capacity. No custodian, seal or measurement
followed. Material stop SHA-256
`0ebb50d7ac0bbdf31304708f2437b1cf570a44e842c0da62989a8553f01c43a5`.
The third completed journal SHA-256 is
`de29f099d0ebfcb6066a60de6366948fd18d7cbd581761e5f64d1687cc01391a`.
The new worker used 270.254 wall seconds and 16.76 CPU seconds. The third
packet reported 31308 input and 10832 output tokens. Preserve the unsealed
custody and independent pre-use. The subsequent official status probe
reported ordinary usage available before the new overnight preparation.

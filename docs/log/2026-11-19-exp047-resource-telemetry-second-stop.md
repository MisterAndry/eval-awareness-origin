# EXP-047 repeated host telemetry timeout and native sampler verification

The second model-free dry run used `65e46f7` with the same original
implementation and configuration. Both synthetic numeric summaries and
development transport completed. The final transport phase stopped when
`vm_stat` received 6.23 ms remaining from the common 100 ms host-sample
window and timed out. The supervisor exited 0 while reporting a technical
stop. No aggregate monitored resource receipt or scientific result was
published. The attempt consumed 449.93 wall and 440.90 local CPU seconds.

The second scratch is retained as
`resources-reference-custody-quota-telemetry-stop-v2`, with stop SHA-256
`e6ece22906233f6eefb843be343ecf710adbe30b265fd67ca72b90cba6a2dc74`
and supervisor exit SHA-256
`2e70ef46ffb907f16c692811fa9d5c2460a3628b8a2ed4b65b46a4fbfaf4adfe`.
Together both failed passes commit a conservatively rounded 1,016
seconds to the original 7,200-second resource allowance.

The installed arm64e tools query the same Darwin API and metrics used by
the native sampler: memory pressure via `sysctlbyname`, total memory via
`hw.memsize`, integer free percentage via `memorystatus_get_level`, and
swapout/compressor page counters via `host_statistics64`. The SDK
`mach/vm_statistics.h` and `mach/host_info.h` define the requested
152-byte revision 1 layout. In 24 bracketed host comparisons all 96
stable observations matched the original command readings. The native
worst sample was 0.208 ms. This is a readiness check without scientific
input. The exact late/malformed rejection, thresholds, sampling interval,
watchdog, bank seal and scientific rules remain required.

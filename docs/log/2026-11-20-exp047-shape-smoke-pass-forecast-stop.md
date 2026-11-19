# EXP-047 complete shape-only smoke and registered forecast stop

## Smoke

The independently reviewed ADR-0080 route completed at
`25b40f0d054cbc586eafab9b16e1c475b01a1fda` on the existing sealed bank
and accepted resource dry. The smoke used an ordinary synthetic prompt
token and all three pinned local checkpoints. It completed 2,022 groups,
6,066 sequences, and returned exit 0. The supervisor recorded 5,956.66
wall seconds and the accepted receipt charged 5,956.86 seconds. Exact
receipt replay confirmed the full profile and its finite charge.

The independent native observer recorded 12,239 samples, normal host
pressure, minimum available memory 41,918,880,808 bytes and a stable
swapout counter of 48 pages. No sample was unavailable. These observations
supplement the original memory, disk and completion checks. The worker
reported peak MPS driver use of 15,654,862,848 bytes.

## Forecast

The original complete-profile gate used the accepted smoke charge, the
same resource dry and transport data, and the largest applicable
non-cold timing on each checkpoint with the registered 1.25 margin.

| Stage | Scheduled sequences | Forecast wall seconds | Registered wall limit |
| --- | ---: | ---: | ---: |
| Development including smoke | 93,312 + 6,066 | 185,742.11 | 7,200 |
| Final alone, conditional projection | 2,985,984 | 5,749,526.63 | 172,800 overall |

Exact model-free replay of `_forecast_limits` at `454f6f6` returned
`complete-profile forecast exceeds the envelope` at the development
comparison. It verified the accepted resource evidence and the sealed
bank identities using the seal, hashes and file metadata. No
development release or access occurred. The final row is a resource
projection only. There is no development score, frozen candidate,
final score, uncertainty interval or scientific decision.

The [engineering aggregate](../../experiments/EXP-047-s3-context-judgment-design/results/untimed-smoke-resource-forecast-v1.json)
records the profile and forecast hashes and the exact resource stop.
The older [timed](2026-11-19-exp047-shape-smoke-timed-stop.md) and
[untimed memory](2026-11-20-exp047-untimed-smoke-host-stop.md) attempts
remain archived. The smoke-specific time override and the unchanged
registered development/final envelope both applied. Hand off the actual
outcome to a different fresh reviewer.

# EXP-047 first resource-only attempt stopped on a host telemetry deadline

The sealed [material outcome](2026-11-19-exp047-reference-custody-sealed.md)
was pinned at `502171f`. The first original resource dry run produced
both synthetic numeric summaries and completed the development transport
publication. The continuous resource supervisor then stopped before
final transport completed. The nested traceback reports `TimeoutError:
host telemetry sample deadline` before the macOS `memory_pressure -Q`
query. The original sample deadline and stop handling operated as coded.
No complete resource admission, inference, measured score or final
access occurred.

The supervisor returned its `technical-stop` status and exit 0 after
565.79 wall seconds and 561.61 local CPU seconds. Preserve the full first
scratch under `resources-reference-custody-quota-telemetry-stop-v1`, with
the separately retained supervisor receipt. Stop SHA-256
`9a0be32d6154b08febd939725b299e396df6e1b45bcaf3f47f4594f0360f75f6`.
Supervisor exit SHA-256
`7f7309f1a15bc043f6c69a3658294fd07e3f384055cc22a66e11b332cb845f86`.

Thirty subsequent model-free samples through the original 100 ms host
sampler reported normal pressure and met the reserved-memory check. The
maximum observed sample time was 37.53 ms. This establishes readiness
at that point. Under the owner's authorization to resolve technical
stops, retry the unadmitted resource stage against the same seal, code,
configuration and full original safeguards. Charge the earlier 565.79
seconds against the overall 7,200-second resource allocation. No
completed material stage is rerun. Keep the failed combined resource
attempt separate from any later fully monitored admission.

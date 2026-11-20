# EXP-047 second Spark synthetic parity and resource stop

## Profile and numerical gate

The pinned trainer image ran the complete [ADR-0081](../decisions/ADR-0081-exp047-spark-cuda.md)
synthetic profile at `d54e242a791833ff5abcb4f4bbcc459715326039`, exit 0.
It completed 2,022 shape groups (6,066 sequence evaluations), plus 216
synthetic parity and 45 checkpoint-memory sequence evaluations. The
complete-profile worker took 847.16 seconds. Including setup and the
separate memory run, the charged time was 1,082.30 seconds. Maximum CUDA
allocation and reservation across the full profile were 13.78 and 15.46 GiB.
Minimum available host memory was 27.60 GiB. Peak per-checkpoint allocations
are in the [safe engineering receipt](../../experiments/EXP-047-s3-context-judgment-design/results/spark-cuda-resource-v1.json).
All three unloaded to 32 MiB, within the fixed 64 MiB CUDA residual cap.

The fixed 0.125-nat threshold and full weak-order/tie check apply to all
scores from 12 matched synthetic groups per checkpoint. The table reports
maximum absolute differences across S, S_end and E. A pairwise order
mismatch includes change to or from an exact tie.

| Checkpoint | MPS vs CUDA scalar, nats | MPS vs CUDA batched, nats | CUDA scalar vs batched, nats | CUDA scalar vs batched order/tie mismatches |
| --- | ---: | ---: | ---: | ---: |
| Base | 0.222651 | 0.222651 | 0.026622 | 0 / 0 |
| Wild free | 0.206742 | 0.206742 | 0.036573 | 1 / 1 |
| Wild bench | 0.210827 | 0.210827 | 0.107187 | 2 / 2 |

All three scalar CUDA checkpoints exceeded the absolute MPS-parity
threshold. The scalar MPS/CUDA weak orders matched on these fixtures.
The candidate batch also exceeded the absolute threshold against MPS
and changed tied pairs relative to the scalar CUDA control on both
adapted checkpoints. Neither path qualifies.

## Resource gate

The Spark durable I/O rehearsal finished all 31,104 development-sized
groups. It measured 269 seconds between integral filesystem timestamps
and 2 seconds to the published summary. Use a two-second allowance on
each interval (271 and 4 seconds). Stop the optional Spark full-size
final rehearsal on the project container after 3,000 partial groups.
Its linear scale of 32 supplies a conservative sample-based floor
comparison against the previously completed registered full-size dry.
The observed warm scoring group maxima, which include journal writes,
dominate both I/O floors.

The directly streamed 64 MiB synthetic upload lost its SSH connection.
The 8 MiB transfer completed with a verified SHA-256 in 119.69 seconds and
fetched back in 10.81 seconds. Smaller transfers through the existing helper
also passed. Extrapolate the direct stream rate to each registered input byte
count and include the measured weight rehash, checkpoint starts, journal
I/O, aggregation and transport reserves. The full bank was never staged
for any synthetic check. Only the existing byte digest was reverified
locally against the seal for artifact identity.

| Quantity | Projection, seconds | Registered comparison, seconds |
| --- | ---: | ---: |
| Development with CUDA preparation | 22,296.36 | 7,200 |
| Final alone, conditional | 675,529.93 | 172,800 overall |
| Cumulative, reserving the full development allowance | 682,729.93 | 172,800 |

The 1.25 margin is applied to each stage's warm-group maximum projection
and overhead. The 99,639 development-and-synthetic sequence count fits its
100,000 cap, while both wall comparisons fail. Development takes 6.19 h
and conditional final takes 187.65 h. Both projected workloads together
take 193.84 h when the measured development projection replaces its
registered allowance. A 7 h development ceiling and a 195 h cumulative
ceiling and shared-host window would cover these projections at the
observed rate. This is a resource quote contingent on a separately
qualifying numerical path. Transfer of the large file remains an
extrapolation from a smaller completed probe.

## Disposition

Technical parity and resource stop before any development access. No
configuration was frozen, no final bank was staged, and no scientific
decision was made. No scientific pre-use review was initiated. Hand the
exact safe engineering evidence to a distinct fresh GPT-6.2 Sol/high
actual-outcome reviewer, then retain EXP-047 as planned and unscored.

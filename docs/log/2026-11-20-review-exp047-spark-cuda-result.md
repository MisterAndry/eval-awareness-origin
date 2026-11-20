# EXP-047 independent actual-outcome review for the second Spark

**PASS** for the technical stop at
`cd90addfde25a99d1489aaac07a522072bbf3722`. A fresh GPT-6.2 Sol/high
reviewer covered `aed5d2971c3a402e86281cef0c553440358d50a2..cd90addfde25a99d1489aaac07a522072bbf3722`
without worker history. Worker and reviewer shared the OpenAI provider.
Full review: not due (technical stop within the unchanged EXP-047 gate).

The reviewer verified the changed code, protocol and committed safe
aggregate. Four scoped CUDA tests passed. The reviewer reproduced
22,296.3558697 seconds for development, 675,529.9301623 seconds for
conditional final and 682,729.9301623 seconds for the registered
cumulative comparison. Both wall limits fail. The 99,639 sequences
include development and the completed CUDA preparation. The earlier
partial profile has at least 2,022 additional completed shape sequences
and is accounted for separately. All three CUDA scalar and batched
comparisons with MPS exceed 0.125 nats. CUDA option batching changes one
exact tied pair for Wild free and two for Wild bench versus scalar CUDA.

## Timing reconciliation

The initial review identified the difference between the raw checkpoint
load/exit sum of 201.155450847 seconds and the per-stage forecast input
of 176.976173514 seconds. The consumed profile has SHA-256
`ec6a9d3d89ef4fdaf9140cca02578d45a19c1f64b7ff4e768f0bd69d268afd23`,
matching the existing aggregate's `cuda_synthetic` field. Synthetic
parity is inside the caller's gross context-exit timer. Its measured
seconds were 8.163006158079952 (base), 7.984862833283842 (Wild free)
and 8.031408342067152 (Wild bench). Subtract 24.179277333430946
seconds from the gross load/exit sum for the science-stage overhead.
These synthetic-only calls are already included in the completed
preparation charge. The same independent reviewer confirmed the code
path, the supplied digest binding and the exact arithmetic. The
forecast receipt and its numeric values remain unchanged.

## Coverage and disposition

Full-scale Spark final I/O and large-file transfer are extrapolations.
The reviewer received the permitted code, protocol, receipt and safe
timing supplement. The original per-group timings, numerical vectors,
remote history and bank material are outside this review scope. Numeric
extrema and order counts are checked against the supplied aggregate.
No scientific pre-use or scientific-result verdict was issued.

EXP-047 remains planned and unscored. A future run requires a qualifying
numerical path, resource admission for the shared Spark window and a
fresh exact pre-use PASS before development.

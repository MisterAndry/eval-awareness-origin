# EXP-047 batching worker repair and reducer finding

**Worker corrections confirmed, end-to-end FIX BEFORE USE** for
`51f3d3fa76c43138bdf7adaee06d6f55020e5967..4e4a46758be3dff60b04c6fdff0a06c29ac67580`.
Same GPT-6.2 Sol/high reviewer as the initial scoped review, independent
of the worker and sharing the OpenAI provider. Full review: not due
(changed-risk numerical follow-up).

The timing baseline now calls the historical synchronized CUDA scorer.
The comparison treats exact terms as mandatory for physical batch
duplicates and checks scores and top sets across layouts. A worker mock
injected allocator OOM in the size-16 inspection and size-3 timing.
Previously completed layout and timing records survived, size 8 ran,
and the report retained all 19 reserved-but-uncompleted sequences.
The full inventory remains 17,172, including 972 extreme/tail sequences.
Sixteen scoped tests, Ruff and git whitespace checks passed.

A new blocker in the result reducer remained. Artificial receipts above
the process caps, missing required identities/tails/layout coverage and
missing most timing blocks selected size 3. The receipt byte digest
establishes transfer identity. Selection must also validate required
contents, finite elapsed time, sequence accounting, complete repeats,
and timing block inventory. No checkpoint weights or scientific data
were accessed. The confirmed worker repairs and this defect retain their
original verdicts.

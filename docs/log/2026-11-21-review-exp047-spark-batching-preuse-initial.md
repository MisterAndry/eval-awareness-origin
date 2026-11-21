# EXP-047 fixed-Spark batching policy and integration review

**Policy PASS, numerical FIX BEFORE USE** for
`bd3a2ccdf799c64d6d9b729995d47c26d14a6175..51f3d3fa76c43138bdf7adaee06d6f55020e5967`,
by the GPT-6.2 Sol/high reviewer from the initial scoped design review.
OpenAI provider shared with the worker. Full review: not due (no change
to the endpoint or registered scientific inference).

The revised schedules, timeline, selection rule and sensitivity proposal
resolve the design findings. One arithmetic correction remains: 972
extreme/tail sequences because size 1 is checked once per arm and repeat.
The total of 17,172 in the plan is correct.

Three numerical findings at the reviewed head:

1. The timing baseline omitted the registered scalar caller's explicit
   synchronization and trace validation. Use the historical caller.
2. The comparison rejected unequal individual terms for a duplicate
   scored in separate physical batches, even when its scores and top sets
   were equal. Require exact terms for duplicates scored together and
   check the registered score/top sets across layouts.
3. A mock allocator OOM during size 3 timing lost the completed size 1
   measurement and prevented size 8 from running. Preserve completed
   layouts and timing cells, stop the affected size and retain reservation
   counts. A deadline or host guard still stops the worker.

Twelve focused tests, Ruff and git diff whitespace checks passed at the
reviewed head. An independent CPU fake causal backbone and separate
selected-row head matched the full-logit FP64 reference within 3e-7
nats. It exercised a permutation, mixed lengths, a real EOS token in the
input, and the controlled perturbation. The scientific banks, model
weights and Spark were outside the review. Review the exact repairs
before any CUDA checkpoint forward.

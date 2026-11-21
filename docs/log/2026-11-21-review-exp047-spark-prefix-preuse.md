# EXP-047 independent optional shared-prefix pre-use

**PASS** for the base-only finite synthetic prototype at
`1b07de47379786021565ccd86304167c6cffb789`, and launcher SHA-256
`b90f3ce85a63574605a8119375f866a5f8549eef430f4eec503d13d24ae8396c`.
Fresh GPT-6.2 Sol/high, exact coverage `d41764e..1b07de4), including
targeted corrections. Worker and reviewer share the OpenAI provider.
Full review: not due (synthetic engineering only).

The initial FIX identified the distinction between the minimum remaining
window and a worker cap, and a receipt that could claim success after
failed CUDA unload. A durable-caller mock reproduced the false success
at 70 MiB post-unload. The corrected worker confirms 516 reservations
and completions after the unload and final guard. The exact launcher
binds terminal completion of the matrix, the shared elapsed budget
and remaining reservations. It verifies S3/S4 with deadline-bounded
queries and rechecks the same driver under the profile lock.

Two checked-in CPU cases passed. Independent no-weight CPU replay in a
toy OLMo 3 using both eager and SDPA confirmed the selected terms in
12 length/backend combinations, including sliding-window boundaries.
Full-logit terms, cache branch permutation, duplicates and fresh repeats
matched exactly after FP32 normalization. A forced timeout between
the prefill and suffix withheld the suffix forward. The independent
inventory is 196 control and 320 timed reservations including the
explicit shared-prefix row on each cached call.

The reviewer had no Spark, registered checkpoint weights, or scientific
bank access. The main matrix scores were outside this review. The
prototype requires actual budget and fresh guarded Spark admission;
all CUDA performance and numerical findings require outcome review.

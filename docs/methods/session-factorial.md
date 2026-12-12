# Paired factorial session reports

Use [session reports](session-reports.md) without changing the grammar,
including exact and wrapped successes and every error. Run the original
report replay (which first checks EXP-078), require identical bytes and
hash, check the preparation and trace hashes. Keep all GT partners.
In each arm, condition and repeat preserve the original case index
throughout. Use the original input and singleton caller, changing the
schema field to None only in N. Verify full strings, JSON, singleton
tokens and masks. The original response dispatcher also describes what
a block would do against the original note map, even for N. That field is
hypothetical. Tool markup takes zero credit and no tool response enters
any history. Keep all ledger rows, stop IDs, input receipts, seeds and
output IDs. Reject missing, extra, reordered or inconsistent rows.

## Unit and estimand

The independent draw comprises the two ordered IDs, schema orientation
and all RNG streams for that parent across models and interventions.
The two bindings, both forms, direct requests and repeats stay together.
For every request estimate one-draw success by its mean indicator.
For each opposite pair multiply its two means **before** averaging over
parents. Independent generation streams make this an unbiased estimate
of both requests succeeding on separate fresh draws conditional on
that parent. For example 3/5 and 2/5 give 6/25 even if the first three
and last two repeats succeeded. All 25 combinations share ten draws.
They contribute one bounded parent value. For greedy this reduces to
the original conjunction. Use the same parent weighting for all means,
contrasts and differences of contrasts. The variance of the resulting
parent observations includes both between-layout variation and conditional
Monte Carlo variation (law of total variance). A second injection of
within-parent noise into these already noisy values can double count it.
This target averages over the bank generator and decoding distribution.
It does not estimate uncertainty from stochastic decoding alone on a
fixed bank. Independence assumes stable inference and separate seeded
streams behaving like independent random draws.

## Simultaneous bounds

For each bounded parent quantity linearly rescale its support to [0,1].
Rates use [0,1], bias and single-probability differences [−1,1].
Double that span for interactions and again for model differencing.
For a candidate normalized mean m > 0 form

    E(m) = (product_i(x_i / m) + product_i((1 + x_i / m) / 2)) / 2.

Each product is nonnegative and has expectation one under independent
draws of mean m. They correspond to betting all or half on observations
above the candidate. Half remains positive after zero observations.
Markov's inequality gives probability at most alpha/2 for E ≥ 2/alpha.
E is nonincreasing in m. Invert by bisection from zero to the sample
mean, returning the outer endpoint. Apply the same procedure to 1−x
for the upper endpoint, then undo scaling. A zero sample mean has
lower endpoint zero. A true mean zero produces only zeros. The same
reasoning covers one. These finite-sample bounds remain nondegenerate
at constants. Use Bonferroni over the registered family regardless of
dependence between columns. The guarantee assumes a fixed design.
The spent GT sample informed this registration, so the bounds cannot
correct for historical selection or certify a fresh replication.

For descriptive 95% marginal intervals use the paired parent sample SD
times t(.975,71)/sqrt(72), clipped to support. For constant samples
use the bounded procedure at alpha .05. Marginal t intervals can be
fragile near boundaries or with few discordances. No multiplicity claim.
Report a histogram of successes per prompt, fraction with mixed outcomes
and probability of differing success indicators across two repeats,
estimated by 2k(R−k)/(R(R−1)) per prompt. Category counts are exact
ledger censuses, with absent categories zero. See the
[registration](../../experiments/EXP-080-s3-session-factorial/README.md)
for decision limits and seeds.

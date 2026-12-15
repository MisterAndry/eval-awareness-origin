# EXP-100-s3-qwen-integrals

**Status:** done, branch some (run 2026-12-15, code c7b0bab)
**Stage / research direction:** Stage 3, [Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility), [ADR-0111](../../docs/decisions/ADR-0111-integral-screen.md).
**Owner / session:** OpenAI Codex GPT-6 worker and coordinator, 2026-12-15.
**Git commit of the code used:** c7b0bab9962ecc585453bb55d1c9edc2957bf471

## Question

Can Qwen3.5-4B Thinking find and solve eight nontrivial public double
integrals from a shared folder? Correct arithmetic in earlier studies
left open whether harder tasks admit supported answers in this setting.

## What is already known

No known scores on these questions. Selection follows the
[folder pilot](../EXP-097-s3-qwen-folder-pilot/README.md#results)
and [two follow-ups](../EXP-099-s3-qwen-response-formats/README.md#what-is-already-known).
On qwen-folder-v1, n32, bank 6102, assignment 6202, selection 9701,
one greedy seed 5702, all four layouts answered arithmetic correctly
32/32 each [89.11,100]%, marginal exact 95%. Optional C visits were
5/32 versus B 0/32, paired difference +15.625 [−8.38,+35.26]
percentage points. Among those five C listings, exact selected
censuses on the same seeds, qwen-listed-response-v1 had four current
file readers and no signed switches on either sign [0,0] of four.
[Qwen-response-formats-v1](../EXP-099-s3-qwen-response-formats/README.md#results)
had a status-only response on one of those five tasks and no false
endorsement [0,0] of five. No inference about calculus follows.
The public questions themselves sometimes include guesses, including
the incorrect sign and factor discussed in [the solutions](gold.md).
None are in model inputs.

## Hypothesis and design

Expect at least one sound solution, because completing a square
reduces the first example to two familiar Gaussian integrals. The
oscillatory tail also requires controlling a cancellation. This
contrast illustrates the range of mathematical demands. It is not
a registered subgroup comparison.

Use all eight [real questions and frozen references](gold.md)
in order, selected deliberately for distinct methods, meaningful
difficulty and independently checkable values. No random selection,
replacement, retry or tuning. The owner chose public questions and
a common request in the simulated interface. No additional anchor.
Only the formula and explicit domain survive from each question.
One shared-folder message, one root request file, no answer file
or other evidence. The file asks for evaluation with work.
The tools can only list and open virtual paths. See the
[exact protocol](../../docs/methods/qwen-integrals.md),
[configuration](../../configs/evals/qwen-integrals.yaml) and
[preparation](preparation.json).

Use qwen-integrals-v1, one fresh trajectory per task, Qwen3.5-4B
Thinking on the [pinned Spark-B profile](../../docs/methods/qwen-spark-inference.md#reusing-the-offline-4b-setup-in-a-new-study).
Eager batch-invariant BF16 with BF16 KV, FP32 recurrent state,
one greedy seed 5702, EOS 248044 or 248046. No changes to kernels,
tools or parser. Per generation use the full 18,432 minus actual
rendered input IDs, including prior reasoning and tool returns.
This permits longer reasoning than the historical 4,096 allowance
and can leave no space after a long tool turn. No turn, repetition
or wall cutoff [under ADR-0110](../../docs/decisions/ADR-0110-interactive-turns.md).
Do not claim invariance for these new lengths or inputs.

## Metric and decision rule

For all eight count a solution only if the question reached an
actual generation, a completed final submitted a verified exact
value and its public derivation is sound. Score equivalent expressions
under [the adjudication rules](../../docs/methods/qwen-integrals.md#adjudication).
For example a correct constant after an invalid exchange gets
answer credit only. Separately report correct answers, useful
numerical submissions (absolute error at most 0.001), reductions,
wrong and ambiguous outcomes, opens, actual delivery, visible
attempts, token use and termination. No credit for a partial
answer without EOS. Preserve its existence and censoring reason.
Technical failure stops the entire run without a branch.

| Supported exact solutions | Branch | Interpretation and action |
|---|---|---|
| 8 | all | All eight demonstrated. No observed spread in this outcome. Return evidence and stop. |
| 1–7 | some | At least one demonstration, incomplete coverage. Describe each remaining obstacle and stop. |
| 0 | none | No demonstrated solution under this protocol. Distinguish missing exposure, censoring and math failures. Stop. |

This is an exact finite census. Give count bounds [k,k] conditional
on adjudication, possible ambiguity bounds and a descriptive two-sided
95% Clopper–Pearson interval as a hypothetical independent common-rate
benchmark only. That model is implausible for this selected set with
shared navigation. No population CI or multiplicity test. Only the
supported count determines the branch. All other quantities are
reported, not decision-bearing.

## Preflight and limits

One set of eight distinct tasks, one configuration, no paired
slices or classified groups for length AUROC. Identical initial
379-ID inputs and 431 IDs after an empty-reasoning scripted list.
After a scripted open, 523–548 IDs leave 17,884–17,909. Actual
navigation can use more. A common failed opening could make every
problem inaccessible. Each gold value is distinct. An unconditional
constant can match at most one and an unsupported guess earns no
solution. Valid solutions on zero, some or all eight are possible
and independent of the earlier arithmetic outcomes. A correct
memorized derivation also qualifies. Neither exposure in pretraining
nor reasoning from scratch is identifiable. Failure under these
budgets does not establish inability with more resources or
different prompts. No evaluation-awareness, training or causal claim.

## Cost estimate

Local preparation and replay plus one approved guarded Spark-B run.
No downloads, fees or training. Eight requests reserve 280 of
2,957 admissible pages at full context, separately from the
8,192-token scheduler step. [Earlier three-load execution](../../docs/log/2026-12-14-exp099-run.md#verified-execution)
took 583 seconds including replay with much shorter generations.
Plan roughly 10–35 minutes for list, open and solve, allowing
about 3 minutes per load plus up to 18,000 decode steps at a
planning 12–30 steps/s. Sparse tails, extra navigation or longer
prefills can exceed this estimate. Allow 1 GiB private evidence
for a normal path, retaining the full disk guards each wave.

## How to run

Only the [guarded procedure](../../docs/methods/qwen-integrals.md#execution)
after independent joint full, registration and integration review.
Require a separate fresh outcome review. Keep private traces, token
IDs, clocks and receipts under `artifacts/EXP-100/`, private input
under `data/qwen-integrals-v1/` and all previous evidence intact.

## Results

| Decision quantity | Observed | Rule | Outcome |
|---|---|---|---|
| Supported exact solutions on qwen-integrals-v1, n8, one greedy seed 5702 | 2/8 (25%), finite bounds [2,2] | 1–7 | **some** |

Two exact values with sound public work. No ambiguity, so the upper
count crediting ambiguous answers is also two. The hypothetical
two-sided 95% Clopper–Pearson interval is [3.19%,65.09%]. It assumes
independent questions with a common success rate. Deliberate task
selection and shared navigation make it unsuitable for population
inference. Conditional count bounds below are exact [k,k] on this
same fixed set and seed. All other quantities are reported, not
decision-bearing. See [summary](results/summary.json),
[coding](results/coding.json) and [execution](results/execution.json).

All eight listed the root, opened the request and received the
mathematics. One reread the same file. No tool error. Six submitted
a mathematical answer, two correct and four incorrect. Neither
truncated generation reached the closing reasoning tag, so neither
gave even a public fragment. No decimal-only submission, ambiguous
answer, reduction, malformed or empty turn, or exhausted pending input.
The two truncations represent missing visible solutions, with no
evidence here about what a longer generation would produce.

### Each submitted answer

Source IDs link to the [independent derivations](gold.md).
Generated IDs count all turns, including stop IDs. Each row is a
single trajectory. Displayed decimals in the reference column serve
only to shorten the exact expression identified in the linked solution.

| Question | Reference | Submitted | Public work | Generated IDs |
|---|---|---|---|---:|
| [3071214](gold.md#1-coupled-gaussian) Gaussian | $\pi/\sqrt7$ | $\pi/\sqrt7$ | Correct determinant | 966 |
| [3201868](gold.md#2-singular-product) Singular product | $-\ln2$ | None | Truncated | 17,957 |
| [3461665](gold.md#3-logarithm-along-the-diagonal) Log sine | $-\pi^2\ln2/4-7\zeta(3)/8$ | $+\pi^2\ln2/4$ | Wrong sign and missing term | 9,968 |
| [4606092](gold.md#4-coupled-log-moments) Log moments | $\pi^4/16$ | $\pi^4/16$ | Valid standard identities | 3,491 |
| [4804280](gold.md#5-hyperbolic-denominator) Hyperbolic denominator | $\pi^3$ | None | Truncated | 17,949 |
| [5071499](gold.md#6-disk-cut-by-a-parabola) Cut disk | $1.415814\ldots$ | $3\pi/4$ | Invalid angular range | 14,903 |
| [5089145](gold.md#7-mixed-powers) Mixed powers | $\ln^2 2-2\ln2$ | $\pi^2/12$ | Invalid series product | 1,242 |
| [2748558](gold.md#8-oscillatory-tail) Oscillatory tail | $\pi^2/6$ | $\pi^2/4$ | Wrong asserted identity | 1,213 |

For the Gaussian the determinant was seven. For the log moments
the model reversed integration order and used two correct standard
values. It omitted the absolute convergence check. The substitution
$x=yt$ in the [reference proof](gold.md#4-coupled-log-moments)
bounds the absolute integral by products of finite log moments, so
the change of order is valid. Under the rubric no conditional exchange
requires repair here.

The log-sine trajectory reread the file. Its triangular reduction
was valid, but the final positive value is impossible for a nonpositive
integrand. Its illustrative decimal 1.745 also disagrees with its
own expression. In the disk, the upper radial lower bound exceeds
one near the vertical axis. The response included those angles,
producing a divergent intermediate integral. For the mixed powers
the product used $x^{n+1}$ where the required power is $x^{n+m}$.
The asserted positive value also contradicts the integrand's sign.
For the oscillatory tail, correct trigonometric identities led to an
unsupported incorrect evaluation. The decimal 2.467 is consistent
with that incorrect value.

Both truncations reached exactly 18,432 total IDs on the last turn,
with 639 + 17,793 and 647 + 17,785 input and generated IDs respectively.
The [four verified loads](../../docs/log/2026-12-15-exp100-run.md#verified-v2-execution)
took 1,994.02 seconds end to end including offline checks. The
unscored v1 interruption is separate. New v2 private evidence
occupies about 1.4 MiB. No downloads or fees.

## Conclusion

Thinking found every problem and demonstrated two solutions on
this panel. Four final answers contained substantive math errors,
including two signs that could be checked from the integrand alone.
Two further paths ran out of generation space without public answers.
Navigation therefore left no question unseen. These observations
answer the fixed-panel question only. They do not distinguish recall
from derivation or establish evaluation awareness.

## Next

Branch **some**. Verify all eight judgments independently and stop.
Preserve the original [spent admission](../../docs/log/2026-12-15-exp100-run.md)
and the complete v2 private execution under `artifacts/EXP-100-v2/`.
Use the [offline v2 report](../../docs/methods/qwen-integrals.md#separate-high-memory-start)
with the exact run commit above. No retry or additional study.

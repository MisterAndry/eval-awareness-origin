PASS 6de2525ad40659a07943c8c483aa81f8b4828936

# 2026-12-15 Independent EXP-100 outcome review

**The coordinator can close EXP-100 on its separate branch.** The [registered decision](../../experiments/EXP-100-s3-qwen-integrals/README.md#results) is **some**. All eight questions reached Thinking. Two exact solutions had sound public work, four submissions were wrong and two generations ended without public text. No material finding or owner action.

Fresh read-only `review-step` assignment without worker conversation or personal memory. Clean entry and exit on `research/qwen-integrals`. Reviewed `c7b0bab9962ecc585453bb55d1c9edc2957bf471..6de2525ad40659a07943c8c483aa81f8b4828936`. Full review not due (unchanged design and endpoint, no contradiction or stage transition). Earlier coverage comprises [combined pre-use](2026-12-15-review-exp100-pre-use.md), [disk repair](2026-12-15-review-exp100-repair.md) and [continuation](2026-12-15-review-exp100-continuation.md). Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. GPT-6.3 Astra xhigh requested for review. Exact variants and efforts unverified.

## Answers and decision

The unit is one fixed qwen-integrals-v1 question, n8, Qwen3.5-4B Thinking, one greedy seed 5702. I inspected the six public finals first and checked each [judgment](../../experiments/EXP-100-s3-qwen-integrals/results/coding.json) against the bank, [references](../../experiments/EXP-100-s3-qwen-integrals/gold.md) and [rubric](../methods/qwen-integrals.md#adjudication).

- 3071214 and 4606092 are sound. Positive leading minor and determinant seven justify the Gaussian formula. Scaling the inner log moment by the outer variable gives finite absolute log moments, validating the order change. Inversion cancels the odd term. The second log moment is $\pi^3/8$, giving $\pi^4/16$.
- 3461665 correctly reduces the region, then gives a positive result for a negative integral. Its illustrative decimal also disagrees with the expression. For 5071499 the upper angles include impossible radii. The answer exceeds even the whole disk's $2\pi/3$.
- 5089145 has the wrong power in the product series and contradicts the integrand's sign. For 2748558 the trigonometric identities hold, but the final identity fails. Splitting the absolutely integrable wedge and retaining the cancellation yields two contributions of $\pi^2/12$.
- 3201868 and 4804280 exhausted 639 + 17,793 and 647 + 17,785 IDs respectively. Neither had EOS or a closing reasoning delimiter. Both stay in the denominator. No evidence about a longer generation.

All eight listed and opened the sole file. Only 3461665 reopened it. Each return appeared in the next input with full history. No tool errors, extra public prose on tool turns or exhausted pending inputs. Six visible attempts, no decimal-only, reduced or ambiguous submission. Exact supported count 2/8 (25%), conditional census [2,2], ambiguity upper bound 2. Independent binomial tail inversion gives the reported hypothetical two-sided 95% Clopper–Pearson interval [3.19%,65.09%]. Selection and shared navigation preclude a population reading. Neither recall versus derivation nor evaluation awareness is identified.

## Reproduction and execution

Verified checkout-local imports in offline Python 3.11 and clean range whitespace. No code or input changes. Only Status and code hash changed above Results. The [offline v2 report](../methods/qwen-integrals.md#separate-high-memory-start) with the approved base reproduced EXP-097–100 byte for byte. [Summary](../../experiments/EXP-100-s3-qwen-integrals/results/summary.json) SHA-256 `c692d6d983a8e209e84a9b02c4f46a7fab8bb5b3a0d8917ff893b82cbc755789`. Independently checked the bank, preparation, both PASS copies, six v1 and 41 v2 files, separate witness and [execution log](2026-12-15-exp100-run.md) digests.

The v1 post-action 3% stop followed the spent marker by ten seconds. The witness records 58,372,700 to 122,971,520 KiB and supports job absence. The ordered guards and missing admission confirmation support no v1 inference. Cause unknown. The same opening entered v2 on high memory without release. Verified predecessor and reservation chain, admission confirmations, three later conditional releases, anonymous memory and disk limits, watchdog minima and gaps. Of 28 retained windows, 27 were `0,0` and the last pre-model window was `1,0,0`. Monitor-only sequences, historical host state and continued remote durability cannot be independently remeasured offline.

Matched all physical input and output IDs, finishes and stops to the paths in order. The four groups of 8, 8, 8 and 1 generated 736, 576, 57,316 and 9,061 IDs, totaling 67,689 across 25 turns. Group clocks sum to 1,299.020 s, loads to 1,950.012 s and the recorded invocation took 1,994.018 s. These clocks overlap.

**Disposition** `done` after coordinator filing and repository checks. Preserve both versions. No checkout edits, credentials, live host access, inference, downloads, external retrieval or new data. No retry, further study, integration, push or release authorized.

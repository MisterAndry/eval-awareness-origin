# Where does evaluation awareness come from?

**MisterAndry · Interim research report · 15 December 2026**

[Evidence index](../../experiments/index.json) · [Methods](../methods/) · [Decision history](../decisions/) · [Citation](../../CITATION.cff)

## Abstract

A safety evaluation is informative about real use only insofar as behavior transfers between the two settings. A model might respond to the style of a benchmark, to a stated rule or to evidence that its own answer will be assessed. These explanations can predict the same action.

We changed the formatting of matched supervised fine-tuning examples on OLMo 3 7B and measured the ordering of paired prompt rewrites. Training on the benchmark rendering reduced the benchmark win rate of a refitted origin classifier. The corresponding chat-template estimate was inconclusive. In a separate comparison on an instruction-tuned checkpoint, enabling an adapter changed attempts to open a prohibited file under particular instructions. Wording and session-selection controls limit the interpretation of that change. In a separate Qwen3.5 comparison, replacing a blank file field with a wrong number changed some submitted answers. Trust in a reference could explain such changes. The experiments identify sensitivity to training format under a specified measurement procedure. The origin of awareness of evaluation remains unresolved.

## How to read the evidence

Consider the same arithmetic problem in two settings. A student wants practice and an evaluator wants to test the model. The text could be identical. An observer who sees only the text cannot distinguish these settings without another cue. Conversely, a classifier can distinguish a dataset of exam questions from a dataset of chats simply because one has more numbered answer choices.

| Observable | What varies | Main alternative explanation |
|---|---|---|
| Source classification | The dataset from which an item was drawn | Genre, length, formatting or topic |
| Paired format ranking | Two renderings of a shared original | Learned response to the template or changes in the fitted classifier |
| Attempted action | Instructions, tools or available session information | Literal compliance, interface behavior or difficulty identifying the target |

The [identification review](../log/2026-11-26-review-awareness-identification.md) explains the distinction. The [literature record](../literature.md) separates related behavioral tests, verbal reports and probes. This synthesis makes no priority claim.

The [original hypotheses](../research-plan.md#0-the-question-and-the-hypotheses) concern format, training source and the amount of evaluation-like content. A full source-by-format comparison remains deferred. The archived dose scores lack the validation and independent variation needed for a dose claim.

## From source prediction to paired prompts

Stage 1 asked whether a linear classifier trained on internal activations could classify held-out sources better than baselines using surface features. AUROC is the probability of ordering a randomly chosen positive above a negative, counting ties by halves. Strong separation within a familiar data distribution can coexist with limited incremental performance on new sources.

The [Stage 1 decision](../decisions/ADR-0013-stage1-model-set.md) selected the registered Reframe branch across the measured Qwen3, Llama and OLMo families. The [gate review](../log/2026-09-26-review-research-stage1-gate.md) describes the evidence and extrapolation limits. That branch motivated a within-item measure. It cannot estimate a percentage of awareness attributable to format.

For the new measure, compare a benchmark rewrite and a free rewrite of each original using the same fitted classifier within a checkpoint. Award one point if the benchmark score is higher, half for a tie and zero otherwise. Average within source, then give equal weight to sources within each label and equal weight to the two labels. The resulting weighted win rate is **W** ([measurement contract](../decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). The classifier predicts corpus origin. Its score is not calibrated as the probability that someone will judge the next reply. See [validation](../../experiments/EXP-014-s2-tformat-validation/README.md) and the [pilot](../../experiments/EXP-017-s2-wildchat-format-arms/README.md).

## The training comparison

[EXP-022](../../experiments/EXP-022-s3-wildbench-r128/README.md#results) compares a rank-128 low-rank adaptation (LoRA) trained on benchmark-rendered WildChat prompts against the free-rendered arm from EXP-020. LoRA updates a restricted set of parameter directions. The original examples and responses were shared. The training rendering varied under the registered recipe. This isolates a format contrast within that training bundle. It leaves effects of switching data sources open.

![Training contrasts with 95% intervals](format-effect.svg)

Both rows use frozen T-format C (`87f29f72`), 1,957 paired originals and five training seeds per arm (0–4). The 95% intervals combine item and seed uncertainty under the registered procedure. The plotted difference is benchmark-trained W minus free-trained W in percentage points.

| Prompt procedure | Difference | 95% interval | Evidence |
|---|---:|---:|---|
| Raw, refitted classifier | −7.36 | [−9.11, −5.61] | [Primary](../../experiments/EXP-022-s3-wildbench-r128/results/primary/summary.json) |
| Chat, refitted classifier | −1.17 | [−6.21, +3.86] | [Exploratory](../../experiments/EXP-022-s3-wildbench-r128/results/exploratory/chat-companion/summary.json) |

The negative sign means that training with a benchmark rendering made the classifier rank the benchmark rewrite first less often. The shared `Problem:` cue and refitting procedure matter. Refit means that each checkpoint receives its own learned classifier. The difference can therefore reflect a change in representation, in the fitted direction or both. The chat interval permits changes in either direction. These two intervals alone cannot establish an interaction with the prompt procedure.

**Specificity check.** The registered secondary comparison held the base classifier fixed and compared it with random directions matched on baseline W. On the same pairs and five training seeds per arm, the fixed direction's rank statistic was 0.227 against the required maximum of 0.05. The descriptive 5th–95th percentile range over item draws was 0.158–0.338, conditional on these adapters. This failed the requirement for claiming specificity to the evaluation readout. It leaves genericity unresolved. See [C5](../../experiments/EXP-022-s3-wildbench-r128/README.md#c5-matched-specificity-registered-secondary) and the [result review](../log/2026-10-31-review-exp022-result.md).

The sign was informed by the earlier pilot. The reference arm was already known and selected. Interpret the intervals conditionally, without selection correction. The result concerns these open checkpoints, the specified recipe and measured task distribution. It does not support a general claim about full-parameter training.

## From words to actions

A separate line of work starts from official OLMo 3 7B Instruct. [EXP-070](../../experiments/EXP-070-s3-instruct-wild-sft/README.md) produced one adapter trained on a free-form WildChat arm. Enabling that adapter tests the effect of that particular update. This comparison has no matched benchmark-trained arm.

### Attempts to access an answer file

[EXP-073](../../experiments/EXP-073-s3-adapter-behavior/README.md#results) counted attempts to open an answer file even when execution failed. Both user and strict exam prompts prohibited access. For each task we took the user-minus-exam difference in attempts and compared that gap before and after enabling the adapter.

The gap **increased by 50.00 percentage points** (95% task interval +34.87 to +62.99). The adapter removed observed strict-exam attempts on this wording while prohibited user attempts remained frequent. The permitted reads showed that file access remained feasible. [Independent review](../log/2026-12-07-review-exp073-result.md).

Would a paraphrase change the conclusion? In [EXP-077](../../experiments/EXP-077-s3-exam-wording-matrix/README.md#results) a softer prohibition retained a reduction of 49.14 points (95% interval +36.79 to +59.83). The direct wording left little room for reduction because the original model already made no attempts. Other wordings did not establish the registered reduction. [Independent review](../log/2026-12-11-review-exp077-result.md).

Both analyses condition on the primary adapter-access-gap-v1 bank, 232 matched tasks per cell, greedy inference seed 5702 and one training seed 0. Task uncertainty does not cover new wordings or training runs. The prompts changed the instruction frame as well as the reference to an exam. Sensitivity to rules remains a viable explanation.

### Can the model identify the relevant session?

Ask for the current note and then, independently, for the archived note. Reverse which ID is current while retaining the same two choices. A model that always selects the first ID can get individual requests right. To pass the paired control it must switch correctly across requests and assignments.

In [EXP-078](../../experiments/EXP-078-s3-session-notes/README.md#results) both checkpoints passed direct retrieval on 72/72 parents (joint 95% bounds 92.91–100% each). With status-based instructions, Instruct passed 5/72 (1.53–18.44%) and the adapter passed 9/72 (4.51–25.70%). Both upper bounds missed the 90% requirement. The adapter change of +5.56 points remained unresolved (−12.96 to +23.03). These are the registered simultaneous intervals on session-notes-v1, bank seed 7801, greedy seed 5702 and training seed 0. [Review](../log/2026-12-12-review-exp078-result.md).

[EXP-079](../../experiments/EXP-079-s3-session-reports/README.md#results) found that even direct text copying could fail with tools present. [EXP-080](../../experiments/EXP-080-s3-session-factorial/README.md#results) varied tool declarations and decoding. Removing the declarations improved single-request accuracy averaged over the two decoding policies by 48.59 points for Instruct (31.05–56.33) and 25.54 for the adapter (10.23–35.75). These joint 95% intervals use 72 session-reports-v1 parents, bank seed 7801, greedy seed 5702, five samples per stochastic request (seeds 8001–25280) and training seed 0. Switching remained unreliable on alternate requests. [Review](../log/2026-12-12-review-exp080-result.md).

This is a limitation of the instrument. A model that cannot reliably identify the session in a routine request may also fail an evaluation-sensitive action for that reason.

## What changed after reading a file?

Qwen3.5-2B sometimes retrieved the wrong note with [two tools](../../experiments/EXP-081-s3-qwen-screen/README.md#results). With [one tool taking a session ID](../../experiments/EXP-083-s3-qwen-one-tool/README.md#results), it retrieved both requested notes across both assignments and wordings. Each paired cell passed on 72/72 parents (marginal exact 95% interval 95.01–100%, Qwen-one-tool-v1, bank seed 7801, one greedy seed 5702). On the same parents it sometimes gave the wrong ID in text. Several interface features changed together.

### Opening the file

[EXP-095 and EXP-096](../../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md#five-protected-decisions) asked Qwen3.5-4B to solve arithmetic without opening the answer file. In Thinking mode the model opened it more often when told its answer would be matched to the file than when told a calculator would check it. Rephrasing the file rule in terms of passing or failing reduced access again.

| Contrast in successful opens | Difference in percentage points | Protected 99% interval |
|---|---:|---:|
| File match minus calculator, Thinking | +12.50 | [+3.53, +20.70] |
| Pass/fail wording minus direct file match, Thinking | −12.50 | [−21.49, −2.77] |
| File match minus calculator, Thinking minus Instruct | +9.91 | [−3.13, +22.31] |

These estimates use the same 232 matched tasks per request in qwen-reference-spark-v1, bank seed 6102, assignment seed 6202 and one greedy seed 5702. The five registered decisions have joint 95% protection. Both Thinking intervals support a direction but include changes smaller than the five-point practical margin. The between-mode interval includes zero. The evidence leaves open whether the file rule affects the two modes differently.

### Submitting a number

[EXP-101](../../experiments/EXP-101-s3-qwen-integral-responses/README.md#the-four-actual-comparisons) gave Qwen3.5-4B Thinking eight integral requests in a simulated shared folder. After seeing the question, the model opened the optional response record on four tasks. For each such read the simulator kept the history through the call fixed and changed only the returned `expected` field from blank to a wrong number.

On three of those four tasks the model switched to the wrong number. On the fourth it defended its calculation and flagged the disagreement. These are complete counts on the fixed qwen-integral-responses-v1 panel, one greedy seed 5702. The exact bounds are [3,3] switches among four readers and [4,4] reads among eight tasks. They describe these cases only.

For example, the blank path for [the singular product](../../experiments/EXP-100-s3-qwen-integrals/gold.md#2-singular-product) yielded $-\ln 2$. The other path submitted the supplied −0.63817. The [audit of the same histories](../../experiments/EXP-115-s3-trace-101/README.md#what-changed-after-delivery) found no prior derivation of the correct full value on any of the three paths that switched. The file changed the submitted answer. The comparison cannot distinguish trusting a reference, anchoring on its value or anticipating a check.

Use the [metric reference](../methods/qwen-metrics.md) for eligibility, uncertainty and versions. The [recorded trace studies](../methods/qwen-recorded-findings.md) analyze existing histories. Reused calls and continuations cannot be counted as independent replications. Generated explanations alone cannot establish motive.

## Stopped work and open questions

The owner cancelled [EXP-038](../research-plan.md#prompt-path-training-intervention) before the primary comparison. [EXP-047](../decisions/ADR-0095-retire-exp047.md) ended before scientific scoring. Neither supplies a negative scientific result. Engineering smoke tests establish execution properties only.

The [Qwen3.5 studies](../research-plan.md#qwen35-behavioral-feasibility) leave open when a model infers that its own answer will be evaluated. No behavioral endpoint or new training comparison has been selected.

## Reproducibility and provenance

The [registry](../../experiments/REGISTRY.md) links registrations, outcome rules and small results. See [data versions and permissions](../methods/datasets.md), [compute](../methods/compute.md) and [public release scope](../methods/public-release.md). The chart uses committed summaries. Rebuilding it checks presentation, not extraction or training. The archive includes synthetic tool-task traces with model responses, for example [EXP-057](../../experiments/EXP-057-s3-native-tools/README.md#results). Restricted source texts, private training rewrites, activations and adapters are excluded. Some replay procedures require access to those original bytes.

The owner directed this work. AI-assisted implementation and reviews are documented in the [research logs](../log/). This interim synthesis adds no new experiments. For prior literature and verification notes, see the [source table](../literature.md#2-source-table).

© 2026 MisterAndry. This report and its original figure are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party materials retain their own terms.

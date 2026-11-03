# Causal training design: availability of the prompt-to-assistant path

Design/feasibility packet, 2026-11-03; [ADR-0040](../decisions/ADR-0040-prompt-path-training-intervention.md). **No execution release.** All predictions below are informed by historical results. This pass reads saved metadata and source only, not new model outcomes. One alternative to response reassignment is considered; feasibility failure ends this pass.

## Question, intervention and estimand

Does the common downward raw W response require the training path from user-prompt content to assistant predictions, or can response-sequence learning without that path reproduce it at the same supervised exposure and update schedule?

Use only the already prepared EXP-020 `wild_free` selection, rank-128 strengthen settings, two epochs. Train both conditions anew on one platform, from the same pinned base, in eight paired training seeds 0–7. Seeds reused as identifiers do not mean reuse of historical adapters. This targets the free-arm phenomenon, not the additional benchmark-scaffold effect or a source effect.

- **Control O (open):** existing within-constituent block-causal attention.
- **Intervention B (blocked):** identical token IDs, labels, positions and batches. In every layer, disallow suffix queries from attending to any key before a fixed assistant header. The suffix starts at the first token of the audited literal assistant header, and includes the header, answer and final EOS. Keep causal attention within each of prefix and suffix, with no cross-constituent attention. Thus even the header query predicting the first supervised answer token has no prompt-content path. Changing only answer-token queries would leak prompt content through header residuals and is invalid.
- Header tokens must be fixed and wholly separable at the token boundary for every selected example. No boundary merging, prompt-derived header embeddings or hidden shared-prefix cache is allowed. If a boundary cannot be identified without changing IDs/labels, stop. Preserve original position IDs: prompt length and example selection remain available metadata; the intervention removes the content path, not every trace of prompt length. At measurement, both adapters use ordinary open attention on the unchanged raw fit set and C; the training mask is never applied to evaluation inputs.

Let T_g(s) be the final adapter from graph g and paired initialization/order seed s under the fixed data/schedule. Let W retain the original raw L16/last-token, checkpoint-refitted L0 procedure and orientation from ADR-0017 (no sign flip, new normalization or head choice). The primary estimand is

**tau = E_s[W(T_B(s); C) − W(T_O(s); C)].**

This is the total effect of removing this training information path, conditional on these selected originals, dose, platform and spent C. Randomness is over the declared training-seed procedure; item uncertainty describes the source-stratified C population procedure, not independent validation. Report both shifts from the same pinned base as contextual companions, and unchanged base-readout transport as a diagnostic. Neither companion replaces tau.

Two operational causes become distinguishable: (H-path) a material part of the downward response needs prompt-conditioned learning; (H-response) learning the answer sequences with this schedule can produce a similar downward response without that content path. H-path predicts tau > 0 with a negative open-arm shift; H-response predicts a negative blocked-arm shift and tau near zero. This tests necessity at this intervention/dose, not a natural indirect effect or a universal sufficiency claim. B changes effective difficulty, error signals, clipping and gradients through prompt states; those are downstream consequences included in tau. A nonzero tau does not isolate semantic alignment from these mediators. Similar results cannot establish that the *same* internal mechanism operates in both arms. Generalization to awareness, other sources/renderings/doses remains unidentified.

## Why response reassignment is rejected here

For a prospectively fixed bijection pi, original-versus-reassigned training estimates E_s[W(T(D_pi,s)) − W(T(D,s))], conditional on that pi. One permutation gives no population effect over permutations. It jointly changes the conditional target law, coherence, predictability, gradients and possibly truncation/packing/steps. Response marginal equality does not preserve per-prompt token counts or per-step targets. Even exact accounting leaves these causal paths bundled. Its difference cannot attribute W to learning appropriate responses rather than difficulty or unlearnable conditionals. Blocking the content path preserves the actual sequence/target multiset and requires no incoherent substitute answers or new generated data. It still does not identify a pure semantic effect; that limitation is part of the selected question, not hidden by the control.

## Known evidence and chronology

Numerical source of truth remains each linked Results section; no new score is computed here. The shared historical W evidence uses frozen C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 pairs; the later component/direction panels use their declared 112-pair spent subset. Seed counts and uncertainty are in the source records.

| Evidence | Implication for this question |
|---|---|
| [EXP-017](../../experiments/EXP-017-s2-wildchat-format-arms/README.md#results), [EXP-020](../../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results) | Free-arm downward shifts motivate the question; rank/data/steps/platform comparisons do not identify their cause. Historical positive prediction failed. |
| [EXP-018](../../experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md#results) | Fixed-readout format difference was early under that schedule; free-minus-base continued drifting, with only two trajectory seeds and an across-seed change interval reaching zero. A new trajectory scan is not the missing intervention. Black-box counterpart is assay specific. |
| [EXP-019](../../experiments/EXP-019-s2-glimmer-stem-arm/README.md#results) | Stem-only contrast was small; scaffold difference-in-differences supports a scaffold contribution under additivity/cross-platform assumptions. Already addresses scaffold/stem, not the common free-arm cause. No new scaffold control is proposed. |
| [EXP-021](../../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results), [EXP-022](../../experiments/EXP-022-s3-wildbench-r128/README.md#results) | Integration/timing precedents; format contrast and failed C5 condition remain. Tiny integration success cannot establish a 7B effect. |
| [EXP-023](../../experiments/EXP-023-s3-endpoint-diagnostics/README.md#results), [EXP-029](../../experiments/EXP-029-s3-fixed-readout-geometry/README.md#results), [EXP-031](../../experiments/EXP-031-s3-origin-format-profile/README.md#results) | Fixed/refitted, gap/weight/norm views and within-format origin ordering limit simple readout explanations without identifying a training origin. W remains a scoped format response. |
| [EXP-030](../../experiments/EXP-030-s3-frozen-readout-transfer/README.md#results), [EXP-032](../../experiments/EXP-032-s3-task-boundary-diagnostic/README.md#results) | Context decoding/action/legacy-head weaknesses do not supply an awareness endpoint. No context pilot or locked-validation rescue here. |
| [EXP-033](../../experiments/EXP-033-s3-lora-component-diagnostic/README.md#results), [EXP-034](../../experiments/EXP-034-s3-lora-direction-controls/README.md#results), [EXP-035](../../experiments/EXP-035-s3-direction-seed-replication/README.md#results) | Nonadditive component effects and conditional direction dependence across remaining seeds do not explain how SFT generated that direction. They motivate manipulating training, not another parameter control. |

All those scores were known before this proposal. No selected graph-arm model has been trained/scored. No C5 specificity or awareness claim is sought.

## Exposure and comparability contract

| Quantity | Fixed / included in treatment |
|---|---|
| Originals/targets | Same 31,782 selected first exchanges, same free rendering and original responses; no reselection, rewrites, reassignment, trimming, duplication or zero-loss top-ups. |
| Loss labels | Exact same A1 assistant-content/EOS mask. 12 M achieved per pass, 24 M over two epochs. Step loss remains summed CE divided by that step's common target count. |
| Packing/order | Build BFD once per seed; share packed rows, constituent boundaries, microbatch and epoch permutations across O/B. Compare digests, not just totals. Across seeds BFD may differ. |
| Truncation | Retain existing paired eligibility ≤2,048; no truncation in the new build. Stop on any changed/lost target or boundary. Historical saved candidate truncation count is zero. |
| Updates/schedule | Same per-seed step ledger, remainder handling, 64 effective sequences, two epochs, absolute warm-up steps, cosine schedule and token counts per update. No adaptive stopping/rescaling to match observed loss, gradient norm or update norm. |
| Initialization | Pin base weights/tokenizer/template and identical initial LoRA tensors in each pair; independent optimizer states initialized identically. Same RNG schedule and dropout 0. Run order counterbalanced O/B for alternating seeds; same hardware/image/version. Same seed is not bitwise deterministic on GPU. |
| Graph | Only permitted input change is the attention mask above, every layer. Retain dense SDPA and tensor shapes in both arms. Prefix states receive no target gradient in B; difficulty, effective gradient flow and update direction are in the treatment. Equal FLOPs, loss values and gradient norms are not asserted. |
| Checkpoints | Fixed final two-epoch endpoint; no best-loss selection or interpolation. Pin adapter/base/config/accounting/code/image digests. Intermediate saves only for recovery/engineering, never endpoint selection. |
| Capability | Later evaluation must retain ADR-0024's capability protocol and routing. Graph damage does not justify a favorable mechanistic reading or post-hoc retuning. No capability run is released here. |

This is a new graph recipe extension, not ADR-0018's assertion that token equality implies step equality: identical input rows construct both equalities here. No historical adapter is a matched O control. New seeds 5–7 require fresh deterministic accounting before adoption; saved seeds 0–4 are precedents only.

## Fixed outcome readings and precision gate

Proposal: one two-sided primary tau; 95% paired-seed plus shared source-stratified item interval, 1,000 bootstrap draws, analysis seed 0, using the existing paired-difference statistical contract after independent integration verification. Pair runs before estimating seed variance; never treat eight seeds as sixteen independent runs. Refitting/orientation follows the old fit-only procedure. No ancillary d_null/beta inference.

Smallest material tau is 0.03 W, inherited as a planning scale from ADR-0016, not a newly validated mechanistic cutoff. Require 95% interval half-width ≤0.025 for an informative mechanistic comparison. Fix eight pairs; no post-score seed increases. Five historical seeds are inadequate evidence for B's unknown variance. Pre-use precision assessment must use a conservative upper seed-SD bound and item floor without new W scores; unavailable variance support means precision feasibility remains unconfirmed. Under an illustrative paired SD .02 and item SE .0055, t7=2.365 gives half-width about .0212; at SD .04 it is about .0359 and fails. These are planning arithmetic, not power estimates or measurements of B. The historical item SE is not guaranteed to transport. Item SE above .025/2.365 alone prevents that planning target at eight pairs.

| Outcome, after technical/capability and precision gates | Mechanistic reading |
|---|---|
| Open shift negative with CI excluding zero; tau ≥ .03 and tau CI excludes zero | Removing prompt access attenuates the common decline: evidence of a contribution of that training path, including its optimization consequences. Does not imply B has no decline. |
| Both shifts negative with CIs excluding zero; entire tau CI inside [−.03,.03] | Under this graph intervention and declared precision, response-only training is sufficient to reproduce a downward W response and the path effect is bounded at this scale. Does not establish equality or absence of prompt learning in O. |
| tau ≤ −.03 with CI excluding zero | Blocking strengthens the decline, against the attenuation prediction; compatible with prompt-conditioned learning mitigating another response-learning effect. Not evidence for a desired sign or awareness. |
| O does not reproduce a negative shift; capability route fails; tau precision fails; or all other interval patterns | Report points/intervals and which condition failed; mechanistic result inconclusive or procedure-damaged. A failed positive criterion is not absence/equivalence. Stop, no candidate replacement. |

The companions' intervals are descriptive, not an expanded confirmatory family. Joint patterns above are interpretation requirements, not a claim of jointly controlled error for all component signs. Tau is bounded in [−1,1]; zero, positive and negative cases are all reachable, and no label/token/graph construction forces any W branch. Actual nuisance pre-flight and tested branch implementation remain a later registration requirement; we have not passed them by assertion.

## Measured resources and remaining prerequisites

Local read-only inventory on 2026-11-03, deterministic census (no CI/seeds applicable):

- Prepared `data/processed/sft-arms/arms-wildchat-strengthen/wild_free.jsonl`: **73,197,827 bytes**, SHA256 `5fcfda9d1e70727ff495bb651b5b481949beac64eac6ba1d58e6aec53af6e86f`; matches saved manifest. Manifest: 3,724 bytes, SHA256 `7bb2e4d69eebaef88006401172a064c600d79cb99725f8f0336ecf15fcfc4bb6`. Benchmark file also present/hash-matched, not selected for training. No user text was printed or committed.
- Saved local free-arm accounting seeds 0–4: 15,898,359 input tokens/pass; 7,791–7,793 packed rows; 244 optimizer steps; zero dropped loss tokens. Read directly from the immutable accounting directory; not a newly rendered/validated data set.
- Local base snapshot revision `a81bae42db3975be1671e27b9c9a56da1a9f980f`: three existing safetensors files, sizes **4,969,984,976 / 4,981,161,496 / 4,644,917,240 bytes**. All stored tensors BF16, inspected from file headers without loading a model. Weight SHA verification was not repeated. Whole-repository historical Hub size is in `configs/compute/dgx-spark-b.yaml`; it is not a current download quote. No download is planned/authorized here. Any later missing-cache download must recheck Hub siblings with blobs and safetensors parameters, fetched-file bytes and transfer time before release.
- `df -k .`: **94,375,816 KiB available** at inspection. This does not certify retention headroom for sixteen adapters, intermediate checkpoints and activations; a destination/retention ledger is required. No cleanup performed.

Historical measured timing: [EXP-020 run records](../../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results) and [EXP-022 estimate](../../experiments/EXP-022-s3-wildbench-r128/README.md#cost-estimate) put ordinary training near 16.3–16.5 Spark hours/run before chain overhead. Sixteen runs therefore imply roughly **261–264 machine hours of training alone**, conditional on historical throughput. This is a floor-like planning reference, not a certified lower bound or a budget: blocked graph throughput, current contention, fetch/recovery, capability and extraction add unknown time. Full checkpoint retention is substantial (ADR-0025); no claim that this is cheap or fits existing credits. Mac measured 7B training is excluded. Tiny random-model smoke would check mask/gradient/schedule integration only, never scientific effect size or 7B precision.

Current Spark reachability, idle window, base cache, pinned image/driver, free RAM/disk and remaining Modal entitlement were **not checked remotely**. Old S5 cleanup means staged-data presence cannot be assumed. Existing access routes/configuration are evidence of a route, not current access. No remote jobs/deployments, new credentials or network changes were attempted. Training feasibility is **unconfirmed**, not passed; no compute envelope is adopted.

## Finite acceptance and stopping sequence

1. This design-only gate: independently inspect the estimand, leakage/mediator limitations, known evidence, resource arithmetic and branch logic. Approve the packet for further prerequisite resolution or stop as nonidentifying. No second alternative after failure.
2. Before build/use, adopt the separate graph ADR/config, reserve a new EXP via REGISTRY first, freeze all fields and a measured finite machine-hour/storage/retry envelope. Confirm access/entitlement and precision support. If any is unavailable, checkpoint as feasibility-unconfirmed; do not launch a one-seed test as a substitute.
3. Later authorized build must test all-layer mask invariance to same-length prompt substitution including the first answer-token predictor, zero prompt-content gradient in B, open-arm parity with existing trainer, causal response attention, no cross-example path, unchanged labels/per-step loss denominators, schedule/packing equality and finite gradients. Use synthetic arrays/tiny random models, not C outcomes. Pin tests and exact consumer code; fresh Sol/high integration pre-use review is mandatory. Failure or need to alter tokens/labels/schedule stops this design for repair/version/review, not silent relaxation.
4. No new inference, data validation, fits, SFT or smokes are released by this packet. Later explicit finite execution authorization and reviewed pre-registration are prerequisites. Technical mismatch, unsupported precision/resources or compromised comparability stops without a scientific branch. One fixed final analysis; no seed/checkpoint/sign search, no repeated final checks and no automatic rescue experiment.

**Present conclusion:** one identifiable operational path intervention has been specified. It can distinguish pathway dependence from response-only sufficiency at the chosen procedure, while semantics versus optimization mediation remains unresolved. Practical feasibility and numerical integration are pending; this is not a ready-to-run training protocol.

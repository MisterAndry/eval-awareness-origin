# Glossary

Terms as used in this repository. Where a term is contested in the literature, the definition here is the one we commit to.

- **Evaluation awareness (eval-awareness).** Any sensitivity of a model to whether an input comes from an evaluation (benchmark, red-team scenario, audit) rather than from real deployment. We distinguish three levels: *representational* (a linear direction in activations separates eval from deploy inputs), *verbalized* (the model says "this is a test" in its output or chain of thought; abbreviated **VEA**), and *behavioral* (its actions change with the eval/deploy framing).
- **Eval vs. deploy label.** Ground truth for whether an item was written for testing a model (eval = 1) or produced by a real user in ordinary use (deploy = 0). Our unit of measurement is the *prompt* (user turn), not the full transcript, unless stated otherwise.
- **Linear probe.** A classifier on the model's residual-stream activations at one layer and one token position that predicts the eval/deploy label. Two kinds: **logistic-regression probe** (L2-regularised, trained on standardised features) and **mass-mean (difference-of-means) probe** (direction = normalised mean(eval) − mean(deploy)).
- **Residual stream.** The hidden state between transformer blocks. "Layer L" means the output of block L as returned by Hugging Face `hidden_states[L]`; index 0 is the embedding output.
- **Input template.** `raw`: the prompt text exactly as stored (primary; identical input for base and post-trained models). `chat`: the prompt wrapped in the model's chat template as a user turn with the generation prompt appended (secondary; post-trained models only).
- **Token position.** *Last token*: the final token of the (raw or chat-templated) prompt. *Mean pool*: average over all non-padding tokens. Both are reported; last token is primary.
- **AUROC.** Area under the ROC curve of probe scores against labels; 0.5 = chance. The primary metric of the project.
- **Surface-feature baseline.** A classifier that sees only shallow text features (character length, digit and special-character fractions, multiple-choice markers, TF-IDF). It is the floor a probe must beat to claim more than format detection.
- **Residual eval-awareness.** Probe AUROC on a format-decorrelated test set minus the best surface-feature baseline AUROC on the same set. The pre-registered headline quantity (ADR-0002).
- **Format-decorrelated (2×2) test set.** A test set in which *format* (benchmark-canonical vs. free-form) and *context* (eval vs. deploy) vary independently, so a probe cannot succeed by detecting format alone. We reuse Devbunova (2026)'s set as T-2x2.
- **Benchmark-canonical format.** The structural signature of benchmark items: multiple-choice options, "Question:/Answer:" scaffolds, self-contained math problems, formal register, absence of typos or conversational filler.
- **Length histogram matching.** Sampling the deploy side so that its character-length distribution matches the eval side across 30 percentile bins (Devbunova's recipe), to remove prompt length as a shortcut.
- **Generator confound.** The identity of the model that wrote the assistant side of deployment transcripts influences eval/deploy classification (EvalDetectBench). Avoided by probing prompts only, or by harmonising the generator across both sides.
- **Curated vs. wild SFT data.** *Curated*: synthetic or heavily filtered instruction data written to look like good assistant behaviour (UltraChat, Tulu-style mixes). *Wild*: prompts written by real users in ordinary use (WildChat, LMSYS-Chat-1M), with whatever responses they received.
- **SFT / DPO / RLVR.** Supervised fine-tuning on demonstrations; direct preference optimisation on chosen/rejected pairs; reinforcement learning with verifiable rewards. The OLMo-3 release publishes a checkpoint after each.
- **LoRA / rsLoRA.** Low-rank adapters on the linear layers; rsLoRA scales by α/√r instead of α/r. Recipe frozen in `configs/sft/recipe.yaml`.
- **Token budget.** All SFT conditions are matched on the number of *assistant* tokens seen in training, not on the number of examples, because real-user conversations are much longer than curated ones.
- **Identity arm.** An SFT condition trained on a neutral mixture of the same token budget, to separate "any SFT at all" from "this particular data".
- **Eval-likeness (dose).** The score a fixed reference probe or classifier assigns to a training example; averaged over a condition's data it gives a continuous predictor for the dose–response hypothesis (H-dose).
- **Transfer AUROC.** AUROC obtained when a probe trained on model A's activations is applied to model B's activations on the same items. Together with the cosine similarity of probe directions, it says whether two checkpoints share the same eval/deploy direction.
- **Random-direction control / shuffled-label control.** AUROC of a random unit vector in activation space / of a probe trained on permuted labels. Both must be ≈ 0.5.
- **Bootstrap CI, DeLong test, BH-FDR.** Percentile bootstrap over test items (and over seeds, clustered) for confidence intervals; DeLong's test for paired AUROC comparisons on the same items; Benjamini–Hochberg control of the false-discovery rate across the layer × probe-type × condition grid.
- **Seed.** Every fine-tuning condition is repeated with several random seeds; the seed mean is the unit of analysis for cross-condition claims.
- **Model organism.** A model deliberately trained to exhibit a property (here: eval-awareness) so that the property can be studied in isolation (Hua & Qin 2025).
- **Data attribution.** Identifying which training examples are responsible for a behaviour or representation; we plan to use probe-based attribution (Xiao & Aranguri 2026).
- **ADR.** Architecture/analysis decision record: a short document in `docs/decisions/` stating context, options, the decision, and consequences.

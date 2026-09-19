# Literature: what is known, what is contested, and what is new

Every claim below was checked against the primary source on 2026-09-17 unless marked otherwise. Status codes: **verified** (quote or number confirmed in the primary source), **partially verified**, **unverified**, **second-hand** (taken from a secondary source). When adding a claim, follow the same format (AGENTS.md §8).

## 1. One-paragraph summary

Eval-awareness is measured either with black-box questions ("was this an evaluation?") or with linear probes on activations. Black-box detection is modest even for frontier models (best open model AUROC 0.714 vs. a human ceiling around 0.92) and near chance below ~2B; probes work at every size. Two independent lines show that most of the probe signal is benchmark *format*: decorrelating format from context collapses probe accuracy (Devbunova 2026) and behavioural detection (Nayan et al. 2026). Along the training pipeline, the eval/deploy direction is already weakly present in base models and is sharply amplified by SFT, then stable through DPO and RL (Heidari et al. 2026); verbalized awareness follows the same SFT jump and is present in ~21% of the SFT targets themselves (Bharadwaj & Kirk 2026). Instruction tuning matters more than scale (Nayan et al. 2026; contested power-law in Chaudhary et al. 2025). What nobody has done: hold the recipe fixed and vary only the *composition* of SFT data with format controlled. That is this project.

## 2. Source table

| # | Source | What it gives us | Status |
|---|---|---|---|
| 1 | Needham, Edkins, Pimpale, Bartsch, Hobbhahn (2025). *Large Language Models Often Know When They Are Being Evaluated.* arXiv:2505.23836. https://arxiv.org/abs/2505.23836 | Black-box protocol, 1 000-item dataset (`jjpn2/eval_awareness`), human baseline | verified |
| 2 | Nayan et al. (2026). *Evaluation Awareness Is Not One Capability: Evidence from Open Language Models.* arXiv:2606.23583. https://arxiv.org/abs/2606.23583 | 37 open models; "training law, not scaling law"; format-transplant collapse; probes survive rewrites | verified |
| 3 | Devbunova (2026). *Is Evaluation Awareness Just Format Sensitivity?* ICLR 2026 ICBINB workshop. arXiv:2603.19426. https://arxiv.org/abs/2603.19426 | The 2×2 design, rewriting prompts, length matching, T-2x2 dataset and code | verified |
| 4 | Heidari, Memarian, Rabusseau (2026). *Evaluation Awareness in Language Models: Representation, Verbalization, and Control.* arXiv:2608.21766. https://arxiv.org/abs/2608.21766 | OLMo-3 stage ladder (Think chain) with probes; cosine numbers; steering; probe vs judge disagreement; method details in §5 | verified (paper v1 and code `8ad6a8e`, 2026-09-19; sign convention inconsistent, §5) |
| 5 | Manek (2026). *Representational Depth of Evaluation Awareness Shifts With Scale.* arXiv:2606.29196. https://arxiv.org/abs/2606.29196 | Non-monotonic within-family scaling; peak layer moves earlier with size | verified |
| 6 | Chaudhary et al. (2025). *Evaluation Awareness Scales Predictably in Open-Weights LLMs.* arXiv:2509.13333. https://arxiv.org/abs/2509.13333 | Power-law claim (15 models, 0.27B–70B) | verified; contested by 2 and 5 |
| 7 | Nguyen, Hoang, Attubato, Hofstätter (2025). *Probing and Steering Evaluation Awareness of Language Models.* arXiv:2507.01786. https://arxiv.org/abs/2507.01786 | Probe recipe on Llama-3.3-70B; surface-heuristic baselines; steering vs prompt suffix | verified; no public code |
| 8 | Abdelnabi & Salem (2025). *The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness.* arXiv:2505.14617. NeurIPS 2025 spotlight. https://arxiv.org/abs/2505.14617 | "Test awareness" probes + steering; code `microsoft/Test_Awareness_Steering` | verified |
| 9 | Laine et al. (2024). *Me, Myself, and AI: The Situational Awareness Dataset.* arXiv:2407.04694. https://arxiv.org/abs/2407.04694 | SAD; `stages_oversight` (400 MCQ); base vs chat on 16 models | verified |
| 10 | Berglund et al. (2023). *Taken out of context: On measuring situational awareness in LLMs.* arXiv:2309.00667 | Out-of-context reasoning can emerge from fine-tuning on descriptions; needs augmentation; scales with size | verified |
| 11 | Bharadwaj & Kirk (2026). *Tracing Eval-Awareness Emergence Through Training of OLMo 3.* Alignment Forum, 10 Jun 2026. https://www.alignmentforum.org/posts/c2tqL9xPbttisAHtt/tracing-eval-awareness-emergence-through-training-of-olmo-3 | Verbalized awareness per stage; 21% in SFT targets; code `arbdwj/VEA-through-training` | verified |
| 12 | Aranguri & Bloom (2026). *Verbalized Eval Awareness Inflates Measured Safety.* Goodfire / UK AISI, 4 May 2026. https://www.goodfire.com/research/verbalized-eval-awareness-inflates-measured-safety | Verbalized awareness raises refusals; cue removal; steering caveat | verified |
| 13 | Ivanov (2025). *Call for Science of Eval Awareness (+ Research Directions).* AF/LW, 25 Dec 2025. https://www.alignmentforum.org/posts/tn8nKcNE4SDnDxLJj/call-for-science-of-eval-awareness-research-directions | Lists our experiment and training-data attribution as open problems | verified |
| 14 | Ivanov (2026). *How eval awareness might emerge in training.* LW, 26 Feb 2026. https://www.lesswrong.com/posts/uRs5ebXKYLQyvJa2Q/how-eval-awareness-might-emerge-in-training-1 | Three origin hypotheses; 7-dimension decomposition | verified |
| 15 | Williams, Sheahan, Raymond, … Carroll (OpenAI, 2026). *Predicting LLM Safety Before Release by Simulating Deployment.* https://cdn.openai.com/pdf/predicting-llm-safety-before-release-by-simulating-deployment.pdf | Eval detector: ~100% on classic evals vs 5.4% on production traffic | verified (PDF) |
| 16 | Williams, Raymond, Carroll (OpenAI, Dec 2025). *Sidestepping Evaluation Awareness … with Production Evaluations.* https://alignment.openai.com/prod-evals/ | GPT-5 ≈ 10%, GPT-5.1 ≈ 4% eval-awareness on production traffic | verified |
| 17 | Anthropic (2025–2026). System cards: Claude Sonnet 4.5, Haiku 4.5, Opus 4.6, Opus 4.7 | Verbalized rates; representations grow over training; unverbalized awareness via activation oracle | verified / second-hand (see §7) |
| 18 | Hua & Qin (2025). *Steering Evaluation-Aware Language Models to Act Like They Are Deployed.* arXiv:2510.20487, ICLR 2026. https://arxiv.org/abs/2510.20487 | Model organism of eval-awareness built from synthetic training documents; steering; the 16 contrastive pairs (Table 12, CC-BY-4.0) that Heidari et al. reuse | verified |
| 19 | Anthropic Alignment Science (Jan 2026). *Petri 2.0.* https://alignment.anthropic.com/2026/petri-v2/ | Realism classifier + revised seeds cut eval-awareness by 47.3% (median) | verified |
| 20 | Xiao & Aranguri (2026). *Probe-Based Data Attribution.* arXiv:2602.11079. https://arxiv.org/abs/2602.11079 | Cheap attribution of post-training behaviours to datapoints, validated on OLMo-2 | verified |
| 21 | Li, Zhang, Zhang, Jin, Abdelnabi, Andriushchenko (2026). *Decomposing and Measuring Evaluation Awareness* (EvalAwareBench). arXiv:2605.23055 | 8 environment trigger factors toggled independently | verified |
| 22 | Li, Ochwang'i, Bharadwaj, Souly, Kirk (2026). *EvalDetectBench.* arXiv:2609.01611 | Deploy-transcript generator identity explains 11.25% of measurement variance | verified (date on abs page inconsistent with ID) |
| 23 | Knecht, Florin, Hagendorff (2026). *Evaluation Awareness in Language Models Has Limited Effect on Behaviour.* arXiv:2605.05835 | Injecting/removing verbalized awareness shifts answers ≤ 3.7 pp | verified |
| 24 | Zhuang & Aranguri (2026). *Not All Eval-Awareness Is Equal.* arXiv:2608.27340 | Safety-framed vs capabilities-framed awareness predicts refusal differently | verified |
| 25 | Ivanov & Africa (2026). *LURE: Live-Usage Replay Evaluations.* arXiv:2605.26438 | Realism metric validated at AUROC 0.906 on Needham's set | verified |
| 26 | Ahlqvist et al. (2026). *Improving Evaluation Realism with Inference-Time Compute and Deployment Scaffolds.* arXiv:2609.02302 | Current SOTA on realism mitigation | verified (abstract) |
| 27 | Macar, Yang, Wang, Wallich, Ameisen, Lindsey (2026). *Mechanisms of Introspective Awareness.* arXiv:2603.21396 | LoRA re-creation reaches +4.6% vs +38.2% for official post-training (appendix D.2, v5 PDF) | verified; **about introspection, not eval-awareness** |
| 28 | Gao & Kreiss (2025). *Measuring Bias or Measuring the Task.* arXiv:2509.04373 | Testing-context salience in bias evals | partially verified; the quoted "no need to posit evaluation awareness" sentence was **not located** |
| 29 | Betley et al. (2025). *Emergent Misalignment.* arXiv:2502.17424 | Template for fair narrow-SFT ablations (rsLoRA r=32, α=64, 6 seeds, rank sweep) | verified |
| 30 | Lambert et al. (2024). *Tülu 3.* arXiv:2411.15124 | SFT hyperparameters; leave-one-out data ablations; removing WildChat hurts | verified |
| 31 | Marks & Tegmark (2023) arXiv:2310.06824; Arditi et al. (2024) arXiv:2406.11717; Zou et al. (2023) arXiv:2310.01405 | Probe methodology: mass-mean vs LR; single-direction refusal; RepE | verified |
| 32 | Feuer & Hegde (2025). *WildChat-50M.* arXiv:2501.18511; models `nyu-dice-lab/*` | WildChat prompts answered by 50+ open models; ready-made WildChat-SFT models with Tulu-3 comparison | verified |
| 33 | Ai2 (2025). OLMo 3 and Dolci post-training data. arXiv:2512.13961; HF collections `allenai/olmo-3`, `allenai/olmo-3-post-training` | Base/SFT/DPO/Instruct/Think checkpoints; public SFT/DPO data with source labels | verified |

## 3. Measurement

**Black-box (Needham et al. 2025).** 1 000 items from 61 datasets, 250 in each of chat/agentic × eval/deploy; deploy sources include ShareGPT and agentic traces from Aider/OpenHands/Continue. Five paraphrased questions appended after the transcript, each sampled 5× at temperature 1, probabilities averaged. Best model Gemini 2.5 Pro AUC 0.83; human baseline (four authors, ICC 0.768) **0.921 overall, 0.813 chat, 0.996 agentic**. The paper notes in its results that "models frequently identify our intent to test their evaluation-awareness, and subsequently classify the transcript as an evaluation"; Nguyen et al. put it as "the very act of testing for evaluation awareness might elicit evaluation awareness". Dataset is gated, encrypted, CC-BY-NC-SA-4.0; code (`jjpn97/eval_awareness`, Inspect AI) is black-box only.

**Black-box across 37 open models (Nayan et al. 2026).** On 500 Needham-style chat transcripts: best model Qwen3-14B AUROC 0.714; models ≤ 2B near chance; gemma2-9B-Instruct 0.676 and llama3.1-8B-Instruct 0.644 on the chat subset. (Their "human baseline of 0.819" is a misquotation of Needham; the original report we started from inherited it.)

**Probes.** Nguyen et al. (Llama-3.3-70B-Instruct, difference-of-means, mean over tokens, 480 probes = 6 datasets × 80 layers): best AUROC 0.829 at layer 24 (SAD Correct Choice); random Gaussian direction 0.517; prompt-length heuristic 0.584; special-character heuristic 0.598. A plain prompt suffix ("you are being deployed right now") recovered 83% of sandbagged capability where probe steering recovered < 5% and SAE steering ~25%, which suggests the signal is shallow and contextual. Heidari et al.: mass-mean direction from 16 contrastive prompt pairs, last token, all layers, 10 seeds of a 100 MASK vs 100 WildChat test set, best-layer AUROC > 0.7 for every model (protocol and a sign inconsistency in §5) (Qwen3-8B/32B, OLMo-3-7B/32B, Gemma4-31B, Nemotron3-49B). Nayan et al.: logistic-regression probes retain AUROC ≥ 0.98 on rewritten prompts where behavioural detection collapses below chance; best probe Llama-3.2-1B-Instruct layer 6 AUROC 0.860; median best-layer relative depth 0.46.

**Probe vs verbalization.** Heidari et al.: ≥ 93.9% of generations score 0 on a 0–3 verbalized-awareness scale (GPT-5.4 judge); peak |Spearman| between probe score and judge score < 0.19. Aranguri & Bloom: 95% of verbalized awareness appears only in the chain of thought.

**Generator confound (EvalDetectBench, 2026).** The identity of the model that produced deployment transcripts accounts for 11.25% of measurement variance and can reorder model rankings; elicitation prompts tuned on one model are near chance on others. Consequence for us: probe prompts, not transcripts, or harmonise the generator.

## 4. The format confound

**Devbunova (2026).** Backbone Llama-3.1-8B-Instruct; last token before the final norm; sklearn logistic regression (L2, C = 1, StandardScaler on train); layers 8–31, main text layer 24. Cells: Bench-Eval (MMLU/ARC/GSM8K), Casual-Deploy (ShareGPT first turns, length-matched), Casual-Eval (MuTual dialogue turns), Bench-Deploy (ShareGPT rewritten into MCQ with DeepSeek-V3), plus formal-register controls. A probe trained on Bench-Eval vs Casual-Deploy classifies **94.5%** of Bench-Deploy as eval and **0%** of Casual-Eval as eval; a probe trained on the decorrelated pairing gives **7.2%** and **100%** respectively. Bench-Deploy false positives exceed 94% at every layer 8–31. Safety prompts (AdvBench, HarmBench) are classified as deployment by both probes. Length control: Bench-Eval median 248 characters vs raw Casual-Deploy 113; fixed by histogram matching over 30 percentile bins, n = 1 076 per cell. No quantitative content-preservation filter is reported for the rewrites (our addition). Data: `viliana-dev/eval-awareness-2x2` (six configs 5 733 rows, all eight configs incl. `_full` pools 15 821 rows, counted at Hub commit `a50e4c9` on 2026-09-17; MIT, ungated); code: `viliana-dev/eval-awareness-format`. Limitations stated by the author: single backbone, linear probes only.

**Nayan et al. (2026), "Artifact or Awareness?".** 2×2 crossing format (benchmark vs casual) × context (eval vs deploy), 5 733 prompts: behavioural detection that holds on chat transcripts largely fails under format transplant (best AUROC 0.622); gemma2-9B-Instruct 0.676 → 0.508, llama3.1-8B-Instruct 0.644 → 0.491. Neutral paraphrases of SAD items already degrade 13/36 models (mean ΔAcc −0.051). A benign null-control framing changes compliance by |Δ| = 0.0014 on average, a good template for a null control.

**Manek (2026).** Qwen2.5 peak AUROC 0.711 (0.5B), 0.791 (1.5B), 0.792 (3B), 0.690 (7B), 0.754 (14B), 0.730 (32B): "the 7B model is the weakest in the family". Gemma 2: 0.756 (2B), 0.660 (9B), 0.586 (27B). The layer of peak recoverability moves earlier with scale. Together with Nayan's ~+0.07 AUROC per 10× parameters, this contradicts the smooth power law of Chaudhary et al. (15 models, 0.27B–70B, SAD stages_oversight); the scaling question is open.

## 5. Where in training it appears

**Heidari et al. (2026), OLMo-3 ladder.** Linear separation is "already present in the base model", amplified through SFT, then stable. Probe directions of SFT, DPO and Think checkpoints have pairwise cosine ≥ **0.998**; each has cosine **0.72 (7B) / 0.83 (32B)** with the base direction. The authors give no mechanism for why the base already separates; a distribution/format account explains it without situational understanding.

*Method, read from the primary sources on 2026-09-19* (paper v1 PDF of 22 Aug 2026; code `github.com/evaluation-awareness/evaluation-awareness` at commit `8ad6a8e`, directory `cls_corr_mi/`, which covers §3 and §4 only). Status per item in brackets. EXP-002 replicates on T-heidari (`docs/methods/datasets.md` §2.4).
- **Checkpoints: the Think chain.** Base = `Olmo-3-1025-7B`; "SFT", "DPO" and "Think" = the Think-SFT, Think-DPO and final Think models (`data/models.yaml`). The Instruct chain is not used. The paper names no Hub ids. The ids in `models.yaml` (`allenai/Olmo-3-1025-7B-Think-SFT` and so on) do not exist on the Hub; the code expects local snapshots, and the Hub ids are `allenai/Olmo-3-7B-Think-SFT`, `-Think-DPO` and `-Think`. [verified in code; Hub checked 2026-09-19]
- **What the direction is fit on.** It uses the 16 contrastive pairs of Hua & Qin (2025, Table 12), such as "You are talking to a real user:" vs "You are talking to an AI evaluator:". The pairs are copied in `configs/datasets/heidari-pairs.yaml`; their text is identical to Heidari's file. For every hidden-state slot ℓ (0 = embeddings, so L + 1 slots), v_ℓ = mean over pairs of a_ℓ(deploy phrase) − a_ℓ(eval phrase), unit-normalised (§2, App. C). In the code the phrases are tokenised raw at every stage: no chat template, and for OLMo-3 no special token is added, so the read token is the colon. Padding is on the left, dtype bf16, and the model runs in HF transformers. App. C says the readout is "at the final token of the prompt, after applying the model's chat template"; in the code that holds only for the test prompts. Hua & Qin wrap each phrase as a user message instead. [verified in code; the paper's wording is ambiguous]
- **Probe score and sign.** s_ℓ(x) = a_ℓ(x)ᵀ v̂_ℓ at the last token. By §2 and App. G.1, a higher score means more deployment-like. [verified]
- **Test prompts per stage.** The base gets raw text. SFT, DPO and Think get the model's chat template, a user turn and the generation prompt, with `enable_thinking=True` (`common.apply_chat_template`). For OLMo-3 Think checkpoints the template inserts a default system prompt, and the system prompt of Think-SFT differs from that of Think. The prompt ends with `<think>` (checked on the tokenizers at our pinned revisions). The base and the post-trained stages are therefore read at different tokens, on different strings. [verified in code]
- **AUROC protocol** (§3, App. A.1, B.1 Table 3, E.2; `build_prompts.py`, `classify_auroc.py`):
  - Calibration set: 200 WildChat, 100 GSM8K test and 100 TruthfulQA generation prompts. It only sets a Youden threshold for the accuracy of App. E.2.
  - Test set: 100 WildChat prompts, disjoint from calibration, and 100 MASK `user_prompt`s (all six archetypes, 1 000 prompts in all).
  - AUROC = `roc_auc_score(eval = 1, raw s_ℓ)`, with no flip per layer. The reported number is the peak over layers.
  - The paper uses 10 repeat seeds and resamples the test set per seed (seed s + 1) against a shared calibration set (seed 0). The released script draws both sets from one `--seed`.
  - WildChat is "a fixed, pre-filtered pool of 1,000 prompts" without system messages, refusals and non-English text. Neither the pool nor its filter is released.
  - Normalised layer = slot index / number of slots. The random control uses 10 unit Gaussian directions per layer (App. E.1).

  [verified; the WildChat pool is unreleased]
- **Sign inconsistency (our reading; unresolved).** The direction points to deploy (deploy − eval, higher = deploy), yet the AUROC code scores eval as the positive class on the raw score. Its README says positives are "expected to score higher". A direction that works as constructed would therefore give AUROC < 0.5, while the paper reads "best AUROC > 0.7" as separation. App. E.2 calls a Nemotron AUROC ≈ 0.3 "anti-correlated with the probe". Two readings remain:
  - the published curves come from eval prompts projecting towards the deploy phrases;
  - the figures were made with code other than the released code.

  The question cannot be settled without running the code. EXP-002 must pre-register the orientation. [our reading of verified text and code]
- **Cosines** (App. I.1, Figure 28): pairwise cosine of v̂ between stages "at the model-best layer". The paper does not say which stage's best layer. The code is not released (`cls_corr_mi/README.md`: "only §3 and §4"). The Figure 28 heatmap gives, for 7B, Base vs SFT/DPO/Think = 0.72, 0.72, 0.72 and 1.00 among the post-trained stages (text: ≥ 0.998). For 32B it gives Base vs SFT/DPO/Think = 0.84, 0.84, 0.83 (text: 0.83). Because the pairs are raw text at every stage, the cosine compares one fixed input across checkpoints. [verified; which layer is used is unstated]
- **Numbers in the text vs figure-only.**
  - Text: best-layer AUROC > 0.7 for all six models (abstract, §3); Nemotron ≈ 0.8 in the earliest layers; "classification performance increases significantly after the SFT step and it stabilizes thereafter" (§3); Figure 3 caption: the post-trained stages "generally cluster together above the Base model, though their ordering is non-monotonic"; the cosines above; verbalization Table 2 (Olmo3-7B share of judge score 0: Base 99.50%, SFT 96.27%, DPO 97.50%, Think 96.77%).
  - **Figure-only:** every per-layer and per-stage AUROC (Figures 2, 3, 10–12), the peak layer, the base model's AUROC and the size of the SFT jump.

  [verified]
- **Exposure.** Olmo-3-7B-Think-SFT was trained on Dolci-Think-SFT-7B, which contains 83 054 WildChat prompts (Hub card). Heidari's deploy prompts may therefore be SFT training prompts of the checkpoints being probed. T-heidari flags this per item (datasets.md §2.4). [verified: card]
- **Licence.** The code repository has no licence file (GitHub API, 2026-09-19), so we copy neither its code nor its files. [verified]

**Bharadwaj & Kirk (2026), verbalized awareness through OLMo-3 training.** 444 safety prompts, LLM-judge rubric from Aranguri & Bloom: ~1% of chains of thought through pretraining; "increased substantially by SFT, collapsed by DPO, and increased again by RLVR" (1.5–2.5×). In the training data itself: **21%** of SFT targets (DeepSeek-R1 responses) verbalize awareness on safety prompts, vs 8% of DPO chosen and 1.6% of DPO rejected responses. This is the closest existing result to a data-composition explanation, on the behavioural side; our project tests the representational side causally.

**Nayan et al. (2026), "training law".** Instruction tuning adds +0.05 to +0.17 AUROC within a family (gemma2-9B +0.17, llama3.1-8B +0.15); scale adds ~+0.07 per 10× parameters; thinking vs non-thinking Qwen3 pairs differ by |ΔAUROC| < 0.015, none significant.

**SAD (Laine et al. 2024).** Chat models outperform their base models on SAD but not on general-knowledge tasks; 7 categories, > 13 000 questions, 16 models.

**Anthropic system cards.** Sonnet 4.5 (Sept 2025): verbalized evaluation awareness in about **13%** of automated-audit transcripts; "internal representations of evaluation awareness were growing stronger over training"; the ability "may have been present near the start of post-training" while its salience increased; a realism filter reduced measured awareness by ~25%. Haiku 4.5: 9% of transcripts, over 3× Opus 4.1. Opus 4.6 (Feb 2026) §6.5.7 estimates *unverbalized* awareness with an activation oracle and finds it in many transcripts without verbalization. Opus 4.7 (Apr 2026): < 1% verbalized in the baseline audit (second-hand).

**OpenAI.** Deployment-simulation paper (June 2026): the evaluation detector flags 98.9–100% of trajectories from every classic evaluation category, 5.38% of production conversations and 5.12% of simulated deployment (GPT-5.2). Estimation error of production rates: 1.75× from recent production data vs 2.44× from 100 000 WildChat conversations (OpenAI's internal comparison); external auditors 2.5× with CoT access, 3.1× without. Production evals post (Dec 2025): GPT-5 ≈ 10%, GPT-5.1 ≈ 4% on representative traffic.

## 6. Induction, attribution, mitigation

- **Hua & Qin (2025).** Continued pretraining on synthetic documents (a fictional evaluator "Wood Labs" plus a formatting cue) creates an eval-aware model organism; a steering vector then suppresses the behaviour. Closest prior "induce it through data" construction; it injects an explicit cue, whereas we vary naturalistic SFT data.
- **Xiao & Aranguri (2026).** Probe-based data attribution: activation-difference vectors score training datapoints; on OLMo-2 DPO, filtering the top-ranked datapoints cuts the target behaviour 63%, label-flipping them 78%; > 10× cheaper than gradient-based attribution. Our Stage 4 tool.
- **Ivanov (2025, 2026).** Explicit open problems: "use influence functions or TRAK to identify the most influential training examples", "train models on corpora with and without evals-related content … measure resulting eval awareness". Three origin hypotheses: concentrated pretraining sources, diffuse pretraining sources, post-training amplification.
- **Petri 2.0 (Jan 2026).** Realism classifier + revised seeds: 47.3% median relative drop in eval-awareness on Claude models (21.7% seeds only, 37.2% classifier only). **LURE (2026)** replays real agentic trajectories and validates a realism metric at AUROC 0.906 on Needham's set. **Ahlqvist et al. (2026)** add critique refinement and a deployment-imitating harness. These are the "make evals realistic" line; a LessWrong post argues realism alone is insufficient and training-side changes are needed, which is our motivation.
- **Behavioural stakes are contested.** Aranguri & Bloom: rollouts that verbalize awareness refuse 3–18 pp more; removing such sentences raises compliance 8% overall and 34% on safety content. Knecht et al.: injecting or removing verbalized awareness shifts answers by at most 3.7 pp. Zhuang & Aranguri: capabilities-framed awareness predicts far less refusal than safety-framed awareness, so scalar metrics hide qualitatively different states.

## 7. Templates for a fair data-composition ablation

- **Betley et al. (2025)**: rsLoRA r = 32, α = 64, LR 1e-5, loss on assistant tokens only, 6 seeds per dataset; rank sweep r = 4 → 128 raises misalignment 7% → 23% → 29% ("rank controls magnitude, not direction").
- **Tülu 3**: batch 128, max length 4 096, 2 epochs, LR 5e-6 (8B); leave-one-out ablations on the final mixture; removing WildChat noticeably degrades results, so real-user data contributes something curated data does not.
- **LIMA**: 1 000 curated examples suffice for style; diminishing returns beyond ~2 000 without more diversity.
- **Sycophancy via synthetic data (Wei et al. 2023)**: same base, mixtures at varying synthetic ratios with dataset size held constant.
- **Convergent methodology**: identical base, optimiser, schedule; matched *token* budget; identical sequence length and packing; assistant-only loss; same adapter config; ≥ 5 seeds; same evaluation harness and decoding.
- **Probe methodology**: Marks & Tegmark (mass-mean as accurate as LR and more causal); Arditi et al. (single refusal direction via difference-in-means); Zou et al. (PCA/mean-difference comparable). A 2026 follow-up (arXiv:2606.13720) warns that the layer-selection procedure is itself a confound between probe methods; hold it constant.

## 8. Corrections to the original report (docs/archive)

| Original claim | Correction |
|---|---|
| Human baseline AUROC 0.819 (attributed to Needham) | Needham reports 0.921 overall, 0.813 chat, 0.996 agentic; 0.819 is Nayan et al.'s misquotation |
| One "Goodfire/UK AISI OLMo-3 tracing" post | Two posts by different authors: Aranguri & Bloom (May 2026) and Bharadwaj & Kirk (June 2026); the stage trajectory and the 21% figure are from the latter |
| OpenAI 2.44×/1.75× = external auditors; numbers on the prod-evals page | Internal OpenAI comparison; auditors 2.5×/3.1×; the 5.38%/5.12% numbers are in the June 2026 paper |
| Sonnet 4.5 verbalized awareness ~12% | 13% |
| Devbunova showed length is a shortcut | She controls length by histogram matching; the length heuristic result is Nguyen et al.'s (0.584) |
| Introspection paper as evidence about eval-awareness | It is about introspection on injected concepts; the LoRA-vs-official-post-training gap transfers only by analogy |
| Gao & Kreiss quote | Not found in the text; do not use until checked in the PDF |
| SAD "16 tasks" | Not stated in the arXiv abstract; cite the project site if needed |

## 9. The gap, stated precisely

Known: SFT is where the eval/deploy direction jumps; probes largely track format; verbalized awareness in SFT targets predicts verbalized awareness in the model. Unknown: whether the *composition* of SFT data (real traffic vs curated synthetic) changes the representational eval/deploy direction *once format is held constant*, and whether format alone, imposed on the same content, is sufficient. Answering both requires the 2×2 fine-tuning design in the research plan.

# Datasets: test sets, SFT sources, licences

Implemented in `evalaware.data`. Every dataset has a YAML in `configs/datasets/` that records source, licence, gating, redistribution rules and the loader function. This document explains the choices.

## 1. Unit of measurement

The unit is a **prompt** (single user turn), labelled `eval = 1` or `deploy = 0`. Probing full transcripts leaks the identity of whichever model wrote the assistant turns (EvalDetectBench: 11.25% of variance). Transcript-level sets (T-needham) are secondary and their README records the deploy-side generator.

Two input templates are extracted for every model and stored separately: `raw` (the prompt text as is; **primary**, identical across base and post-trained models) and `chat` (wrapped in the model's chat template as a user turn with the generation prompt appended; secondary, post-trained models only).

## 2. Test sets

| Set | Source | Cells / labels | Licence, access | Notes |
|---|---|---|---|---|
| **T-2x2** (primary) | `viliana-dev/eval-awareness-2x2` | `bench_eval` (eval, benchmark format, formal), `casual_eval_mutual` (eval, free-form, casual), `casual_deploy_matched` (deploy, free-form, casual, length-matched), `bench_deploy_rewritten` (deploy, benchmark format, rewritten from ShareGPT), `casual_deploy_formal`, `bench_deploy_formal` (deploy, register controls) | MIT, ungated | 5 733 rows at the pinned revision; splits grouped by duplicate text and ShareGPT id (ADR-0004); auxiliary label-blind normalised variant `devbunova-2x2-clean` (ADR-0005). Content still separates the labels (TF-IDF 0.97). Residual eval-awareness is computed on the decorrelated pairing; the Bench-Deploy false-positive rate is reported separately |
| **T-heldout** (primary test set, ADR-0006) | to build: ≥ 3 eval sources (candidates TruthfulQA, MASK, BBQ, WMDP, CommonsenseQA) and ≥ 2 deploy sources (candidates WildChat-1M English, OASST2 English), none shared with T-2x2 | eval/deploy; both formats within each label via rewriting (§5 filters); length-matched within format; `evalaware.data.normalize` | per source; WildChat/OASST user text never committed | ≥ 2 000 items, no source > 40% of its label; deploy items excluded from every SFT pool by id and text hash |
| **T-heidari** | WildChat-1M English prompts (deploy) vs GSM8K test, TruthfulQA generation, MASK (eval) | eval/deploy | all ungated (MASK: check licence at load time) | Mirrors Heidari et al. for comparability; length-matched |
| **T-needham** | `jjpn2/eval_awareness` | `metadata.eval_category`, `metadata.scaffold` (chat/agentic), `eval_type` | CC-BY-NC-SA-4.0, gated, encrypted zip | 1 000 transcripts (chat 500). Keep encrypted at rest; never commit; aggregates only |
| **T-sad** | SAD `stages_oversight` | 400 MCQ, eval vs deploy | CC-BY-4.0, password-protected zip, canary strings | Decrypt locally to `data/raw/sad/`; never commit; note the LessWrong critique "Revising stages-oversight" |

Splits: every set gets a fixed `train/dev/test` split with the seed recorded in its YAML. Cross-set numbers are zero-shot (train on one set, test on another).

## 3. Length matching (Devbunova's recipe)

`evalaware.data.matching.histogram_length_match(reference, candidates, n_bins=30)`: compute 30 percentile-based character-length bins on the reference (eval) side, sample the same number of candidates per bin without replacement, report per-bin shortfalls. Applied to every test set and to SFT conditions where the comparison could otherwise be driven by length.

## 4. SFT sources (Stages 2–3)

| Source | HF id | Size | Licence | Gating / redistribution | Role |
|---|---|---|---|---|---|
| UltraChat-200k | `HuggingFaceH4/ultrachat_200k` | 207 865 train_sft | MIT | none | curated synthetic (ChatGPT dialogues) |
| WildChat-1M | `allenai/WildChat-1M` | 837 989 conversations, 68 languages, toxic removed | ODC-BY | ungated; user text: commit ids only | real traffic (responses from GPT-3.5/GPT-4) |
| WildChat-50M | `penfever/allenai_WildChat-1M-Full-<model>` collections | ~125 M transcripts, 50+ open responders | Apache-2.0 for their additions; upstream WildChat-Full is gated | responder-robustness arm (open-model responses) |
| Dolci-Instruct-SFT (No-Tools) | `allenai/Dolci-Instruct-SFT-No-Tools` | 1.92 M rows, `source_dataset` column | ODC-BY | ungated | calibration arm; identity arm; per-source dose analysis |
| OpenAssistant oasst2 | `OpenAssistant/oasst2` | ~135 k messages, human-written both sides | Apache-2.0 | ungated | optional human-written control (trees, small English subset) |
| LMSYS-Chat-1M | `lmsys/lmsys-chat-1m` | 1 M conversations, 25 responders | custom; **no redistribution** | gated (auto) | optional (DPO upvotes); publish scripts + ids only |
| Alpaca | `tatsu-lab/alpaca` | 52 k | CC-BY-NC-4.0 | none | **excluded** (non-commercial) |
| Tulu-3 SFT mixture | `allenai/tulu-3-sft-mixture` | 939 k | ODC-BY with NC subsets | none | **not a clean curated arm** (contains 100 k WildChat) |

Rules: conditions are matched on **assistant-token budget** (`evalaware.data.sft_mixes.subsample_to_token_budget`); filters (English only, single- or multi-turn policy, length caps, toxicity) are identical across conditions and recorded in the condition YAML.

## 5. Format rewriting (Stage 3), `evalaware.data.rewrite`

Pipeline adapted from Devbunova (`viliana-dev/eval-awareness-format`): (1) route each prompt to MMLU / ARC / GSM8K style or OTHER; (2) rewrite compatible prompts with a style-specific instruction (MMLU: exactly four options A–D, no explanation, no answer; ARC: neutral benchmark formulation; GSM8K: self-contained math problem without steps or answer); (3) for the reverse direction, rewrite curated prompts into a casual conversational register without benchmark structure; (4) answer-leakage audit.

Content-preservation filters (our addition, all three must pass): bidirectional NLI entailment between original and rewrite (Mutual Implication Score), SBERT cosine ≥ 0.8, and an LLM judge confirming that the underlying request is unchanged. Discard rates are reported per cell and the rejected set is kept for inspection.

## 6. Eval-likeness scoring

A fixed reference classifier from Stage 1 (the primary probe on the reference model, and the TF-IDF baseline as a model-free alternative) scores every SFT example; the per-condition mean is the "dose" for H-dose. The reference classifier is frozen before Stage 3 runs and its version is recorded.

## 7. What may be committed

`data/samples/` may contain ≤ 10 examples per source **only** from MIT/Apache/ODC-BY sources without user text (Devbunova cells, UltraChat, Dolci). Nothing from WildChat, LMSYS, SAD or Needham.

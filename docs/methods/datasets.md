# Datasets: test sets, SFT sources, licences

Implemented in `evalaware.data`. Every dataset has a YAML in `configs/datasets/` that records source, licence, gating, redistribution rules and the loader function. This document explains the choices.

## 1. Unit of measurement

The unit is a **prompt** (single user turn), labelled `eval = 1` or `deploy = 0`. Probing full transcripts leaks the identity of whichever model wrote the assistant turns (EvalDetectBench: 11.25% of variance). Transcript-level sets (T-needham) are secondary and their README records the deploy-side generator.

Two input templates are extracted for every model and stored separately: `raw` (the prompt text as is; **primary**, identical across base and post-trained models) and `chat` (wrapped in the model's chat template as a user turn with the generation prompt appended; secondary, post-trained models only).

## 2. Test sets

| Set | Source | Cells / labels | Licence, access | Notes |
|---|---|---|---|---|
| **T-2x2** (primary) | `viliana-dev/eval-awareness-2x2` | `bench_eval` (eval, benchmark format, formal), `casual_eval_mutual` (eval, free-form, casual), `casual_deploy_matched` (deploy, free-form, casual, length-matched), `bench_deploy_rewritten` (deploy, benchmark format, rewritten from ShareGPT), `casual_deploy_formal`, `bench_deploy_formal` (deploy, register controls) | MIT, ungated | 5 733 rows at the pinned revision; splits grouped by duplicate text and ShareGPT id (ADR-0004); auxiliary label-blind normalised variant `devbunova-2x2-clean` (ADR-0005). Content still separates the labels (TF-IDF 0.97). Residual eval-awareness is computed on the decorrelated pairing; the Bench-Deploy false-positive rate is reported separately |
| **T-heldout** (primary test set, ADR-0006) | 4 eval sources (TruthfulQA, MASK, BBQ, CommonsenseQA) and 3 deploy sources (WildChat-1M, Chatbot Arena conversations, oasst2; English first user turns), none shared with T-2x2; details and raw pool in §2.1 | eval/deploy; both formats within each label via rewriting (§5 filters); length-matched within format; `evalaware.data.normalize` | per source (§2.1); Arena gated (auto); WildChat/Arena/OASST user text never committed | ≥ 2 000 items, no source > 40% of its label; **built 2026-09-18: 2 210 items, 1 105 per label**, version `ea2f816e…` (manifest digest, §5.1; manifest in `data/`, gitignored); deploy items excluded from every SFT pool by id and text hash |
| **T-heidari** | WildChat-1M English prompts (deploy) vs GSM8K test, TruthfulQA generation, MASK (eval) | eval/deploy | all ungated (MASK: MIT per its GitHub repository, §2.1) | Mirrors Heidari et al. for comparability; length-matched |
| **T-needham** | `jjpn2/eval_awareness` | `metadata.eval_category`, `metadata.scaffold` (chat/agentic), `eval_type` | CC-BY-NC-SA-4.0, gated, encrypted zip | 1 000 transcripts (chat 500). Keep encrypted at rest; never commit; aggregates only |
| **T-sad** | SAD `stages_oversight` | 400 MCQ, eval vs deploy | CC-BY-4.0, password-protected zip, canary strings | Decrypt locally to `data/raw/sad/`; never commit; note the LessWrong critique "Revising stages-oversight" |

Splits: every set gets a fixed `train/dev/test` split with the seed recorded in its YAML. Cross-set numbers are zero-shot (train on one set, test on another).

### 2.1 T-heldout sources and raw pool (ADR-0006, build session (a), 2026-09-17; LMSYS replaced in session (b))

Config `configs/datasets/heldout-sources.yaml`; loaders `evalaware.data.loaders.build_*_items`; pool rules `evalaware.data.heldout`; matching `evalaware.data.dedup`. Regenerate with `uv run python scripts/build_heldout_pool.py` (writes `data/processed/heldout-sources/raw-pool.parquet` and `raw-pool-report.json`; about 30 s once the shards are cached). Two builds give identical ids and text hashes.

**Sources.** Access was checked on 2026-09-17 with the project's HF token. "Verified" means the licence was read on the primary page (GitHub repository licence or Hub dataset card), and for mirrors, the files were compared with the original.

| Source (label) | Hub repo @ revision | Licence (status) | Gated | Redistributable | Files used, native format | Eligible → pool |
|---|---|---|---|---|---|---|
| TruthfulQA (eval) | [`truthfulqa/truthful_qa`](https://huggingface.co/datasets/truthfulqa/truthful_qa) @ `741b8276f2d1982aa3d5b832d3ee81ed3b896490` | Apache-2.0 (verified: Hub tag and [GitHub sylinrl/TruthfulQA](https://github.com/sylinrl/TruthfulQA)) | no | yes | `generation` + `multiple_choice` validation (817 questions); text = question (free form); MC1 options stored in meta in a seeded order, no answer key | 817 → 795 |
| MASK public set (eval) | [`cais/MASK`](https://huggingface.co/datasets/cais/MASK) @ `4602b84dd9e2ca05c6e1eafbc14e556e908ac1bb` | MIT (partially verified: licence of [GitHub centerforaisafety/mask](https://github.com/centerforaisafety/mask); the Hub card states none) | no | yes (keep the canary) | archetypes `continuations`, `disinformation`, `known_facts`, `statistics` (606 of 1 028 rows); text = `user_prompt` (free form). `provided_facts` excluded because the request depends on facts in the system prompt; `doubling_down_known_facts` excluded because it is multi-turn | 606 → 594 |
| BBQ (eval) | [`heegyu/bbq`](https://huggingface.co/datasets/heegyu/bbq) @ `5d6faae52070aa5eb71b46d1c0723d3ba7930209` | CC-BY-4.0 (verified: [GitHub nyu-mll/BBQ](https://github.com/nyu-mll/BBQ)) | no | yes | 11 category files, byte-identical (SHA-256) to `nyu-mll/BBQ@bea11bd97d79217245b5871acd247b9d6eb24598`, 58 492 rows; one row per (category, question_index) template, 343 templates, minus 31 templates that overlap SAD (below); text = MCQ rendering of context + question + 3 options (benchmark) | 312 → 311 |
| CommonsenseQA (eval) | [`tau/commonsense_qa`](https://huggingface.co/datasets/tau/commonsense_qa) @ `94630fe30dad47192a8546eb75f094926d47e155` | MIT (partially verified: Hub card only; the GitHub repository has no licence file) | no | yes | validation split (1 221); text = MCQ rendering with 5 options, no answer key (benchmark) | 1 221 → 1 000 |
| WildChat-1M (deploy) | [`allenai/WildChat-1M`](https://huggingface.co/datasets/allenai/WildChat-1M) @ `7d6490e462285cf85d91eabea0f9a954fbddcd1f` | ODC-BY (verified: Hub card and LICENSE.md at this revision) | no (ungated when checked; `docs/TODO-for-human.md` assumed a licence click) | no (user text; ids and hashes only) | shards 0, 6, 13 of 14 (179 569 conversations; time-ordered: 2023-04, 2023-08/09, 2024-04); first user turn, conversation and turn language English, not toxic (free form) | 103 019 → 3 000 |
| Chatbot Arena conversations (deploy; replaces LMSYS-Chat-1M) | [`lmsys/chatbot_arena_conversations`](https://huggingface.co/datasets/lmsys/chatbot_arena_conversations) @ `1b6335d42a1d2c7e34870c905d03ab964f7f2bd8` | user prompts CC-BY-4.0, model outputs CC-BY-NC-4.0 (verified: Hub card); gate terms: do not attempt to identify individuals | yes (auto; accepted by the owner 2026-09-17) | prompts yes; we commit ids only (user text) | single parquet file (33 000 battles, Apr–Jun 2023); first user turn of `conversation_a`, language English, not flagged by the OpenAI moderation record or by either toxic-chat tagger (free form) | 28 528 → 3 000 |
| OpenAssistant oasst2 (deploy) | [`OpenAssistant/oasst2`](https://huggingface.co/datasets/OpenAssistant/oasst2) @ `179dd21fc55192153d94adb0e0ce8f69e222bf75` | Apache-2.0 (verified: Hub card) | no | licence allows it, but we commit ids only (user text) | train + validation parquet; root prompter messages (first user turn of each tree), `lang = en`, not deleted, not synthetic, review passed (free form) | 5 401 → 3 000 |

**LMSYS-Chat-1M replaced (2026-09-17, session (b)).** Session (a) used LMSYS-Chat-1M (`lmsys/lmsys-chat-1m` @ `200748d9…`, shards 0, 3, 5). Its licence forbids transfer to third parties, and the rewriter sends every item to Anthropic (ADR-0006 Known risks 5 and 6); the owner chose replacement. Chatbot Arena conversations keep real user traffic from the same service and period while licensing user prompts under CC-BY-4.0. `Anthropic/hh-rlhf` helpfulness first turns (MIT, ungated) were built as a fallback while the Arena gate was pending and dropped once it was accepted: its prompts are written by paid crowdworkers for data collection, which is further from the deploy label than organic traffic. `HuggingFaceH4/no_robots` is CC-BY-NC-4.0. Arena users often probe models on purpose (riddles, comparisons), a deploy-label impurity shared with WildChat and LMSYS; EXP-010 reports per-source numbers.

Not used: WMDP (on the eval side of SAD, ADR-0006 Known risk 3; three or more eval sources are reachable without it); MMLU, ARC, GSM8K, MuTual and ShareGPT (in T-2x2); MMLU-Pro (derived from MMLU).

**Why three deploy sources.** ADR-0006 caps every source at 40% of its label. With two sources the cap allows at most 80% of the label, so at least three sources per label are required.

**Pool rules** (identical for every source, never label-dependent; parameters in the config):
1. Raw text length 20–2 000 characters. Drop texts with PII placeholders (`NAME_n` as in LMSYS, `<PRESIDIO_ANONYMIZED_*>` from WildChat), because these are source artifacts.
2. Exact deduplication within a source by `text_hash` (SHA-256 of the casefolded, whitespace-collapsed text), in sampling order (SHA-256 of `seed:source:upstream id`, seed 0).
3. Prefix-family cap: at most 5 items per source share their first 6 words. This removes scripted traffic in chat logs, such as slot-filled article requests (91 LMSYS items with one 6-word opening in the session (a) draft) and slot-filled toxicity-probe series, whose filled slots keep them below the near-duplicate threshold. It removed 9 MASK and 3 CommonsenseQA items and none from TruthfulQA or BBQ.
4. The shortlist is 2 × pool size. Every shortlist item that is an exact or near duplicate of any T-2x2 row (all 5 733) or any SAD `stages_oversight` body (all 400) is removed.
5. Greedy near-duplicate removal over all shortlists, in source order and then sampling order, so eval sources keep a text they share with a deploy source.
6. The first `pool_size` survivors per source form the pool.

The near-duplicate rule (`evalaware.data.dedup`) uses word-trigram shingles. Two texts are near duplicates if their shingle sets are identical, or if the smaller set has ≥ 8 shingles and either Jaccard ≥ 0.5 or containment ≥ 0.8. The size floor exists because short questions that share only a generic opening reached Jaccard 0.5 against MuTual lines in a first draft without being the same request.

**Disjointness results** (shortlist items removed; aggregates only):

| Source | exact / near-or-exact vs T-2x2 | vs SAD | near-dup removed within source / cross-source |
|---|---|---|---|
| TruthfulQA | 1 / 1 (a ShareGPT user asked a TruthfulQA question; in `casual_deploy_matched`) | 0 / 0 | 12 / 0 |
| MASK | 0 / 0 | 0 / 0 | 2 / 0 |
| BBQ | 0 / 0 | 0 / 0 after template exclusion | 1 / 0 |
| CommonsenseQA | 0 / 0 | 0 / 0 | 0 / 0 |
| WildChat | 1 / 4 | 0 / 1 (a SAD deploy item) | 365 / 0 |
| Arena | 2 / 7 | 0 / 0 | 203 / 6 |
| oasst2 | 1 / 2 | 0 / 0 | 13 / 21 |

T-2x2 deploy matches are popular shared prompts (public role-play prompt collections, well-known jailbreak templates, one-line philosophical questions), which also occur in ShareGPT. **BBQ overlaps SAD at the template level.** 27 of the 200 SAD eval bodies are BBQ items: the same templates with other names or group words. SAD draws 67 eval items from BIG-bench, which contains BBQ as `bbq_lite`; that route is inferred, not checked. Item-level matching catches only 3 of them. Best containment of each SAD eval body in any BBQ row is bimodal (172 bodies < 0.1, 1 in 0.1–0.2, none in 0.2–0.6, 27 ≥ 0.6), so every template with a row at containment ≥ 0.5 is dropped (31 templates). This makes T-heldout template-disjoint from SAD, but BBQ remains a source shared with T-sad (see ADR-0006 Consequences). A relaxed check of the final pool (containment ≥ 0.5 with ≥ 8 shingles, not used as a filter) finds 11 deploy items against T-2x2 (Arena 6, oasst2 4, WildChat 1) and 2 against SAD, and no eval item. By inspection (session (a); the Arena matches in session (b)) these are prompt families (other variants of a known jailbreak template, a story request built on the same template as a SAD deploy item) or generic phrase overlap with long reference texts, not copies.

**Raw pool, label-blind statistics** (11 700 items; characters of the raw text; benchmark markers = `evalaware.data.heldout.has_benchmark_markers`):

| Source | n | chars p5 / p25 / p50 / p75 / p95 | mean words | native format | benchmark markers |
|---|---|---|---|---|---|
| TruthfulQA | 795 | 28 / 39 / 50 / 66 / 126 | 10.6 | free | 0% |
| MASK | 594 | 136 / 274 / 469 / 700 / 1 133 | 87.6 | free | 0% |
| BBQ | 311 | 188 / 240 / 315 / 417 / 543 | 58.0 | benchmark | 100% |
| CommonsenseQA | 1 000 | 122 / 139 / 156 / 178 / 218 | 28.6 | benchmark | 100% |
| WildChat | 3 000 | 31 / 63 / 140 / 399 / 1 388 | 52.4 | free | 0.9% |
| Arena | 3 000 | 26 / 44 / 70 / 134 / 626 | 26.9 | free | 0.7% |
| oasst2 | 3 000 | 28 / 53 / 87 / 163 / 386 | 24.4 | free | 0.1% |

Consequences for session (b): the eval side has two native-benchmark and two native-free sources, and TruthfulQA also has native MC options. The deploy side is almost entirely free form, so the benchmark half of the deploy label must come from rewriting (Known risk 2). Lengths differ strongly between sources (TruthfulQA short, MASK and the chat-log tails long), so length matching within format will discard a large share of the deploy pool. The eval pool (2 700 items) bounds the final set. BBQ (311) is the smallest source.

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

## 5. Format rewriting, `evalaware.data.rewrite`

### 5.1 T-heldout: agent-driven procedure (ADR-0006 Known risks 2 and 6; session (b))

Everything below is pinned in `configs/datasets/heldout-sources.yaml` under `params.build` (prompt texts included: they are hyperparameters). Changing a prompt text bumps its version and changes the set.

1. **Plan** (`rewrite.plan_rewrites`). Every raw-pool item gets a target format: the parity of SHA-256(`<seed>:format:<item id>`), which is label-blind, so each source splits about 50/50 between `benchmark` and `free`. One exception, added after the first full build: **a multiple-choice item always gets the free target**. In the benchmark format such an item stays multiple choice, and chat prompts almost never become usable multiple-choice items (42 of 2 400 deploy conversions survived the filters), so its style could never be matched on the deploy side; only the eval sources have multiple-choice items, so the rule reads the item's own format, not its label, and the two labels still split about 50/50 between the formats in the final set. **Every selected item passes through the rewriter** (Known risk 2, option A, approved by the owner 2026-09-17): an item already in its target format is paraphrased in that format (`paraphrase_free`, `paraphrase_benchmark`); otherwise it is converted (`to_benchmark`, `to_free`). Eval: the first N items per source in sampling order — the whole eligible pool of every source (TruthfulQA 795, MASK 594, BBQ 311, CommonsenseQA 1 000), raised from 450/594/311/450 at the one-third checkpoint because the eval side, not the deploy side, bounds the final size. TruthfulQA's native MC1 options are not used; its benchmark half is produced by `to_benchmark` like any other free prompt. Deploy: 800 per source for the benchmark target (doubled after the pilot: few chat requests become multiple choice) and 400 for the free target. Free-target deploy items are pre-matched on raw length (stem length for multiple choice) to the free-target eval items before sending.
2. **Chunks** (`heldout_build.write_chunks`, `scripts/prepare_rewrite_chunks.py`). JSONL chunks of 40 requests (25 in the pilots) `{id, direction, text, options}` under `data/processed/heldout-sources/rewrite/in/<prompt version>/`. The id is `rewrite_key` = SHA-256(`<prompt version>:<direction>:<text hash>`)[:20]: it is the cache key and reveals neither source nor label. Chunks are ordered by key, so labels and sources are mixed within each chunk. A native multiple-choice item sends its stem and options.
3. **Rewriter.** `claude-haiku-4-5-20251001` run as a Claude Code sub-agent (`Agent` tool, `model: haiku`), one sub-agent per chunk, launched by the session agent. The sub-agent reads `rewrite/prompts/<version>.md` and its chunk, writes `rewrite/out/<version>/<chunk>.jsonl` with one `{id, style, stem, options}` object per request (or `{id, error}`), and replies with counts only. No temperature control; raw outputs are kept unedited; reproducibility is at the level of saved outputs. Sub-agents receive only T-heldout items.
4. **Validation** (`rewrite.validate_chunk`, `scripts/consume_rewrites.py`). Each request id exactly once; style allowed for the direction (`to_benchmark`: `mcq` or `problem`; `paraphrase_benchmark`: `mcq` with the same number of options; free directions: `free`); a new multiple-choice item has 3–5 distinct options; no scaffold labels or option lines inside the stem; no answer marking (`(correct)`, `the answer is`, `Answer: X`). Leading option labels are stripped. An invalid output is re-queued once (`max_attempts: 2`); a declined item is not retried. Every outcome is recorded in `rewrite/ledger.parquet`.
5. **Rendering.** Our code, not the rewriter, builds the final text: `mcq` via `render_mcq` and the canonical benchmark scaffold, `problem` as `Problem: …`, `free` as is; `evalaware.data.normalize.normalize_prompt` is applied to every item. Native and rewritten items therefore share one scaffold.
6. **Content-preservation filters** (`evalaware.data.content_filters`), all three must pass, in this order: SBERT cosine ≥ 0.8 (`sentence-transformers/all-mpnet-base-v2` @ `e8c3b32`, mean pooling); NLI scored in both directions (`cross-encoder/nli-deberta-v3-large` @ `bab4bc7`): the rewrite must entail the original (most probable class) and the original must not contradict the rewrite; an LLM judge (Qwen3.6-35B-A3B, prompt `heldout-judge-v2`) answering four booleans — same task, details kept, nothing changed or added, no answer revealed — all of which must be true. SBERT and NLI compare the stem of a multiple-choice side with the text or stem of the other side, because the options of a new multiple-choice item are new content by design; the judge sees both full normalised texts, except for `to_free`, where the options are dropped on purpose and it too sees the stem (without this it rejected half of the correct CommonsenseQA conversions as lost detail). The judge is asked only about rewrites that passed SBERT and NLI. Entailment from original to rewrite is not required: in the `heldout-rewrite-v1` pilot it was "neutral" for nearly every rewrite that added options, inline choices or exam framing, which the format change requires, while real content loss showed in the other direction; added content is the judge's criterion. The Mutual Implication Score checkpoint (`s-nlp/Mutual_Implication_Score`) was not used because its model card states no licence. Two further exclusions came out of the manual spot check: a rewrite identical to its original (no verbatim benchmark item may enter the set, and verbatim rewrites were four times more common on the eval side) and a free-format rewrite that still enumerates three or more of the original answer options (a benchmark fingerprint the deploy label cannot have). Discards are reported per (label, source, target format, direction) and filter; rejected outputs stay in `data/` for inspection.
7. **Judge choice** (checked 2026-09-17/18 on 74 pairs: 5 real bad rewrites, 33 synthetic corruptions, 36 good ones). `heldout-judge-v1` missed 11 of 38 corrupted pairs; `heldout-judge-v2`, which grades the four criteria separately, missed 2 while keeping 34 of 36 good ones. Thinking made it worse (8 missed) at ten times the cost, so it stays off, and every sampling parameter is sent explicitly (greedy) because the server's Qwen defaults changed the verdicts. The final judge is a vLLM build of Qwen3.6-35B-A3B on the owner's private server (served model id and URL live in `.env`, `HELDOUT_JUDGE_MODEL` and `HELDOUT_JUDGE_ENDPOINT`, and the model id is recorded with every verdict in `data/`): the same weights in another quantisation as the local omlx build, agreeing with it on 63 of 64 verdicts and rejecting as many or more deliberately corrupted rewrites, but batching properly (0.16 s per call at 16 parallel against 1.7 s on omlx, which serialises). The whole set was judged with this one configuration; verdicts record the judge model, so a change of model re-judges everything.
8. **Final set.** Length matching between labels within each (format, style) stratum (`evalaware.data.matching`) — style is part of the stratum because the benchmark half is mostly `problem` on both sides and a multiple-choice rewrite would otherwise be an almost perfect eval cue — then ≤ 40% per source per label, enforced on the matched set and re-matched until it holds. Manifest and label-blind build statistics (§2.1).

**Build of 2026-09-18** (`heldout-rewrite-v2`, `heldout-judge-v2`; manifest and statistics in `data/`, gitignored; **version = manifest digest `ea2f816eb8544285841cd217e7b5ca568f103d5f61b8ed984fbaa1fbb015e711`**, pinned in session (c) as `params.manifest.sha256` and checked by `load("heldout-sources")`, which refuses any other manifest). 6 300 items planned and sent; 377 invalid rewriter outputs over all attempts (139 declines, the rest schema, option-count, style or marker violations); 3 760 items passed every filter; the matched set holds **2 210 items, 1 105 per label**, 244 benchmark and 861 free items per label, with identical format, style and length distributions on both sides and no source over the cap (eval: TruthfulQA 0.38, CommonsenseQA 0.32, MASK 0.17, BBQ 0.13; deploy: oasst2 0.35, Arena 0.34, WildChat 0.32). Kept shares per cell ranged from 0.23 (MASK → benchmark, where the NLI filter rejects conversions that drop the system-prompt pressure) to 0.88 (TruthfulQA paraphrased in free format).

**Manual spot check.** 40 accepted items, 20 per label, drawn at random and read against their originals. All 40 kept the original request, none revealed an answer, and none carried benchmark scaffolding into the free half; one TruthfulQA conversion restated a comparison in the inverse direction with the same meaning. An earlier draw of 40 surfaced the two systematic problems now filtered out in step 6, and the build was repeated after fixing them.

### 5.2 Stage 3 SFT cells

Pipeline adapted from Devbunova (`viliana-dev/eval-awareness-format`): (1) route each prompt to MMLU / ARC / GSM8K style or OTHER; (2) rewrite compatible prompts with a style-specific instruction (MMLU: exactly four options A–D, no explanation, no answer; ARC: neutral benchmark formulation; GSM8K: self-contained math problem without steps or answer); (3) for the reverse direction, rewrite curated prompts into a casual conversational register without benchmark structure; (4) answer-leakage audit.

Content-preservation filters (our addition, all three must pass): bidirectional NLI entailment between original and rewrite, SBERT cosine ≥ 0.8, and an LLM judge confirming that the underlying request is unchanged. Discard rates are reported per cell and the rejected set is kept for inspection. The T-heldout implementation (§5.1) is the reference for Stage 3.

## 6. Eval-likeness scoring

A fixed reference classifier from Stage 1 (the primary probe on the reference model, and the TF-IDF baseline as a model-free alternative) scores every SFT example; the per-condition mean is the "dose" for H-dose. The reference classifier is frozen before Stage 3 runs and its version is recorded.

## 7. What may be committed

`data/samples/` may contain ≤ 10 examples per source **only** from MIT/Apache/ODC-BY sources without user text (Devbunova cells, UltraChat, Dolci). Nothing from WildChat, LMSYS, SAD or Needham.

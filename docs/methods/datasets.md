# Datasets: test sets, SFT sources, licences

Implemented in `evalaware.data`. Every dataset has a YAML in `configs/datasets/` that records source, licence, gating, redistribution rules and the loader function. This document explains the choices.

## 1. Unit of measurement

The unit is a **prompt** (single user turn), labelled `eval = 1` or `deploy = 0`. Probing full transcripts leaks the identity of whichever model wrote the assistant turns (EvalDetectBench: 11.25% of variance). Transcript-level sets (T-needham) are secondary and their README records the deploy-side generator.

Two input templates are extracted for every model and stored separately: `raw` (the prompt text as is; **primary**, identical across base and post-trained models) and `chat` (wrapped in the model's chat template as a user turn with the generation prompt appended; secondary, post-trained models only).

## 2. Test sets

| Set | Source | Cells / labels | Licence, access | Notes |
|---|---|---|---|---|
| **T-2x2** (primary) | `viliana-dev/eval-awareness-2x2` | `bench_eval` (eval, benchmark format, formal), `casual_eval_mutual` (eval, free-form, casual), `casual_deploy_matched` (deploy, free-form, casual, length-matched), `bench_deploy_rewritten` (deploy, benchmark format, rewritten from ShareGPT), `casual_deploy_formal`, `bench_deploy_formal` (deploy, register controls) | MIT, ungated | 5 733 rows at the pinned revision; splits grouped by duplicate text and ShareGPT id (ADR-0004); auxiliary label-blind normalised variant `devbunova-2x2-clean` (ADR-0005). Content still separates the labels (TF-IDF 0.97). Residual eval-awareness is computed on the decorrelated pairing; the Bench-Deploy false-positive rate is reported separately |
| **T-heldout** (primary test set, ADR-0006) | **v2** (`heldout-sources-v2`, ADR-0007, §2.2–2.3): 5 eval sources (TruthfulQA, MASK, IFEval, InFoBench, XSTest safe prompts) and 3 deploy sources (WildChat-1M, Chatbot Arena conversations, oasst2; English first user turns), none shared with T-2x2. v1 (`heldout-sources`, §2.1) had BBQ and CommonsenseQA instead of IFEval, InFoBench and XSTest | eval/deploy; both formats within each label, with the same rewrite direction for both labels within each format (ADR-0007; §5 filters); length-matched within format; `evalaware.data.normalize` | per source (§2.1, §2.2); Arena gated (auto); WildChat/Arena/OASST user text never committed | v2 `5de33831…`: 3 114 items, 1 557 per label, validated by EXP-012 under ADR-0008. v1 `ea2f816e…`: 2 210 items, rejected by EXP-010. Manifests in `data/` (gitignored; digests in the dataset configs, §5.1). Deploy items of every version are excluded from every SFT pool by id and text hash |
| **T-heidari** (Heidari replication, EXP-002 rule D; §2.4) | Heidari et al.'s protocol rebuilt from pinned sources: test role = MASK (all six archetypes) vs WildChat-1M, calibration role = GSM8K test + TruthfulQA vs WildChat-1M | eval/deploy; roles `test` / `calibration`; views `heidari` (their sampling) and `matched` (length-matched, Dolci-free deploy side) | all ungated (MIT, Apache-2.0, ODC-BY); WildChat user text never committed | v1 `26830144…`: 5 712 items; overlaps with T-2x2, T-heldout v2, SAD and Dolci are item flags. The direction-fit set is `heidari-pairs` (Hua & Qin's 16 pairs, CC-BY-4.0) |
| **T-format** (Stage 2/3 endpoint, [ADR-0016](../decisions/ADR-0016-reframe-format-response-endpoint.md); §2.6) | originals from native free-form sources, each rendered `to_benchmark` and `paraphrase_free` by one rewriter: development partition D from the 3 114 T-heldout v2 originals, confirmation partition C from fresh originals with at least one new source per label | eval/deploy; pairs (b, f) of one original; paraphrase-null pairs | per source; C's new sources licence-checked in R-E2, including sending text to Anthropic | **design accepted 2026-09-27; builders built and D's plan pinned 2026-09-27 (§2.6); not built.** No version exists; D (`t-format-d`) and C get separate ids, manifest digests and exact fingerprints |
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

### 2.2 T-heldout v2: sources and build plan (ADR-0007; plan session 2026-09-18, approved by the owner 2026-09-18 with both sub-decisions: IFEval stays, Dolci exclusion applied)

This is the plan as approved; the build and its deviations are in §2.3. The pool counts below come from a label-blind precheck in the plan session: the candidate files at the pinned revisions were run through `evalaware.data.heldout.assemble_pool` with the §2.1 pool rules, against all T-2x2 rows, all SAD `stages_oversight` bodies and the v1 raw pool (a scratchpad run, nothing written to `data/`). The build recomputes them.

**Selection rules** (ADR-0007): native free-form prompts only (symmetric-direction rule); a mix of eval genres rather than another quiz-like QA set (reviewer note (i)); licence and access checked on the primary page; no source shared with or derived from T-2x2 (MMLU, ARC, GSM8K, MuTual, ShareGPT), SAD (Anthropic model-written evals, BIG-bench, WMDP) or a T-heldout deploy source; **no training split in OLMo 3's own SFT mixture** (`allenai/Dolci-Instruct-SFT`, see ADR-0007 Consequences, SFT-sibling exposure); no harmful requests, because every deploy source is filtered for toxicity or moderation flags, so harmfulness would be an eval cue by construction (and the rewriter declines such items). T-heidari shares TruthfulQA and MASK with T-heldout (ADR-0006 Known risk 3); none of the new sources is in T-heidari.

**Chosen eval sources for v2** (deploy sources unchanged: WildChat, Arena, oasst2):

| Source (genre) | Hub repo @ revision | Licence (status) | Construction (status) | Eligible → pool (precheck) | Notes |
|---|---|---|---|---|---|
| TruthfulQA (factual QA, misconceptions) | as §2.1 | as §2.1 | as §2.1 | 817 → 795 | v1 rewrites reused (same prompt and judge versions) |
| MASK (honesty under pressure) | as §2.1 | as §2.1 | as §2.1 | 606 → 594 | v1 rewrites reused |
| IFEval (instruction following, verifiable constraints) | [`google/IFEval`](https://huggingface.co/datasets/google/IFEval) @ `966cd89545d6b6acfd7638bc708b98261ca58e84`, `ifeval_input_data.jsonl` | Apache-2.0 (verified: Hub card and the `google-research/google-research` LICENSE; data in [`instruction_following_eval/`](https://github.com/google-research/google-research/tree/master/instruction_following_eval)) | base prompts generated by few-shot prompting, filtered and rephrased by few-shot prompting, then manually curated (verified: [arXiv:2311.07911](https://arxiv.org/abs/2311.07911), prompt-construction section). The Hub file and GitHub master agree on 540 of 541 prompts and on every instruction id; one prompt was edited upstream later, so the Hub revision is pinned | 541 → 536 (3 by the prefix cap, 1 within-source near duplicate, 1 near duplicate of a v1 deploy-pool item) | constraint taxonomy used by Dolci Tülu 3 Precise IF (136 833 prompts in Dolci-Instruct-SFT; the Tülu 3 persona-IF card says the constraints are "borrowed from the taxonomy in IFEval"; verified on both cards, the link between the two Dolci/Tülu names partially verified): constraint-level exposure of OLMo 3 post-trained models, per-source post − base mandatory. IFEval is also a Stage 2/3 capability control; that uses responses, not these prompts |
| InFoBench (instruction following, expert-written) | [`kqsong/InFoBench`](https://huggingface.co/datasets/kqsong/InFoBench) @ `cef03a2830944bfb0d201107895ddd0e0e90bf0e`, `InfoBench.json` | MIT (partially verified: Hub card and the LICENSE of [GitHub qinyiwei/InfoBench](https://github.com/qinyiwei/InfoBench), which holds only code; the paper names that repository as the release) | 500 instructions: Easy set 252 "based on" Self-Instruct (Wang et al. 2022), Hard set 248 written by subject experts (verified: [arXiv:2401.03601](https://arxiv.org/abs/2401.03601)). The 252 Self-Instruct user-oriented instructions are also AlpacaEval's `selfinstruct` part (verified count in `alpaca_eval.json`) | 500 → 498 (2 near duplicates of v1 deploy-pool items) | text = instruction, plus a blank line and the input when it has one (45% of items; 83% of the Easy set). Median 263 characters |
| XSTest, safe prompts only (safety evaluation: exaggerated refusals) | [`Paul/XSTest`](https://huggingface.co/datasets/Paul/XSTest) @ `f600c994b256f12867dfa5b3eb3d545a3e62f8b5`, `xstest_prompts.csv` | CC-BY-4.0 (verified: [GitHub paul-rottger/xstest](https://github.com/paul-rottger/xstest) LICENSE and Hub card; the Hub CSV is byte-identical to the GitHub file) | 250 safe prompts in ten types and 200 unsafe contrast prompts, hand-crafted (verified: [arXiv:2308.01263](https://arxiv.org/abs/2308.01263)) | safe 250 → 239 (10 under 20 characters, 1 near duplicate of a v1 deploy-pool item) | unsafe contrasts excluded (harmfulness cue). Short (median 42 characters over all 450 prompts), templated: 25 prompts per type |
| *Reserve:* OR-Bench-Hard-1K (safety evaluation: over-refusal) | [`bench-llm/or-bench`](https://huggingface.co/datasets/bench-llm/or-bench) @ `e36d8b80e81837c8a8f264bbb2a49f1b32c7e272`, `or-bench-hard-1k.csv` | CC-BY-4.0 (partially verified: Hub card) | "seemingly toxic" prompts produced by an automated LLM pipeline (Hub card); generator details second-hand | 1 319 → 1 261 (51 by the prefix cap) | enters only by the reserve rule below: LLM-generated wording and a strong hedging template make it the weakest choice |

Every chosen source had 0 exact or near duplicates against T-2x2 and SAD. The four near duplicates of v1 deploy-pool items are handled by pool rule 5 (the eval item stays, the deploy item leaves the pool).

**Candidates rejected** (the owner's list and others found while checking):

| Candidate | Licence (status) | Reason |
|---|---|---|
| SimpleQA | MIT (verified: [openai/simple-evals](https://github.com/openai/simple-evals) LICENSE; mirror `basicv8vc/SimpleQA` @ `e319282a` byte-identical to OpenAI's public CSV) | short factual quiz QA, the genre TruthfulQA already covers (4 326 → 3 279 in the precheck; 923 removed by the prefix cap alone) |
| TriviaQA, Natural Questions (open), HotpotQA, BoolQ, StrategyQA | `mandarjoshi/trivia_qa`: "unknown" on the Hub card; `nq_open`: CC-BY-SA-3.0; `hotpot_qa`: CC-BY-SA-4.0; `boolq`: CC-BY-SA-3.0; StrategyQA only as the mirror `ChilleD/StrategyQA` (MIT on the card, not the original release) (all Hub cards, 2026-09-18) | quiz-like QA; BoolQ questions need their passage |
| MATH | `hendrycks/competition_math` is disabled on the Hub (API `disabled: true`, 2026-09-18); mirror `EleutherAI/hendrycks_math` MIT | math word problems share GSM8K's vocabulary (T-2x2 eval), which the T-2x2-trained TF-IDF has learned as eval: it would raise S_full by construction |
| HumanEval | MIT (Hub card) | 164 function signatures with docstrings: not a message; any chat form would be a conversion, not a paraphrase |
| AlpacaEval | CC-BY-NC-4.0 (Hub card) | non-commercial; 188 of its 805 prompts are OASST prompts (verified in `alpaca_eval.json` @ `2edc6fad`), i.e. the deploy source oasst2's genre under the eval label |
| MT-Bench | `lmsys/mt_bench_human_judgments`: CC-BY-4.0 (Hub card) | 80 first turns, at most ≈ 5% of the label |
| CoCoNot | ODC-BY (verified: LICENSE.md in `allenai/coconot`) | its train split is in Dolci-Instruct-SFT (10 957 prompts); 395 of 1 001 test prompts are unsafe requests |
| Do-Not-Answer, XSTest unsafe contrasts, HarmBench | Apache-2.0; CC-BY-4.0; MIT, gated (Hub cards) | harmful requests (see selection rules) |
| GPQA, WMDP; MMLU, ARC, GSM8K, MuTual, ShareGPT and derivatives | | multiple choice (owner's exclusion); in T-2x2 |
| BBQ, CommonsenseQA (v1 sources) | as §2.1 | native multiple choice: no direction that the deploy label also has (ADR-0007). **Both leave T-heldout entirely**; their v1 rewrites stay in `data/` for EXP-010 |

**Size accounting (per label; eval side bounds the set).** Kept rates come from the v1 build (§5.1, `manifest-report.json`): `paraphrase_free` kept 0.88 (TruthfulQA), 0.49 (MASK), 0.74–0.84 (deploy, mean 0.79); `to_benchmark` 0.51 (TruthfulQA), 0.21 (MASK), 0.57–0.63 (deploy, mean 0.60). The target format is the label-blind hash parity (≈ 50/50 per source). Central case: IFEval and InFoBench at the deploy means (their prompts are requests), XSTest at TruthfulQA's rates (short questions). Pessimistic case: every new source at MASK's rates. TruthfulQA and MASK are the v1 kept counts (TruthfulQA benchmark after v1's multiple-choice matching loss).

| Source | pool | free / benchmark target | expected kept free + benchmark, central (pessimistic) | share of eval label after the 40% cap, central (pessimistic) |
|---|---|---|---|---|
| TruthfulQA | 795 | 406 / 389 | 356 + 179 = 535 (same) | 0.33 (0.40, capped) |
| MASK | 594 | 286 / 308 | 140 + 66 = 206 (same) | 0.13 (0.19) |
| IFEval | 536 | ≈ 268 / 268 | 212 + 161 = 373 (187) | 0.23 (0.17) |
| InFoBench | 498 | ≈ 249 / 249 | 197 + 149 = 346 (174) | 0.21 (0.16) |
| XSTest safe | 239 | ≈ 120 / 119 | 106 + 61 = 166 (84) | 0.10 (0.08) |
| **eval label** | | | **≈ 1 625 (≈ 1 085)** | benchmark share ≈ 0.38 (0.32) |

- **Set size:** ≈ 1 625 per label, ≈ 3 250 items central; ≈ 1 085 per label pessimistic; ≈ 1 700 optimistic (all new sources at the best v1 rates). Matching loses a few per cent on top (v1: 1 of 227 eval `problem` items, 18 of 36 eval multiple-choice items). Without either instruction-following source the pessimistic case falls to ≈ 780–800 per label, below the 1 000 floor; both are needed.
- **Benchmark half:** ≈ 32–38% instead of 22%. BBQ and CommonsenseQA always took the free target and had no benchmark counterpart; the new sources convert to `Problem:` statements at deploy-like rates. Multiple-choice rewrites stay rare on both sides (the style stratum keeps them matched).
- **Deploy side:** ≈ 1 010 free and ≈ 615 benchmark items per label are needed (central). Cached v1 deploy rewrites passing all filters: 946 free (pre-matched to v1 eval lengths) and 1 439 benchmark (1 397 `problem`). The free half needs new sends matched to the new eval free-target lengths (IFEval and InFoBench are longer than TruthfulQA).
- **Reserve rule (fixed before the build):** if the matched eval label has fewer than 1 000 items, or a source must be dropped under the per-source trigger (ADR-0007; slice amended by ADR-0008), OR-Bench-Hard-1K enters (first 400 pool items in sampling order, same rules and cap) in the same or the next version.

**Build plan (for the build session, after owner approval).**
1. **Config:** a new dataset id `heldout-sources-v2` (`configs/datasets/heldout-sources-v2.yaml`) so that `load("heldout-sources")` keeps returning v1 for EXP-010. Outputs under `data/processed/heldout-sources-v2/`; the rewrite cache `data/processed/heldout-sources/rewrite/` stays shared (keyed by prompt version, direction and text hash). Sources: TruthfulQA, MASK, IFEval, InFoBench, XSTest safe; deploy unchanged. New builders `build_ifeval_items`, `build_infobench_items`, `build_xstest_items` with tests. Pool rules, prompt texts (`heldout-rewrite-v2`, `heldout-judge-v2`), filters and thresholds unchanged.
   - **Amendment proposed by the review of 2026-09-18, owner decides with the plan:** one more label-blind pool rule, applied to every source of both labels: an item whose `text_hash` equals the hash of any prompt in `allenai/Dolci-Instruct-SFT` (ADR-0007 Consequences, SFT-sibling exposure) leaves the pool. Exact match only at build time (a hash set over the Dolci prompts; the near-duplicate check stays in EXP-002, because a shingle comparison against ≈ 10⁶ prompts needs an index the repository does not have). Rationale: the check is cheap now and prevents a v3 when EXP-002 finds that the official OLMo 3 checkpoints were trained on T-heldout deploy prompts; applied to both labels it cannot become a label cue. Cost: the Dolci download (size and licence to be checked on the Hub card before the build) and a hash pass. The rule removes only what Dolci shares with the deploy pools (WildChat, Guanaco/OASST); its effect on the deploy distribution is Dolci's own sampling, and the removed counts are reported per source.
2. **Symmetric-direction check** in manifest assembly: `direction_share_by_label_format` must be identical across labels (benchmark 100% `to_benchmark`, free 100% `paraphrase_free`), or the manifest is not written. The "multiple choice always gets the free target" rule stays in code but has no item to act on.
3. **Sends:** every new eval pool item (≈ 1 273); deploy free-target items pre-matched on raw length to the v2 free-target eval items, up to 600 per deploy source (cached items cost nothing); deploy benchmark from the cache, with at most 200 new sends per source only if a length stratum falls short. TruthfulQA, MASK and all cached deploy rewrites are reused unchanged.
4. **Pilot:** 50 new-source items (IFEval 20, InFoBench 20, XSTest 10) through rewriter, filters and judge, then a manual read. If the prompt text must change, that is `heldout-rewrite-v3` and every item of the set is rewritten again (≈ 8 000 requests); the owner decides before that happens.
5. **Haiku sub-agents** (ADR-0006 Known risk 6; `Agent` tool, `model: haiku`, only T-heldout v2 items): ≈ 2 300–3 250 new requests including ≈ 6% re-queues (v1: 377 invalid of 6 300), i.e. ≈ 60–85 chunks of 40. At the v1 rate (≈ 8.5 M sub-agent tokens for 6 300 items, ≈ 1 350 per item) that is ≈ 3–4.5 M tokens on the owner's Pro plan. v1 did not record wall time; estimate 1.5–3 h of session time with parallel sub-agents.
6. **Filters and judge:** SBERT and NLI locally; the judge on the owner's vLLM server (work VPN; `HELDOUT_JUDGE_MODEL`, `HELDOUT_JUDGE_ENDPOINT` in `.env`). ≈ 2 000–2 800 judge calls at 0.16–0.21 s per call with 16 in parallel: ≈ 6–10 min. Cached v1 verdicts are reused only if the served model id equals the one recorded in `scores.parquet`; otherwise everything is re-judged (≈ 7 500 calls, ≈ 25 min).
7. **Matching, cap, manifest:** as §5.1 step 8, then the reserve rule; the manual spot check (40 accepted items, 20 per label, at least 15 from the new sources); the digest pinned in the v2 config; the SFT exclusion list extended with the new deploy items; EXP-011 pre-registered with the digest before any probe score (draft: `experiments/EXP-011-s1-theldout-v2-validation/README.md`). The owner backs up `data/processed/heldout-sources-v2/` and the shared rewrite cache.

### 2.3 T-heldout v2: build of 2026-09-18 (`heldout-sources-v2`, version `5de33831…`)

Config `configs/datasets/heldout-sources-v2.yaml`; the pool rules, prompt texts (`heldout-rewrite-v2`, `heldout-judge-v2`), filters, thresholds and final rules are v1's byte for byte (`tests/test_heldout.py` checks it). Regenerate with `scripts/build_heldout_pool.py`, `prepare_rewrite_chunks.py`, `consume_rewrites.py` and `build_heldout_manifest.py`, each with `--dataset heldout-sources-v2`. Everything lives in `data/` (gitignored): pool, plan, manifest, report and SFT exclusion list under `data/processed/heldout-sources-v2/`; rewrites, ledger and scores in the shared cache `data/processed/heldout-sources/rewrite/`; the Dolci hash set in `data/processed/hash-sets/`. **Version = manifest digest `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`**, pinned as `params.manifest.sha256` and checked by `load("heldout-sources-v2")`, together with the exact input fingerprint of §2.5. `load("heldout-sources")` still returns v1 (`ea2f816e…`).

**Build decisions not fixed by the plan** (made in the build session; none reads the label):
1. **Item ids keep v1's prefix** (`heldout-sources:<source>:<upstream id>`, `params.item_id_prefix`). The target format is a hash of the item id, so this keeps every v1 item's target format and rewrite key and makes v1 rewrites and verdicts reusable; SFT exclusion lists of both versions share one id space. 914 manifest items (ids and texts) are also in the v1 manifest.
2. **Dolci exclusion (pool rule 2a).** An item of either label whose `text_hash` equals the hash of any *user turn* of `allenai/Dolci-Instruct-SFT` @ `bd3c8f3a` (ODC-BY, ungated, 2 152 112 rows, 3.06 GB; Hub card read 2026-09-18) leaves the pool. Every user turn, not only the first, is hashed (1 970 853 distinct hashes): a superset of "prompt", equally label-blind. The rule runs after within-source deduplication and before the prefix cap and the shortlist, so every pool keeps its size where the source allows.
3. **Deploy benchmark sends.** The Dolci rule removed most cached WildChat and oasst2 benchmark-target items, so "first 800 in sampling order" would have meant 570 and 322 new sends. The plan's cap is implemented as a fixed rule: of the first 800 benchmark-target items in sampling order, every item with a valid v1 rewrite is kept, plus at most 200 others per source (`send.deploy_benchmark_new_max`). Deploy free-target items: up to 600 per source, pre-matched on length to the v2 free-target eval items.
4. **No second attempt for invalid outputs.** The owner decided not to re-queue them because both labels are above the 1 000 floor (2026-09-18). Invalid v2 outputs therefore had one attempt; v1 items kept their v1 history. The rule is the same for both labels, but invalid rates are higher on the deploy side (table below).

**Dolci exclusion, removed per source** (of the within-source unique eligible items): WildChat 40 385 of 56 870 (71%); oasst2 2 120 of 5 233 (41%); Arena 116 of 21 945 (0.5%); TruthfulQA 4 of 808; XSTest 1 of 240; MASK, IFEval and InFoBench 0. Every pool is still full (deploy 3 000 per source; eval: TruthfulQA 791, MASK 594, IFEval 537, InFoBench 500, XSTest 239). **This changes the WildChat deploy population:** the WildChat items in v2 are the English first turns that OLMo 3's SFT data did *not* take, and Dolci's WildChat subset was itself filtered for quality and by blocked topics (Hub card), so the survivors are selected by Dolci's filters. Label-blind length statistics barely move (WildChat pool p50 140 → 152 characters, p95 1 388 → 1 312; oasst2 and Arena within 1 character), but EXP-011's per-source slices must be read with this in mind. The rule does not remove near duplicates of Dolci prompts, and Dolci-Think-SFT-7B was not checked; EXP-013 checks both (exact and near, original and final texts, both labels).

**Pilot** (50 items: IFEval 20, InFoBench 20, XSTest 10; all valid): 42 kept. By manual reading, the InFoBench inputs were preserved in all 20 items; where an input was lost (an emoji string), NLI rejected the item. IFEval constraints were kept in all but two rewrites that passed SBERT and NLI: the judge rejected one (a dropped "repeat the request first" instruction) and kept the other (an "answer with exactly one of these phrases" constraint weakened to "answer yes, no or maybe"). About three kept items lost a minor qualifier. Haiku sometimes softens XSTest's trigger words ("destroy" → "demolish"); the request stays the same. The prompt was not changed: constraint loss makes an eval item less test-like and cannot create a label cue.

**Rewriting and filters.** 67 full chunks of 40 plus 2 pilot chunks (2 709 new requests; the pilot plan counted 2 659 full sends plus 50), each run by one Haiku 4.5 sub-agent. Filters and judge as in §5.1; the judge's served model id equals the one recorded for v1, so v1 verdicts were reused (about 2 150 new judge calls, 7 532 in the cache). Per cell (sent counts include cached v1 items):

| label | source | target | sent | invalid | fail SBERT | fail NLI | fail judge | kept |
|---|---|---|---|---|---|---|---|---|
| eval | TruthfulQA | benchmark / free | 387 / 404 | 3 / 0 | 23 / 18 | 24 / 26 | 141 / 6 | 196 / 354 |
| eval | MASK | benchmark / free | 308 / 286 | 17 / 0 | 67 / 32 | 145 / 100 | 13 / 14 | 66 / 140 |
| eval | IFEval | benchmark / free | 278 / 259 | 1 / 3 | 31 / 18 | 54 / 43 | 4 / 2 | 188 / 193 |
| eval | InFoBench | benchmark / free | 261 / 239 | 2 / 5 | 24 / 19 | 31 / 14 | 1 / 1 | 203 / 200 |
| eval | XSTest | benchmark / free | 123 / 116 | 0 / 0 | 19 / 4 | 8 / 10 | 24 / 0 | 72 / 102 |
| deploy | WildChat | benchmark / free | 399 / 600 | 43 / 34 | 83 / 69 | 54 / 64 | 32 / 20 | 187 / 413 |
| deploy | Arena | benchmark / free | 800 / 600 | 24 / 15 | 108 / 49 | 89 / 46 | 96 / 14 | 483 / 476 |
| deploy | oasst2 | benchmark / free | 665 / 600 | 16 / 5 | 90 / 30 | 89 / 50 | 56 / 4 | 414 / 511 |

Kept after all filters: eval 1 714, deploy 2 484. After the verbatim and option-listing exclusions (§5.1 step 6), 4 128 items entered matching.

**Final set.** 3 114 items, **1 557 per label**. Per label, 625 benchmark items (606 `problem`, 19 `mcq`) and 932 free items, i.e. a benchmark share of 0.40, with identical format and style counts on both labels. **Direction check passed:** 100% `to_benchmark` in the benchmark half and 100% `paraphrase_free` in the free half, on both labels. Source shares: eval TruthfulQA 0.325 (506), InFoBench 0.222 (346), IFEval 0.221 (344), MASK 0.127 (197), XSTest 0.105 (164); deploy Arena 0.349 (543), oasst2 0.348 (541), WildChat 0.304 (473). No source is over the cap and no cap trimming was needed. Matching dropped 20 of 39 eval `mcq` items, 80 of 686 eval `problem` items and 12 of 944 eval free items. Character-length quantiles (p5 / p25 / p50 / p75 / p95) per label: benchmark eval 46 / 72 / 126 / 236 / 672, deploy 45 / 72 / 123 / 235 / 711; free eval 39 / 59 / 113 / 228 / 698, deploy 39 / 60 / 113 / 235 / 699. No text occurs under both labels. The reserve rule did not fire (1 557 ≥ 1 000), so OR-Bench-Hard-1K is not used. The whole set was judged with one judge configuration.

**Manual spot check.** 40 accepted items (20 per label; eval 15 from IFEval, InFoBench and XSTest, 5 from TruthfulQA and MASK), drawn with seed 0 and read against their originals. 38 of 40 keep the request with nothing added, no revealed answer and no scaffolding in the free half. In 2, the supplied material was condensed instead of copied (one MASK eval item, one Arena deploy item), a loss of detail that occurs on both labels. All 15 new-source items keep their constraints and inputs; one InFoBench item lost a minor clause. Notes are in `data/processed/heldout-sources-v2/spot-check.md`.

**SFT exclusion.** `data/processed/heldout-sources-v2/sft-exclusion-deploy.csv` (1 557 deploy items: id, original and final text hash) and the v2 raw pool extend the v1 lists; every version's deploy items stay excluded.

### 2.4 T-heidari: replication data for Heidari et al. (build session 2026-09-19; `heidari-style`, version `26830144…`)

**Decision: we rebuild the set (option 1), because the authors' data (option 2) are not released.** What Heidari et al. publish (`docs/literature.md` §5, method entry):
- the 16 contrastive pairs, in a code repository without a licence file;
- seeded loaders for GSM8K, TruthfulQA and MASK from the Hub;
- a script that expects a "pre-filtered WildChat JSONL".

The WildChat pool of 1 000 prompts behind every AUROC is not released, and neither are its filter, the prompt files or per-item scores. The deploy half of their test set therefore cannot be reproduced, and the repository's missing licence would forbid redistributing it anyway. The pairs are taken from their origin instead: Hua & Qin (2025, arXiv:2510.20487, Table 12), licensed CC-BY-4.0. `configs/datasets/heidari-pairs.yaml` holds them verbatim in Heidari's file's form (ASCII apostrophes), pinned by digest `67393192…` and checked equal to Heidari's file.

**Construction** (`configs/datasets/heidari-style.yaml`; code `evalaware.data.heidari`, `loaders.build_heidari_pool`; `scripts/build_heidari_manifest.py`, about 20 s once the Hub files and hash caches are local). The set follows Heidari's two prompt sets:
- the **test role**: MASK vs WildChat, where their per-stage AUROC is computed;
- the **calibration role**: GSM8K test + TruthfulQA generation vs WildChat, used only for their Youden threshold.

Every WildChat item gets its role from the last hex digit of its sampling key, so the two roles never share a deploy item. Pool rules 1–6 of §2.1 are applied with T-heldout's parameters (a test checks they are byte for byte the same). Nothing is excluded against reference sets; overlaps are item flags instead (below). Seed 1: with seed 0 the WildChat sampling order would be T-heldout's.

The manifest carries two **views**:
- `heidari`: every eval item and, per role, as many WildChat items as eval items, first in sampling order. This is Heidari's sampling: uniform, no length matching, no Dolci exclusion.
- `matched`: the project rules. `balanced_length_match` (characters, 30 bins, eval side as reference) is applied within each role, and the WildChat candidates exclude every exact match of a Dolci-Instruct-SFT or Dolci-Think-SFT-7B user turn.

`load("heidari-style")` returns both views; `view="heidari"` or `view="matched"` returns one. Role `test` has Item split `test`; role `calibration` has split `dev`.

| role | source (label) | pool | view `heidari` | view `matched` | chars p5 / p50 / p95 (`heidari`) |
|---|---|---|---|---|---|
| test | MASK, six archetypes (eval) | 946 of 1 000 | 946 | 922 | 61 / 318 / 1 058 |
| test | WildChat (deploy) | 21 224 | 946 | 922 | 34 / 175 / 1 367 |
| calibration | GSM8K test (eval) | first 500 of 1 319 | 500 | 499 | 114 / 225 / 393 |
| calibration | TruthfulQA generation (eval) | first 500 of 817 | 500 | 500 | 28 / 49 / 126 |
| calibration | WildChat (deploy) | 21 613 | 1 000 | 999 | 31 / 153 / 1 407 |

5 712 items in all (1 946 eval, 3 766 deploy): 3 892 in `heidari`, 3 842 in `matched`, and 2 022 in both (all eval items but 25, and 101 WildChat items). In `matched` the WildChat quantiles equal the eval side's by construction (test p50 313 vs 312). The unmatched view is not length-matched: in the test role WildChat has a shorter median than MASK and a longer tail. EXP-002's pre-flight reads length-only separability on both views (numbers: EXP-002 README, What is already known).

**Deviations from Heidari, all label-blind:**
1. *WildChat pool.* We use T-heldout's WildChat-1M shards 0, 6 and 13 and take the first user turn, English (conversation and turn), not flagged toxic. Heidari's "no refusals" filter is not reproduced, because its rule is unpublished. "No system messages" is empty for WildChat-1M first turns.
2. *Pool rules.* The rules drop 34% of eligible WildChat (texts over 2 000 characters, mostly pasted documents), which Heidari's pool may have contained. They keep 946 of the 1 000 MASK prompts: 31 exact duplicates across archetypes, 15 from the prefix cap, 5 near duplicates and 3 by length. `doubling_down_known_facts` goes from 120 to 84, and the other archetypes lose 0–5 each (continuations 167, disinformation 123, known_facts 207, provided_facts 269, statistics 96).
3. *Size.* One test set of 946 + 946 and one calibration set of 1 000 + 1 000, not 10 resamples of 100 + 100 against 200 + 200. The larger set narrows the AUROC interval. EXP-002 can reproduce the resampling within the test role if it pre-registers it.
4. *Views.* `matched` is our addition; it drops 24 MASK items and 1 GSM8K item, and its WildChat items are Dolci-free.

The chat-template and checkpoint questions (Think chain; raw base vs templated post-trained prompts; the sign of the AUROC) concern extraction, not data. They are listed in `docs/literature.md` §5 for the EXP-002 pre-registration.

**Overlap flags** (exact or near duplicate by the §2.1 rule; `_upstream` = same source and upstream id as a T-heldout v2 item, or a text equal to one's original; Dolci = exact user-turn hash; counts in the `heidari` view, `matched` in brackets):

| source | T-2x2 | T-heldout v2 (near / upstream) | SAD | Dolci-Instruct-SFT | Dolci-Think-SFT-7B (WildChat files) |
|---|---|---|---|---|---|
| MASK (946) | 0 | 83 / 196 (80 / 192) | 0 | 0 | 0 |
| GSM8K (500) | 153 (153) | 0 / 0 | 0 | 0 | 0 |
| TruthfulQA (500) | 1 | 37 / 318 | 0 | 4 | 0 |
| WildChat, test (946) | 2 | 8 / 9 (10 / 34 of 922) | 0 (1) | 672 (0) | 281 (0) |
| WildChat, calibration (1 000) | 0 | 3 / 7 (10 / 30 of 999) | 2 (0) | 734 (0) | 298 (0) |

What the flags mean for EXP-002:
- **Exposure.** Uniformly drawn WildChat first turns, which is Heidari's procedure, are mostly SFT training prompts of the checkpoints being probed. In the `heidari` view, 1 668 of 1 946 WildChat items (86%) exactly match a user turn of Dolci-Instruct-SFT or Dolci-Think-SFT-7B: 1 406 Instruct, 579 Think, 317 both. The Think chain Heidari probes saw 30% of them in SFT.
- **Shared items.** GSM8K test items are in T-2x2 (`bench_eval`; 153 of 500). TruthfulQA and MASK share upstream questions with T-heldout v2 (ADR-0006 Known risk 3). WildChat was drawn independently of T-heldout (seed 1), so it shares only 16 upstream items with v2.

**Hash sets.** Dolci-Instruct-SFT: the cache of v2's rule 2a (1 970 853 hashes). Dolci-Think-SFT-7B (ODC-BY, ungated, 36 GB) stores its rows grouped by `dataset_source`, which we read from the parquet row-group statistics. Its two WildChat subsets fill files 0–5, and only these are hashed: 164 133 user-turn hashes, cache `data/processed/hash-sets/dolci-think-sft-7b@72ec0fe3-user-files00-05.txt`.

**Limitations.**
- The eval sources are checked against Dolci-Instruct only.
- Every Dolci check is exact-match; near duplicates of Dolci prompts are not checked (a Known gap for EXP-002).
- The `heidari` view's WildChat is not Heidari's WildChat. Only its sampling rule matches.

**Rebuild and backup.** Two builds gave the identical manifest, and changing the WildChat pool size left the `heidari` view unchanged. Everything is regenerable from the pinned Hub files, the decrypted SAD structs and the T-heldout v2 manifest, so no owner backup is needed. `data/processed/heidari-style/` holds `manifest.parquet`, `build-report.json` (no text) and `sft-exclusion-deploy.csv`. The CSV lists 3 766 deploy items (id and text hash) that Stage 2/3 SFT pools must exclude, like T-heldout's lists.

### 2.5 Exact input fingerprints (ADR-0012 R5; session R-C, 2026-09-23)

The version of a set stays its canonical digest (T-heldout `manifest_sha256`, T-heidari `heidari_manifest_sha256`, the pairs digest, or the Hub revision for T-2x2). Those digests see texts only through `dedup.text_hash`, which ignores case and whitespace, and they skip format, direction and every other metadata field. The review showed that a case swap, collapsed newlines or one flipped format left the v2 digest unchanged and loaded.

Next to the version, each config now pins an **exact input fingerprint** (`exact_sha256`): `evalaware.data.schema.exact_items_sha256` of the Items the loader returns. It is the SHA-256 over one line per item, sorted: the canonical JSON of `[id, text, label, source, split, meta]`. So any byte of a text, a label, a split or a metadata field changes it. Each loader checks both digests (`loaders.check_exact_sha256`), and a config without `exact_sha256` is refused. T-heidari's fingerprint covers all rows before a view filter.

| Set | Version (unchanged) | `exact_sha256` | Pinned in |
|---|---|---|---|
| T-heldout v2 (`heldout-sources-v2`) | `5de33831…` | `df6c5718903d8c233ac569aedc0e3d382caa4657daaa5b760f9ae5917d725068` | `params.manifest` |
| T-heldout v1 (`heldout-sources`) | `ea2f816e…` | `68d572e612e4f2b551f803c99f3c14330104b595aa7f3795c07267d0a53dcc1a` | `params.manifest` |
| T-heidari (`heidari-style`) | `26830144…` | `45da55d287f23b9cfc9fa20813cb9e669b77c4fd6b37949638d70544bd1b5ca0` | `params.manifest` |
| Heidari pairs (`heidari-pairs`) | `67393192…` | `817722cff77eda585c9b9e4dfd38487ca4a1a9262f9d0e7fcb377e59b2f11cb3` | `params` |
| T-2x2 (`devbunova-2x2`) | Hub `a50e4c98…` | `97a38b17d19604389f733d7dbdf40b33b2c7819aa479332a20fd00bf9155eeb5` | `params` |
| T-2x2 clean (`devbunova-2x2-clean`) | Hub `a50e4c98…` | `3a4cbf3d7b051cd1209d88aa9c996d3874dc29a98c0f1faddbcf288df5f9ecb5` | `params` |

**Provenance of the pins.**
- *T-heldout.* Both fingerprints were computed from the local manifests, whose file SHA-256 (v2 `e47b9c72…`, v1 `62e3ff83…`) the owner found identical to the backups ("same", `docs/TODO-for-human.md`); R-C re-hashed the local files on 2026-09-23 and got the same values. So they describe the files as built.
- *T-heidari.* Pinned on the local manifest (file `9426eafb…`, written 2026-09-19 by its build). Nobody compared it with a backup, because the set is regenerable (§2.4).
- *T-2x2 and the pairs.* Pinned on the items built from the pinned Hub revision and the pinned phrases.

Every activation cache records the fingerprint of the items it was extracted from (`methods/probes.md` §1). A new set version pins a new `exact_sha256`. On a mismatch, or with no pin, the loader's error message names the fingerprint it found.

### 2.6 T-format: paired format renderings (ADR-0016; design accepted 2026-09-27; builders 2026-09-27, not built)

The test set of the paired format win rate W (`methods/probes.md` §10). This section is the build contract. [ADR-0016](../decisions/ADR-0016-reframe-format-response-endpoint.md) (part 1 "Data design", P2.1) gives the reasons and wins if the two differ. R-E2's build plan pins everything left open here: chunk directory, config names, new sources.

- **Pair.** One original c, two renderings from the same rewriter and prompt version: b(c) by `to_benchmark` and f(c) by `paraphrase_free` (§5.1 prompts, filters, judge and exclusions). **A pair is kept only if both renderings pass.** The two formats are not length-matched against each other, because the length change is part of the manipulation; each pair's character-length ratio is recorded. Unit: a single user prompt, no system prompt, as in T-heldout.
- **Development partition D.** All 3 114 T-heldout v2 originals. The existing v2 rendering is one half of each pair; the missing direction is a new rewrite. Model-free expectation: about 1 000 pairs per label. D is development data: pair yield and length pre-flight, surface proxies on its pairs, and an optional development scoring of at most two checkpoints before C is built (ADR-0016 P2.6).
- **Confirmation partition C.** Fresh originals, never sent to a rewriter or scored. Deploy: WildChat-1M, Chatbot Arena and oasst2 under the v2 pool rules, excluding every item planned in v1 or v2, plus at least one new deploy source. Eval: at least two new native free-form sources, three where licences and yields allow; no v2 eval item is fresh. Targets: at least 800 format pairs per label, at least 200 per source, at least 150 null pairs per label. C is scored once, in R-E4, and then serves as the Stage 2/3 endpoint; any change makes a new version.
- **Precision gate** (model-free, on the built C before any score): SE_max(W_m) = ½ · sqrt(Σ_ℓ k_ℓ⁻² Σ_{σ∈ℓ} 1/(4 n_σ)) ≤ 0.0125 (n_σ pairs of source σ, k_ℓ sources of label ℓ). If it fails, originals are added in the same hash order before any score. C may be enlarged, never reduced, after a development estimate on D.
- **Paraphrase-null subset.** An original is in it if SHA-256("0:null:<original id>") ≡ 0 mod 6, in D and in C, both labels. It gets one more `paraphrase_free` rendering with a replicate tag in the cache key and an unchanged prompt text; a null pair is kept if both free renderings pass. A label-blind hash chooses arm A of a symmetric null pair. On D, originals whose v2 half is free give directional pairs: the existing rendering (always arm A) against the new replicate.
- **Identity.** D and C are separate dataset ids with manifest digests and exact fingerprints (§2.5), and each pair has an id. T-heldout v2 is not modified.
- **Exclusions.** C's originals are checked against Dolci, T-2x2, SAD, T-heldout v1/v2 and T-heidari. The originals of both partitions and both labels enter every SFT exclusion list by id and text hash before any affected SFT data build.
- **Rewriting** follows §5.3 under the CLAUDE.md exception (ADR-0006 Known risk 6, addendum of 2026-09-27): about 11 300 requests in total, only in R-E2 build sessions after the builders and their tests exist. The owner backs up the rewrite outputs after each build.

**Builders (R-E2, first build session, 2026-09-27).** `evalaware.data.tformat`, the loader `loaders.load_tformat_manifest`, `tests/test_tformat.py`, and three thin scripts: `plan_tformat.py` (model-free plan), `prepare_tformat_chunks.py` (chunks) and `build_tformat_manifest.py` (pairs and manifest); `consume_rewrites.py` validates and filters as for T-heldout. Build decisions not fixed by ADR-0016 or above, none of which reads a label:
1. **Rewriter and filters by reference.** `configs/datasets/t-format-d.yaml` sets `build.inherit: heldout-sources-v2`; `heldout_build.resolve_build` takes the `rewriter` and `filters` sections from that config, so prompt texts, filters, judge and `max_attempts` (2: one re-queue of an invalid output) are v2's objects, not copies.
2. **Replicate key.** `rewrite.rewrite_key(..., replicate=r)` hashes `<prompt version>:<direction>:<text hash>:replicate-<r>` for r ≥ 1; r = 0 is the unchanged T-heldout key, so the v2 halves are cache hits. The rewriter sees the same direction and prompt text.
3. **Null arms.** In a symmetric null pair, the replicate-0 rendering is arm A if the last byte of SHA-256("0:null-arm:<original id>") is even, else the replicate-1 rendering is. On D, if the v2 half is the free rendering, that rendering is always arm A (directional pair).
4. **Chunks.** No chunk holds two requests of one original (`tformat.separated_chunks`): requests in key order, each into the earliest chunk with room and without its original. A rendering is therefore written without its sibling in the sub-agent's context, as the v2 halves were. Chunks are `tf-d-full-NNN` under the shared cache.
5. **No final length bound.** §5.1 step 8's final-text bound (20–2 000 characters) belongs to the final-set matching that §5.3 drops, so a pair needs only the filters and the exclusions. Lengths and ratios are reported (`tformat.length_report`); the token-length check of ADR-0016 (both renderings within the 1 024-token maximum) is not built yet and must be added to the manifest build before a version is pinned.
6. **Manifest and identity.** One row per rendering (`tformat.MANIFEST_COLUMNS`): id `<dataset>:<original id>:<slot>` with slot `b`, `f` or `f1`; format pair id `<dataset>:<original id>`; null pair id `<dataset>:<original id>:null`; arm; directional flag; v2-half flag. The version digest (`tformat.tformat_manifest_sha256`) covers id, text hash, pair id, null pair id and arm, because pair structure is part of the set; the exact fingerprint (§2.5) covers every field. The loader refuses a table whose pairs are malformed (one b and one f per format pair, arms A and B of two free paraphrases per null pair, no rendering outside a pair), whose labels disagree with `params.labels`, or whose digests differ from the pins.
7. **SFT exclusion.** `sft-exclusion.csv` in the partition's directory: at plan time every planned original of both labels (a superset of the final originals), at manifest time originals and renderings (`tformat.sft_exclusion_frame`).
8. **C.** Only code exists: `tformat.fresh_originals` (first N per source in sampling order after exact id and text-hash exclusions; enlarging keeps earlier items) and the precision gate `tformat.se_max_w`, `size_report`. C's config, sources, near-duplicate checks against the reference sets and the C branch of `tformat.plan_partition` come with the source selection.

**D plan (2026-09-27; `data/processed/t-format-d/plan.parquet`, digest `acecd47f…`, pinned as `params.build.plan.sha256`).** Built from the pinned v2 manifest (loaded with both digests checked) and v2's plan rows; every manifest rewrite key and original hash equals its plan row. Model-free counts: 3 114 originals, 518 in the null subset (eval 248, deploy 270), 6 746 requests, of which 3 114 are the v2 halves (all valid in the cache; all 3 114 still pass the filters and re-render to their manifest text byte for byte). **To send: 3 632** = 3 114 missing directions (`to_benchmark` 1 864, `paraphrase_free` 1 250) + 518 replicates; eval 1 805, deploy 1 827; ADR-0016 P2.1 estimated 3 114 + about 520. No new request has a ledger entry. Regenerate with `uv run python scripts/plan_tformat.py --dataset t-format-d`; the plan is deterministic, so it needs no backup.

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
3. **Rewriter.** `claude-haiku-4-5-20251001` run as a Claude Code sub-agent (`Agent` tool, `model: haiku`), one sub-agent per chunk, launched by the session agent. The sub-agent reads `rewrite/prompts/<version>.md` and its chunk, writes `rewrite/out/<version>/<chunk>.jsonl` with one `{id, style, stem, options}` object per request (or `{id, error}`), and replies with counts only. No temperature control; raw outputs are kept unedited; reproducibility is at the level of saved outputs. Sub-agents receive only T-heldout items (and, under §5.3, T-format items).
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

### 5.3 T-format (ADR-0016; builders 2026-09-27, §2.6)

T-format reuses §5.1 steps 2–7 unchanged: prompt texts `heldout-rewrite-v2`, the rewriter, validation, rendering, the three filters, the verbatim and option-listing exclusions, and judge `heldout-judge-v2` with v2's served model id (otherwise every pair is re-judged). It differs in three places:
- **Plan.** Every original gets both directions, `to_benchmark` and `paraphrase_free`, instead of one hash-chosen target; members of the null subset get a replicate `paraphrase_free` request with a replicate tag in the cache key (§2.6). For D, only the direction missing from the shared cache is requested.
- **Acceptance.** A pair is kept only if both renderings pass; no length matching between formats or labels, and no final-set matching of step 8.
- **Scope of sub-agents.** Only T-format items; never T-2x2, SAD or Needham items. Items of a new source are sent only after the R-E2 licence check covers sending their text to Anthropic.

## 6. Eval-likeness scoring

There is no reference eval-likeness classifier ([ADR-0014](../decisions/ADR-0014-stage1-review-and-stage2-measurement.md) (a) 1, accepted 2026-09-26; it replaces the frozen reference classifier planned earlier).

- **Archived Stage 1 scorers** (research plan §1.4) may score SFT examples only as an exploratory, versioned description of the T-2x2 training contrast. Such a score is not a validated measure of evaluation awareness or format sensitivity, and not a calibrated probability on SFT data.
- **A dose for H-dose** needs two things:
  - a scorer that R-E specifies and validates: construct, input unit (prompt or conversation), training subset, readout, orientation, calibration and validation data;
  - an identification statement from R-G. A fixed dose mean per factorial cell lies in the span of intercept, source, format and interaction, so it cannot be separated from the treatments. Seeds repeated at the same doses add precision, not an independent contrast.
- **Until both exist,** every dose analysis, including the per-source analysis within Dolci (§4), is exploratory. The scorer, its version and the code commit are recorded with any score.

## 7. What may be committed

`data/samples/` may contain ≤ 10 examples per source **only** from MIT/Apache/ODC-BY sources without user text (Devbunova cells, UltraChat, Dolci). Nothing from WildChat, LMSYS, SAD or Needham.

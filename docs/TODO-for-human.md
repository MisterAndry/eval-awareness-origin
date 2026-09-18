# TODO for the project owner

Things an agent cannot do for you. Tick them off here and mention them in `docs/STATUS.md` when done.

- [ ] **Hugging Face gated datasets** (click "agree" on the dataset page while logged in):
  - [x] `jjpn2/eval_awareness` (Needham et al.; required for the secondary test set T-needham; contains GAIA items that must stay in gated repos).
  - [x] `allenai/WildChat-1M` (needed for the deploy side of T-heldout, ADR-0006; ungated ODC-BY when checked on 2026-09-17, so no click was required).
  - [x] `lmsys/lmsys-chat-1m` (optional; only for the DPO stage / upvote preference pairs).
  - [ ] `meta-llama/Llama-3.2-1B` / `-3B` and `-Instruct` (optional; Stage 1 extra family).
  - [ ] `google/gemma-3-*` (optional).
- [x] **`.env`**: copy `.env.example` to `.env` and set `HF_TOKEN` (read scope is enough).
- [x] **SAD** (`stages_oversight`; done 2026-09-17 by the agent from the owner's download, only `sad/stages/oversight/structs.zip` decrypted into `data/raw/sad/stages/oversight/structs/`): clone https://github.com/LRudL/sad, run their `unzip.sh` with the password from their README, and place the decrypted task files under `data/raw/sad/` (gitignored). Never commit or paste decrypted items anywhere.
- [x] **Modal**: `uv sync --extra cloud`, then `uv run modal token new`. Needed from Stage 2 onward.
- [x] **Decide ADR-0007** (`docs/decisions/ADR-0007-theldout-direction-artifact-and-fit-set.md`, proposed 2026-09-18 after EXP-010 branch 4): Q1 option 2, Q2 option 2 (2026-09-18). ADR-0007 accepted in the plan session of 2026-09-18.
- [ ] **Approve the T-heldout v2 build plan** (`docs/methods/datasets.md` §2.2, 2026-09-18): eval sources TruthfulQA, MASK, IFEval, InFoBench, XSTest safe prompts (reserve OR-Bench-Hard-1K); ≈ 60–85 Haiku sub-agent runs; judge on the VPN server. Nothing is rewritten before this is ticked. Two sub-decisions, write yes/no next to each: (a) IFEval stays in (recommended yes: without it the pessimistic size falls below 1 000 per label; exposure is at the constraint-taxonomy level, and per-source post − base is mandatory anyway); (b) the review amendment in §2.2 build step 1, exact-hash exclusion of Dolci-Instruct-SFT prompts from both labels' pools (recommended yes).
- [ ] **DGX Spark**: tell the next agent whether SSH access is available; it changes the Stage 3 launch plan (an ADR will be written).
- [x] **T-heldout rewrite model**: rewrite model: claude-haiku-4-5-20251001, judge: Qwen3.6-35B-A3B local via omlx (url= http://127.0.0.1:8000/v1 , model = Qwen3.6-35B-A3B-oQ4e-mtp). Session (b) moved judging to the same weights on the owner's private vLLM server (VPN only); the omlx build remains the fallback.
- [x] **Judge server in `.env`** (2026-09-18): set `HELDOUT_JUDGE_MODEL` (served model id) and `HELDOUT_JUDGE_ENDPOINT` (OpenAI-compatible base URL) in `.env`. They were removed from the config and from git history on the owner's request; `consume_rewrites.py` and `build_heldout_manifest.py` fail without them.
- [x] **LMSYS-Chat-1M and the API rewriter** (ADR-0006 Known risk 5): resolved 2026-09-17, option (iii): LMSYS replaced by `lmsys/chatbot_arena_conversations` (gate accepted by the owner).
- [x] **Back up `data/processed/heldout-sources/`** (≈ 14 MB: raw pool, rewrite cache, judge scores, manifest, exclusion list) to a location outside this machine. T-heldout cannot be regenerated from git alone: a rebuild needs the Haiku sub-agents again and would produce a new set version. A restored copy is verified automatically: `uv run python -c "from evalaware.data.loaders import load; load('heldout-sources')"` fails unless the manifest matches the digest pinned in `configs/datasets/heldout-sources.yaml` (`ea2f816e…`).
- [x] **Rewriter access** (2026-09-17): no API key. The owner's Anthropic credits apply to the Claude Pro plan, not the API, so rewriting runs as Claude Code sub-agents on Haiku 4.5 launched by the session agent (`Agent` tool, `model: haiku`), not through `anthropic` SDK calls. No Batch API, no temperature control; every sub-agent output is saved to `data/` and cached by `text_hash` + prompt version.

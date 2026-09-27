# 2026-09-27: R-E2, second build session: T-format C's sources, exclusions and model-free plan

**Who:** Claude Code (Opus 5.5)
**Scope:** R-E2 (ADR-0016 inventory, second row; `methods/datasets.md` §2.6 item 8). No experiment touched. No sub-agent request, no rewrite, no filter or judge call, no model score; D was not rewritten.

## What was done

- **Source selection** (ADR-0016 P2.1 "C (confirmation)", Q3 = 1; R6). Candidates were checked on their release pages and, where the choice depended on it, counted label-blind under v2's pool rules in a scratchpad precheck (no model):
  - eval: **SimpleQA** (MIT), **OR-Bench-Hard-1K** (CC-BY-4.0), **LongFact** (data CC-BY-4.0, GitHub only, canary per row). Three sources, as ADR-0016 asks "where licences and yields allow";
  - deploy: **LMArena arena-human-preference-140k** (user prompts CC-BY-4.0; 2025 traffic), besides the reused WildChat, Arena and oasst2 rows of the v2 raw pool;
  - rejected: MBPP (408 after the pool rules, about 180 pairs), BiGGen-Bench (system prompts), the FLAN family (training splits in Dolci-Instruct-SFT's FLAN subset), Dolci subsets (CoCoNot, WildJailbreak, WildGuardMix), small sets, non-commercial licences, deploy-origin eval sets, sets with no-reshare terms, WildChat-4.8M and an older Arena release. Reasons, licence statuses and the R6 statement per source: `datasets.md` §2.6 "C sources, exclusions and plan".
  - Dolci composition read from the `source_dataset` columns of both corpora (22 and 16 subsets): none of the chosen sources is a subset.
- **Package.**
  - `loaders`: builders `build_simpleqa_items`, `build_orbench_items`, `build_longfact_items`, `build_arena2025_items`; `github_files` (files of a GitHub commit through the git tree API and raw URLs, cached under `data/raw/github/`, checked against `github_files_sha256` of the bytes) behind `_source_rows`; `build_tformat_c_pool` (reused v2 raw-pool rows plus new pools built with v2's pool rules by reference).
  - `tformat`: `pool_sha256`, `c_exclusions` (planned ids; exact and near duplicates of v1/v2 planned originals, sent texts, v1/v2/T-heidari final texts, T-2x2, SAD; flags for sent keys and Dolci), `sent_requests` and `sent_ids` (the shared cache's ledger and chunk inputs), `cross_source_duplicates`, `select_c_originals` (raises on a shortfall), `read_candidate_pool`, `c_reference_sets`, and C's branch of `plan_partition`, which now returns `(plan, originals, report)`.
  - `exposure.exposure_flags` accepts `finals=None` (original texts only).
- **Config** `configs/datasets/t-format-c.yaml`: labels, targets (ADR-0016 P2.1), `per_source` counts, candidate pool path and digest, reuse and new-source specs, exclusions (with both Dolci corpora at EXP-013's revisions), build inherited from v2 with chunk prefix `tf-c-`, plan path and digest.
- **Scripts** (thin): `build_tformat_c_pool.py`, `check_tformat_c_overlap.py`; `plan_tformat.py` handles C.
- **Tests.** 14 new test functions (`tests/test_tformat.py` 13, `tests/test_exposure.py` 1): pool digest; sent keys and texts from ledger and chunk inputs; every exclusion rule and label blindness; cross-source priority; selection order, growth and shortfall; C's plan branch with a monkeypatched reference loader; the precision gate at three eval sources; the four builders (no answer read, opening English text turn only); the GitHub reader against a local cache and digest; the config contract including the P2.1 sizing; local pool and plan pins (skip if absent).
- **Data written** under `data/processed/t-format-c/` (gitignored): `candidate-pool.parquet` and its report, `dolci-overlap.parquet` and its report, `plan.parquet`, `plan-report.json`, `sft-exclusion.csv`.
- **Docs.** `datasets.md` (T-format row, §2.6 heading, item 8, "C sources, exclusions and plan"), `docs/TODO-for-human.md` (the account's training setting before C's rewriting), STATUS.

## Why

STATUS Next step 1. ADR-0016 leaves C's sources, their licence checks (R6) and the exclusions to R-E2, and C's plan must exist before C's originals can be sent.

## Outcome

- **C's plan is pinned** (`f116dfdb…`): 3 542 fresh originals (eval 1 782: SimpleQA, OR-Bench-Hard-1K and LongFact 594 each; deploy 1 760: WildChat 513, Arena 417, oasst2 385, Arena 2025 445), 594 in the null subset (eval 300, deploy 294). **7 678 requests to send** (3 542 `to_benchmark`, 3 542 `paraphrase_free`, 594 replicates); ADR-0016 P2.1 estimated about 7 700. The per-source counts are P2.1's joint-acceptance sizing and may only be raised.
- **Inputs pinned:** candidate pool `e2a934b2…` (18 426 rows; rebuilt once with the same digest and texts), LongFact files `41445d45…` (same digest from a git clone), Dolci flag table `8240f7e0…` (every user turn of both corpora, the counts of EXP-013; 667 s).
- **Exclusions, per source** (funnel table in `datasets.md` §2.6): no candidate matched T-2x2 or SAD. The new eval sources lose almost nothing (LongFact 5, 4 of them Dolci). WildChat is tight: 2 389 of 3 000 rows leave (1 029 sent in v1/v2, 536 exact T-heidari texts, 1 618 near Dolci turns, mostly Dolci-Think), leaving 611 for 513.
- **A freshness gap in the plans, found and closed.** With exclusions by the final v1/v2 plans only, 69 C requests (Arena 36, oasst2 30, WildChat 3) already had ledger entries from v1's `full` chunks, which were sent under a plan later regenerated. The rule now also reads the ledger and every chunk input (`sent_requests`, `sent_ids`, plus exact and near duplicates of sent texts); afterwards no C request has a ledger entry. ADR-0016 P2.1's "never planned" counts include 11 / 36 / 30 sent items; its conclusions do not change.
- **Licence checks (R6):** every chosen source allows sending (MIT, CC-BY-4.0); LongFact's per-row canary is a request, not a term, as MASK's was; the owner item asks about the account's training setting before C's rewriting. Statuses: SimpleQA and LongFact verified on the authors' repositories, OR-Bench and Arena 2025 verified on their Hub cards (the release pages).
- `make check` passes (323 tests).

## Open questions / follow-ups

- The next build session rewrites D (3 632 requests, `prepare_tformat_chunks.py --dataset t-format-d`); C's rewriting follows in a later session, after the owner's item on the account's training setting.
- Arena 2025 has no moderation record; the rewriting session reports per-source decline and filter rates.
- Arena 2025 shares the platform with Arena 2023; leave-one-source-out W (P2.1) reads it as a separate source.
- N8 (retry rules) does not apply to C: every C request has `max_attempts: 2`.

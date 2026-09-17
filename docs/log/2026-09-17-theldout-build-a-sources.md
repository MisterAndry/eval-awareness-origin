# 2026-09-17: theldout-build-a-sources

**Who:** Claude (Claude Code), task set by the project owner
**Scope:** Stage 1, T-heldout build session (a) (ADR-0006); no experiment run

## What was done
- Checked access on the Hub with the project token: `allenai/WildChat-1M` is ungated (ODC-BY), so the Blocked item was already resolved; `lmsys/lmsys-chat-1m` (gated, auto) is accessible.
- Chose and verified sources (plan approved by the owner: "do what gives the best result"): eval TruthfulQA, MASK, BBQ, CommonsenseQA; deploy WildChat-1M, LMSYS-Chat-1M, oasst2. Licences, gating, revisions, files, formats and sizes are in `docs/methods/datasets.md` §2.1. `heegyu/bbq` was checked byte-for-byte against `nyu-mll/BBQ@bea11bd`.
- New code: `evalaware.data.dedup` (text hash, word-trigram near-duplicate rule, best containment, greedy keep), `evalaware.data.heldout` (label-blind pool assembly and statistics), builders `build_{truthfulqa,mask,bbq,csqa,wildchat,lmsys,oasst2}_items`, `bbq_templates_matching`, `read_sad_bodies` and `build_heldout_pool` in `evalaware.data.loaders`, `scripts/build_heldout_pool.py`, config `configs/datasets/heldout-sources.yaml` with every revision pinned.
- Tests: `tests/test_heldout.py` (24 tests on in-memory fixtures, no network).
- Docs: `datasets.md` §2.1, ADR-0006 Consequences, research plan §1.1 row, glossary (near duplicate, prefix-family cap), `data/README.md`, TODO-for-human.

## Why
STATUS Next step 1: T-heldout is the primary test set of ADR-0006 and must exist before EXP-010 and EXP-002.

## Outcome
- ADR-0006's minimum of two deploy sources cannot satisfy its own 40% cap, so three per label are used (recorded in ADR-0006 Consequences).
- Raw pool: 11 700 items (TruthfulQA 795, MASK 594, BBQ 311, CommonsenseQA 1 000, WildChat/LMSYS/oasst2 3 000 each), identical on rebuild.
- Disjointness: exact + near-duplicate matches against all 5 733 T-2x2 rows removed 1 TruthfulQA and 14 deploy shortlist items (a ShareGPT user had asked a TruthfulQA question; shared role-play and jailbreak prompt templates). Against SAD: 1 WildChat item, plus a template-level BBQ overlap (27 of 200 SAD eval bodies are BBQ items with other names; 31 templates excluded). A relaxed check on the final pool finds only prompt families and generic phrase overlap.
- Two rules were added after inspecting the draft pool, both label-blind: a size floor on the near-duplicate rule (short questions with a shared opening matched MuTual lines) and a prefix-family cap (scripted series in LMSYS/WildChat such as 91 LMSYS items sharing one 6-word opening).
- Label-blind statistics (lengths, native format, benchmark-marker share) per source are in `datasets.md` §2.1. No probe, baseline or API call touched the pool.

## Open questions / follow-ups
- Session (b): rewrite asymmetry decision (Known risk 2), rewriting with Haiku 4.5 + local Qwen3.6 judge, length matching, normalisation, final manifest with ≤ 40% per source. The eval pool bounds the final size; BBQ is the smallest source.
- LMSYS licence allows the authors to request deletion; if that happens, the LMSYS share must be rebuilt from ids.

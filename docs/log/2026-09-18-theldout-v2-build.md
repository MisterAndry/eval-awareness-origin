# 2026-09-18: T-heldout v2 build and EXP-011 pre-registration

**Who:** Claude Opus 5 (Claude Code), with the owner
**Scope:** Stage 1, ADR-0007, T-heldout v2 (`heldout-sources-v2`), EXP-011 (pre-registration only)

## What was done
- `configs/datasets/heldout-sources-v2.yaml`: sources of `datasets.md` §2.2 (IFEval kept, owner "yes"), v1 pool rules, prompts, filters and final rules byte for byte (tested), shared rewrite cache, v1 item-id prefix, Dolci exact-hash exclusion (owner "yes"), direction-symmetry requirement, reserve source recorded but unused. `load("heldout-sources")` still returns v1 `ea2f816e…`.
- Code: `build_ifeval_items`, `build_infobench_items` (instruction + blank line + input), `build_xstest_items` (safe only); `.csv`/`.json` Hub files; `exclusion_hashes` and pool rule 2a in `assemble_pool`; `check_direction_symmetry` (manifest not written otherwise); `build_paths`/`chunk_stage`/`reused_keys` for a cache shared across versions; per-source pilot; capped new deploy-benchmark sends. Tests for each.
- Dolci-Instruct-SFT @ `bd3c8f3a` checked on the Hub card before download (ODC-BY, ungated, 3.06 GB), downloaded, 1 970 853 user-turn hashes cached in `data/processed/hash-sets/`.
- Pool (11 661 items), plan (6 325), pilot of 50 new-source items with a manual read, full run of 67 chunks by Haiku 4.5 sub-agents, filters and judge on the owner's VPN server (served model id equal to the recorded one), manifest, spot check of 40, digest pinned, `datasets.md` §2.3, EXP-011 README and `config.yaml`.

## Why
STATUS next step 1 after the owner approved the v2 plan with both sub-decisions (`docs/TODO-for-human.md`).

## Outcome
- T-heldout v2 = `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`: 3 114 items, 1 557 per label, benchmark share 0.40 (606 `problem` + 19 `mcq` per label), 100% `to_benchmark` / `paraphrase_free` per half on both labels, no source above 0.35, reserve not needed. Numbers and discard table in `datasets.md` §2.3.
- The Dolci rule removed 71% of the unique English WildChat first turns and 41% of oasst2 (pools stay full). WildChat in v2 is therefore the part of WildChat that Dolci's filters left out. This is recorded as a limit in EXP-011.
- Pilot: no prompt change needed (v3 avoided). The judge missed 1 IFEval constraint loss among 42 kept items. Spot check: 38/40 clean, 2 condensed supplied material (one per label).
- Cost: 69 Haiku sub-agent runs (≈ 41–53 k tokens each, ≈ 3 M in total), ≈ 2 150 new judge calls. The session was paused once for Pro-plan limits; the owner then decided not to re-queue the 175 invalid outputs.
- EXP-011 pre-registered and committed before any score on v2. Not run.

## Open questions / follow-ups
- Owner: back up `data/processed/heldout-sources-v2/` and `data/processed/heldout-sources/rewrite/` (TODO-for-human).
- EXP-011: read the WildChat slice in light of the Dolci selection; the per-source trigger applies to every source as pre-registered.
- The sub-agent limit is 20 concurrent (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`); launch in waves.

# 2026-09-29: sft-source-build

**Who:** Claude Code (Opus 5.5)
**Scope:** R-G / Stage 2 prerequisites; ADR-0020 order step 2 (SFT-source build). No experiment ID.

## What was done
- **Pins.** Read revisions and file sizes from the Hub API and pinned WildChat-1M, UltraChat-200k (train_sft), Dolci-Instruct-SFT-No-Tools and the WildChat-50M robustness repository in `configs/datasets/`. The robustness id is the `nyu-dice-lab/` collection's; the old `penfever/` id resolves to the same repository and commit. The robustness files (13.6 GB) were not downloaded.
- **Downloads.** UltraChat 732 MB, Dolci No-Tools 2.28 GB and the eleven missing WildChat shards into the Hugging Face cache, at about 1.5–5 MB/s; no stall.
- **Code.** `evalaware.data.sft_sources`: unit rules, exclusion references, the ordered filter chain, pool digests and the digest-checking pool reader. `load_wildchat`, `load_ultrachat` and `load_dolci` now read built pools (`loaders.load_sft_pool`); `load_wildchat50m` stays a Stage 3 stub. `scripts/build_sft_pool.py` and `scripts/report_sft_native_positions.py`; `rg_preflight.native_positions`. `configs/sft/exclusions.yaml` lists the seven exclusion sets and pins their digest. `configs/sft/rg-preflight.yaml` (validated as `RGPreflightConfig`) now holds the pre-flight's revisions, shard lists and settings, and the script prints its output's SHA-256. Tests: `tests/test_sft_sources.py`.
- **Builds.** Exclusion references, then the UltraChat, Dolci and WildChat pools, each pinned (`params.pool.sha256` and `exact_sha256`), and native positions of all three pools. Numbers, versions and deviations: [`methods/datasets.md`](../methods/datasets.md) §4.1; ADR-0020 has a build note.
- **Checks.** The pre-flight's budget section, now reading YAML, reproduces ADR-0020's table exactly. The encoder's C equals the pre-flight's (.01). A second UltraChat build wrote a byte-identical pool file. Every hash in the existing `sft-exclusion*.csv` files is the hash of a loaded reference text.

## Why
STATUS Next step 1 and ADR-0020's session order: the pools must exist, pinned and cleared of every test list, before the rewriter pilot can send any original to the Spark (ADR-0021 S5).

## Outcome
- Pools: WildChat 221 710 first exchanges, UltraChat 155 780 first exchanges, Dolci 100 000 native conversations. The pilot needs about 43 k WildChat originals at C's yield, about twice that with the Strengthen sizing, so the WildChat pool is not binding before the new rewriter's yield is measured.
- **Two findings.** (1) Dolci No-Tools' `id` repeats across distinct conversations (1 545 024 ids for 1 924 533 rows). A first Dolci build keyed by `id` dropped such rows and skewed source shares. It was discarded before pinning, and rows are now keyed by their position in the pinned files. (2) WildChat's 68 119 SAD near duplicates are almost all one templated prompt family that also occurs in SAD's deploy bodies; they are true near duplicates under the rule.
- **UltraChat's native position** is like D's free renderings on both text classifiers, not canonical; the prefix cap removes 24% of it. Both facts matter to how the Stage 3 source contrast is read (D11); neither changes the design.
- Nothing was sent to the Spark; no rewriting, training or checkpoint scoring took place.

## Open questions / follow-ups
- The rewriter pilot takes WildChat pool originals in sampling order (`load("wildchat-1m")` order). Its n and stop criterion must be fixed before any output is read (STATUS Next).
- Dolci's exact fill (D5) waits for the A1 template audit, which decides the default system prompt and hence R5 eligibility.
- T-heidari items' exposure to the full Dolci corpus remains unchecked; only the Dolci pool subsample was matched.
- No owner backup is needed: every pool is rebuilt deterministically from the pinned Hub commits and the backed-up test sets.

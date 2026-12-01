# 2026-09-27: R-E2, first build session: T-format builders and D's model-free plan

**Who:** Claude Code (Opus 5.5)
**Scope:** R-E2 (ADR-0015, ADR-0016 inventory, first row); `methods/datasets.md` §2.6 and §5.3. No experiment touched. No sub-agent request, no rewrite, no filter or judge call, no model score.

## What was done

- **Package.** New module `src/evalaware/data/tformat.py` (contract: ADR-0016 part 1 "Data design", P2.1; `datasets.md` §2.6, §5.3):
  - planning of every slot per original (`plan_tformat`: b = `to_benchmark`, f = `paraphrase_free`, f1 = replicate for the null subset) and a plan digest (`plan_sha256`);
  - D's originals from the pinned v2 manifest and v2's plan rows (`d_originals`) and the v2-half marking (`mark_v2_halves`); `plan_partition` for the config, with C's branch left to the C session;
  - the null subset (`in_null_subset`: SHA-256("0:null:<id>") ≡ 0 mod 6) and null arms (`replicate0_is_arm_a`);
  - chunks without two requests of one original (`separated_chunks`);
  - pair acceptance (`accept_pairs`), pair ids, the manifest frame, its version digest over pair structure (`tformat_manifest_sha256`), structural checks (`check_manifest_structure`), Items and pair tables (`format_pairs`, `null_pairs`);
  - the precision gate (`se_max_w`), size and length reports, C's fresh-original selection (`fresh_originals`), SFT exclusion rows (`sft_exclusion_frame`), request accounting (`request_counts`).
- **Existing code.** `rewrite.rewrite_key` takes a replicate number (r = 0 unchanged). `heldout_build.write_chunk_files` split out of `write_chunks` (behaviour unchanged, tested). `heldout_build.resolve_build` fills `rewriter` and `filters` from `build.inherit`; `consume_rewrites.py` uses it, which is a no-op for T-heldout configs. `loaders.load_tformat_manifest` and `tformat_items_from_manifest` check structure, both pinned digests and the source labels.
- **Config.** `configs/datasets/t-format-d.yaml`: labels, manifest path (digests null until the build), originals = `heldout-sources-v2`, `build.inherit: heldout-sources-v2`, seed 0, null modulus 6, shared rewrite cache with chunk prefix `tf-d-` (the configured directory under the ADR-0016 rewrite exception), plan path and pinned plan digest.
- **Scripts** (thin): `plan_tformat.py` (run), `prepare_tformat_chunks.py` and `build_tformat_manifest.py` (not run; their package functions are tested).
- **Tests.** `tests/test_tformat.py`, 33 tests on in-memory fixtures. They cover:
  - the key and hash rules; planning and its refusals; D's v2-half checks;
  - that only missing directions and replicates are sent;
  - chunk separation, with no source, label or item id in a chunk;
  - acceptance: a pair only if both renderings pass; directional arms on D;
  - loader round trip and refusals, including eight malformed-table counterexamples; the digest covering pair structure;
  - the precision gate at the design sizes (exactly 0.0125); sizes and lengths; fresh-original order; exclusions of both labels;
  - the config contract. A skip-if-absent test checks the local D plan against its pin and ADR-0016's count.
- **D plan written** to `data/processed/t-format-d/` (gitignored): `plan.parquet`, `plan-report.json` (no text), `sft-exclusion.csv` (3 114 originals, 1 557 per label). Digest `acecd47f447697f57ea89ddffbb9f13b62b3c1dc062f1cd0e94899b5a3c6dcba`, pinned.
- **Docs.** `datasets.md`: T-format row, §2.6 "Builders" with eight build decisions and "D plan", §5.3 heading. STATUS.

## Why

STATUS Next step 1 after ADR-0016's acceptance. The owner's prompt added three things. The builders are general across sources and tested on fixtures. C is code only, because its sources are chosen in the next session. D's request plan is model-free: missing directions come from the shared cache and replicates from the hash, and the count is checked against P2.1. D_len and β belong to the estimator session (reviewer note N6).

## Outcome

- **D's request count reproduces ADR-0016 P2.1.**
  - 3 114 originals; 3 114 v2 halves, all valid in the shared cache; 3 632 requests to send.
  - The 3 632 are 3 114 missing directions (1 864 `to_benchmark` for originals whose v2 half is free, 1 250 `paraphrase_free` for those whose v2 half is benchmark) and 518 null replicates (eval 248, deploy 270). P2.1 estimated 3 114 + about 520.
  - Per label: eval 1 805, deploy 1 827.
  - No new request has any ledger entry, so none was attempted before.
- **The v2 halves are intact.** All 3 114 still pass the filters in `scores.parquet` and re-render from the cache to their manifest text byte for byte. So D's existing halves are exactly T-heldout v2's items.
- **Build decisions** (`datasets.md` §2.6 items 1–8; all label-blind):
  - **Rewriter and filters** are inherited by reference, not copied. `max_attempts` stays 2 as pinned in v2's config, so an invalid output is re-queued once. v2's own build skipped the re-queue by an owner decision specific to v2.
  - **Keys and arms:** the replicate tag in the key, and the null-arm hash.
  - **Chunks:** no two requests of one original share a chunk.
  - **Length:** no final length bound; the token-length check is still to be built.
  - **Identity:** one manifest row per rendering, with a digest over pair structure.
  - **Exclusions:** at plan time the list is a superset of the final originals.
  - **C:** code only.
- `make check` passes (309 tests).

## Open questions / follow-ups

- **Next R-E2 session: C's sources** (STATUS Next 1). Its tasks:
  - the licence check must cover sending text to Anthropic (R6);
  - near-duplicate checks against T-heidari (WildChat deploy side) and the other reference sets;
  - the C branch of `plan_partition`, and a `t-format-c` config with `targets` (800 pairs per label, 200 per source, 150 null pairs per label, `max_se` 0.0125).
- **Before D's manifest is pinned:** add the token-length check (both renderings within 1 024 tokens under the OLMo tokenizer) to `build_tformat_manifest.py`.
- **The rewriting session for D** runs `prepare_tformat_chunks.py --dataset t-format-d` (about 91 chunks of 40) and one Haiku sub-agent per chunk, then `consume_rewrites.py --dataset t-format-d`. Judge: v2's served model id, or everything is re-judged. The owner then backs up the shared cache and `data/processed/t-format-d/`.
- **If the owner wants an order different from the inventory's,** D's rewriting could come before C's source selection. It needs only the pinned plan, and its yields would inform C's sizing label-blind (P2.6).

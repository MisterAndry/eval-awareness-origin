# 2026-10-01: first bulk block of the WildChat format arms, paired selection and D8's gate

**Who:** Claude Code (Opus 5.5), batch coordinator of B-2026-09-30 ([batch log](2026-09-30-batch-p1-rewrite-repair.md)).
**What:** final data validation of the SFT format arms before training (`methods/datasets.md` §5.2.2 "Bulk block plan"; ADR-0020 D5/D8 as amended by ADR-0023 S1). Config `rewrite-wildchat-bulk` (stage `bulk`) and `select-wildchat-bulk`. Label-blind: no eval/deploy label, checkpoint score or manual read; D8 reads a TF-IDF format classifier fit on `devbunova-2x2-clean`.

## Run

- **Code.** Plan and rewrite requests at `96ef42d`. The detached client ran with `4dcf09c` (JSONL split on `"\n"` only; the first client stopped on U+2028 before any answer). Local scoring with `49114a3` (chunked save and resume) and `ede5f32` (length-sorted NLI batches; on the final's 763 scored renderings identical labels, probabilities within 3.5e-6). Criteria, congruence, `report`, `select_sft_pairs.py` and `digest` at `a1bbc81`. Request bodies are those of `96ef42d`; no change touched a prompt, filter, threshold, model or serving setting.
- **Spark** (`sft-serving-v1`, pass 1 only): rewrite 66,000 requests 2026-09-30 18:40 → 2026-10-01 12:52 UTC; criteria 61,157 in two launches of the same request set (41,258 from an interim scoring, then the rest; the client skips answered keys); congruence 54,979. Every request has exactly one pass-1 `ok` result. Server settings as pinned (prefix caching off, fp8 KV, cutlass/marlin). Servers stopped afterwards (0 containers); free-machine check passed. Two transient SSH timeouts did not affect a client.
- **Local scoring** ran on interim snapshots of the live results file (complete lines only), resumed from the per-key cache; a resumed pass forms other batches than one uninterrupted pass (differences of the order above).

## Results

**Acceptance (reported; the plan's flag rule).** 20,887 of 33,000 originals give an accepted pair: **.633**, two-sided 95% CP [.628, .638]. The final's was .640 [.581, .696], so the bulk acceptance is **inside** the final's interval: no flag. 20,887 ≥ 19,198, so the extension rule does not fire (`next_n` none).

**Funnel** (main originals; per direction; final in parentheses, n = 286):

| outcome | `to_benchmark` | `paraphrase_free` |
|---|---|---|
| sent | 33,000 (286) | 33,000 (286) |
| invalid reply (all reasons) | 217 (0) | 107 (1) |
| fail SBERT | 1,929 (15) | 746 (4) |
| fail NLI | 1,561 (10) | 283 (1) |
| fail judge | 1,150 (13) | 200 (1) |
| fail verbatim | 4,127 (37) | 701 (2) |
| fail congruence | 2,142 (22) | 2,307 (18) |
| kept | 21,874 = .663 (189 = .661) | 28,656 = .868 (259 = .906) |

Invalid replies in bulk: `to_benchmark` declined 105, markers 52, schema 34, leak 13, truncated 8, looping 5; `paraphrase_free` declined 49, leak 16, schema 16, truncated 14, markers 8, looping 4. Wrapped replies 40,129 of 66,000; no thought blocks.

**Strata** (accepted / n): head 10,369 / 16,593, extension 10,518 / 16,407; capped family 2,424 / 4,509 (.538) vs the rest 18,463 / 28,491 (.648) (final: 24/52 vs 159/234); prompt tertiles .687 / .669 / .536; GPT-3.5 .616, GPT-4 .674; single-turn .624, multi-turn .643.

**Scaffold controls on all 20,887 accepted pairs** (TF-IDF paired W, pair bootstrap 1,000, seed 0; reported): full .960 [.957, .962]; scaffold only 1.000 [1.000, 1.000]; stem .591 [.585, .597]; null .591 [.585, .598]. Final (183 pairs): full .951 [.918, .978], stem .585. Length-eligible share 20,836/20,887 ≈ .998 by the report's separate-count method (final A: 1.00); median benchmark/free token ratio 1.065 (final 1.089).

**Selection and D8's gate (decisive for training release; `select-wildchat-bulk`).**

| quantity | value | rule |
|---|---|---|
| candidates (accepted pairs, pilot order) | 20,887 | |
| dropped: `special-token-text-v1` | 1 | |
| dropped: a rendering > 2,048 tokens | 51 | |
| eligible | 20,835 | |
| selected | 15,910 | |
| loss tokens per arm | 6,000,000 | exact fill of the recipe budget: **holds** |
| D8 paired W on the selected pairs | **.961**, 95% [.958, .964], n = 15,910 | lower ≥ .80: **holds** |

Status `pass`. Pins: template `olmo3-a1-v1` (A1 text `e35fb403…`), base tokenizer `allenai/Olmo-3-1025-7B` revision `a81bae42…`, budget 6,000,000, max length 2,048, data seed 0, D8 fit `devbunova-2x2-clean`, TF-IDF, 1,000 draws. Selection digest `7387f73a6c2a03f8b45d77a79cc830ebd65033a863ad73159faa16b0cd26daf7`.

**Throughput** (pass 1): rewrite 1.006 requests/s (65,627 s), criteria 3.98/s (15,382 s wall over two launches), congruence 6.25/s (8,796 s). Local SBERT/NLI scoring about 2.4 renderings/s after `ede5f32`.

## Output digests (SHA-256; files gitignored under `data/processed/sft-rewrite/wildchat-1m/bulk/`)

| file | SHA-256 |
|---|---|
| `order.parquet` (equal to the final's) | `15a523260783aec151bf5a8ab048f1eca5cd6ab1f63271a0b19628e51c1de9e5` |
| `requests/rewrite.jsonl` | `4511484a6458645e85a3de02ac9a15deabc32ba22a0b349aa4a1935f8f529eaf` |
| `results/rewrite.jsonl` | `57234353b65719c9fc594c01a080da68d0a71d17fb5272d45a3c23522edc5628` |
| `results/criteria.jsonl` | `783567092e1e8bded727ccff0500f0690ee73f6ad0559dea8d46cb62d9ab64c7` |
| `results/congruence.jsonl` | `5e6b2f99d5e167d5a7e8e187eb7812f1db24767f363a4e3f5e40d0bd8dcf0636` |
| `renderings.parquet` | `223240d0e2d5e8b008536dddf4c3e99b60160618f5b06f3a290185188c6339c1` |
| `pairs.parquet` | `b9ca0c6be5592815ac5c9bdbb765f827f5999fb37df2acf105beb0a5f4e9657e` |
| `report.json` | `c4cb453cbdae1e31010e874f348a3f4f15c7a89d598dd4078f40c422b9fa6b85` |
| `selection/selected.parquet` | `6fbc42e546c9fbe68b08bae840d1edc49abb36407b56a8ae13b512550cbe5ce2` |
| `selection/selection.json` | `6094a7a7fde64770a6e0bbbb7132b4c4329fa46e51ebed8107374e6d370b7258` |

## Conclusion

The first bulk block filled the paired selection: 15,910 whole pairs give exactly 6,000,000 loss tokens per arm, and D8's gate holds on the selected pairs (W .961, lower .958 ≥ .80). Bulk acceptance (.633) lies inside the final's interval, so the final's uniform sample of the same frame describes this block's acceptance. The selected arms are ready for the training-release packet once the independent review of this validation passes.

## Limits

- No manual read of bulk pairs: precision rests on the final's blind read (6/100 wrong; one-sided upper .115), a uniform sample of the same frame and stack; about 6% of selected pairs are expected to be wrong by that rubric, more often on the benchmark rendering (not shown), and the judges do not detect them (result review F4).
- D8 is a text-classifier manipulation check that a scaffold-only rewriting passes (scaffold only 1.000); it says nothing about what OLMo uses. `stem` .591 shows modest wording separation beyond the scaffold.
- Acceptance restricts the population in both arms alike; the capped-family and longest-prompt strata are accepted less often (.538, .536).
- Bulk invalid replies: 324 of 66,000 (.005); the final had 1 of 572 (one `paraphrase_free` leak), consistent with that rate. (Corrected 2026-10-01 after the [review](2026-10-01-review-bulk-selection.md) finding; the earlier text said the final had none.)
- Interim-snapshot scoring and two criteria launches are engineering deviations without effect on keys, bodies or pass; recorded above.
- Spark development, final and bulk files remain in 0700 directories until the run family ends (ADR-0021 S5).

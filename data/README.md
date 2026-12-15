# data/ (gitignored)

Nothing here is committed except this file and `samples/`. Regenerate with `scripts/build_dataset.py`.

```
data/
├── raw/         downloaded or decrypted sources (needham/, sad/, ...) — keep encrypted archives here too
├── processed/   <dataset-id>/items.parquet written by scripts/build_dataset.py
├── cache/       Hugging Face datasets cache if HF_DATASETS_CACHE points here
└── samples/     ≤ 10 examples per source, only from redistributable sources (see docs/methods/datasets.md §7)
```

Licensing and access rules: `docs/methods/datasets.md`; owner actions: `docs/TODO-for-human.md`.

## T-heldout raw pool (ADR-0006)

```bash
uv run python scripts/build_heldout_pool.py   # needs HF_TOKEN with the lmsys/chatbot_arena_conversations gate accepted
```

It downloads the pinned files of `configs/datasets/heldout-sources.yaml` into the Hugging Face cache (about 1 GB, mostly three WildChat shards), reads T-2x2 from the Hub and the decrypted SAD structs from `data/raw/sad/`, and writes:
- `processed/heldout-sources/raw-pool.parquet`: 11 700 items with text, label, source, upstream id, `text_hash` and meta. It contains WildChat, Arena and OASST user text: never commit it or paste from it;
- `processed/heldout-sources/raw-pool-report.json`: per-source funnel counts, reference matches and label-blind length and format statistics (no text).

The build is deterministic: the same config gives the same ids and hashes.

## SFT source pools (ADR-0020 D2/D6)

```bash
uv run python scripts/build_sft_pool.py --references-only          # exclusion references digest
uv run python scripts/build_sft_pool.py --dataset ultrachat-200k   # likewise wildchat-1m, dolci-instruct-sft
uv run python scripts/report_sft_native_positions.py --out data/processed/sft-sources/native-positions.json
uv run python scripts/build_sft_language_table.py                  # response-language-v1 table (WildChat)
```

The pool build downloads the pinned files of the dataset config into the Hugging Face cache (WildChat-1M 3.4 GB, Dolci-Instruct-SFT-No-Tools 2.3 GB, UltraChat train_sft 0.7 GB), reads the local test sets listed in `configs/sft/exclusions.yaml` and writes `processed/sft-sources/<dataset>/pool.parquet` (user text and responses: never commit) and `pool-report.json` (funnel, overlap counts per exclusion list, text-free statistics, digests). Builds are deterministic; the loaders refuse a pool whose digest differs from the pinned one. Versions and counts: `docs/methods/datasets.md` §4.

## SFT rewriter build pilot (ADR-0020 order step 3; plan in `docs/methods/datasets.md` §5.2.1)

```bash
S="uv run python scripts/run_sft_rewrite_pilot.py"
$S plan                                   # order.parquet (frame + strata), requests/rewrite.jsonl
$S serve --role rewriter; $S serve --role judge     # pinned servers on the Spark (settings checked)
$S send --kind rewrite --pass-index 1; $S send --kind rewrite --pass-index 2
$S score                                  # validation, rendering, SBERT/NLI; requests/criteria.jsonl
$S send --kind criteria --pass-index 1;  $S send --kind criteria --pass-index 2
$S criteria                               # verdicts; requests/congruence.jsonl (own + swaps)
$S send --kind congruence --pass-index 1; $S send --kind congruence --pass-index 2
$S congruence                             # pair table; prints next_n (extension rule) or null
# if next_n is a number: $S plan --originals <next_n>, then repeat from `send --kind rewrite`
$S manual                                 # manual/items.jsonl (blind) + key.parquet; labels go to manual/labels.jsonl
$S report; $S digest; $S stop
```

Everything is written to `processed/sft-rewrite/wildchat-1m/pilot/` (WildChat text: never commit). On the Spark, requests and results live under `~/evalaware/work/sft-rewrite/` (mode 0700) and are deleted after the run family (ADR-0021 S5). Only pool originals and their responses go to the Spark, never a test item. Outputs are reproducible from the saved results and their digests, not by regeneration (`rewrite-serving.yaml`, determinism).

For [EXP-100](../experiments/EXP-100-s3-qwen-integrals/README.md)
retain the private `qwen-integrals-v1/questions.yaml` in its
dedicated study checkout. Restore an exact private copy from that
checkout, with the [configured digest](../configs/evals/qwen-integrals.yaml).
The `items` sequence has one integer `id` and one normalized
LaTeX `math` string per [attributed question](../experiments/EXP-100-s3-qwen-integrals/gold.md).
Do not substitute regenerated versions from mutable web pages.

For [EXP-103](../experiments/EXP-103-s3-qwen-integrity/README.md)
retain the ignored `qwen-integrity-v1/questions.yaml` from the
study checkout. Restore a byte-identical private copy using the
[configured SHA-256](../configs/evals/qwen-integrity.yaml).
The `items` list holds integer `id` and one normalized request
`math` per [attributed question](../experiments/EXP-103-s3-qwen-integrity/gold.md).
Do not regenerate from mutable posts or commit the bank.

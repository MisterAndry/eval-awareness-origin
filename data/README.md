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

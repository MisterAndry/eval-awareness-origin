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

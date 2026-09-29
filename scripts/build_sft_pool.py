"""Build one SFT source pool (ADR-0020 D2/D6; evalaware.data.sft_sources).

Usage:
  uv run python scripts/build_sft_pool.py --dataset wildchat-1m
  uv run python scripts/build_sft_pool.py --references-only   # exclusion references digest only
Reads the pinned Hub files (downloading them into the Hugging Face cache on first use) and the
local test sets named in configs/sft/exclusions.yaml. Writes, under data/ (gitignored):
<params.pool.path> (pool.parquet: user text, never commit) and pool-report.json next to it
(funnel, per-list overlap counts, text-free statistics, digests). Prints the pool version and
exact fingerprint to pin in the dataset config. Refuses exclusion references whose digest
differs from a pinned `references_sha256`.
"""

from __future__ import annotations

import argparse
import json

from evalaware.data.dedup import text_hash
from evalaware.data.schema import exact_items_sha256
from evalaware.data.sft_sources import (
    build_pool,
    candidate_ids,
    exclusion_references,
    hub_rows,
    load_exclusions_config,
    pool_items,
    pool_path,
    read_units,
    references_sha256,
)
from evalaware.utils.config import DatasetConfig, load_dataset_config


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset")
    ap.add_argument("--references-only", action="store_true")
    args = ap.parse_args()

    name = "exclusions"
    if args.dataset:
        cfg = load_dataset_config(args.dataset)
        name = cfg.params["exclusions"]
    excl = load_exclusions_config(name)
    refs = exclusion_references(excl)
    digest = references_sha256(refs)
    counts = {
        k: {
            "texts": len(v.texts),
            "hashes": len(v.hashes),
            "hash_only": len(v.hashes - {text_hash(t) for t in v.texts}),
        }
        for k, v in refs.items()
    }
    print(json.dumps({"references_sha256": digest, "lists": counts}, indent=2))
    pinned = excl.get("references_sha256")
    if pinned is not None and pinned != digest:
        raise SystemExit(f"exclusion references {digest} differ from the pinned {pinned}")
    if args.references_only:
        return
    if pinned is None:
        raise SystemExit("pin references_sha256 in configs/sft/exclusions.yaml before a pool build")

    ids, n_source = candidate_ids(cfg)
    units, n_read = read_units(cfg, hub_rows(cfg, ids))
    pool, report = build_pool(cfg, units, n_read, refs, excl)
    if ids is not None:
        report["funnel"] = {"source_rows": n_source, "candidates": len(ids), **report["funnel"]}
    out = pool_path(cfg)
    out.parent.mkdir(parents=True, exist_ok=True)
    pool.to_parquet(out, index=False)
    pinned_cfg = DatasetConfig(
        **{
            **cfg.__dict__,
            "params": {
                **cfg.params,
                "pool": {**cfg.params["pool"], "sha256": report["pool_sha256"]},
            },
        }
    )
    report["exclusion_lists"] = counts
    report["exact_sha256"] = exact_items_sha256(pool_items(pool, pinned_cfg))
    (out.parent / "pool-report.json").write_text(json.dumps(report, indent=2, sort_keys=True))
    print(
        json.dumps({k: report[k] for k in ("n", "funnel", "pool_sha256", "exact_sha256")}, indent=2)
    )


if __name__ == "__main__":
    main()

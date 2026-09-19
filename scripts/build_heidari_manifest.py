"""Build T-heidari (docs/methods/datasets.md section 2.4) and write its manifest.

Usage: uv run python scripts/build_heidari_manifest.py [--dataset heidari-style] [--out DIR]
Writes under data/processed/<dataset>/ (gitignored):
- manifest.parquet: one row per item (text included), the columns of
  evalaware.data.loaders.heidari_manifest_frame;
- build-report.json: pool funnel, per-role view counts, per-view length and flag statistics and
  the manifest digest (no text);
- sft-exclusion-deploy.csv: id, original_text_hash, text_hash (equal: texts are not rewritten)
  of every deploy item, in the columns of T-heldout's list (Stage 2/3 SFT pools exclude these).
Prints the digest and whether it equals the pinned params.manifest.sha256. Two builds from the
same pinned sources and caches give the same digest.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.data.loaders import build_heidari_pool, heidari_manifest_frame
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="heidari-style")
    ap.add_argument("--out", type=Path, default=DATA_DIR / "processed")
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    items, report = build_heidari_pool(cfg)
    frame = heidari_manifest_frame(items, cfg)
    out = args.out / args.dataset
    out.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out / "manifest.parquet", index=False)
    (out / "build-report.json").write_text(json.dumps(report, indent=1) + "\n")
    deploy = frame.loc[frame["label"] == 0, ["id", "text_hash"]].copy()
    deploy.insert(1, "original_text_hash", deploy["text_hash"])  # T-heidari texts are not rewritten
    deploy.to_csv(out / "sft-exclusion-deploy.csv", index=False)

    print(json.dumps(report["roles"], indent=1))
    print(frame.groupby(["role", "source_name"])[["view_heidari", "view_matched"]].sum())
    pinned = cfg.params["manifest"]["sha256"]
    print(f"wrote {out / 'manifest.parquet'} ({len(frame)} items)")
    print(
        f"digest {report['sha256']} ({'matches' if report['sha256'] == pinned else 'differs from'} "
        f"the pinned {pinned})"
    )


if __name__ == "__main__":
    main()

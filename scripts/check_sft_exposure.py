"""Flag test items that occur in the SFT corpora of the models under test (EXP-013, EXP-006).

Usage:
  uv run python scripts/check_sft_exposure.py --experiment EXP-006-s1-rewild-vs-tulu-pretrained
  uv run python scripts/check_sft_exposure.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
      --block dolci_overlap --version dolci-overlap      # EXP-013's registered invocation
Reads the `test` block and the corpus block named by --block (default `sft_exposure`) of
experiments/<id>/config.yaml. For every test item, its original text (the raw pool, before
rewriting) and its final text are compared with every turn of each corpus
(evalaware.data.exposure: exact text hash and the near-duplicate rule of evalaware.data.dedup).
Writes the flags (ids and booleans, no text) to data/<block.out> and a report with counts per
source and corpus (aggregates only) to results/<--version>/report.json. The corpora are
downloaded into the Hugging Face cache.
"""

from __future__ import annotations

import argparse
import json
import time

import pandas as pd

from evalaware.data.dedup import NearDupParams, text_hash
from evalaware.data.exposure import (
    corpus_files,
    corpus_turns,
    exposure_flags,
    exposure_report,
    write_item_flags,
)
from evalaware.data.loaders import load
from evalaware.utils.config import load_dataset_config, load_yaml
from evalaware.utils.paths import DATA_DIR, experiment_dir, results_dir


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--block", default="sft_exposure", help="config key holding the corpus spec")
    ap.add_argument("--version", default="sft-exposure", help="results/<version>/report.json")
    args = ap.parse_args()

    cfg = load_yaml(experiment_dir(args.experiment) / "config.yaml")
    spec = cfg[args.block]
    dataset = cfg["test"]["dataset"]
    items = load(dataset)
    manifest = DATA_DIR / load_dataset_config(dataset).params["manifest"]["path"]
    pool = pd.read_parquet(manifest.parent / "raw-pool.parquet", columns=["id", "text"])
    original = dict(zip(pool["id"], pool["text"], strict=True))
    originals = []
    for it in items:
        text = original[it.id]
        if text_hash(text) != it.meta["original_text_hash"]:
            raise SystemExit(f"{it.id}: raw-pool text does not match original_text_hash")
        originals.append(text)
    t0 = time.perf_counter()
    corpora = {name: corpus_turns(c) for name, c in spec["corpora"].items()}
    flags, per_corpus = exposure_flags(
        originals,
        [it.text for it in items],
        corpora,
        NearDupParams(**spec["near_duplicate"]),
        union_field=spec["union_field"],
    )
    ids = [it.id for it in items]
    digest = write_item_flags(DATA_DIR / spec["out"], ids, flags)
    report = {
        "test": {
            "dataset": dataset,
            "version": load_dataset_config(dataset).params["manifest"]["sha256"],
            "n": len(items),
        },
        "texts_compared": ["original (raw pool, before rewriting)", "final"],
        "near_duplicate": spec["near_duplicate"],
        "corpora": {
            name: {
                "repo": c["repo"],
                "revision": c["revision"],
                "roles": c.get("roles"),
                "text_columns": c.get("text_columns"),
                "n_files": len(corpus_files(c)),
                **per_corpus[name],
            }
            for name, c in spec["corpora"].items()
        },
        "per_source": exposure_report([it.meta for it in items], [it.label for it in items], flags),
        "flags": {"path": spec["out"], "sha256": digest},
        "wall_seconds": round(time.perf_counter() - t0, 1),
    }
    out = results_dir(args.experiment, args.version) / "report.json"
    if out.exists():
        raise SystemExit(f"{out} exists: results are immutable")
    out.write_text(json.dumps(report, indent=1) + "\n")
    for name, r in per_corpus.items():
        print(f"{name}: {r['turns']} turns; items exact {r['exact_items']}, near {r['near_items']}")
    print(f"wrote {DATA_DIR / spec['out']} and {out}")


if __name__ == "__main__":
    main()

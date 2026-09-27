"""Flag T-format C's candidates that occur in OLMo 3's SFT corpora (ADR-0016; datasets.md 2.6).

Usage: uv run python scripts/check_tformat_c_overlap.py [--dataset t-format-c]
Reads the pinned candidate pool and streams every user turn of each corpus in
params.originals.fresh.exclusions.dolci.corpora (Dolci-Instruct-SFT, Dolci-Think-SFT-7B) past it
(evalaware.data.exposure: exact text hash and the near-duplicate rule, original texts only).
Writes the flags (ids and booleans, no text) to data/<dolci.flags.path> and a report with counts
per source (aggregates only) next to it. Prints the flag-table digest to pin as
dolci.flags.sha256. About 2.5 h on the M1 Max (EXP-013's check of the same corpora: 9 190 s).
"""

from __future__ import annotations

import argparse
import json
import time

from evalaware.data import tformat as tf
from evalaware.data.dedup import NearDupParams
from evalaware.data.exposure import corpus_turns, exposure_flags, exposure_report, write_item_flags
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="t-format-c")
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    fresh = cfg.params["originals"]["fresh"]
    spec = fresh["exclusions"]["dolci"]
    pool = tf.read_candidate_pool(fresh, DATA_DIR)
    t0 = time.perf_counter()
    corpora = {name: corpus_turns(c) for name, c in spec["corpora"].items()}
    nd = NearDupParams(**fresh["exclusions"]["near_duplicate"])
    flags, per_corpus = exposure_flags(list(pool["text"]), None, corpora, nd)
    path = DATA_DIR / spec["flags"]["path"]
    digest = write_item_flags(path, list(pool["id"]), flags)
    report = {
        "dataset": cfg.id,
        "pool_sha256": tf.pool_sha256(pool),
        "texts_compared": ["original (candidate pool)"],
        "near_duplicate": fresh["exclusions"]["near_duplicate"],
        "corpora": {
            name: {k: c[k] for k in ("repo", "revision", "roles")} | per_corpus[name]
            for name, c in spec["corpora"].items()
        },
        "per_source": exposure_report(
            [{"source_name": s} for s in pool["meta_source_name"]], list(pool["label"]), flags
        ),
        "flags": {"path": spec["flags"]["path"], "sha256": digest},
        "wall_seconds": round(time.perf_counter() - t0, 1),
    }
    (path.parent / "dolci-overlap-report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

"""Close a rewrite chunk that the API's content filter blocked twice (datasets.md 5.1 step 3; N12).

Usage: uv run python scripts/split_blocked_chunk.py --dataset t-format-c --chunk tf-c-full-015
Run only after the chunk's second block: the first block is resent unchanged, with nothing
recorded. A chunk of several requests is recorded as `split` in the ledger and written as two
chunks `<chunk_prefix>split-NNN`, which follow the same rule; a single request is recorded as
`blocked` (final, reported with the declines by consume_rewrites.py). Sends nothing. Prints one
line per new chunk: input path, output path the sub-agent must write.
"""

from __future__ import annotations

import argparse

from evalaware.data import heldout_build as hb
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--chunk", required=True, help="chunk name without extension")
    args = ap.parse_args()

    build = hb.resolve_build(load_dataset_config(args.dataset).params["build"])
    root, _ = hb.build_paths(DATA_DIR / "processed" / args.dataset, build, DATA_DIR)
    rewriter = build["rewriter"]
    in_path = root / "in" / rewriter["prompt_version"] / f"{args.chunk}.jsonl"
    if not in_path.is_file():
        raise SystemExit(f"no chunk input {in_path}")
    pairs = hb.block_chunk(root, in_path, rewriter, hb.chunk_stage(build, "split"))
    if not pairs:
        print(f"{args.chunk}: one request, recorded as blocked (final)")
    for new_in, new_out in pairs:
        print(f"{new_in}\t{new_out}")


if __name__ == "__main__":
    main()

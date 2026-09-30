"""Label one chunk of a blind read with a fresh, isolated Claude Code session (datasets.md 5.2.2).

Usage: uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --split
       uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --chunk N
       uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --merge
`--split` writes the chunks once; `--chunk N` makes one attempt (`blind_reader.read_chunk`: the
session gets only the pinned reader instructions and the chunk's items, in --safe-mode, without
tools or MCP servers, with a minimal environment in an empty directory; every attempt is recorded
and only the first valid read of a chunk is kept); `--merge` merges and freezes the labels.
Prints counts, outcomes and hashes only, never item text. Exit code 1 when an attempt is not
valid (run --chunk N again for a new session, up to the configured attempts).
"""

from __future__ import annotations

import argparse
import json

from evalaware.data import blind_reader as br
from evalaware.data import sft_pilot_run as run


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="rewrite-wildchat-final")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--chunk", type=int)
    group.add_argument("--split", action="store_true")
    group.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    p = run.Pilot(args.config)
    manual = p.conf.pilot["manual"]
    reader = manual["reader"]
    if args.split:
        paths = run.reader_chunks(p, int(reader["chunk_size"]))
        print(json.dumps({"chunks": len(paths)}))
        return 0
    if args.merge:
        print(json.dumps(run.merge_labels(p)))
        return 0
    result = br.read_chunk(
        p.path("manual", "items.jsonl").parent,
        args.chunk,
        reader,
        manual["criteria"],
        manual["failure_cases"],
    )
    print(json.dumps(result))  # outcome, hashes, session and cost; a reason names no item text
    return 0 if result["outcome"] == "valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())

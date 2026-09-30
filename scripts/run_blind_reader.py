"""Label one chunk of a blind read with a fresh, tool-less Claude Code session (datasets.md 5.2.2).

Usage: uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --chunk N
       uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --split
       uv run python scripts/run_blind_reader.py --config rewrite-wildchat-final --merge
The session gets only the pinned reader instructions and the chunk's items on stdin; it has no
tools, no MCP servers and runs in an empty scratch directory, so it cannot open the key, the
verdicts or any other file. Its structured reply is checked and written to
manual/chunks/labels-NN.jsonl (gitignored). Prints counts only, never item text.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile

from evalaware.data import sft_pilot_run as run
from evalaware.data import sft_rewrite as sr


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
    chunk = p.path("manual", "chunks", f"items-{args.chunk:02d}.jsonl")
    items = [json.loads(x) for x in chunk.read_text(encoding="utf-8").splitlines() if x.strip()]
    criteria, cases = manual["criteria"], manual["failure_cases"]
    schema = json.dumps(sr.reader_schema(criteria, cases))
    prompt = sr.reader_prompt(reader["instructions"], items)
    cmd = [
        "claude", "-p", "--model", str(reader["model"]), "--effort", str(reader["effort"]),
        "--output-format", "json", "--json-schema", schema, "--tools", "",
        "--strict-mcp-config", "--no-session-persistence",
    ]  # fmt: skip
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True, cwd=empty, check=False
        )
    if done.returncode != 0:
        raise SystemExit(f"reader session failed with exit code {done.returncode}")
    out = json.loads(done.stdout)
    if out.get("is_error") or "structured_output" not in out:
        raise SystemExit(f"reader session returned no structured output: {out.get('subtype')}")
    labels = sr.reader_labels(out["structured_output"], [i["item"] for i in items], criteria, cases)
    dest = p.path("manual", "chunks", f"labels-{args.chunk:02d}.jsonl")
    dest.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in labels), "utf-8")
    print(
        json.dumps(
            {
                "chunk": args.chunk,
                "items": len(labels),
                "session": out.get("session_id"),
                "cost_usd": out.get("total_cost_usd"),
                "turns": out.get("num_turns"),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

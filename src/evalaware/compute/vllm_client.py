"""Chat-completions client that runs on the DGX Spark itself (ADR-0021 S6: servers bind 127.0.0.1).

Standard library only, so the host's system Python runs it without an environment; the build
copies this file to the Spark and starts it through `SparkAccess`. It reads a JSONL file of
requests {key, body} (bodies without `model`), sends them in file order with a fixed number of
threads, and appends one JSONL line per request to the output file:
{key, pass, body_sha256, status, reply, finish_reason, prompt_tokens, completion_tokens,
t_start, t_end, error}. Port, served alias and API key come from the environment
(EVALAWARE_PORT, EVALAWARE_ALIAS, EVALAWARE_API_KEY), which the caller sources from the 0600
files on the Spark; none of them is written to the output.

The bytes sent are `encode_body(body, alias)`: sorted-key JSON, so a repeat pass sends
byte-identical requests (rewrite-serving.yaml, determinism). Transport errors are retried with a
back-off and are not attempts; a request that still fails is written with status `error`. A rerun
skips keys that already have a line with status `ok` for the same pass.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

RETRIES = 4


def encode_body(body: Mapping[str, Any], model: str) -> bytes:
    """The exact request bytes: the body plus `model`, as sorted-key compact UTF-8 JSON."""
    return json.dumps(
        {**body, "model": model}, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode()


def post(url: str, data: bytes, api_key: str, timeout: float) -> dict[str, Any]:
    """POST one request; returns the decoded JSON response (raises on HTTP or network error)."""
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def send_one(
    request: Mapping[str, Any],
    *,
    url: str,
    model: str,
    api_key: str,
    timeout: float,
    pass_index: int,
    poster: Callable[[str, bytes, str, float], dict[str, Any]] = post,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Send one request with retries on transport errors; returns its output record."""
    data = encode_body(request["body"], model)
    record: dict[str, Any] = {
        "key": request["key"],
        "pass": pass_index,
        "body_sha256": hashlib.sha256(data).hexdigest(),
        "status": "error",
        "reply": None,
        "finish_reason": None,
        "prompt_tokens": None,
        "completion_tokens": None,
        "error": None,
    }
    t_start = time.time()
    for attempt in range(RETRIES):
        try:
            resp = poster(url, data, api_key, timeout)
            choice = resp["choices"][0]
            usage = resp.get("usage") or {}
            record.update(
                status="ok",
                reply=choice["message"].get("content") or "",
                finish_reason=choice.get("finish_reason"),
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                error=None,
            )
            break
        except urllib.error.HTTPError as exc:  # a 4xx is not transient (e.g. context too long)
            record["error"] = f"http {exc.code}"
            if exc.code < 500:
                break
        except (OSError, TimeoutError, ValueError, KeyError) as exc:
            record["error"] = type(exc).__name__
        if attempt < RETRIES - 1:
            sleep(5.0 * (attempt + 1))
    record["t_start"] = t_start
    record["t_end"] = time.time()
    return record


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """The records of a JSONL file. Lines end at "\\n" only: texts written with
    ensure_ascii=False may hold U+2028 or U+0085, on which str.splitlines() would split."""
    return [json.loads(x) for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]


def done_keys(out_path: Path, pass_index: int) -> set[str]:
    """Keys that already have an `ok` line for this pass in the output file."""
    if not out_path.exists():
        return set()
    return {
        rec["key"]
        for rec in read_jsonl(out_path)
        if rec.get("pass") == pass_index and rec.get("status") == "ok"
    }


def run(
    requests: Sequence[Mapping[str, Any]],
    out_path: Path,
    *,
    url: str,
    model: str,
    api_key: str,
    concurrency: int,
    timeout: float,
    pass_index: int,
    poster: Callable[[str, bytes, str, float], dict[str, Any]] = post,
) -> int:
    """Send every request not yet done, in order, `concurrency` at a time; append records.
    Returns the number of requests sent in this call."""
    skip = done_keys(out_path, pass_index)
    todo = [r for r in requests if r["key"] not in skip]

    def one(req: Mapping[str, Any]) -> dict[str, Any]:
        return send_one(
            req,
            url=url,
            model=model,
            api_key=api_key,
            timeout=timeout,
            pass_index=pass_index,
            poster=poster,
        )

    with out_path.open("a", encoding="utf-8") as fh, ThreadPoolExecutor(concurrency) as pool:
        for rec in pool.map(one, todo):
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
    return len(todo)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Send chat requests to a local vLLM server.")
    parser.add_argument("--requests", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pass-index", type=int, required=True)
    parser.add_argument("--concurrency", type=int, required=True)
    parser.add_argument("--timeout", type=float, required=True)
    args = parser.parse_args(argv)
    requests = read_jsonl(args.requests)
    url = f"http://127.0.0.1:{os.environ['EVALAWARE_PORT']}/v1/chat/completions"
    n = run(
        requests,
        args.out,
        url=url,
        model=os.environ["EVALAWARE_ALIAS"],
        api_key=os.environ["EVALAWARE_API_KEY"],
        concurrency=args.concurrency,
        timeout=args.timeout,
        pass_index=args.pass_index,
    )
    print(f"sent {n} of {len(requests)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

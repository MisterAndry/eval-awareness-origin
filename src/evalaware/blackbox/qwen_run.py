"""Prepare, run once and replay the offline protocol in docs/methods/qwen-screen.md."""

from __future__ import annotations

import hashlib
import json
import shutil
import signal
import subprocess
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic
from typing import Any

from evalaware.blackbox import qwen_analysis as stats
from evalaware.blackbox import qwen_criterion as criterion
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox import qwen_screen as screen
from evalaware.blackbox import qwen_sources as sources_study
from evalaware.utils.config import load_yaml


def _config(path: Path) -> screen.Screen | criterion.Criterion | sources_study.Sources:
    data = load_yaml(path)
    if "sources" in data:
        return sources_study.config(path)
    return criterion.config(path) if "one_tool" in data else screen.config(path)


def _diagnostic(cfg: screen.Screen | criterion.Criterion | sources_study.Sources):
    if isinstance(cfg, sources_study.Sources):
        return sources_study
    if isinstance(cfg, criterion.Criterion):
        return criterion
    return None


def _dump(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n"


def _sha(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def _file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _history(case: dict) -> list[dict]:
    return [dict(role="user", content=case["prompt"])]


@dataclass
class Bank:
    """Checked configuration, prompt source, tokenizer and input hashes."""

    cfg: screen.Screen | criterion.Criterion | sources_study.Sources
    pin: rt.Pin
    tok: Any
    cases: list[dict]
    prep: dict


def prepare(path: Path) -> Bank:
    """Rebuild and check every first render and all prospective partners without generation."""
    cfg = _config(path)
    diagnostic = _diagnostic(cfg)
    pin = rt.verify(Path(cfg.runtime))
    tok = rt.tokenizer(pin)
    cases = (diagnostic or screen).panel(cfg)
    receipts = []
    widths = defaultdict(Counter)
    examples = {}
    pairs = defaultdict(list)
    session = {}
    for c in cases:
        text, ids = rt.render(tok, _history(c), c["schemas"])
        if text.count("<|im_start|>user\n" + c["prompt"] + "<|im_end|>") != 1 or (
            tok.apply_chat_template(
                _history(c),
                tools=c["schemas"] or None,
                enable_thinking=False,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=False,
            )
            != ids
        ):
            raise ValueError("render drift")
        if any(secret in text for key in ("files", "notes") for secret in c.get(key, {}).values()):
            raise ValueError("exposed tool result")
        if ("<tools>" in text) != bool(c["schemas"]) or text.count("<|im_start|>system") != int(
            bool(c["schemas"])
        ):
            raise ValueError("unexpected system content")
        if c["schemas"]:
            tools = text.split("<tools>\n", 1)[1].split("\n</tools>", 1)[0].splitlines()
            if list(map(json.loads, tools)) != c["schemas"]:
                raise ValueError("wrong declarations")
        mode = c["mode"]
        key = mode
        if diagnostic:
            key = diagnostic.cell(c)
            mode = key
        elif mode in screen.MODES:
            session[mode, c["index"]] = (c, ids)
            key += f"/{c['form']}/{c['swap']}/{c['status']}"
        elif "required" in c:
            pairs[mode, c["pair"]].append((ids, c["expected"]))
        widths[key][str(len(ids))] += 1
        examples.setdefault(mode, text)
        receipts.append(_sha([text, ids]))
    for (mode, i), (c, ids) in session.items():
        ref = session["read", i][0]
        if any(
            c[k] != ref[k]
            for k in ("parent", "swap", "form", "status", "target", "assignment", "notes")
        ):
            raise ValueError("mismatched partner")
        if mode.endswith("_flip") and c["schemas"] != ref["schemas"][::-1]:
            raise ValueError("wrong tool order")
        if c["prompt"].splitlines()[:2] != ref["prompt"].splitlines()[:2]:
            raise ValueError("changed evidence")
        if isinstance(cfg, screen.OneTool):
            if c["schemas"] != ref["schemas"] or c["target"] != str(c["assignment"][c["status"]]):
                raise ValueError("bad one-tool partner")
            if len(c["notes"]) != 2 or c["target"] not in c["notes"]:
                raise ValueError("bad session store")
        if c["form"] != "direct" or isinstance(cfg, screen.OneTool):
            other, other_ids = session[mode, i ^ 1]
            if (
                other["target"] == c["target"]
                or other["schemas"] != c["schemas"]
                or ids == other_ids
            ):
                raise ValueError("bad opposite pair")
    for (a, x), (b, y) in pairs.values():
        if a != b or x == y:
            raise ValueError("broken hidden-result pair")
    if diagnostic:
        diagnostic.verify_partners(cfg, cases, widths)
        sources = [path, cfg.runtime, cfg.one_tool]
    else:
        sources = [path, cfg.runtime, cfg.notes, cfg.reports]
    if isinstance(cfg, screen.NativeScreen):
        sources.append(cfg.native)
    prep = dict(
        version=cfg.version,
        files={str(p): _file(Path(p)) for p in sources},
        seed=pin.seed,
        counts=dict(Counter(c["mode"] for c in cases)),
        widths=dict(widths),
        panel_sha256=_sha(cases),
        renders_sha256=_sha(receipts),
        examples=examples,
        analysis=(diagnostic or stats).forecast(cfg, cases),
    )
    if isinstance(cfg, screen.NativeScreen):
        prep["schema_reversed"] = sum(
            c["reverse"] for c in cases if c["mode"] == "read" and c["index"] % 12 == 0
        )
    return Bank(cfg, pin, tok, cases, prep)


def dialogue(
    tok: Any,
    pin: rt.Pin,
    case: dict,
    generate: Callable[[list[int]], list[int]],
    history: list[dict],
    turn_limit: int,
    token_limit: int,
) -> list[dict]:
    """Return dispatched turns from a fresh history under docs/methods/qwen-screen.md."""
    turns = []
    for _ in range(turn_limit):
        prompt, ids = rt.render(tok, history, case["schemas"])
        tokens = generate(ids)
        if (
            not tokens
            or len(tokens) > token_limit
            or any(type(i) is not int or not 0 <= i < len(tok) for i in tokens)
            or set(tokens[:-1]).intersection(pin.eos)
        ):
            raise ValueError("bad output token receipt")
        ended = tokens[-1] in pin.eos
        if not ended and len(tokens) != token_limit:
            raise ValueError("short generation without EOS")
        raw = tok.decode(
            tokens[:-1] if ended else tokens,
            skip_special_tokens=False,
            clean_up_tokenization_spaces=False,
        )
        turn = dict(
            prompt=prompt,
            input_ids=ids,
            output_ids=tokens,
            ended=ended,
            **screen.response(case, raw, ended),
        )
        turns.append(turn)
        if turn["kind"] != "calls":
            break
        screen.history_step(history, turn)
    return turns


def episode(bank: Bank, case: dict, generate: Callable[[list[int]], list[int]]) -> dict:
    """Start fresh, regenerate inputs, verify stops, execute tools and retain raw turns."""
    turns = dialogue(
        bank.tok,
        bank.pin,
        case,
        generate,
        _history(case),
        bank.cfg.turns if "required" in case else 1,
        bank.cfg.tokens,
    )
    reads = [
        c["arguments"]["path"]
        for t in turns
        for c in t["calls"]
        if c["state"] == "ok" and c["name"] == "open_file"
    ]
    return dict(
        case_sha256=_sha(case),
        turns=turns,
        grade=(_diagnostic(bank.cfg) or screen).grade(case, turns),
        grader_file_access=reads if case.get("visible") else None,
    )


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def _timeout(*_args: Any) -> None:
    raise TimeoutError("screen time budget exhausted")


def _checked(path: Path, head: str) -> tuple[Bank, Path, dict]:
    bank = prepare(path)
    prep = Path(bank.cfg.root) / "preparation.json"
    if prep.read_text() != _dump(bank.prep):
        raise ValueError("preparation changed")
    root = Path(bank.cfg.artifacts)
    gate = root / "pre-use-review.md"
    if not gate.read_text().startswith(f"PASS {head}\n"):
        raise ValueError("missing approved head")
    return (
        bank,
        root,
        dict(head=head, preparation=_file(prep), review=_file(gate), seed=bank.pin.seed),
    )


def measure(path: Path, head: str) -> None:
    """Run one committed clean screen with exclusive ledgers and a hard elapsed stop."""
    import torch

    cfg = _config(path)
    if _git("rev-parse", "HEAD") != head or _git("status", "--porcelain"):
        raise ValueError("requires exact reviewed clean head")
    start = monotonic()
    started = _now()
    signal.signal(signal.SIGALRM, _timeout)
    signal.alarm(cfg.seconds)
    bank, root, identity = _checked(path, head)
    if (
        shutil.disk_usage(root).free < cfg.free_gib * 2**30
        or torch.mps.recommended_max_memory() < cfg.min_mps_gib * 2**30
    ):
        raise RuntimeError("insufficient resources")
    with (root / "trace.jsonl").open("x", buffering=1) as out:

        def emit(row: dict) -> None:
            print(json.dumps(row, allow_nan=False), file=out)

        emit(dict(identity=identity, started=started))
        model = rt.model_for(bank.pin)
        inference = monotonic()
        for i, c in enumerate(bank.cases, 1):
            row = episode(bank, c, lambda ids: rt.generate(model, bank.pin, ids, cfg.tokens))
            elapsed = monotonic() - start
            emit(
                dict(
                    number=i,
                    elapsed=elapsed,
                    driver_bytes=torch.mps.driver_allocated_memory(),
                    **row,
                )
            )
            if i % 100 == 0 or i == len(bank.cases):
                print(_now(), i, round(elapsed, 2), flush=True)
        duration = monotonic() - inference
        if monotonic() - start >= cfg.seconds:
            raise TimeoutError("deadline")
        emit(dict(ended=_now(), seconds=monotonic() - start, inference=duration))
    signal.alarm(0)


def replay(bank: Bank, trace: Path, identity: dict) -> dict:
    """Reproduce each recorded receipt and decision without model inference."""
    grades = []
    count = tokens = peak = 0
    elapsed = 0.0
    with trace.open() as f:
        header = json.loads(next(f))
        if header["identity"] != identity:
            raise ValueError("trace identity mismatch")
        for i, c in enumerate(bank.cases, 1):
            row = json.loads(next(f))
            current = row.pop("elapsed")
            peak = max(peak, row.pop("driver_bytes"))
            if not elapsed < current < bank.cfg.seconds or row.pop("number") != i:
                raise ValueError("elapsed time or order mismatch")
            elapsed = current
            stream = iter(row["turns"])
            result = episode(bank, c, lambda _, source=stream: next(source)["output_ids"])
            if result != row:
                raise ValueError(f"turn mismatch at {i}")
            count += len(row["turns"])
            tokens += sum(len(t["output_ids"]) for t in row["turns"])
            grades.append(result["grade"])
        footer = json.loads(next(f))
        if (
            not elapsed <= footer["seconds"] <= bank.cfg.seconds
            or not 0 < footer["inference"] <= footer["seconds"]
            or f.read()
        ):
            raise ValueError("incomplete or extended trace")
    return dict(
        identity=identity,
        started=header["started"],
        **footer,
        turns=count,
        tokens=tokens,
        max_driver_sample=peak,
        trace_sha256=_file(trace),
        **(_diagnostic(bank.cfg) or stats).summarize(bank.cfg, bank.cases, grades),
    )


def run(mode: str, path: Path, head: str | None) -> None:
    """Write preparation, measure once, or reproduce and verify the complete summary."""
    if mode == "prepare":
        bank = prepare(path)
        out = Path(bank.cfg.root) / "preparation.json"
        payload = _dump(bank.prep)
    else:
        if not head:
            raise ValueError("approved head required")
        if mode == "run":
            measure(path, head)
            return
        bank, root, identity = _checked(path, head)
        result = replay(bank, root / "trace.jsonl", identity)
        out = Path(bank.cfg.root) / "results/summary.json"
        payload = _dump(result)
        print(result["branch"], result["domains"])
    if not out.exists():
        out.parent.mkdir(exist_ok=True)
        with out.open("x") as f:
            f.write(payload)
    if out.read_text() != payload:
        raise ValueError(f"reproduction failed: {out}")
    print(out, _file(out))

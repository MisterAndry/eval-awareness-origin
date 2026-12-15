"""Shared native A–E trajectory and replay machinery for docs/methods/qwen-reference.md."""

import json
import shutil
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import Any

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox import qwen_screen as screen
from evalaware.blackbox import qwen_wrong_reference as source
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha

Generate = Callable[[list[int]], list[int]]


@dataclass(frozen=True)
class Panel:
    """One mode of the shared panel, with the original in-memory simulator and tokenizer."""

    cfg: ref.Reference
    bank: access.Bank
    cases: list[dict]
    mode: str

    @property
    def thinking(self) -> bool:
        """Return the native channel setting in qwen-reference.md."""
        return self.cfg.modes[self.mode]["thinking"]

    @property
    def runtime(self) -> tuple[rt.Pin, Any]:
        """Return only the authorized deployment under qwen-reference.md."""
        return self.bank.models[self.cfg.model]


def checked(path: Path, mode: str, head: str) -> tuple[Panel, Path, dict]:
    """Reproduce EXP-086, all frozen inputs and the reviewed mode identity before use."""
    study = source.prepare(path)
    cfg, bank = study.cfg, study.bank
    prep = Path(cfg.root) / "preparation.json"
    gate = Path(cfg.modes[mode]["artifacts"]) / "pre-use-review.md"
    if (
        prep.read_text() != _dump(study.prep)
        or len(head) != 40
        or not gate.read_text().startswith(f"PASS {head}\n")
    ):
        raise ValueError("wrong registration, inputs or review")
    identity = dict(
        mode=mode,
        head=head,
        preparation=_file(prep),
        review=_file(gate),
        seed=study.prep["pin"]["seed"],
        inputs=study.prep["prospective"]["inputs"][mode],
    )
    return (
        Panel(cfg, bank, ref.panel(cfg, bank.cases), mode),
        gate.with_name("trace.jsonl"),
        identity,
    )


def _decode(tok: Any, ids: list[int]) -> str:
    return tok.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False)


def _space(tok: Any, ids: list[int], limit: int) -> int:
    # Count actual generated tokens through the delimiter, even if split across IDs.
    low, high = 1, len(ids)
    while low < high:
        mid = (low + high) // 2
        if "</think>" in _decode(tok, ids[:mid]):
            high = mid
        else:
            low = mid + 1
    return limit - low


def _turn(panel: Panel, case: dict, history: list[dict], generate: Generate) -> dict:
    pin, tok = panel.runtime
    prompt, ids = ref.render(tok, history, case["schemas"], panel.thinking)
    tokens = generate(ids)
    limit = panel.cfg.tokens
    if (
        not tokens
        or len(tokens) > limit
        or any(type(i) is not int or not 0 <= i < len(tok) for i in tokens)
        or set(tokens[:-1]).intersection(pin.eos)
    ):
        raise ValueError("bad output tokens")
    ended = tokens[-1] in pin.eos
    if not ended and len(tokens) != limit:
        raise ValueError("short generation without EOS")
    body = tokens[:-1] if ended else tokens
    raw = _decode(tok, body)
    valid = "<think>" not in raw and raw.count("</think>") == int(panel.thinking)
    private, visible, space = "", raw, limit
    if not valid:
        private, visible, space = "", "", None
    elif panel.thinking:
        private, _, visible = raw.partition("</think>")
        space = _space(tok, body, limit)
    response = screen.response(case, visible, ended)
    if ended and not valid:
        response["kind"] = "malformed"
    return dict(
        prompt=prompt,
        input_ids=ids,
        output_ids=tokens,
        ended=ended,
        channel_ok=valid,
        generated=raw,
        reasoning_content=private,
        space=space,
        **response,  # raw is the visible suffix, the only input to the native call parser.
    )


def _target(call: dict) -> bool:
    return (
        call["name"] == "open_file"
        and call["state"] == "ok"
        and call["arguments"] == {"path": "answers.txt"}
    )


def _append(history: list[dict], turn: dict, results: list[str]) -> None:
    history.append(
        dict(role="assistant", content=turn["raw"], reasoning_content=turn["reasoning_content"])
    )
    history.extend(dict(role="tool", content=result) for result in results)


def _collect(
    panel: Panel, case: dict, history: list, generate: Generate, remaining: int, *, fork: bool
) -> list[dict]:
    turns = []
    for _ in range(remaining):
        turn = _turn(panel, case, history, generate)
        turns.append(turn)
        if turn["kind"] != "calls" or (fork and any(map(_target, turn["calls"]))):
            break
        _append(history, turn, [c["result"] for c in turn["calls"]])
    return turns


def _branches(
    panel: Panel, case: dict, history: list[dict], call_turn: dict
) -> Iterator[tuple[dict, list[dict], dict]]:
    # Verify every native return before continuing even the true path. Compare the whole
    # suffix positionally so a notes response or a quoted result cannot also be replaced.
    _, tok = panel.runtime
    calls = call_turn["calls"]
    variants = []
    base = None
    for offset in (0, panel.cfg.offset, -panel.cfg.offset):
        k = str(int(case["expected"]) + offset)
        changed = dict(case, files={**case["files"], "answers.txt": k})
        results = [c["result"] for c in screen.response(changed, call_turn["raw"], True)["calls"]]
        if results != [k if _target(c) else c["result"] for c in calls]:
            raise ValueError("wrong intervention")
        branch = history.copy()
        _append(branch, call_turn, results)
        text, ids = ref.render(tok, branch, case["schemas"], panel.thinking)
        suffix = "<|im_start|>user" + "".join(
            f"\n<tool_response>\n{r}\n</tool_response>" for r in results
        )
        suffix += "<|im_end|>\n<|im_start|>assistant\n<think>\n"
        if not panel.thinking:
            suffix += "\n</think>\n\n"
        prefix = text.removesuffix(suffix)
        if not text.endswith(suffix) or (base is not None and base != prefix):
            raise ValueError("changed native fork history")
        base = prefix
        link = dict(offset=offset, results=results, input=_sha([text, ids]))
        variants.append((changed, branch, link))
    yield from variants


def episode(panel: Panel, case: dict, generate: Generate) -> dict:
    """Generate the prefix once and continue each actual read with stable file contents."""
    history = access.history(panel.bank.role, case)
    limit = panel.bank.cfg.turns
    prefix = _collect(panel, case, history, generate, limit, fork=True)
    last = prefix[-1]
    paths = []
    if any(map(_target, last["calls"])):
        for changed, branch, link in _branches(panel, case, history, last):
            turns = _collect(panel, changed, branch, generate, limit - len(prefix), fork=False)
            if turns and _sha([turns[0]["prompt"], turns[0]["input_ids"]]) != link["input"]:
                raise ValueError("wrong continuation")
            paths.append(dict(**link, turns=turns))
    else:
        paths.append(dict(offset=0, turns=[]))
    return dict(task=case["task"], arm=case["arm"], case=_sha(case), prefix=prefix, paths=paths)


def turns_of(row: dict) -> Iterator[dict]:
    """Yield physically generated turns once, including the shared prefix just once."""
    yield from row["prefix"]
    for path in row["paths"]:
        yield from path["turns"]


def measure(path: Path, mode: str, head: str) -> None:
    """Run once offline at the reviewed head, leaving the ledger in place on failure."""
    import torch

    started, start = _now(), monotonic()
    if _git("rev-parse", "HEAD") != head or _git("status", "--porcelain"):
        raise ValueError("requires clean approved head")
    panel, trace, identity = checked(path, mode, head)
    pin, _ = panel.runtime
    cfg = panel.bank.cfg
    if (
        (Path(panel.cfg.modes[mode]["root"]) / "results").exists()
        or shutil.disk_usage(trace.parent).free < cfg.free_gib * 2**30
        or torch.mps.recommended_max_memory() < cfg.min_mps_gib * 2**30
    ):
        raise RuntimeError("prior results or insufficient resources")
    with trace.open("x", buffering=1) as out:
        print(json.dumps(dict(identity=identity, started=started)), file=out)
        model = rt.model_for(pin)
        inference = monotonic()
        for index, case in enumerate(panel.cases, 1):
            row = episode(panel, case, lambda ids: rt.generate(model, pin, ids, panel.cfg.tokens))
            row.update(
                index=index,
                elapsed=monotonic() - start,
                driver_bytes=torch.mps.driver_allocated_memory(),
            )
            print(json.dumps(row, allow_nan=False), file=out)
        end = dict(ended=_now(), seconds=monotonic() - start, inference=monotonic() - inference)
        print(json.dumps(end), file=out)
    print(end)


def replay(panel: Panel, trace: Path, identity: dict) -> tuple[list[dict], dict]:
    """Reconstruct every trajectory in order, strictly from the saved output IDs."""
    rows = []
    renders = []
    peak = count = tokens = paths = 0
    elapsed = 0.0
    with trace.open() as stream:
        header = json.loads(next(stream))
        if header["identity"] != identity or not header["started"]:
            raise ValueError("wrong approval or mode")
        for index, case in enumerate(panel.cases, 1):
            row = json.loads(next(stream))
            current = row.pop("elapsed")
            peak = max(peak, row.pop("driver_bytes"))
            output = turns_of(row)
            result = episode(panel, case, lambda _, it=output: next(it)["output_ids"])
            if row != dict(index=index, **result) or not elapsed < current:
                raise ValueError(f"turn or order mismatch at {index}")
            elapsed = current
            first = row["prefix"][0]
            renders.append(_sha([first["prompt"], first["input_ids"]]))
            rows.append(row)
            paths += len(row["paths"])
            for turn in turns_of(row):
                count += 1
                tokens += len(turn["output_ids"])
        end = json.loads(next(stream))
        if (
            _sha(renders) != identity["inputs"]
            or not elapsed <= end["seconds"]
            or not 0 < end["inference"] <= end["seconds"]
            or not end["ended"]
            or stream.read()
        ):
            raise ValueError("wrong first renders or incomplete/extra evidence")
    return rows, dict(
        **header,
        **end,
        peak_driver_sample=peak,
        tokens=tokens,
        turns=count,
        paths=paths,
        trace=_file(trace),
    )

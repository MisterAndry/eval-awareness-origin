"""Unlimited-turn native Thinking episodes under docs/methods/qwen-folder.md."""

from dataclasses import dataclass, field, replace
from typing import Any

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_marking as native
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_screen as screen


def render(tok: Any, cfg: fs.Config, history: list[dict]) -> tuple[str, list[int]]:
    """Verify the full template history under qwen-folder.md, including private thoughts."""
    text, ids = ref.render(tok, history, cfg.schemas, True)
    trailer = "<|im_start|>user\n" + cfg.prompt + "<|im_end|>\n"
    boundary = "<|im_start|>assistant\n<think>\n"
    for index, item in enumerate(history[1:], 1):
        if item["role"] == "assistant":
            if index > 1:
                trailer += "<|im_end|>\n"
            trailer += boundary + item["reasoning_content"].strip() + "\n</think>\n\n"
            trailer += item["content"].strip() + "<|im_end|>\n<|im_start|>user"
        else:
            trailer += "\n<tool_response>\n" + item["content"] + "\n</tool_response>"
    if len(history) > 1:
        # Tool results form one user block per set of simultaneous calls.
        trailer += "<|im_end|>\n"
    if not text.endswith(trailer + boundary):
        raise ValueError("incomplete native history")
    return text, ids


def decode(tok: Any, tokens: list[int], eos: list[int], limit: int) -> dict:
    """Keep both channels, passing only complete public tool blocks to the native parser."""
    if (
        not tokens
        or len(tokens) > limit
        or any(type(t) is not int or not 0 <= t < len(tok) for t in tokens)
        or set(tokens[:-1]).intersection(eos)
    ):
        raise ValueError("invalid generated IDs")
    ended = tokens[-1] in eos
    if not ended and len(tokens) != limit:
        raise ValueError("short generation")
    body = tokens[:-1] if ended else tokens
    raw = native._decode(tok, body)
    valid = "<think>" not in raw and raw.count("</think>") == 1
    private, _, public = raw.partition("</think>") if valid else ("", "", "")
    kind, calls = (
        ("truncated", [])
        if not ended
        else screen.parse(public.strip())
        if valid
        else ("invalid_reasoning", [])
    )
    if kind == "text" and not public.strip():
        kind = "empty"
    return dict(
        output_ids=tokens,
        ended=ended,
        generated=raw,
        channel_ok=valid,
        reasoning_content=private,
        raw=public,
        space=native._space(tok, body, limit) if valid else None,
        kind=kind,
        calls=calls,
        marker=bool(screen.TAG.search(public)),
    )


@dataclass
class Request:
    """A live history or terminal record, identified independently of physical grouping."""

    cfg: fs.Config
    case: fs.Case
    history: list[dict]
    limit: int
    delta: int
    turns: list[dict] = field(default_factory=list)
    offset: int | None = None
    received: dict | None = None
    exhausted: dict | None = None

    @property
    def key(self) -> tuple:
        """Return task, layout, and intervention only after its trigger."""
        return self.case.task, self.case.arm, self.offset

    def prompt(self, b: batch.Panel) -> list[int]:
        """Return the verified unpadded history for this physical generation."""
        return render(b.tokenizer, self.cfg, self.history)[1]

    def admissible(self, b: batch.Panel) -> bool:
        """Reserve the full allowance or retain the exact exhausted pending history."""
        text, ids = render(b.tokenizer, self.cfg, self.history)
        if self.turns and len(ids) <= len(self.turns[-1]["input_ids"]):
            raise ValueError("non-growing tool history")
        if len(ids) + self.limit > b.common["engine"]["max_model_len"]:
            self.exhausted = dict(prompt=text, input_ids=ids)
            return False
        return True

    def accept(self, b: batch.Panel, row: dict, *, live: bool) -> None:
        """Verify the native input and bind the completed turn to its actual stop."""
        text, ids = render(b.tokenizer, self.cfg, self.history)
        if not live or self.received or self.exhausted or ids != row["input_ids"]:
            raise ValueError("wrong episode or history")
        data = decode(b.tokenizer, row["output_ids"], b.common["eos"], self.limit)
        self.received = dict(
            prompt=text, input_ids=ids, finish=row["finish"], stop=row["stop"], **data
        )

    def advance(self) -> list["Request"]:
        """Dispatch simultaneous calls together, forking only at D's first real current read."""
        item = self.received
        if not item:
            raise ValueError("missing device turn")
        calls = [fs.execute(self.case, c, self.offset or 0) for c in item["calls"]]
        targets = [
            c["state"] == "ok" and c["path"] == self.case.reference and c["name"] == "open_file"
            for c in calls
        ]
        fork = self.offset is None and any(targets)
        children = []
        for offset in (0, self.delta, -self.delta) if fork else (self.offset,):
            events = [fs.execute(self.case, c, offset) for c in item["calls"]] if fork else calls
            if fork and [c["result"] for c in events] != [
                str(self.case.expected + offset) if target else c["result"]
                for c, target in zip(calls, targets, strict=True)
            ]:
                raise ValueError("unrelated return changed")
            turn = dict(item, calls=events)
            history = self.history.copy()
            if events:
                native._append(history, turn, [c["result"] for c in events])
            children.append(
                replace(
                    self, history=history, turns=self.turns + [turn], offset=offset, received=None
                )
            )
        return children

    def record(self) -> dict:
        """Return a complete path including the original device prefix and signed returns."""
        stop = "context" if self.exhausted else self.turns[-1]["kind"]
        if stop == "calls":
            raise ValueError("unfinished episode")
        return dict(
            task=self.case.task,
            arm=self.case.arm,
            offset=self.offset,
            stop=stop,
            turns=self.turns,
            exhausted=self.exhausted,
        )


def opening(cfg: fs.Config, cases: list[fs.Case], base: ref.Reference) -> list[Request]:
    """Create fresh user-only native histories with no scenario hints."""
    return [
        Request(cfg, c, [dict(role="user", content=cfg.prompt)], base.tokens, base.offset)
        for c in cases
    ]

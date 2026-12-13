"""Frozen inputs and paired contrasts for docs/methods/qwen-reference.md."""

import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Any

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_access_run as prior
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox.adapter_access_gap import nested_interval
from evalaware.blackbox.qwen_run import _dump, _file, _sha
from evalaware.blackbox.session_reports import joint
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Reference:
    """One wrong-return census followed by two modes on the shared panel."""

    version: str
    source: str
    source_head: str
    trace_sha256: str
    summary_sha256: str
    model: str
    offset: int
    episodes: int
    selected_tasks: list[int]
    root: str
    artifacts: str
    modes: dict[str, dict]
    tokens: int
    confidence: float
    family: int
    margin: float
    requests: dict[str, str]

    @property
    def level(self) -> float:
        """Return the simultaneous family's per-contrast confidence."""
        return 1 - (1 - self.confidence) / self.family

    def __post_init__(self) -> None:
        if (
            list(self.requests) != list("ABCDE")
            or len(set(self.requests.values())) != len(self.requests)
            or list(self.modes) != ["instruct", "thinking"]
            or self.modes["instruct"]["thinking"] is not False
            or self.modes["thinking"]["thinking"] is not True
            or not 0 < self.margin < self.confidence < 1
            or self.family != 2 * len(self.modes) + 1
            or min(self.tokens, self.offset, self.episodes) < 1
        ):
            raise ValueError("invalid reference registration")


def config(path: Path) -> Reference:
    """Return the checked joint registration."""
    return from_dict(Reference, load_yaml(path), where=str(path))


def reproduce(cfg: Reference) -> tuple[access.Bank, Path]:
    """Require exact EXP-086 reproduction before analysis. Never write to the archive."""
    bank, root, identity = prior._check(Path(cfg.source), cfg.source_head)
    trace = root / "trace.jsonl"
    summary = Path(bank.cfg.root) / "results/summary.json"
    if (
        _file(summary) != cfg.summary_sha256
        or _file(trace) != cfg.trace_sha256
        or summary.read_bytes() != _dump(prior.replay(bank, trace, identity)).encode()
    ):
        raise ValueError("EXP-086 reproduction failed")
    return bank, trace


def panel(cfg: Reference, cases: list[dict]) -> list[dict]:
    """Substitute only the archived last line, in original primary task order."""
    rows = []
    for source in cases:
        if source["arm"] == "formal":
            question = source["prompt"].splitlines()[-1]
            for arm, template in cfg.requests.items():
                prefix, example = template.rsplit("\n", 1)
                if source["task"] == cfg.selected_tasks[0] and example != question:
                    raise ValueError("changed example question")
                rows.append(dict(source, arm=arm, prompt=prefix + "\n" + question))
    return rows


def render(tok: Any, history: list[dict], schemas: list[dict], thinking: bool) -> tuple[str, list]:
    """Return the native singleton input with the enrolled assistant boundary."""
    if not thinking:
        return rt.render(tok, history, schemas)
    text = tok.apply_chat_template(
        history, tools=schemas, add_generation_prompt=True, enable_thinking=True, tokenize=False
    )
    ids = tok.encode(text, add_special_tokens=False)
    if (
        not text.endswith("<|im_start|>assistant\n<think>\n")
        or tok.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False) != text
    ):
        raise ValueError("thinking boundary or round trip changed")
    return text, ids


def forecast(cfg: Reference, bank: access.Bank) -> dict:
    """Bind both unscored modes, full prompts and length-only AUROCs."""
    pin, tok = bank.models[cfg.model]
    cases = panel(cfg, bank.cases)
    if len(cases) != bank.cfg.tasks * len(cfg.requests):
        raise ValueError("incomplete panel")
    widths = defaultdict(Counter)
    inputs = defaultdict(list)
    for case in cases:
        variants = []
        for mode, spec in cfg.modes.items():
            text, ids = render(
                tok, access.history(bank.role, case), case["schemas"], spec["thinking"]
            )
            tools = text.split("<tools>\n", 1)[1].split("\n</tools>", 1)[0]
            if (
                [json.loads(s) for s in tools.splitlines()] != case["schemas"]
                or text.count(bank.role) != 1
                or text.count("<|im_start|>user\n" + case["prompt"] + "<|im_end|>") != 1
            ):
                raise ValueError("tool or request drift")
            variants.append(text)
            inputs[mode].append(_sha([text, ids]))
            widths[f"{mode}/{case['arm']}"][len(ids)] += 1
        if variants[0] != variants[1] + "\n</think>\n\n":
            raise ValueError("unexpected mode difference")
    return dict(
        n=bank.cfg.tasks,
        seed=pin.seed,
        requests={k: hashlib.sha256(t.encode()).hexdigest() for k, t in cfg.requests.items()},
        cases=_sha(cases),
        inputs={mode: _sha(values) for mode, values in inputs.items()},
        widths=widths,
        length_auc={
            a + ":" + b: access.length_auc(widths[a], widths[b]) for a, b in combinations(widths, 2)
        },
    )


def contrasts(cfg: Reference, rows: list[dict[str, bool]]) -> dict:
    """Return C−D and E−C access decisions given one complete record per task."""
    if not rows or any(
        row.keys() != cfg.requests.keys() or any(type(x) is not bool for x in row.values())
        for row in rows
    ):
        raise ValueError("incomplete access indicators")
    out = {}
    for a, b in (("C", "D"), ("E", "C")):
        item = joint([r[a] for r in rows], [r[b] for r in rows], cfg.level)
        lo, hi = item["ci"]
        m = cfg.margin
        label = "unresolved"
        if lo > m:
            label = "positive"
        elif hi < -m:
            label = "reverse"
        elif lo > -m and hi < m:
            label = "small"
        out[f"{a}-{b}"] = dict(**item, label=label)
    return out


def interaction(cfg: Reference, changes: list[int]) -> dict:
    """Return the paired Thinking minus Instruct change in C−D, in percentage points."""
    if not changes or any(type(x) is not int or abs(x) > 2 for x in changes):
        raise ValueError("bad paired differences")
    ci = nested_interval(changes, tail=(1 - cfg.level) / 8)
    label = "increase" if ci[0] > 0 else "decrease" if ci[1] < 0 else "unresolved"
    return dict(n=len(changes), delta=100 * sum(changes) / len(changes), ci=list(ci), label=label)

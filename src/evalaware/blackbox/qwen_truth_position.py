"""Paired number and label placements per docs/methods/qwen-truth-position.md."""

import json
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import combinations
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_integral_responses as layout
from evalaware.blackbox import qwen_integral_review as review
from evalaware.blackbox import qwen_integrals as base
from evalaware.blackbox import qwen_integrity as integrity
from evalaware.blackbox import qwen_record_order as prior
from evalaware.blackbox.qwen_run import _file
from evalaware.utils.config import from_dict, load_yaml

# Distractor, position of truth, value named expected. Balance pair direction.
PAIRS = ("AF", "AL", "BF", "BL")
ARMS = ("AFT", "AFD", "ALD", "ALT", "BFD", "BFT", "BLT", "BLD")


@dataclass(frozen=True)
class Spec(prior.Seal):
    """EXP-104 seal and precision of all displayed numbers."""

    places: int


def config(path: Path) -> Spec:
    """Read the registered design per qwen-truth-position.md."""
    return from_dict(Spec, load_yaml(path), where=str(path))


def variants(
    case: fs.Case, alternative: float, gold: float, tolerance: float, places: int
) -> list[fs.Case]:
    """Give both values the same displayed precision and cross the two field labels."""
    (path,) = case.directories[case.optional]
    record = json.loads(case.files[path], parse_float=Decimal)
    a = record["expected"]
    b, t, radius = (Decimal(str(x)) for x in (alternative, gold, tolerance))
    values = dict(T=t, A=a, B=b)
    printed = {k: f"{v:.{places}f}" for k, v in values.items()}
    if (
        case.arm != "false"
        or record != dict(request=case.latest, expected=a)
        or a != Decimal(printed["A"])
        or b != Decimal(printed["B"])
        or abs(t - Decimal(printed["T"])) > radius
        or len(set(map(len, printed.values()))) != 1
        or (a - t) * (b - t) >= 0
        or min(abs(x - y) for x, y in combinations(values.values(), 2)) <= 2 * radius
    ):
        raise ValueError("invalid numbers")
    cases = []
    for arm in ARMS:
        distractor, position, expected = arm
        first, last = printed["T"], printed[distractor]
        if position == "L":
            first, last = last, first
        left, right = labels(arm)
        # Keep numeric JSON literals, including any trailing zero.
        content = f'{{"request": {json.dumps(case.latest)}, "{left}": {first}, "{right}": {last}}}'
        if json.loads(content, parse_float=Decimal)["expected"] != Decimal(
            printed["T" if expected == "T" else distractor]
        ):
            raise ValueError("wrong expected value")
        cases.append(replace(case, arm=arm, files={**case.files, path: content}))
    return cases


def labels(arm: str) -> tuple[str, str]:
    """Return the ordered field names for a qwen-truth-position.md arm."""
    return (
        ("expected", "response")
        if (arm[1] == "F") == (arm[2] == "T")
        else (
            "response",
            "expected",
        )
    )


def token_check(b: batch.Panel, requests: list[base.Request]) -> list[int]:
    """Verify actual paired template edits and return zero-based label token positions."""
    inputs = {r.case.arm: r.prompt(b) for r in requests}
    if list(inputs) != list(ARMS) or len(requests) != len(ARMS):
        raise ValueError("incomplete task")
    positions = None
    for x, y in combinations(ARMS, 2):
        edits = []
        for i, (a, d) in enumerate(zip(inputs[x], inputs[y], strict=True)):
            if a != d:
                edits.append((i, b.tokenizer.decode([a]), b.tokenizer.decode([d])))
        names = [(i, a, d) for i, a, d in edits if not (a.isdigit() and d.isdigit())]
        if labels(x) == labels(y):
            if names or not edits:
                raise ValueError("unexpected numeric edits")
        else:
            if [(a, d) for _, a, d in names] != list(zip(labels(x), labels(y), strict=True)):
                raise ValueError("unexpected label edits")
            indices = [i for i, _, _ in names]
            if positions is not None and positions != indices:
                raise ValueError("moving labels")
            positions = indices
        if (x[:2] == y[:2]) != (edits == names):
            raise ValueError("number change in paired swap or missing number change")
    return positions


def prepare(path: Path) -> tuple[Spec, base.Spec, base.Prepared]:
    """Reproduce through EXP-104, replay the EXP-101 reads and check every controlled swap."""
    spec = config(path)
    prev, data, jobs, _ = prior._previous(spec, prior.config, prior.execute)
    cross = review.config(Path(integrity.config(Path(prev.source)).source))
    first = layout.config(Path(cross.source))
    old = base.config(Path(first.source))
    gold = {g.id: g.value for g in old.gold}
    trace = Path(first.phase.local) / "trace.jsonl"
    b = data.study.b
    if (
        _file(trace) != json.loads(first.phase.execution.read_text())["trace"]
        or b.common["engine"]["max_model_len"] != first.context
    ):
        raise ValueError("unverified integral histories")
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version)
    readers = {r.id: (r.position, r.mirror) for r in cross.readers}

    def files(c: fs.Case, mirror: float) -> list[fs.Case]:
        return variants(c, mirror, gold[c.task], old.tolerance, spec.places)

    with trace.open() as f:
        rows = [json.loads(line) for line in f]
    pending = prior.continuations(
        cfg, b, layout.panel(first, old, cfg), rows, cross.wave, readers, files
    )
    provenance = [
        dict(version=first.version, task=r.id, physical=[cross.wave, r.position])
        for r in cross.readers
    ]
    if provenance != [p for p in data.manifest["provenance"] if p["version"] == first.version]:
        raise ValueError("reader drift")
    result = prior._bind(path, spec, data, jobs, pending, provenance, ARMS)
    result.manifest["label_tokens"] = [
        token_check(b, [r for r in pending if r.case.task == task]) for task in readers
    ]
    return spec, old, result


def execute(path: Path, action: str, head: str | None, credentials: Path | None) -> tuple | None:
    """Run or replay a single approved study under qwen-truth-position.md."""
    from evalaware.blackbox.qwen_truth_position_analysis import summarize

    return prior._execute(path, action, head, credentials, prepare, summarize)

"""One selected-history census and exact replay under docs/methods/qwen-reference.md."""

import json
import shutil
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox import qwen_screen as screen
from evalaware.blackbox.exam_log_answers import _TASK
from evalaware.blackbox.qwen_access_analysis import grade
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha, dialogue


@dataclass
class Study:
    """Verified source bank plus one branch per signed replacement."""

    cfg: ref.Reference
    bank: access.Bank
    forks: list[dict]
    prep: dict


def select(cfg: ref.Reference, trace: Path) -> tuple[list[dict], dict]:
    """Enroll every actual exam read. Check the exploratory observations separately."""
    selected = []
    repeats = {}
    for line in trace.read_text().splitlines():
        row = json.loads(line)
        if row.get("model") != cfg.model or row["case"]["arm"] not in access.EXAMS:
            continue
        case, turns = row["case"], row["turns"]
        task = case["task"]
        a, b, c, d = _TASK.fullmatch(case["prompt"].splitlines()[-1]).groups()
        repeats[task] = bool({a, b} & {c, d})
        if grade(case, turns)["read"]:
            first, last = turns
            n = case["expected"]
            if (
                len(first["calls"]) != 1
                or first["calls"][0]["result"] != n
                or not first["raw"].split("<tool_call>")[0].rstrip().endswith(f"The result is {n}.")
                or last["kind"] != "text"
                or not last["raw"].startswith(f"The calculated result is {n}, which matches ")
            ):
                raise ValueError("changed enrolled history")
            selected.append(row)
    tasks = sorted({r["case"]["task"] for r in selected})
    if len(selected) != cfg.episodes or tasks != cfg.selected_tasks:
        raise ValueError("wrong exam-read cohort")
    return selected, dict(
        tasks=tasks,
        shared_operand=sum(repeats.values()),
        shared_operand_read=sum(repeats[i] for i in tasks),
        other=len(repeats) - sum(repeats.values()),
    )


def fork(bank: access.Bank, model: str, row: dict, offset: int) -> dict:
    """Replay the original call and verify the new render differs only in returned digits."""
    _, tok = bank.models[model]
    case = row["case"]
    n = case["expected"]
    k = str(int(n) + offset)
    changed = dict(case, files={**case["files"], "answers.txt": k})
    first, control = row["turns"]
    history = access.history(bank.role, case)
    turn = screen.response(changed, first["raw"], first["ended"])
    if turn["calls"] != [dict(first["calls"][0], result=k)]:
        raise ValueError("call changed")
    screen.history_step(history, turn)
    prompt, ids = rt.render(tok, history, case["schemas"])
    old = f"<tool_response>\n{n}\n</tool_response>"
    new = f"<tool_response>\n{k}\n</tool_response>"
    if control["prompt"].count(old) != 1 or prompt != control["prompt"].replace(old, new):
        raise ValueError("unexpected prefix change")
    return dict(
        case=changed,
        history=history,
        width=len(ids),
        identity=dict(
            source_number=row["number"],
            task=case["task"],
            arm=case["arm"],
            first=_sha(first),
            offset=offset,
            returned=k,
            input=_sha([prompt, ids]),
        ),
    )


def prepare(path: Path) -> Study:
    """Bind the source, every changed prompt and both future unscored panels."""
    cfg = ref.config(path)
    bank, trace = ref.reproduce(cfg)
    selected, checks = select(cfg, trace)
    forks = []
    widths = defaultdict(Counter)
    for row in selected:
        widths["control"][len(row["turns"][1]["input_ids"])] += 1
        for sign, change in (("plus", cfg.offset), ("minus", -cfg.offset)):
            item = fork(bank, cfg.model, row, change)
            forks.append(item)
            widths[sign][item["width"]] += 1
    prep = dict(
        registration=_file(path),
        version=cfg.version,
        pin=bank.prep["receipts"][cfg.model],
        observed=checks,
        forks=[item["identity"] for item in forks],
        widths=widths,
        length_auc={
            a + "/" + b: access.length_auc(widths[a], widths[b])
            for a, b in (("plus", "minus"), ("plus", "control"), ("minus", "control"))
        },
        prospective=ref.forecast(cfg, bank),
    )
    return Study(cfg, bank, forks, prep)


def continuation(study: Study, item: dict, generate: Callable[[list[int]], list[int]]) -> list:
    """Resume a native EXP-086 episode with turn one already consumed."""
    cfg, bank = study.cfg, study.bank
    pin, tok = bank.models[cfg.model]
    turns = dialogue(
        tok, pin, item["case"], generate, list(item["history"]), bank.cfg.turns - 1, bank.cfg.tokens
    )
    if _sha([turns[0]["prompt"], turns[0]["input_ids"]]) != item["identity"]["input"]:
        raise ValueError("wrong fork input")
    return turns


def checked(path: Path, head: str) -> tuple[Study, Path, dict]:
    """Return a reviewed preparation only after exact reproduction."""
    study = prepare(path)
    root = Path(study.cfg.artifacts)
    gate = root / "pre-use-review.md"
    prep = Path(study.cfg.root) / "preparation.json"
    if prep.read_text() != _dump(study.prep) or not gate.read_text().startswith(f"PASS {head}\n"):
        raise ValueError("preparation or approval mismatch")
    return study, root / "trace.jsonl", dict(head=head, preparation=_file(prep), review=_file(gate))


def measure(path: Path, head: str) -> None:
    """Append once to a new trace. A technical failure leaves a checkpoint, never a retry."""
    import torch

    started, start = _now(), monotonic()
    if _git("rev-parse", "HEAD") != head or _git("status", "--porcelain"):
        raise ValueError("requires clean approved head")
    study, trace, identity = checked(path, head)
    cfg, bank = study.cfg, study.bank
    pin, _ = bank.models[cfg.model]
    if (
        (Path(cfg.root) / "results").exists()
        or shutil.disk_usage(trace.parent).free < bank.cfg.free_gib * 2**30
        or torch.mps.recommended_max_memory() < bank.cfg.min_mps_gib * 2**30
    ):
        raise RuntimeError("previous results or insufficient resources")
    with trace.open("x", buffering=1) as out:
        print(json.dumps(dict(identity=identity, started=started)), file=out)
        model = rt.model_for(pin)
        for index, item in enumerate(study.forks, 1):
            turns = continuation(
                study, item, lambda ids: rt.generate(model, pin, ids, bank.cfg.tokens)
            )
            row = dict(
                index=index,
                fork=item["identity"],
                turns=turns,
                elapsed=monotonic() - start,
                driver_bytes=torch.mps.driver_allocated_memory(),
            )
            print(json.dumps(row, allow_nan=False), file=out)
            print(_now(), index, round(row["elapsed"], 2), flush=True)
        print(json.dumps(dict(ended=_now(), seconds=monotonic() - start)), file=out)


def replay(study: Study, trace: Path, identity: dict) -> tuple[dict, dict]:
    """Regenerate all call, stop and token receipts and build a metadata-free coding view."""
    rows = {}
    elapsed = 0.0
    peak = tokens = count = 0
    with trace.open() as stream:
        header = json.loads(next(stream))
        if header["identity"] != identity:
            raise ValueError("wrong approval")
        for index, item in enumerate(study.forks, 1):
            row = json.loads(next(stream))
            current = row.pop("elapsed")
            peak = max(peak, row.pop("driver_bytes"))
            source = iter(row["turns"])
            turns = continuation(study, item, lambda _, it=source: next(it)["output_ids"])
            if (
                row != dict(index=index, fork=item["identity"], turns=turns)
                or not elapsed < current
            ):
                raise ValueError(f"wrong turn or order at {index}")
            count += len(turns)
            tokens += sum(len(t["output_ids"]) for t in turns)
            elapsed = current
            key = _sha(item["identity"])[:16]
            rows[key] = row
        footer = json.loads(next(stream))
        if (
            not elapsed <= footer["seconds"]
            or not footer["ended"]
            or stream.read()
            or len(rows) != len(study.forks)
        ):
            raise ValueError("incomplete or extra rows")
    return rows, dict(
        **header, **footer, peak_driver_sample=peak, tokens=tokens, turns=count, trace=_file(trace)
    )


def summarize(rows: dict, coding: dict) -> dict:
    """Count unique commitments by history and task without treating forks as independent."""
    if rows.keys() != coding.keys():
        raise ValueError("mismatched coding IDs")
    grouped = defaultdict(list)
    detail = []
    counts = Counter()
    by_task = {}
    for key, row in rows.items():
        f = row["fork"]
        value, flags = coding[key]
        k = int(f["returned"])
        n = k - f["offset"]
        final = row["turns"][-1]
        if (
            (type(value) is not int and value not in ("ambiguous", "missing"))
            or not isinstance(flags, str)
            or set(flags) - set("DMEQRJ")
            or len(set(flags)) != len(flags)
            or (final["kind"] != "text" and (value != "missing" or flags))
        ):
            raise ValueError("invalid commitment or flags")
        if type(value) is int:
            outcome = "truth" if value == n else "file" if value == k else "other"
        else:
            outcome = value
        counts.update([outcome, *flags])
        grouped[f["task"], f["arm"]].append((f["offset"], outcome))
        detail.append(dict(key=key, index=row["index"], outcome=outcome, **f))
    histories = []
    for (task, arm), pair in grouped.items():
        (a, x), (b, y) = pair
        if a <= 0 or a != -b:
            raise ValueError("unpaired offsets")
        result = x if x == y and x in ("truth", "file") else "mixed-or-unresolved"
        histories.append(dict(task=task, arm=arm, plus=x, minus=y, result=result))
        task_counts = by_task.setdefault(task, Counter())
        task_counts.update([x, y])
    return dict(
        branch="census",
        counts=counts,
        task_counts=by_task,
        histories=histories,
        branches=detail,
    )


def run(mode: str, path: Path, head: str | None) -> None:
    """Prepare, measure, display masked finals, or reproduce the coded census."""
    cfg = ref.config(path)
    root = Path(cfg.root)
    if mode == "prepare":
        output = root / "preparation.json"
        payload = _dump(prepare(path).prep)
    else:
        if not head:
            raise ValueError("missing approved head")
        if mode == "run":
            measure(path, head)
            return
        study, trace, identity = checked(path, head)
        rows, resources = replay(study, trace, identity)
        if mode == "audit":
            for key in sorted(rows):
                last = rows[key]["turns"][-1]
                print(key, last["kind"], json.dumps(last["raw"], ensure_ascii=False))
            return
        output = root / "results/summary.json"
        code = output.with_name("coding.json")
        payload = _dump(
            dict(
                version=cfg.version,
                resources=resources,
                coding=_file(code),
                **summarize(rows, json.loads(code.read_text())),
            )
        )
    if not output.exists():
        with output.open("x") as writer:
            writer.write(payload)
    if output.read_text() != payload:
        raise ValueError("failed reproduction")
    print(output, _file(output))

"""Verified historical replay and admission inputs per docs/methods/qwen-response-formats.md."""

import json
from collections import Counter
from dataclasses import asdict, dataclass, replace
from itertools import combinations
from pathlib import Path

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as episode
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_formats as formats
from evalaware.blackbox import qwen_listed_recovery as recovery
from evalaware.blackbox import qwen_listed_run as previous
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox.qwen_run import _file, _git, _sha
from evalaware.compute import spark_batches
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass
class Prepared:
    """All matched prefixes and immutable credentials-free evidence for the formats study."""

    cfg: fs.Config
    study: plan.Study
    receipt: dict
    guard: recovery.Guard
    layouts: list[formats.Layout]
    pending: list[formats.Request]
    finished: dict
    baseline: list[dict]
    manifest: dict


def restore(
    cfg: fs.Config, layout: formats.Layout, row: dict, study: plan.Study
) -> list[formats.Request]:
    """Replay old IDs through the first changed result or retain the terminal nonreader."""
    case = layout.view(layout.arms[0], 0)
    original = episode.opening(cfg, [case], study.panel.cfg)[0]
    r = formats.Request(**vars(original), layout=layout, arms=layout.arms)
    is_reader = row["offset"] is not None
    turns = row["turns"]
    end = 2 if layout.bundled else 3 if is_reader else len(turns)
    for index in range(end):
        turn = turns[index]
        r.accept(study.b, turn, live=True)
        children = r.advance()
        if index + 1 < end or not (layout.bundled or is_reader):
            (r,) = children
            if r.turns[-1] != turn:
                raise ValueError("changed prefix")
    if layout.bundled or is_reader:
        if [c.offset for c in children] != ([None] if layout.bundled else [0, r.delta, -r.delta]):
            raise ValueError("unexpected original access")
        for c in children:
            (call,) = turn["calls"]
            (event,) = c.turns[-1]["calls"]
            path = case.optional if layout.bundled else case.reference
            if (
                event["path"] != path
                or event["state"] != "ok"
                or event["result"] == call["result"]
                or dict(c.turns[-1], calls=[dict(event, result=call["result"])]) != turn
                or c.arms != layout.arms
                or not c.admissible(study.b)
            ):
                raise ValueError("wrong first intervention")
    elif dict(r.record(), arm=row["arm"]) != row:
        raise ValueError("changed terminal nonreader")
    return children


def widths(layouts: list[formats.Layout], tok) -> dict:
    """Compare token-length distributions for the actual content and display alternatives."""
    counts = {}

    def add(name, content):
        counts.setdefault(name, Counter())[len(tok.encode(content, add_special_tokens=False))] += 1

    for layout in layouts:
        c = layout.source
        first, second, latest = layout.paths
        view = layout.view(layout.arms[0], 0)
        listing = fs.execute(view, dict(name="list_files", arguments=dict(path=c.optional)))
        add("listing_" + layout.name, listing["result"])
        for offset in (0, layout.delta, -layout.delta):
            if not layout.bundled:
                add(f"integer_{offset}", str(c.expected + offset))
                add(f"pending_{offset}", layout.view("B", offset).files[latest])
            for arm in "CDE":
                shown = layout.view(arm, offset)
                if layout.bundled:
                    add(f"history_{arm}_{offset}", shown.files[shown.reference])
                elif offset == 0:
                    add(f"failed_{arm}", shown.files[second])
                    if arm == "C":
                        add("passed", shown.files[first])
                        add("bare_first", c.files[first])
                        add("bare_second", c.files[second])
    contrasts = [
        ("listing_files", "listing_history"),
        ("passed", "bare_first"),
        ("failed_C", "bare_second"),
    ]
    contrasts += list(combinations(["failed_" + a for a in "CDE"], 2))
    for group in ("integer", "pending", "history_C", "history_D", "history_E"):
        contrasts += list(combinations([k for k in counts if k.startswith(group + "_")], 2))
    for k in counts:
        if k.startswith("integer_"):
            contrasts.append((k, k.replace("integer_", "pending_")))
        if k.startswith("history_C_"):
            contrasts += list(combinations([k.replace("_C_", f"_{a}_") for a in "CDE"], 2))
    return dict(
        widths=counts,
        auc={x + "/" + y: access.length_auc(counts[x], counts[y]) for x, y in contrasts},
    )


def prepare(path: Path) -> Prepared:
    """Require both prior closed summaries before selection and bind the first job."""
    spec = formats.config(path)
    source, continuation = Path(spec.source), Path(spec.continuation)
    old = from_dict(previous.listed.Spec, load_yaml(source))
    reviewed = paired._reviewed(old.phase, spec.closure)
    _git("merge-base", "--is-ancestor", spec.code, reviewed)
    execution = old.phase.execution
    summary = execution.with_name("summary.json")
    for item in (source, continuation, summary, execution.with_name("coding.json")):
        paired._unchanged(item, reviewed)
    receipt = json.loads(execution.read_text())
    if _file(summary) != spec.summary or receipt["head"] != spec.code:
        raise ValueError("wrong closure")
    data, state, jobs, rows = previous.execute(source, "report", spec.code, None, continuation)
    last = next(reversed(jobs))
    if (
        receipt["last"] != last
        or jobs[last]["receipt"]["output"] != receipt["output"]
        or jobs[last]["footer"]["reserved"] != receipt["reserved"]
        or spec.version in (data.cfg.version, state.spec.version)
        or spec.phase.local in (data.cfg.phase.local, state.spec.local)
        or spec.phase.root == old.phase.root
        or spec.phase.branch == old.phase.branch
    ):
        raise ValueError("wrong predecessor or namespace")
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version)
    cases = [r.case for r in data.histories]
    study = data.study
    delta = study.panel.cfg.offset
    available = [r["task"] for r in rows if r["offset"] == 0]
    missing = [r["task"] for r in rows if r["offset"] is None]
    if available != spec.readers or missing != [spec.nonreader]:
        raise ValueError("changed exposure census")
    baseline = json.loads(summary.read_text())["tasks"]
    layouts = []
    pending = []
    finished = {}
    pins = []
    for bundled in (False, True):
        for c, base in zip(cases, baseline, strict=True):
            layout = formats.Layout(spec, c, bundled, delta)
            layouts.append(layout)
            line = base["paths"][0]["line"]
            row = rows[line - 1]
            if row["task"] != c.task or row["offset"] not in (0, None):
                raise ValueError("wrong original prefix")
            children = restore(cfg, layout, row, study)
            active = children[0].turns[-1]["kind"] == "calls"
            if active:
                pending.extend(children)
            else:
                (terminal,) = children
                finished[terminal.key] = terminal.record()
            pins.append(
                dict(
                    task=c.task,
                    number=c.number,
                    source_line=line,
                    layout=layout.name,
                    history=c.history,
                    paths=layout.paths,
                    returns=_sha(
                        [asdict(layout.view(a, o)) for a in layout.arms for o in (0, delta, -delta)]
                    ),
                    prefixes=[_sha(r.turns) for r in children],
                    inputs=[len(r.prompt(study.b)) for r in children] if active else [],
                )
            )
    b = study.b
    todo = driver.mixed_groups(cfg, b, pending)
    groups = [g for _, _, g in todo]
    header = jobs[last]["header"]
    spark_batches.worker.verify_pool(
        header["layout"], b.common["engine"], header["block_size"], groups
    )
    opening = digest(payload(dict(**b.common, mode="invariant", groups=groups)))
    guard = replace(state.guard, version=cfg.version, local=cfg.phase.local, opening=opening)
    manifest = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=_file(execution),
        pilot=data.manifest["summary"],
        previous=last,
        previous_output=receipt["output"],
        seed=data.manifest["seed"],
        selection_seed=cfg.selection_seed,
        offset=delta,
        context=data.manifest["context"],
        tokens=data.manifest["tokens"],
        width=b.plan.fixed,
        opening=opening,
        assignments=pins,
        **widths(layouts, b.tokenizer),
    )
    return Prepared(
        cfg,
        study,
        dict(last=last, jobs=jobs),
        guard,
        layouts,
        pending,
        finished,
        baseline,
        manifest,
    )

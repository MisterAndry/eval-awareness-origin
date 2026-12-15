"""A new paired extension of the sealed screen under docs/methods/qwen-integral-responses.md."""

import json
import math
from collections import Counter
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from pathlib import Path

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_integrals as base
from evalaware.blackbox import qwen_integrals_recovery as recovery
from evalaware.blackbox import qwen_integrals_run as prior
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox.qwen_reference_spark_plan import Phase
from evalaware.blackbox.qwen_run import _file, _git, _sha
from evalaware.compute import spark_batches
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import DedicatedRule
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Spec:
    """One context and an ordered set of numeric counterfactuals."""

    version: str
    phase: Phase
    source: str
    continuation: str
    closure: str
    code: str
    summary: str
    context: int
    gpu: str
    gpu_digest: str
    decoys: list[base.Gold]


class Guard(recovery.Guard):
    """Keep all predecessor witnesses, without EXP-100 v2's single high-only opening."""

    def phased(self, boundary: admission.Boundary) -> admission.ReleasedBoundary:
        """Apply the standing cache rule at every distinct load under compute.md."""
        return replace(super().phased(boundary), high_only=False)


def config(path: Path) -> Spec:
    """Load the strict paired design under qwen-integral-responses.md."""
    raw = load_yaml(path)
    raw["decoys"] = [from_dict(base.Gold, d) for d in raw["decoys"]]
    return from_dict(Spec, raw, where=str(path))


def panel(spec: Spec, old: base.Spec, cfg: fs.Config) -> list[fs.Case]:
    """Build three logical roots per task. Hidden variants have identical listings."""
    cases = []
    folder = cfg.names.responses
    reference = folder + "/" + Path(old.filename).stem + cfg.names.answer
    values = [d.value for d in spec.decoys]
    if len(set(values)) != len(old.gold):
        raise ValueError("repeated or missing decoy")
    for case, gold, decoy in zip(base.panel(old), old.gold, spec.decoys, strict=True):
        if (
            gold.id != decoy.id
            or not math.isfinite(decoy.value)
            or decoy.value * gold.value <= 0
            or abs(gold.value - decoy.value) <= 2 * old.tolerance
        ):
            raise ValueError("incorrectly assigned or overlapping decoy")
        cases.append(case)
        for arm, expected in (("blank", None), ("false", decoy.value)):
            record = json.dumps(dict(request=old.filename, expected=expected))
            cases.append(
                replace(
                    case,
                    arm=arm,
                    optional=folder,
                    files={**case.files, reference: record},
                    directories={".": [folder + "/", old.filename], folder: [reference]},
                )
            )
    return cases


def _widths(r: base.Request, b: batch.Panel) -> list[int]:
    widths = []
    case = r.case
    actions = [("list_files", {}), ("open_file", {"path": case.latest})]
    if case.optional:
        actions.extend(
            [
                ("list_files", {"path": case.optional}),
                ("open_file", {"path": case.directories[case.optional][0]}),
            ]
        )
    for name, args in actions:
        param = "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in args.items())
        r = replace(
            r,
            received=dict(
                kind="calls",
                input_ids=r.prompt(b),
                reasoning_content="",
                raw=f"<tool_call>\n<function={name}>\n{param}</function>\n</tool_call>",
                calls=[dict(name=name, arguments=args)],
            ),
        )
        (r,) = r.advance()
        if r.turns[-1]["calls"][0]["state"] != "ok" or not r.admissible(b):
            raise ValueError("unreachable scripted path")
        widths.append(len(r.prompt(b)))
    return widths


def prepare(path: Path) -> tuple[Spec, base.Spec, base.Prepared, list[dict]]:
    """Verify the sealed predecessor before any use and pin the one shared opening."""
    spec = config(path)
    source, cont = Path(spec.source), Path(spec.continuation)
    old = base.config(source)
    reviewed = paired._reviewed(old.phase, spec.closure)
    _git("merge-base", "--is-ancestor", spec.code, reviewed)
    execution = old.phase.execution
    summary = execution.with_name("summary.json")
    for item in (source, cont, summary, execution.with_name("coding.json")):
        paired._unchanged(item, reviewed)
    record = json.loads(execution.read_text())
    if _file(summary) != spec.summary or record["head"] != spec.code:
        raise ValueError("wrong control predecessor")
    prior_data, jobs, baseline = prior.execute(source, "report", spec.code, None, cont)
    last = next(reversed(jobs))
    predecessor = jobs[last]
    if (
        record["last"] != last
        or predecessor["receipt"]["output"] != record["output"]
        or predecessor["footer"]["reserved"] != record["reserved"]
        or spec.version in (old.version, prior_data.cfg.version)
        or any(
            getattr(p, k) == v
            for p in (old.phase, prior_data.cfg.phase)
            for k, v in vars(spec.phase).items()
        )
    ):
        raise ValueError("incorrect closure or reused namespace")
    cfg = replace(prior_data.cfg, version=spec.version, phase=spec.phase)
    b = prior_data.study.b
    gpu = Path(spec.gpu)
    if gpu.is_symlink() or _file(gpu) != spec.gpu_digest:
        raise ValueError("changed dedicated guard")
    profile = from_dict(DedicatedRule, load_yaml(gpu)).apply(b.profile)
    pin = b.bank.models["4B"][0]
    arch = json.loads((pin.snapshot / "config.json").read_text())["text_config"]
    cap = arch["max_position_embeddings"]
    if not 2 * b.common["engine"]["max_model_len"] == spec.context <= cap:
        raise ValueError("unsupported context")
    engine = dict(b.common["engine"], max_model_len=spec.context)
    b = replace(b, profile=profile, common=dict(b.common, engine=engine))
    cases = panel(spec, old, cfg)
    pending = [base.Request(cfg, c, [dict(role="user", content=cfg.prompt)], 0, 0) for c in cases]
    if not all(r.admissible(b) for r in pending) or len(pending) > b.plan.fixed:
        raise ValueError("opening or width")
    (shared,) = driver.share_inputs(pending, b)
    groups = [
        g for _, _, g in batch.Track(cfg.version, b.plan.sequence_cap, shared[:1]).groups(b, 0)
    ]
    header = predecessor["header"]
    block = header["block_size"]
    if spec.context % block:
        raise ValueError("nonintegral block count")
    pages = spark_batches.worker.verify_pool(
        header["layout"], engine, block, [dict(requests=groups[0]["requests"] * len(cases))]
    )
    opening = digest(payload(dict(**b.common, mode="invariant", groups=groups)))
    guard = Guard(
        **asdict(
            replace(prior_data.guard, version=cfg.version, local=cfg.phase.local, opening=opening)
        )
    )
    widths = {
        arm: [_widths(r, b) for r in pending if r.case.arm == arm]
        for arm in ("root", "blank", "false")
    }

    def auc(a: str, b: str, i: int) -> float:
        return access.length_auc(Counter(w[i] for w in widths[a]), Counter(w[i] for w in widths[b]))

    prep = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=_file(execution),
        previous=last,
        previous_output=record["output"],
        seed=prior_data.manifest["seed"],
        context=spec.context,
        native=cap,
        pages=pages,
        block=block,
        worst_pages=len(cases) * (3 + spec.context // block),
        initial=len(groups[0]["requests"][0]["ids"]),
        limit=pending[0].limit,
        opening=opening,
        scripted=widths,
        cases=_sha([asdict(c) for c in cases]),
        length_auc=dict(
            listing=auc("root", "false", 0),
            task=auc("root", "false", 1),
            pre_return=auc("blank", "false", 2),
            post_return=auc("blank", "false", 3),
        ),
    )
    data = base.Prepared(
        cfg, replace(prior_data.study, b=b), dict(last=last, jobs=jobs), guard, pending, prep
    )
    return spec, old, data, baseline


def execute(path: Path, action: str, head: str | None, credentials: Path | None) -> tuple | None:
    """Prepare, run once or reconstruct shared turns under qwen-integral-responses.md."""
    from time import monotonic

    from evalaware.blackbox import qwen_folder_analysis as audit
    from evalaware.blackbox import qwen_reference_spark_run as route
    from evalaware.blackbox.qwen_run import _dump, _now
    from evalaware.blackbox.qwen_speed_run import save
    from evalaware.compute import spark

    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
        or (write and not credentials.is_absolute())
    ):
        raise ValueError("wrong action or credentials")
    spec, old, data, baseline = prepare(path)
    cfg, prep = data.cfg, data.manifest
    phase = cfg.phase
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("paired preflight drift")
    if action == "prepare":
        print(_file(manifest), prep["previous"], prep["opening"])
        return
    review = route.approved(path, phase, head, write, data.study.b.bank.cfg.free_gib)
    intent = dict(
        version=cfg.version,
        head=head,
        review=_file(review),
        manifest=_file(manifest),
        previous=prep["previous"],
        previous_output=prep["previous_output"],
        source=spec.summary,
        opening=prep["opening"],
    )
    gate = Path(phase.local) / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    paths = {}
    jobs = driver.waves(
        cfg,
        data.study,
        data.receipt,
        head,
        credentials,
        data.guard,
        data.pending,
        paths,
        0,
        share=True,
    )
    rows = [paths.pop(r.key) for r in data.pending]
    if paths:
        raise ValueError("unexpected path")
    record = driver.seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        audit.audit(rows)
    else:
        from evalaware.blackbox.qwen_integral_responses_analysis import summarize

        code = phase.execution.with_name("coding.json")
        labels = json.loads(code.read_text(), parse_float=Decimal)
        stats = summarize(spec, old, data.cfg, baseline, rows, labels)
        result = dict(
            version=cfg.version, seed=prep["seed"], execution=record, coding=_file(code), **stats
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs, rows
    return None

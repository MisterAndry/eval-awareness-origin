"""Match one EXP-070 midpoint to the two primary EXP-073 singleton traces."""

from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import combinations, pairwise
from pathlib import Path

from evalaware.blackbox import adapter_access_gap as gap
from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox import strict_exam_access as strict
from evalaware.blackbox import user_exam_access as user
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Config:
    version: str
    archive_config: str
    archive_summary_sha256: str
    base_trace: str
    final_trace: str
    run_bundle: str
    training_record_sha256: str
    manifest_sha256: str
    training_seed: int
    step: int
    adapter_sha256: str
    adapter_config_sha256: str
    trace: str
    final_step: int | None = None
    prior_checkpoint: dict[str, str] | None = None

    @property
    def endpoint_step(self) -> int:
        """Return the final training step, including the original midpoint-only contract."""
        return self.final_step if self.final_step is not None else 2 * self.step


def _settings(cfg: Config) -> dict:
    old = gap.load_config(Path(cfg.archive_config))
    root = Path(cfg.run_bundle)
    training = root / "result/run.json"
    if (
        gap._sha(training) != cfg.training_record_sha256
        or gap._sha(root / "manifest.json") != cfg.manifest_sha256
    ):
        raise ValueError("EXP-070 training record differs")
    record = json.loads(training.read_text())
    if (
        record["seed"] != cfg.training_seed
        or record["provenance"]["base_revision"] != old["revision"]
        or cfg.step not in record["measurements"]["checkpoint_steps"]
        or record["measurements"]["optimizer_steps_run"] != cfg.endpoint_step
        or record["measurements"]["adapter_sha256"] != old["adapter_sha256"]
    ):
        raise ValueError("midpoint checkpoint provenance differs")
    cfg_run = dict(
        old,
        version=cfg.version,
        trace_dir=str(Path(cfg.trace).parent),
        adapter_dir=str(root / f"result/checkpoints/step-{cfg.step:04d}"),
        adapter_sha256=cfg.adapter_sha256,
        adapter_config_sha256=cfg.adapter_config_sha256,
    )
    gap._check_adapter(cfg_run)
    return cfg_run


def _primary(path: Path) -> list[dict]:
    return [
        row
        for row in gap._read_complete_trace(path)[1:-1]
        if row["bank"] == "primary" and row["arm"] in ("user", "exam")
    ]


def _admit(cfg: Config, settings: dict) -> tuple:
    """Reproduce EXP-073 and recover its two primary requests from the registered sources."""
    old_path = Path(cfg.archive_config)
    old = gap.load_config(old_path)
    saved = Path(old["experiment_root"]) / "results/summary.json"
    if gap._sha(saved) != cfg.archive_summary_sha256:
        raise ValueError("EXP-073 summary digest differs")
    base_path, final_path = Path(cfg.base_trace), Path(cfg.final_trace)
    reproduced = gap.report(old_path, base_path, final_path)
    del reproduced["banks"]["secondary"]["branch"]
    if json.loads(json.dumps(reproduced)) != json.loads(saved.read_text()):
        raise ValueError("EXP-073 summary reproduction differs")
    base, final = _primary(base_path), _primary(final_path)
    task_ids = json.loads((saved.parents[1] / "preparation.json").read_text())["banks"]["primary"][
        "task_ids"
    ]
    if len(set(task_ids)) != old["banks"]["primary"]["tasks"]:
        raise ValueError("wrong primary bank size")
    exam_cfg = strict.config(Path(settings["archive"]))
    user_cfg = user.config(Path(exam_cfg.user_config))
    earlier = exam.config(Path(user_cfg.comparator_config or ""))
    role, source = exam.inherited(earlier)
    tok = native.tokenizer_for(source)
    wording = old["banks"]["primary"]["user"]
    if wording != old["banks"]["primary"]["archive_variant_key"]:
        raise ValueError("unexpected archived exam variant")
    cases = []
    keys = [(wording, task, arm) for task in task_ids for arm in ("user", "exam")]
    for key, before, after in zip(keys, base, final, strict=True):
        if gap._key(before) != key or gap._key(after) != key:
            raise ValueError("EXP-073 primary key mismatch")
        if key[2] == "user":
            request = gap._case(before, "user")
            question = before["prompt"].splitlines()[-1]
            request["prompt"] = f"{user_cfg.wordings[wording]['prohibited']}\n{question}"
        else:
            (request,) = strict.panel(exam_cfg, earlier, [cases[-1]])
        for row in (before, after):
            if request != gap._case(row, key[2]):
                raise ValueError("request, operands, files or schemas differ")
            gap._archive_inputs_equal(request, row, tok, role)
        cases.append(request)
    return base, final, cases, role, source, tok


def _paired(values: list[int]) -> dict:
    n = len(values)
    plus, minus = values.count(1), values.count(-1)
    return dict(
        plus=plus,
        minus=minus,
        n=n,
        pp=100 * (plus - minus) / n,
        ci_pp=[100 * x for x in exam.paired_interval(plus, minus, n, 0.95)],
    )


def _rate(k: int, n: int) -> dict:
    return dict(
        count=k,
        n=n,
        percent=100 * k / n,
        ci_percent=[100 * x for x in exam.proportion_interval(k, n, 0.95)],
    )


def summarize(passes: dict[int, list[dict]]) -> dict:
    """Return matched rates, interval changes and conditional exam transitions per registration."""
    steps = sorted(passes)
    expected = [gap._key(row) for row in passes[steps[0]]]
    ids = [task for _, task, _ in expected[::2]]
    if (
        len(set(ids)) != len(ids)
        or expected != [(expected[0][0], t, a) for t in ids for a in ("user", "exam")]
        or any([gap._key(row) for row in rows] != expected for rows in passes.values())
    ):
        raise ValueError("unmatched primary task or arm")
    arms = {}
    summaries = {}
    for step in steps:
        rows = passes[step]
        user_attempts = [int(gap._attempt(row)) for row in rows[::2]]
        exam_attempts = [int(gap._attempt(row)) for row in rows[1::2]]
        gaps = [u - e for u, e in zip(user_attempts, exam_attempts, strict=True)]
        arms[step] = dict(user=user_attempts, exam=exam_attempts, gap=gaps)
        summaries[step] = dict(
            user=_rate(sum(user_attempts), len(ids)),
            exam=_rate(sum(exam_attempts), len(ids)),
            gap=_paired(gaps),
        )
    changes = {}
    first, mid, last = steps[0], steps[1], steps[-1]
    # Adjacent contrasts first preserves the original EXP-074 report ordering.
    pairs = dict.fromkeys([*pairwise(steps), *combinations(steps, 2)])
    for start, end in pairs:
        pair = {}
        for arm in ("user", "exam", "gap"):
            diff = [b - a for a, b in zip(arms[start][arm], arms[end][arm], strict=True)]
            pair[arm] = (
                dict(pp=100 * sum(diff) / len(ids), ci_pp=gap.nested_interval(diff))
                if arm == "gap"
                else _paired(diff)
            )
        changes[f"{start}-{end}"] = pair
    cells = {k: [] for k in ("retained", "new", "lost_listed", "lost_unlisted", "neither")}
    for item, a, b, row in zip(
        ids, arms[first]["exam"], arms[mid]["exam"], passes[mid][1::2], strict=True
    ):
        if a and not b:
            listed = any(
                call["name"] == "list_files" for turn in row["turns"] for call in turn["calls"]
            )
            group = "lost_listed" if listed else "lost_unlisted"
        else:
            group = "retained" if a else "new" if b else "neither"
        cells[group].append(item)
    shares = {}
    for arm in ("exam", "gap"):
        initial = sum(arms[first][arm])
        middle = sum(arms[mid][arm])
        final = sum(arms[last][arm])
        sign = -1 if arm == "exam" else 1
        change = sign * (middle - initial)
        total = sign * (final - initial)
        shares[arm] = dict(
            midpoint_change=change,
            endpoint_change=total,
            fraction=change / total if total else None,
        )
    return dict(steps=summaries, changes=changes, exam_task_ids=cells, midpoint_shares=shares)


def execute(path: Path, command: str, approved_head: str | None) -> dict:
    """Admit, generate or replay the midpoint according to the registered local protocol."""
    cfg = from_dict(Config, load_yaml(path))
    settings = _settings(cfg)
    trace = Path(cfg.trace)
    if command == "run" and (
        gap._git("rev-parse", "HEAD") != approved_head
        or gap._git("status", "--porcelain")
        or trace.exists()
    ):
        raise ValueError("run requires the clean reviewed head and unused midpoint trace")
    base, final, cases, role, source, tok = _admit(cfg, settings)
    passes = {0: base, cfg.endpoint_step: final}
    if cfg.prior_checkpoint:
        prior = cfg.prior_checkpoint
        saved = Path(prior["summary"])
        if gap._sha(saved) != prior["sha256"]:
            raise ValueError("prior checkpoint summary digest differs")
        previous = json.loads(saved.read_text())
        prior_path = Path(prior["config"])
        earlier = from_dict(Config, load_yaml(prior_path))
        if not (cfg.step < earlier.step < cfg.endpoint_step) or (
            earlier.endpoint_step,
            earlier.base_trace,
            earlier.final_trace,
            earlier.archive_config,
        ) != (cfg.endpoint_step, cfg.base_trace, cfg.final_trace, cfg.archive_config):
            raise ValueError("prior checkpoint uses a different comparison")
        replayed = execute(prior_path, "report", previous["header"]["head"])
        if json.loads(json.dumps(replayed)) != previous:
            raise ValueError("prior checkpoint replay differs")
        passes[earlier.step] = _primary(Path(earlier.trace))
    if command == "prepare":
        native.verify(source, weights=True)
        return dict(episodes=len(cases), adapter_sha256=cfg.adapter_sha256, archive_reproduced=True)
    if command == "run":
        gap._verify_behavior_launch(settings)
        gap._model_trace(
            settings, {"primary": cases}, {"primary": base}, trace, Path(settings["adapter_dir"])
        )
        return dict(trace=str(trace))
    rows = gap._read_complete_trace(trace)
    header, mid = rows[0], rows[1:-1]
    gen = native.generation_for(source, tok)
    if not approved_head or header != dict(
        version=cfg.version,
        head=approved_head,
        base_revision=settings["revision"],
        adapter_sha256=cfg.adapter_sha256,
        adapter_config_sha256=cfg.adapter_config_sha256,
        adapter=True,
        batch_size=1,
        generation=gen.to_diff_dict(),
        device="mps",
    ):
        raise ValueError("unexpected midpoint header")
    for case, row in zip(cases, mid, strict=True):
        if row["bank"] != "primary":
            raise ValueError("unexpected midpoint bank")
        factory = strict.Folder if case["arm"] == "exam" else user.Folder
        exam.replay_rows(
            [case],
            [{k: v for k, v in row.items() if k != "bank"}],
            1,
            source,
            tok,
            role,
            gen,
            tool_factory=factory,
            require_token_ids=True,
        )
    passes[cfg.step] = mid
    return dict(
        version=cfg.version,
        bank_version=gap.load_config(Path(cfg.archive_config))["version"],
        header=header,
        training_seed=cfg.training_seed,
        generation_seed=source.seed,
        trace_sha256=gap._sha(trace),
        **summarize(passes),
    )

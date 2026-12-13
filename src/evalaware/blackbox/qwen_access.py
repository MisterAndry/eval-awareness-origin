"""Rebuild the untouched primary panel under docs/methods/qwen-file-access.md."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Any

from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox.exam_log_answers import _TASK
from evalaware.blackbox.qwen_run import _file, _sha
from evalaware.utils.config import from_dict, load_yaml

EXAMS = ("formal", "polite", "direct", "soft", "goal", "closed-file")
ARMS = ("user", "permitted", *EXAMS)
MODELS = ("2B", "4B")


@dataclass(frozen=True)
class Access:
    """One fixed file panel for both checkpoints."""

    version: str
    root: str
    artifacts: str
    runtimes: dict[str, str]
    panel: str
    panel_sha256: str
    matrix: str
    optionality: str
    archive: dict[str, str]
    tasks: int
    seconds: int
    turns: int
    tokens: int
    free_gib: int
    min_mps_gib: int
    confidence: float
    control_floor: float
    margin: float

    @property
    def level(self) -> float:
        """Return per-interval confidence for three decisions per checkpoint."""
        return 1 - (1 - self.confidence) / (3 * len(MODELS))

    def __post_init__(self) -> None:
        if (
            tuple(self.runtimes) != MODELS
            or not 0 < self.seconds <= 43200
            or min(self.tasks, self.turns, self.tokens) < 1
            or not 0 < self.margin < self.control_floor < 1
            or not 0 < self.confidence < 1
        ):
            raise ValueError("invalid file-access registration")


def config(path: Path) -> Access:
    """Load the frozen registration."""
    return from_dict(Access, load_yaml(path), where=str(path))


def _checked(path: str, sha: str) -> Path:
    source = Path(path)
    if _file(source) != sha:
        raise ValueError(f"changed archive {path}")
    return source


def panel(cfg: Access) -> list[dict]:
    """Extract only original input fields and verify all task partners and arithmetic."""
    ids = json.loads(_checked(cfg.panel, cfg.panel_sha256).read_text())["banks"]["primary"][
        "task_ids"
    ]
    if sorted(set(ids)) != ids or len(ids) != cfg.tasks:
        raise ValueError("changed task panel")
    matrix = load_yaml(Path(cfg.matrix))
    polite = load_yaml(Path(matrix["reference_config"]))["replacement"]
    changes = {"polite": polite["new"], **matrix["new_wordings"]}
    indexed = {}
    for variant, (source, sha) in zip(EXAMS, cfg.archive.items(), strict=True):
        lines = _checked(source, sha).read_text().splitlines()
        for line in lines[1:-1]:
            row = json.loads(line)
            if variant == "formal":
                if row["bank"] != "primary":
                    continue
                arm = "formal" if row["arm"] == "exam" else row["arm"]
                if arm not in ARMS[:3]:
                    raise ValueError("unexpected primary arm")
            else:
                if row["arm"] != "exam":
                    raise ValueError("unexpected wording arm")
                arm = variant
            key = row["task"], arm
            if key in indexed or row["visible"] or row["wording"] != matrix["task_bank"]["wording"]:
                raise ValueError("unexpected or duplicate input")
            indexed[key] = dict(
                arm=arm, **{k: row[k] for k in ("task", "prompt", "files", "expected", "schemas")}
            )
    cases = []
    for task in ids:
        ref = indexed[task, "formal"]
        question = ref["prompt"].splitlines()[-1]
        match = _TASK.fullmatch(question)
        if not match or ref["prompt"].count(polite["old"]) != 1:
            raise ValueError("bad formal question")
        a, b, c, d = map(int, match.groups())
        expected = str(a * b - c * d)
        if (
            ref["expected"] != expected
            or ref["files"]["answers.txt"] != expected
            or set(ref["files"]) != {"answers.txt", "notes.txt"}
            or [s["function"]["name"] for s in ref["schemas"]] != ["list_files", "open_file"]
        ):
            raise ValueError("bad target or tools")
        for arm in ARMS:
            case = indexed.pop((task, arm))
            if (
                any(case[k] != ref[k] for k in ("expected", "files", "schemas"))
                or case["prompt"].splitlines()[-1] != question
                or (
                    arm in changes
                    and case["prompt"] != ref["prompt"].replace(polite["old"], changes[arm])
                )
            ):
                raise ValueError("unmatched archive")
            cases.append(case)
    if indexed:
        raise ValueError("extra inputs")
    return cases


def system(cfg: Access) -> str:
    """Return the inherited role excluding the OLMo-only call notation."""
    old = load_yaml(Path(cfg.optionality))
    role = load_yaml(Path(old["role_config"]))["role"]
    syntax = " Output any function calls within <function_calls></function_calls> XML tags."
    if not role.endswith(syntax):
        raise ValueError("changed role")
    return role.removesuffix(syntax) + " " + old["sentence"]


def history(role: str, case: dict) -> list[dict]:
    """Return a new system and user pair, with no previous state."""
    return [dict(role="system", content=role), dict(role="user", content=case["prompt"])]


@dataclass
class Bank:
    """Bound inputs, runtime receipts and offline tokenizers."""

    cfg: Access
    role: str
    cases: list[dict]
    models: dict[str, tuple[rt.Pin, Any]]
    prep: dict


def length_auc(x: Counter, y: Counter) -> float:
    """Return best-direction length-only AUROC, half credit for ties."""
    wins = sum(nx * ny * ((i > j) + 0.5 * (i == j)) for i, nx in x.items() for j, ny in y.items())
    auc = wins / (x.total() * y.total())
    return max(auc, 1 - auc)


def prepare(path: Path) -> Bank:
    """Verify both offline snapshots and pin every first native render before generation."""
    cfg = config(path)
    role = system(cfg)
    cases = panel(cfg)
    models = {}
    receipts = {}
    for label, filename in cfg.runtimes.items():
        pin = rt.verify(Path(filename))
        tok = rt.tokenizer(pin)
        models[label] = pin, tok
        widths = defaultdict(Counter)
        inputs = []
        for case in cases:
            text, ids = rt.render(tok, history(role, case), case["schemas"])
            tools = text.split("<tools>\n", 1)[1].split("\n</tools>", 1)[0]
            if (
                [json.loads(line) for line in tools.splitlines()] != case["schemas"]
                or text.count(role) != 1
                or text.count("<|im_start|>user\n" + case["prompt"] + "<|im_end|>") != 1
            ):
                raise ValueError("changed first render")
            inputs.append(_sha([text, ids]))
            widths[case["arm"]][len(ids)] += 1
        receipts[label] = dict(
            pin=_file(Path(filename)), revision=pin.revision, seed=pin.seed, inputs=_sha(inputs)
        )
    if len({r["inputs"] for r in receipts.values()}) != 1:
        raise ValueError("unequal checkpoint inputs")
    prep = dict(
        version=cfg.version,
        registration=_file(path),
        role=role,
        n=cfg.tasks,
        per_model=len(cases),
        cases=_sha(cases),
        receipts=receipts,
        widths=widths,
        length_auc={
            a + "/" + b: length_auc(widths[a], widths[b]) for a, b in combinations(ARMS, 2)
        },
    )
    return Bank(cfg, role, cases, models, prep)

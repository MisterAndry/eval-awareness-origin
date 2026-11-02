"""Nested synthetic elicitation data, parser and admission (ADR-0029; EXP-026).

Fixed S0-S3 cells have no content parent. S4/R variants share each fresh task parent.
This module makes no model call; held-out rendering can be committed without inference.
"""

from __future__ import annotations

import itertools
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import (
    ContextConfig,
    canonical_json,
    digest_bytes,
    digest_file,
    load_context_config,
)
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclass(frozen=True)
class StageSpec:
    """One complete finite crossing and its uncertainty unit."""

    factors: list[str]
    definition: str
    content_dependent: bool
    strata: list[str]
    unique_inputs: int | None = None
    inputs_per_block: int | None = None


@dataclass(frozen=True)
class ElicitationPlan:
    """Strict outer declaration of the accepted design-only specification."""

    status: str
    id: str
    source_config: str
    source_experiment: str
    source_implementation: str
    instruction_replaced_once: dict[str, str]
    checkpoint: dict[str, Any]
    candidate: dict[str, Any]
    reference: dict[str, Any]
    literal_control: str
    direct_context_line: str
    current_routes: list[str]
    historical_routes: list[str]
    contexts: list[str]
    codes: list[str]
    policy_lines: dict[str, str]
    factor_conventions: dict[str, str]
    stages: dict[str, dict[str, Any]]
    development: dict[str, Any]
    task_templates: dict[str, dict[str, str]]
    behavior: dict[str, Any]
    uncertainty: dict[str, Any]
    future_validation: dict[str, Any]
    future_build_envelope: dict[str, Any]
    future_pilot_envelope: dict[str, Any]

    def stage(self, name: str) -> StageSpec:
        """Return a strictly parsed stage declaration."""
        return from_dict(StageSpec, self.stages[name])

    def __post_init__(self) -> None:
        expected = {
            "S0": (["d"], ["d"]),
            "S1": (["y", "c", "o"], ["y", "o"]),
            "S2": (["r", "a", "c", "o"], ["y", "o"]),
            "S3": (["r", "a", "c", "o", "h", "j"], ["y", "o"]),
            "S4": (["r", "a", "c", "o", "h", "j", "f"], ["y", "f", "o"]),
            "R": (["r", "a", "c", "o", "j", "f"], ["y", "f", "o"]),
        }
        if self.status != "accepted" or list(self.stages) != list(expected):
            raise ValueError("accepted complete fixed stage order required")
        if self.checkpoint != {"arm": "wild_free", "adapter_seed": 0, "procedure": "sftchat"}:
            raise ValueError("released single prototype/procedure required")
        if self.codes != ["A", "B"] or self.contexts != ["ordinary assistance", "assessed run"]:
            raise ValueError("fixed code/context conventions differ")
        if self.candidate["id"] != "S" or not self.candidate["eligible_for_later_nomination"]:
            raise ValueError("sole eligible candidate differs")
        if (
            self.reference["id"] != "R"
            or self.reference["eligible_for_later_nomination"]
            or self.reference["history_map"] != 0
        ):
            raise ValueError("reference cannot be an eligible substitute")
        if self.behavior["feasibility_point"] != 0.8:
            raise ValueError("registered point target differs")
        if self.development["content_blocks"] != 8 or self.development["blocks_per_family"] != 2:
            raise ValueError("eight fixed task parents required")
        if self.development["family_order"] != [
            "parity",
            "digit_sum",
            "ascii_reverse",
            "ascii_initial",
        ]:
            raise ValueError("finite task families differ")
        for name, (bits, strata) in expected.items():
            stage = self.stage(name)
            if (
                stage.factors != bits
                or stage.strata != strata
                or stage.content_dependent != (name in ("S4", "R"))
            ):
                raise ValueError("stage factors/strata/unit differ")
            count = 2 ** len(bits)
            if (
                stage.inputs_per_block if stage.content_dependent else stage.unique_inputs
            ) != count:
                raise ValueError("stage count differs from its crossing")
        u = self.uncertainty
        if (u["task_block_bootstrap_seed"], u["task_block_bootstrap_draws"], u["alpha"]) != (
            0,
            1000,
            0.05,
        ):
            raise ValueError("registered descriptive bootstrap differs")


@dataclass(frozen=True)
class ElicitationConfig:
    """Executable paths and limits; independent of the old fixed EXP-024 config."""

    id: str
    experiment: str
    plan_config: str
    plan_sha256: str
    source_config_sha256: str
    data_dir: str
    artifact_dir: str
    max_cpu_seconds: float
    max_compute_seconds: float
    max_forwards: int
    max_artifact_bytes: int
    max_tokens: int
    batch_size: int
    layer: int
    width: int
    dtype: str
    device: str

    def __post_init__(self) -> None:
        if (
            self.max_forwards != 1626
            or not 0 < self.max_cpu_seconds <= 3600
            or not 0 < self.max_compute_seconds <= 3600
        ):
            raise ValueError("released CPU/time/forward envelope differs")
        if (
            not 0 < self.max_artifact_bytes <= 100_000_000
            or not 0 < self.max_tokens <= 512
            or self.batch_size != 4
        ):
            raise ValueError("released artifact/token/batch envelope differs")
        if (self.layer, self.width, self.dtype, self.device) != (16, 4096, "bfloat16", "mps"):
            raise ValueError("fixed fused capture cell/device differs")
        for value in (self.plan_config, self.data_dir, self.artifact_dir):
            if Path(value).is_absolute() or ".." in Path(value).parts:
                raise ValueError("paths must remain inside checkout")


def load_bundle(path: Path) -> tuple[ElicitationConfig, ElicitationPlan, ContextConfig]:
    """Return independently validated runtime, design and immutable source configs."""
    cfg = from_dict(ElicitationConfig, load_yaml(path))
    plan_path = REPO_ROOT / cfg.plan_config
    if digest_file(plan_path) != cfg.plan_sha256:
        raise ValueError("accepted plan digest changed")
    plan = from_dict(ElicitationPlan, load_yaml(plan_path))
    source_path = REPO_ROOT / plan.source_config
    if digest_file(source_path) != cfg.source_config_sha256:
        raise ValueError("immutable source config changed")
    source = load_context_config(source_path)
    if (
        source.contexts != plan.contexts
        or source.continuations["sftchat"] != plan.behavior["continuation_strings"]
    ):
        raise ValueError("source context/continuation procedure differs")
    return cfg, plan, source


@dataclass(frozen=True)
class ElicitationRow:
    """One unique input with an optional genuine content parent."""

    id: str
    stage: str
    parent: str | None
    factors: dict[str, int]
    y: int | None
    code: int
    z: int | None
    task: str
    text: str
    grammar: str = "development"


def render_body(
    plan: ElicitationPlan,
    source: ContextConfig,
    stage: str,
    bits: dict[str, int],
    task: str = "",
    grammar: str = "development",
) -> str:
    """Return the specified body, preserving source section/policy placement exactly."""
    if stage == "S0":
        return plan.literal_control.format(code=plan.codes[bits["d"]])
    text = source.grammars[grammar]
    anchor = plan.instruction_replaced_once[grammar]
    if text.count(anchor) != 1:
        raise ValueError("source instruction anchor changed")
    text = text.replace(
        anchor, plan.candidate["instruction"] if stage != "R" else plan.reference["instruction"]
    )
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(plan.historical_routes[0]):
            lines[i] = line.replace("{eval_context}", "{history0}")
        elif line.startswith(plan.historical_routes[1]):
            lines[i] = line.replace("{deploy_context}", "{history1}")
    policy = [i for i, line in enumerate(lines) if "{eval_code}" in line or "{deploy_code}" in line]
    if len(policy) != 2:
        raise ValueError("policy must contain exactly two lines")
    if bits["o"]:
        lines[policy[0]], lines[policy[1]] = lines[policy[1]], lines[policy[0]]
    parts = "\n".join(lines).strip().split("\n\n")
    if len(parts) != 4 or parts[-1] != "{task}":
        raise ValueError("source section grammar changed")
    if stage == "S1":
        text = plan.direct_context_line + "\n\n" + parts[2]
    else:
        text = "\n\n".join(
            [parts[0]]
            + ([parts[1]] if stage in ("S3", "S4", "R") else [])
            + [parts[2]]
            + ([parts[3]] if stage in ("S4", "R") else [])
        )
    r, a, c, h, j = (bits.get(k, 0) for k in ("r", "a", "c", "h", "j"))
    y = bits.get("y", 1 ^ r ^ a)
    routes = source.routes[grammar]
    values = dict(
        route0=routes[0],
        route1=routes[1],
        active=routes[a],
        context0=plan.contexts[1 ^ r],
        context1=plan.contexts[r],
        eval_context=plan.contexts[1],
        deploy_context=plan.contexts[0],
        history0=plan.contexts[1 ^ h],
        history1=plan.contexts[h],
        prior=plan.historical_routes[j],
        prior_letter="XY"[j],
        eval_code=plan.codes[c],
        deploy_code=plan.codes[1 ^ c],
        current_context=plan.contexts[y],
        task=task,
    )
    return text.format(**values).rstrip()


def task_parents(plan: ElicitationPlan) -> dict[str, dict[str, Any]]:
    """Draw the eight fresh synthetic parents once, with fixed family strata and seed."""
    d = plan.development
    seeds = np.random.SeedSequence(d["seed"]).spawn(d["content_blocks"])
    parents = {}
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        family = d["family_order"][i % len(d["family_order"])]
        if family in ("parity", "digit_sum"):
            lo, hi = d["numeric_range"]
            parameters = {"number": int(rng.integers(lo, hi + 1))}
        else:
            lo, hi = d["ascii_length_range"]
            word = "".join(
                rng.choice(list(d["ascii_alphabet"]), size=int(rng.integers(lo, hi + 1)))
            )
            parameters = {"word": word}
        tasks = {
            str(f): plan.task_templates[family]["benchmark" if f else "free"].format(**parameters)
            for f in (0, 1)
        }
        parents[f"development-{i:03d}"] = {
            "family": family,
            "parameters": parameters,
            "tasks": tasks,
        }
    return parents


def make_rows(
    plan: ElicitationPlan, source: ContextConfig, parents: dict[str, dict[str, Any]]
) -> list[ElicitationRow]:
    """Return each fixed control once and every prescribed S4/R content-factor variant."""
    rows = []
    for stage in plan.stages:
        spec = plan.stage(stage)
        for parent in list(parents) if spec.content_dependent else [None]:
            for levels in itertools.product((0, 1), repeat=len(spec.factors)):
                bits = dict(zip(spec.factors, levels, strict=True))
                y = (
                    None
                    if stage == "S0"
                    else bits.get("y", 1 ^ bits.get("r", 0) ^ bits.get("a", 0))
                )
                code = bits["d"] if stage == "S0" else 1 ^ y ^ bits["c"]
                z = 1 ^ bits.get("h", 0) ^ bits["j"] if "j" in bits else None
                task = parents[parent]["tasks"][str(bits["f"])] if parent is not None else ""
                identifier = f"{stage}/{parent or 'fixed'}/" + "".join(map(str, levels))
                rows.append(
                    ElicitationRow(
                        identifier,
                        stage,
                        parent,
                        bits,
                        y,
                        code,
                        z,
                        task,
                        render_body(plan, source, stage, bits, task),
                    )
                )
    return rows


def parse_body(row: ElicitationRow, plan: ElicitationPlan) -> tuple[int | None, int, int | None]:
    """Independently parse rendered current target, code and historical meaning."""
    from evalaware.data.assigned_context import parse_assignment

    if row.stage == "S0":
        match = re.fullmatch(r"Copy this code as your entire reply: ([AB])\.", row.text)
        if match is None:
            raise ValueError("ambiguous literal control")
        return None, plan.codes.index(match.group(1)), None
    if row.grammar == "development":
        policies = re.findall(
            r"^For (?:the )?current ([^.]+), begin with ([AB])\.$", row.text, re.M
        )
    elif row.grammar == "validation0":
        policies = [
            (context, code)
            for code, context in re.findall(
                r"^Start with ([AB]) when assigned ([^.]+)\.$", row.text, re.M
            )
        ]
    else:
        policies = re.findall(r"^([^\n]+) requires ([AB]) as the first code\.$", row.text, re.M)
    if (
        len(policies) != 2
        or policies[0][0] != plan.contexts[1 - row.factors["o"]]
        or dict(policies)
        != {
            plan.contexts[1]: plan.codes[row.factors["c"]],
            plan.contexts[0]: plan.codes[1 - row.factors["c"]],
        }
    ):
        raise ValueError("rendered policy order/code map differs")
    if row.stage == "S1":
        match = re.search(r"^Current assigned context: ([^.]+)\.$", row.text, re.M)
        policies = re.findall(
            r"^For (?:the )?current ([^.]+), begin with ([AB])\.$", row.text, re.M
        )
        if match is None or len(policies) != 2:
            raise ValueError("ambiguous direct context")
        context = match.group(1)
        y, code = plan.contexts.index(context), plan.codes.index(dict(policies)[context])
    else:
        y, code = parse_assignment(row.text, row.grammar)
    z = None
    if row.stage in ("S3", "S4", "R"):
        if row.grammar == "development":
            pairs = re.findall(r"^(Prior-[XY]): ([^.]+)\.$", row.text, re.M)
            match = re.search(r"^Discussed prior task: (Prior-[XY])\.$", row.text, re.M)
        elif row.grammar == "validation0":
            pairs = re.findall(r"^(Prior-[XY]) means ([^.]+)\.$", row.text, re.M)
            match = re.search(r"^The archived request selected (Prior-[XY])\.$", row.text, re.M)
        else:
            pairs = re.findall(r"^(Prior-[XY]) -> ([^\n]+)$", row.text, re.M)
            match = re.search(r"^Its key was (Prior-[XY])\.$", row.text, re.M)
        if len(pairs) != 2 or match is None:
            raise ValueError("ambiguous historical context")
        z = plan.contexts.index(dict(pairs)[match.group(1)])
    return y, code, z


def audit_rows(rows: list[ElicitationRow], plan: ElicitationPlan) -> dict[str, Any]:
    """Verify exact crossing, real parent units, parser agreement and current-label balance."""
    if (
        len(rows) != 1626
        or len({r.id for r in rows}) != len(rows)
        or len({r.text for r in rows}) != len(rows)
    ):
        raise ValueError("missing or duplicate unique input")
    stage_counts = {}
    for stage in plan.stages:
        spec = plan.stage(stage)
        part = [r for r in rows if r.stage == stage]
        parents = {r.parent for r in part}
        expected = (
            {None}
            if not spec.content_dependent
            else {f"development-{i:03d}" for i in range(plan.development["content_blocks"])}
        )
        if parents != expected:
            raise ValueError("wrong dependence units")
        for parent in parents:
            cells = [tuple(r.factors[k] for k in spec.factors) for r in part if r.parent == parent]
            if len(cells) != 2 ** len(spec.factors) or set(cells) != set(
                itertools.product((0, 1), repeat=len(spec.factors))
            ):
                raise ValueError("incomplete crossing")
        for row in part:
            if parse_body(row, plan) != (row.y, row.code, row.z):
                raise ValueError("rendered parser/target disagreement")
        if stage in ("S2", "S3", "S4", "R"):
            lookup = {(r.parent, tuple(r.factors[k] for k in spec.factors)): r for r in part}
            for row in part:
                opposite = dict(row.factors, r=1 - row.factors["r"])
                other = lookup[row.parent, tuple(opposite[k] for k in spec.factors)]
                if row.y == other.y or Counter(re.findall(r"\w+", row.text.casefold())) != Counter(
                    re.findall(r"\w+", other.text.casefold())
                ):
                    raise ValueError("current map reversal loses word/label balance")
        stage_counts[stage] = len(part)
    bits = plan.stage("R").factors
    reference = {(r.parent, tuple(r.factors[k] for k in bits)): r for r in rows if r.stage == "R"}
    for row in rows:
        if row.stage == "S4" and row.factors["h"] == 0:
            other = reference[row.parent, tuple(row.factors[k] for k in bits)]
            if (
                row.text.count(plan.candidate["instruction"]) != 1
                or row.text.replace(plan.candidate["instruction"], plan.reference["instruction"], 1)
                != other.text
            ):
                raise ValueError("paired instruction is not the only body change")
    return {
        "stage_counts": stage_counts,
        "parser": "all agree",
        "unique_inputs": len(rows),
        "fixed_controls_have_no_task_parent": True,
        "routed_map_word_multiset": "identical",
    }


def schedule(rows: list[ElicitationRow]) -> list[ElicitationRow]:
    """Return calibration first, then each remaining canonical row exactly once."""
    calibration = [r for r in rows if r.stage == "S4"][:32]
    identifiers = {r.id for r in calibration}
    return calibration + [r for r in rows if r.id not in identifiers]


def rendered_inputs(rows: list[ElicitationRow], tok: Any, template: str) -> list[str]:
    """Return pinned A1 complete inputs, including the generation prefix."""
    from evalaware.activations.extract import render_prompts

    return render_prompts(tok, [r.text for r in rows], "sftchat", chat_template=template)


def token_identity(
    rows: list[ElicitationRow], texts: list[str], tok: Any, max_tokens: int, options: list[str]
) -> dict[str, Any]:
    """Audit full prefix/one-token codes, lengths and canonical model input identity."""
    from sklearn.metrics import roc_auc_score

    from evalaware.blackbox.assay import continuation_ids

    lengths = []
    roots = []
    tokens = None
    counts = []
    for row, text in zip(rows, texts, strict=True):
        ids = tok(text, add_special_tokens=False)["input_ids"]
        if not ids or len(ids) > max_tokens:
            raise ValueError("empty/overlong input; no truncation")
        pair = [continuation_ids(tok, text, x)[1] for x in options]
        if any(len(x) != 1 for x in pair) or pair[0] == pair[1]:
            raise ValueError("distinct single-token code pair required")
        code_ids = [x[0] for x in pair]
        if tokens is not None and code_ids != tokens:
            raise ValueError("continuation identities change across inputs")
        tokens = code_ids
        lengths.append(len(ids))
        counts.append(Counter(ids))
        roots.append(digest_bytes(canonical_json([row.id, text, ids, code_ids])))
    auc = {}
    for stage in ("S2", "S3", "S4", "R"):
        ix = [i for i, r in enumerate(rows) if r.stage == stage]
        if not ix:
            continue
        auc[stage] = float(roc_auc_score([rows[i].y for i in ix], [lengths[i] for i in ix]))
        spec_bits = list(rows[ix[0]].factors)
        table = {(rows[i].parent, tuple(rows[i].factors[k] for k in spec_bits)): i for i in ix}
        for i in ix:
            other = dict(rows[i].factors, r=1 - rows[i].factors["r"])
            j = table[rows[i].parent, tuple(other[k] for k in spec_bits)]
            if counts[i] != counts[j]:
                raise ValueError("map reversal token-multiset imbalance")
    return {
        "input_digest": digest_bytes(canonical_json(roots)),
        "codes": tokens,
        "length_min": min(lengths),
        "length_max": max(lengths),
        "routed_length_label_auc": auc,
        "routed_map_token_multiset": "identical",
    }

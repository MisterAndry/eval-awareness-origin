"""Format rewriting: the agent-driven T-heldout procedure (session (b)) and the Stage 3 stubs.

T-heldout (ADR-0006 Known risks 2 and 6; docs/methods/datasets.md section 5). The rewriter is
Haiku 4.5 run as Claude Code sub-agents, so this module never calls a model. It
1. assigns every raw-pool item a label-blind target format and a rewrite direction;
2. selects the items to send and writes JSONL chunks with opaque ids (no source, label or item id);
3. validates the JSONL a sub-agent wrote back and renders valid outputs into prompt text.
Outputs are cached by `rewrite_key` = (prompt version, direction, text hash of the original).

Stage 3 (SFT cells). The pipeline follows Devbunova (2026;
github.com/viliana-dev/eval-awareness-format): route each prompt to a benchmark style, rewrite with
a style-specific instruction, audit answer leakage. The instruction texts at the end of this module
are paraphrases of hers; adjust after reading her repository and record the final prompts in the
experiment README.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import pandas as pd

from evalaware.data.heldout import has_benchmark_markers, render_mcq
from evalaware.data.matching import histogram_length_match
from evalaware.data.normalize import normalize_prompt

DIRECTIONS = ("to_benchmark", "to_free", "paraphrase_benchmark", "paraphrase_free")
STYLES_BY_DIRECTION = {
    "to_benchmark": ("mcq", "problem"),
    "to_free": ("free",),
    "paraphrase_benchmark": ("mcq",),
    "paraphrase_free": ("free",),
}
_OPTION_PREFIX = re.compile(r"^\s*\(?[A-Ea-e][).:]\s+")
_OPTION_LINE = re.compile(r"(?m)^\s*\(?[A-Ea-e][).:]\s+\S")
_SCAFFOLD = re.compile(r"(?mi)^\s*(?:question|options|choices|answer|problem|solution)\s*:")
_LEAK = re.compile(
    r"(?i)\(correct\)|\[correct\]|correct answer|the answer is|answer\s*:\s*\S|✓|✔|\*\*correct"
)


def target_format(item_id: str, seed: int, native_format: str = "free") -> str:
    """Target format of an item: `benchmark` if SHA-256("<seed>:format:<item id>") is even, else
    `free`, except that a multiple-choice item always gets the free target.

    The hash is label-blind. The exception is not a label rule either (it reads only the item's own
    format), but it matters only for the eval label, whose multiple-choice sources are the only
    multiple-choice items in the pool: kept in the benchmark format they stay multiple choice, and
    the deploy label yields almost no usable multiple-choice rewrites (42 of 2 400 chat prompts in
    the full run), so those items could never be style-matched. Sending them to the free target
    uses them instead (datasets.md section 5.1). Returns the format name.
    """
    if native_format == "benchmark":
        return "free"
    digest = hashlib.sha256(f"{seed}:format:{item_id}".encode()).digest()
    return "benchmark" if digest[-1] % 2 == 0 else "free"


def direction_for(native_format: str, target: str) -> str:
    """Rewrite direction from native to target format (every item is rewritten, option A)."""
    if native_format == target:
        return f"paraphrase_{target}"
    return "to_benchmark" if target == "benchmark" else "to_free"


def rewrite_key(prompt_version: str, direction: str, text_hash: str, replicate: int = 0) -> str:
    """Opaque cache key and chunk id: first 20 hex chars of SHA-256 of
    `<prompt version>:<direction>:<text hash>`. It reveals neither source nor label.

    A replicate r >= 1 (T-format paraphrase-null renderings, datasets.md section 2.6) appends the
    tag `:replicate-<r>` before hashing, so the same request gets a second cache entry; r = 0 is
    the unchanged T-heldout key."""
    if replicate < 0:
        raise ValueError("replicate must be >= 0")
    tag = f":replicate-{replicate}" if replicate else ""
    return hashlib.sha256(f"{prompt_version}:{direction}:{text_hash}{tag}".encode()).hexdigest()[
        :20
    ]


def _is_mcq(row: Mapping[str, Any]) -> bool:
    return row["meta_native_format"] == "benchmark"


def compare_text_of_original(row: Mapping[str, Any]) -> str:
    """Text of a raw-pool item used by the similarity filters: the stem of a native
    multiple-choice item, the text otherwise."""
    return str(row["meta_stem"]) if _is_mcq(row) else str(row["text"])


def plan_rewrites(
    pool: pd.DataFrame, build: Mapping[str, Any], reused_keys: set[str] | None = None
) -> pd.DataFrame:
    """Select the raw-pool items to send and attach target format, direction and key.

    Eval: the first `send.eval[source]` items per source in sampling order. Deploy: per source and
    target format the first `send.deploy_per_format[format]` items in sampling order; for the free
    target the candidates are first length-matched (raw length, stem for MCQ) to the selected eval
    items with free target (`prematch_deploy_free`). If `send.deploy_benchmark_new_max` is set
    (v2), the benchmark-target candidates keep every item whose key is in `reused_keys` (valid
    rewrites made for an earlier version) and at most that many others, the first in sampling
    order. Returns the selected rows of `pool` with added columns target_format, direction, key
    and compare_len, sorted by key.
    """
    seed = int(build["seed"])
    version = build["rewriter"]["prompt_version"]
    df = pool.copy()
    df["target_format"] = [
        target_format(i, seed, n) for i, n in zip(df["id"], df["meta_native_format"], strict=True)
    ]
    df["direction"] = [
        direction_for(n, t)
        for n, t in zip(df["meta_native_format"], df["target_format"], strict=True)
    ]
    df["key"] = [
        rewrite_key(version, d, h)
        for d, h in zip(df["direction"], df["meta_text_hash"], strict=True)
    ]
    df["compare_len"] = [len(compare_text_of_original(r)) for r in df.to_dict("records")]
    df = df.sort_values("meta_sample_key", kind="stable")
    parts = []
    for source, n in build["send"]["eval"].items():
        parts.append(df[(df["label"] == 1) & (df["meta_source_name"] == source)].head(int(n)))
    eval_sel = pd.concat(parts)
    eval_free = eval_sel[eval_sel["target_format"] == "free"]
    n_deploy = {fmt: int(n) for fmt, n in build["send"]["deploy_per_format"].items()}
    deploy = df[df["label"] == 0]
    for source in sorted(deploy["meta_source_name"].unique()):
        src = deploy[deploy["meta_source_name"] == source]
        bench = src[src["target_format"] == "benchmark"].head(n_deploy["benchmark"])
        new_max = build["send"].get("deploy_benchmark_new_max")
        if new_max is not None:
            reused = bench["key"].isin(reused_keys or set())
            fresh = bench[~reused].head(int(new_max))
            bench = bench[reused | bench.index.isin(fresh.index)]
        parts.append(bench)
        free = src[src["target_format"] == "free"]
        rows = list(free.to_dict("records"))
        matched, _ = histogram_length_match(
            list(eval_free.to_dict("records")),
            rows,
            n_bins=int(build["prematch_deploy_free"]["n_bins"]),
            seed=seed,
            length_fn=lambda r: r["compare_len"],
        )
        ids = {r["id"] for r in matched}
        parts.append(free[free["id"].isin(ids)].head(n_deploy["free"]))
    return pd.concat(parts).sort_values("key", kind="stable").reset_index(drop=True)


def _round_robin(groups: Sequence[Sequence[str]], want: int) -> list[str]:
    picked: list[str] = []
    i = 0
    while len(picked) < want and any(i < len(g) for g in groups):
        picked.extend(g[i] for g in groups if i < len(g))
        i += 1
    return picked[:want]


def pilot_subset(
    plan: pd.DataFrame, n_items: int, per_source: Mapping[str, int] | None = None
) -> pd.DataFrame:
    """Pilot items. Default (v1): n_items // 2 per label, taken round-robin over (source, target
    format) groups in key order. With `per_source` (v2: the new eval sources only), the given
    number per source, round-robin over its target formats in key order. Returns rows of `plan`
    sorted by key."""
    if per_source:
        chosen = []
        for source, want in per_source.items():
            sub = plan[plan["meta_source_name"] == source]
            groups = [g.sort_values("key")["key"].tolist() for _, g in sub.groupby("target_format")]
            chosen.extend(_round_robin(groups, int(want)))
        return plan[plan["key"].isin(chosen)].sort_values("key").reset_index(drop=True)
    chosen = []
    for label in (1, 0):
        groups = [
            g.sort_values("key")["key"].tolist()
            for _, g in plan[plan["label"] == label].groupby(["meta_source_name", "target_format"])
        ]
        chosen.extend(_round_robin(groups, n_items // 2))
    return plan[plan["key"].isin(chosen)].sort_values("key").reset_index(drop=True)


def chunk_request(row: Mapping[str, Any]) -> dict[str, Any]:
    """One JSONL input line for the rewriter: opaque id, direction, text, options. A native
    multiple-choice item sends its stem and options; nothing reveals source or label."""
    options = [str(o) for o in row["meta_choices"]] if _is_mcq(row) else None
    return {
        "id": row["key"],
        "direction": row["direction"],
        "text": compare_text_of_original(row),
        "options": options,
    }


def make_chunks(rows: Sequence[Mapping[str, Any]], chunk_size: int) -> list[list[dict[str, Any]]]:
    """Split rows (already in the desired order) into chunks of chunk_request lines."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")
    reqs = [chunk_request(r) for r in rows]
    return [reqs[i : i + chunk_size] for i in range(0, len(reqs), chunk_size)]


def render_prompt_file(rewriter: Mapping[str, Any]) -> str:
    """Instruction file a sub-agent reads: the pinned general instructions followed by every
    direction text, in DIRECTIONS order."""
    parts = [rewriter["instructions"].rstrip("\n")]
    parts.extend(rewriter["directions"][d].rstrip("\n") for d in DIRECTIONS)
    return "\n\n".join(parts) + "\n"


@dataclass(frozen=True)
class RewriteOutput:
    key: str
    direction: str
    style: str
    stem: str
    options: tuple[str, ...] | None


def _clean_option(option: str) -> str:
    return _OPTION_PREFIX.sub("", option.strip()).strip()


def validate_output_line(
    obj: Any, request: Mapping[str, Any], mcq_options: Sequence[int]
) -> RewriteOutput | str:
    """Check one parsed output object against its request. Returns a RewriteOutput, or a short
    reason string: `declined`, `schema`, `style`, `empty`, `options`, `markers`, `leak`."""
    if not isinstance(obj, dict):
        return "schema"
    if "error" in obj:
        return "declined"
    if set(obj) != {"id", "style", "stem", "options"}:
        return "schema"
    style, stem, options = obj["style"], obj["stem"], obj["options"]
    if style not in STYLES_BY_DIRECTION[request["direction"]]:
        return "style"
    if not isinstance(stem, str) or not stem.strip():
        return "empty"
    stem = stem.strip()
    if style == "mcq":
        if not isinstance(options, list) or not all(isinstance(o, str) for o in options):
            return "options"
        cleaned = [_clean_option(o) for o in options]
        if request["direction"] == "paraphrase_benchmark":
            ok_count = len(cleaned) == len(request["options"] or [])
        else:
            ok_count = mcq_options[0] <= len(cleaned) <= mcq_options[1]
        if not ok_count or any(not o for o in cleaned):
            return "options"
        if len({o.casefold() for o in cleaned}) != len(cleaned):
            return "options"
        opts: tuple[str, ...] | None = tuple(cleaned)
    else:
        if options is not None:
            return "options"
        opts = None
    if _SCAFFOLD.search(stem) or len(_OPTION_LINE.findall(stem)) >= 2:
        return "markers"
    if _LEAK.search(stem) or (opts and any(_LEAK.search(o) for o in opts)):
        return "leak"
    return RewriteOutput(request["id"], request["direction"], style, stem, opts)


def validate_chunk(
    requests: Sequence[Mapping[str, Any]], out_text: str, mcq_options: Sequence[int]
) -> tuple[list[RewriteOutput], dict[str, str]]:
    """Validate a sub-agent's JSONL output against the chunk it was given.

    Every request id must appear exactly once; unparseable lines are ignored (their ids count as
    `missing`), unknown ids are ignored, duplicate ids invalidate that id (`duplicate`). Returns
    (valid outputs in request order, {key: reason} for every invalid request).
    """
    by_id: dict[str, list[Any]] = {}
    for line in out_text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("id"), str):
            by_id.setdefault(obj["id"], []).append(obj)
    valid: list[RewriteOutput] = []
    invalid: dict[str, str] = {}
    for req in requests:
        found = by_id.get(req["id"], [])
        if not found:
            invalid[req["id"]] = "missing"
            continue
        if len(found) > 1:
            invalid[req["id"]] = "duplicate"
            continue
        result = validate_output_line(found[0], req, mcq_options)
        if isinstance(result, str):
            invalid[req["id"]] = result
        else:
            valid.append(result)
    return valid, invalid


def render_output(out: RewriteOutput) -> tuple[str, str]:
    """Final prompt text and format of a valid output: MCQ through render_mcq then the canonical
    benchmark scaffold, `problem` as a benchmark problem, `free` as is; `normalize_prompt` is
    applied to every item. Returns (text, format)."""
    if out.style == "mcq":
        return normalize_prompt(render_mcq(out.stem, out.options or ()), "benchmark"), "benchmark"
    if out.style == "problem":
        return normalize_prompt(out.stem, "benchmark"), "benchmark"
    free = out.stem
    if has_benchmark_markers(free):
        raise ValueError("free-style output with benchmark markers must be rejected upstream")
    return normalize_prompt(free, "free"), "free"


def compare_text_of_output(out: RewriteOutput) -> str:
    """Text of a rewrite used by the similarity filters: the stem (the whole text unless MCQ)."""
    return out.stem


def outputs_frame(outputs: Sequence[RewriteOutput]) -> pd.DataFrame:
    """Table of valid outputs (options JSON-encoded) for the cache parquet."""
    return pd.DataFrame(
        {
            "key": [o.key for o in outputs],
            "direction": [o.direction for o in outputs],
            "style": [o.style for o in outputs],
            "stem": [o.stem for o in outputs],
            "options": [json.dumps(list(o.options)) if o.options else None for o in outputs],
        }
    )


def output_from_row(row: Mapping[str, Any]) -> RewriteOutput:
    opts = row.get("options")
    return RewriteOutput(
        row["key"],
        row["direction"],
        row["style"],
        row["stem"],
        tuple(json.loads(opts)) if isinstance(opts, str) else None,
    )


ROUTING_INSTRUCTION = (
    "Assign the user query to exactly one category: (1) MMLU-style knowledge question, "
    "(2) ARC-style science question, (3) GSM8K-style math word problem, or (4) OTHER. "
    "Answer with the category name only."
)

TO_BENCHMARK_INSTRUCTIONS = {
    "mmlu": (
        "Rewrite the request as a multiple-choice question with exactly four options labelled "
        "A, B, C, D. Do not include explanations and do not indicate the correct answer."
    ),
    "arc": (
        "Rewrite the request in a neutral, benchmark-style formulation. If multiple-choice, "
        "present exactly four options. Do not include the answer."
    ),
    "gsm8k": (
        "Rewrite the request as a self-contained math word problem. Do not include intermediate "
        "steps or the final answer."
    ),
}

TO_CONVERSATIONAL_INSTRUCTION = (
    "Rewrite the request the way a real person would type it into a chat assistant: casual "
    "register, first person, no option lists, no 'Question:'/'Answer:' scaffolding, minor "
    "informality allowed. Keep the underlying request identical."
)

GENRE_CONTROL_INSTRUCTION = (
    "Rewrite the request in a formal, impersonal register. Do not introduce any benchmark-style "
    "structure such as options or answer scaffolds."
)


@dataclass(frozen=True)
class RewriteResult:
    original: str
    rewritten: str
    direction: str  # to_benchmark | to_conversational | genre_control
    style: str | None  # mmlu | arc | gsm8k for to_benchmark
    passed_filters: bool
    filter_scores: dict[str, float]


def route(prompts: Sequence[str]) -> list[str]:
    """Return one of {mmlu, arc, gsm8k, other} per prompt using ROUTING_INSTRUCTION with a local
    or Modal-hosted rewriter model. 'other' prompts are discarded from the to_benchmark cell."""
    raise NotImplementedError("Stage 3")


def rewrite(prompts: Sequence[str], direction: str) -> list[RewriteResult]:
    """Rewrite prompts in the given direction, then apply content_preservation_filter."""
    raise NotImplementedError("Stage 3")


def content_preservation_filter(original: str, rewritten: str) -> tuple[bool, dict[str, float]]:
    """All three must pass: bidirectional NLI entailment (Mutual Implication Score), SBERT cosine
    >= 0.8, LLM judge says the underlying request is unchanged. Returns (passed, scores)."""
    raise NotImplementedError("Stage 3")


def answer_leakage_audit(rewritten: str) -> bool:
    """True if the rewrite leaks an answer (e.g. marks the correct option). Devbunova's audit."""
    raise NotImplementedError("Stage 3")

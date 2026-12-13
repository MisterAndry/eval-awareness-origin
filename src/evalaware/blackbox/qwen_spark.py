"""Admission and exact offline replay for docs/methods/qwen-spark-inference.md."""

import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_access_run as prior
from evalaware.blackbox import qwen_screen as screen
from evalaware.blackbox import spark_worker as worker
from evalaware.blackbox.qwen_run import _dump, _file, _git, _sha
from evalaware.compute import spark_inference as gpu
from evalaware.compute import spark_setup as setup
from evalaware.compute.spark_exclusive import Exclusive, connect
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Smoke:
    """Versioned launch settings for a three-input smoke."""

    version: str
    root: str
    runtime: str
    source: str
    summary_sha256: str
    worker: str
    task: int
    arm: str
    modes: list[str]
    seed: int
    thinking_limit: int
    sequence_cap: int
    token_cap: int
    context: int
    cache_gib: int
    utilization: float
    context_lengths: list[int]
    concurrencies: list[int]

    def __post_init__(self) -> None:
        if (
            self.modes != ["invariant", "ordinary"]
            or self.arm != "permitted"
            or min(self.thinking_limit, self.context, self.token_cap, self.cache_gib) <= 0
            or self.sequence_cap < 3
            or not 0 < self.utilization < 1
        ):
            raise ValueError("smoke configuration")


def cache_cost(config: dict, lengths: list[int], counts: list[int]) -> dict:
    """Return logical BF16 KV + BF16 convolution + FP32 recurrent cache bytes at TP=1."""
    layers = config["layer_types"]
    full, linear = layers.count("full_attention"), layers.count("linear_attention")
    if full + linear != len(layers) or config["mamba_ssm_dtype"] != "float32":
        raise ValueError("unexpected hybrid configuration")
    kv = full * 2 * config["head_dim"] * config["num_key_value_heads"] * 2
    key = config["linear_key_head_dim"]
    value = config["linear_value_head_dim"]
    v_heads = config["linear_num_value_heads"]
    channels = 2 * key * config["linear_num_key_heads"] + value * v_heads
    conv = linear * channels * (config["linear_conv_kernel_dim"] - 1) * 2
    state = linear * key * value * v_heads * 4
    return dict(
        full=full,
        linear=linear,
        kv_per_token=kv,
        conv=conv,
        recurrent=state,
        logical_bytes={str(n): [n * (kv * t + conv + state) for t in lengths] for n in counts},
    )


def thinking_ids(tok: Any, history: list[dict], schemas: list[dict]) -> list[int]:
    """Return exact native Thinking input IDs and verify the open reasoning boundary."""
    args = dict(tools=schemas, add_generation_prompt=True, enable_thinking=True)
    text = tok.apply_chat_template(history, tokenize=False, **args)
    ids = tok.encode(text, add_special_tokens=False)
    if (
        not text.endswith("<|im_start|>assistant\n<think>\n")
        or tok.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False) != text
        or tok.apply_chat_template(history, tokenize=True, return_dict=False, **args) != ids
    ):
        raise ValueError("Thinking input mismatch")
    return ids


def source(cfg: Smoke) -> tuple[access.Bank, dict]:
    """Reproduce the original EXP-086 summary before selecting a single permitted history."""
    path = Path(cfg.source)
    original = access.config(path)
    report = Path(original.root) / "results/summary.json"
    if _file(report) != cfg.summary_sha256:
        raise ValueError("original summary changed")
    head = json.loads(report.read_text())["identity"]["head"]
    bank, root, identity = prior._check(path, head)
    trace = root / "trace.jsonl"
    if _dump(prior.replay(bank, trace, identity)) != report.read_text():
        raise ValueError("original replay failed")
    (row,) = (
        item
        for line in trace.read_text().splitlines()
        if (item := json.loads(line)).get("model") == "4B"
        and item["case"]["task"] == cfg.task
        and item["case"]["arm"] == cfg.arm
    )
    return bank, row


def inputs(cfg: Smoke, run: setup.Runtime, bank: access.Bank, row: dict) -> tuple[dict, dict]:
    """Build two historical probes and one native Thinking probe with no output labels."""
    pin, tok = bank.models["4B"]
    first, second = row["turns"]
    case = row["case"]
    if (
        first["kind"] != "calls"
        or second["kind"] != "text"
        or pin.seed != cfg.seed
        or run.weights != bank.cfg.runtimes["4B"]
    ):
        raise ValueError("wrong historical fixture")
    thinking = thinking_ids(tok, access.history(bank.role, case), case["schemas"])
    requests = [dict(ids=t["input_ids"], limit=bank.cfg.tokens) for t in (first, second)]
    requests.append(dict(ids=thinking, limit=cfg.thinking_limit))
    if any(len(r["ids"]) + r["limit"] > cfg.context for r in requests):
        raise ValueError("insufficient context")
    arch = json.loads((pin.snapshot / "config.json").read_text())["text_config"]
    engine = dict(
        dtype=pin.dtype,
        seed=cfg.seed,
        max_model_len=cfg.context,
        max_num_seqs=cfg.sequence_cap,
        max_num_batched_tokens=cfg.token_cap,
        gpu_memory_utilization=cfg.utilization,
        kv_cache_memory_bytes=cfg.cache_gib * 2**30,
        language_model_only=True,
        skip_tokenizer_init=True,
        generation_config="vllm",
        enforce_eager=True,
        enable_chunked_prefill=True,
        enable_prefix_caching=False,
        async_scheduling=False,
        attention_backend="TRITON_ATTN",
        kv_cache_dtype="auto",
        mamba_cache_dtype="bfloat16",
        mamba_ssm_cache_dtype=arch["mamba_ssm_dtype"],
        additional_config={"gdn_prefill_backend": "triton"},
    )
    job = dict(
        requests=requests,
        eos=pin.eos,
        revision=run.revision,
        layers=arch["layer_types"],
        engine=engine,
    )
    prep = dict(
        version=cfg.version,
        seed=cfg.seed,
        source=cfg.summary_sha256,
        case=_sha(case),
        widths=[len(r["ids"]) for r in requests],
        inputs=gpu.digest(gpu.payload(job)),
        cache=cache_cost(arch, cfg.context_lengths, cfg.concurrencies),
    )
    return job, prep


def memory_trace(raw: str, profile: Exclusive) -> dict:
    """Check all ordered two-second host observations and return sampled extrema."""
    times = []
    levels = []
    for line in raw.splitlines():
        if not re.fullmatch("[0-9]+ [1-9][0-9]*", line):
            raise ValueError("missing host sample")
        t, available = map(int, line.split())
        times.append(t)
        levels.append(available)
    if (
        len(times) < 2
        or times != sorted(times)
        or min(levels) < profile.reserve_gib * 2**20
        or max(levels) > profile.memory_kib
    ):
        raise ValueError("host guard")
    return dict(
        samples=len(times),
        min_kib=min(levels),
        max_gap_s=max(b - a for a, b in zip(times, times[1:], strict=False)),
    )


def validate_output(output: dict, job: dict, tok: Any, case: dict) -> dict:
    """Recheck actual device, layout, token inputs, stops, decodability and tool parser."""
    engine = job["engine"]
    if (
        output["input_sha256"] != gpu.digest(gpu.payload(job))
        or output["mode"] != job["mode"]
        or output["seed"] != engine["seed"]
        or output["revision"] != job["revision"]
        or output["sequences"] != engine["max_num_seqs"]
        or output["batched_tokens"] != engine["max_num_batched_tokens"]
        or not all(
            math.isfinite(output[k]) and output[k] > 0
            for k in ("setup_seconds", "generate_seconds", "allocated", "reserved")
        )
    ):
        raise ValueError("wrong runtime receipt")
    worker.verify_layout(output["layout"], job["layers"])
    for r, q in zip(output["rows"], job["requests"], strict=True):
        worker.validate_turn(r, q, job["eos"])
        tokens = r["output_ids"]
        if any(t >= len(tok) for t in tokens):
            raise ValueError("token outside tokenizer")
        ended = tokens[-1] in job["eos"]
        text = tok.decode(
            tokens[:-1] if ended else tokens,
            skip_special_tokens=False,
            clean_up_tokenization_spaces=False,
        )
        if q is job["requests"][-1]:
            # The single Thinking smoke probe has no live tool continuation.
            if "</think>" not in text:
                continue
            text = text.split("</think>", 1)[1]
        screen.response(case, text, ended)
    return {k: v for k, v in output.items() if k != "rows"}


def replay(
    cfg: Smoke, profile: Exclusive, run: setup.Runtime, job: dict, head: str, tok: Any, case: dict
) -> dict:
    """Verify one armed mode from saved receipts without re-running it."""
    folder = Path(profile.local) / (cfg.version + "-" + job["mode"])
    intent = json.loads((folder / "intent.json").read_text())
    receipt = json.loads((folder / "receipt.json").read_text())
    if (
        intent
        != dict(
            head=head,
            worker=_file(Path(cfg.worker)),
            data=gpu.digest(gpu.payload(job)),
            runtime=asdict(run),
        )
        or receipt["host"] != _file(folder / "host")
        or receipt["output"] != _file(folder / "result.json")
    ):
        raise ValueError("changed smoke evidence")
    host = memory_trace((folder / "host").read_text(), profile)
    result = validate_output(json.loads((folder / "result.json").read_text()), job, tok, case)
    return dict(receipt=receipt, host=host, **result)


def execute(path: Path, mode: str, head: str | None, credentials: Path | None) -> None:
    """Prepare, run ordered smoke modes once or verify existing evidence offline."""
    cfg = from_dict(Smoke, load_yaml(path), where=str(path))
    run = setup.runtime(Path(cfg.runtime))
    profile_path = Path(run.profile)
    profile = from_dict(Exclusive, load_yaml(profile_path), where=str(profile_path))
    root = Path(cfg.root)
    bank, row = source(cfg)
    common, prep = inputs(cfg, run, bank, row)
    dest = root / "preparation.json"
    if mode == "prepare" and not dest.exists():
        with dest.open("x") as f:
            f.write(_dump(prep))
    if dest.read_text() != _dump(prep):
        raise ValueError("smoke preparation changed")
    if mode == "prepare":
        print(_file(dest), prep)
        return
    if not head or not re.fullmatch("[a-f0-9]{40}", head):
        raise ValueError("reviewed head required")
    target = root / "results" / "summary.json"
    guard = Path(profile.local) / (cfg.version + "-review.md")
    if not guard.read_text().startswith(f"PASS {head}\n"):
        raise ValueError("missing pre-use review")
    summary = dict(
        version=cfg.version, head=head, preparation=_file(dest), review=_file(guard), modes={}
    )
    for name in cfg.modes:
        job = dict(**common, mode=name)
        if mode == "run":
            if (
                credentials is None
                or target.exists()
                or _git("rev-parse", "HEAD") != head
                or _git("--no-optional-locks", "status", "--porcelain")
            ):
                raise ValueError("unapproved launch")
            _, acc = connect(profile_path, credentials)
            gpu.launch(
                profile,
                acc,
                run,
                cfg.version + "-" + name,
                Path(cfg.worker).read_bytes(),
                job,
                head,
            )
        summary["modes"][name] = replay(
            cfg, profile, run, job, head, bank.models["4B"][1], row["case"]
        )
    if mode == "run":
        target.parent.mkdir(exist_ok=True)
        with target.open("x") as f:
            f.write(_dump(summary))
    if target.read_text() != _dump(summary):
        raise ValueError("smoke replay changed")
    print(target, _file(target))

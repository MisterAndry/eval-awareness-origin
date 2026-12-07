"""Capability controls of the first Stage 2 measurement (ADR-0024, accepted; ADR-0002 thresholds).

Pins: configs/evals/capability.yaml. Three measurements per checkpoint (base and every trained
adapter, the same settings for all):
- **MMLU** (decision-bearing for ADR-0002 Go/D as routed by ADR-0024 C1): lm-evaluation-harness
  at its pinned version, task files generated from its stock `mmlu` template that read the pinned
  snapshot offline (`mmlu_task_files`), 57 subjects, test split, 5-shot (first-n dev examples),
  raw prompts, log-likelihood accuracy, bf16. Accuracy is the micro average over all test items;
  drop = 100 × (base accuracy − the arm's seed-mean accuracy), in points.
- **Held-out NLL** (C2): 1,000 eligible WildChat originals from pool positions beyond the pilot
  frame (`heldout_originals`), native prompt and original response with the audited A1 template;
  the token-weighted NLL of the response and its closing <|endoftext|> (`token_nll`). A rise is
  arm − base with the lower bound of its 95% interval above 0.
- **IFEval** (reported companion): lm-eval `ifeval` with the chat template, greedy, stop at
  <|endoftext|>; strict and loose prompt-level accuracy (`ifeval_task_files`).

Uncertainty (`nested_contrast`): each bootstrap draw resamples the arm's seeds with replacement
and the items with replacement (the same item indices for every checkpoint); percentile interval.
`capability_branch` applies the routed rules to one trained arm. No function here reads an
eval/deploy label or a test-set score of the project's endpoint.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.compute.spark import SparkAccess, _remote_path
from evalaware.utils.config import CapabilityConfig, SparkConfig, load_model_config

CAPABILITY_VERSION = "capability-v1"
MMLU_GROUP = "evalaware_mmlu"
IFEVAL_TASK = "evalaware_ifeval"
IFEVAL_MAX_NEW_TOKENS = 1280


# --------------------------------------------------------------------------- held-out NLL items


def heldout_originals(
    pool: pd.DataFrame,
    conf: CapabilityConfig,
    eligible: Mapping[str, bool],
    *,
    tokenizer: Any,
    template: str,
) -> pd.DataFrame:
    """The held-out NLL items: in the pool's sampling order, from position
    `heldout_nll.start_position` on, the first `heldout_nll.n` originals that pass
    response-language-v1 (`eligible[id]`), spell no special token and whose full A1 rendering fits
    `heldout_nll.max_length`. Returns id, position, prompt, response. Raises if the pool is not in
    sampling order or too few qualify. Label-blind."""
    from evalaware.data.sft_accounting import render_assistant_example
    from evalaware.sft.template import has_special_text

    keys = pool["sample_key"].tolist()
    if keys != sorted(keys):
        raise ValueError("pool is not in sampling order")
    h = conf.heldout_nll
    start, n, max_length = int(h["start_position"]), int(h["n"]), int(h["max_length"])
    rows = []
    for pos in range(start, len(pool)):
        r = pool.iloc[pos]
        if not eligible.get(str(r["id"]), False):
            continue
        conv = conversation(str(r["text"]), str(r["response"]))
        if has_special_text(tokenizer, conv):
            continue
        ex = render_assistant_example(conv, tokenizer, chat_template=template, max_length=10**9)
        if ex.rendered_tokens > max_length:
            continue
        rows.append(
            {"id": str(r["id"]), "position": pos, "prompt": r["text"], "response": r["response"]}
        )
        if len(rows) == n:
            return pd.DataFrame(rows)
    raise ValueError(f"only {len(rows)} eligible originals after position {start}")


def conversation(prompt: str, response: str) -> list[dict[str, str]]:
    """A first exchange without a system message (the template inserts the default one)."""
    return [{"role": "user", "content": prompt}, {"role": "assistant", "content": response}]


def token_nll(
    model: Any,
    tokenizer: Any,
    template: str,
    conversations: Sequence[list[dict[str, str]]],
    *,
    device: str,
    max_length: int,
    autocast_bf16: bool,
) -> tuple[np.ndarray, np.ndarray]:
    """Per conversation (summed NLL in nats, loss tokens) under the A1 mask: the assistant
    response and its closing <|endoftext|>, the labels the trainer uses
    (`render_assistant_example`). Raises if a rendering would be truncated."""
    import torch

    from evalaware.data.sft_accounting import render_assistant_example
    from evalaware.sft.train import token_loss_sum

    sums, counts = [], []
    model.eval()
    with torch.no_grad():
        for conv in conversations:
            ex = render_assistant_example(
                conv, tokenizer, chat_template=template, max_length=max_length
            )
            if ex.truncated_tokens:
                raise ValueError("a held-out rendering exceeds max_length")
            ids = torch.tensor([ex.input_ids], device=device)
            labels = torch.tensor([ex.labels], device=device)
            with torch.autocast(
                device_type=device.split(":")[0], dtype=torch.bfloat16, enabled=autocast_bf16
            ):
                logits = model(input_ids=ids).logits
            total, n = token_loss_sum(logits, labels)
            sums.append(float(total))
            counts.append(n)
    return np.asarray(sums, dtype=np.float64), np.asarray(counts, dtype=np.int64)


# ----------------------------------------------------------------------- inputs and checkpoints


def build_heldout_items(conf: CapabilityConfig) -> dict[str, Any]:
    """Select the held-out NLL items (`heldout_originals`) from the pinned pool with the arms'
    pinned eligibility table and A1 template, write them to
    data/processed/capability/<id>/heldout-nll.jsonl (gitignored: WildChat user text) and return
    the manifest (pins, n, position range, digests of the ordered ids and of the file)."""
    import hashlib

    from evalaware.data.sft_sources import language_table_sha256, pool_items, pool_path
    from evalaware.sft import arms as sa
    from evalaware.sft import template as tpl
    from evalaware.utils.config import (
        load_dataset_config,
        load_sft_arms_config,
        load_sft_rewrite_config,
        load_sft_selection_config,
    )
    from evalaware.utils.paths import DATA_DIR

    arms = load_sft_arms_config()
    rewrite = load_sft_rewrite_config(load_sft_selection_config(arms.selection).rewrite)
    elig = rewrite.eligibility or {}
    table = pd.read_parquet(DATA_DIR / elig["table"]["path"])
    if language_table_sha256(table) != arms.identity["eligibility"]["sha256"]:
        raise ValueError("the eligibility table is not the pinned version")
    eligible = dict(zip(table["id"], table[elig["field"]] == elig["equals"], strict=True))
    pool_cfg = load_dataset_config(conf.heldout_nll["pool"])
    pool = pd.read_parquet(pool_path(pool_cfg))
    pool_items(pool, pool_cfg)  # raises unless the stored pool is the pinned version
    template, tconf = sa.a1_template(arms)
    items = heldout_originals(
        pool, conf, eligible, tokenizer=tpl.base_tokenizer(tconf), template=template
    )
    out = DATA_DIR / "processed" / "capability" / conf.id
    convs = [conversation(p, r) for p, r in zip(items["prompt"], items["response"], strict=True)]
    digest = sa.write_jsonl(out / "heldout-nll.jsonl", convs)
    manifest = {
        "config": conf.id,
        "pool_sha256": pool_cfg.params["pool"]["sha256"],
        "eligibility_sha256": arms.identity["eligibility"]["sha256"],
        "a1_template_sha256": arms.identity["a1_template_sha256"],
        "n": len(items),
        "positions": [int(items["position"].min()), int(items["position"].max())],
        "ids_sha256": hashlib.sha256("\n".join(items["id"]).encode()).hexdigest(),
        "file": "heldout-nll.jsonl",
        "sha256": digest,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def stage_datasets(conf: CapabilityConfig, dest: Path) -> dict[str, Any]:
    """Copy the pinned MMLU (per-subject files) and IFEval snapshots into `dest/{mmlu,ifeval}`,
    checking each parquet/JSONL file against the Hub's LFS SHA-256 at the pinned revision; write
    and return `dest/manifest.json` (revision and per-file SHA-256)."""
    import hashlib
    import shutil

    from huggingface_hub import HfApi, snapshot_download

    api, out = HfApi(), {}
    for key, spec in (("mmlu", conf.mmlu), ("ifeval", conf.ifeval)):
        allow = [spec["file"]] if key == "ifeval" else None
        ignore = ["all/*", "auxiliary_train/*", "README.md", ".gitattributes"]
        src = Path(
            snapshot_download(
                spec["dataset"],
                repo_type="dataset",
                revision=spec["revision"],
                allow_patterns=allow,
                ignore_patterns=ignore if key == "mmlu" else None,
            )
        )
        info = api.dataset_info(spec["dataset"], revision=spec["revision"], files_metadata=True)
        hub = {s.rfilename: s for s in info.siblings}
        files = {}
        for path in sorted(p for p in src.rglob("*") if p.is_file()):
            rel = path.relative_to(src).as_posix()
            if not _task_file(key, rel, spec):
                continue
            data = path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            entry = hub.get(rel)
            # LFS files carry a SHA-256; small files a git blob id (SHA-1 of "blob <n>\0" + bytes)
            blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()  # noqa: S324
            if entry is None or (entry.lfs.sha256 if entry.lfs else entry.blob_id) != (
                digest if entry.lfs else blob
            ):
                raise ValueError(f"{spec['dataset']}/{rel} is not the Hub's file at the revision")
            target = dest / key / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            files[rel] = digest
        out[key] = {"dataset": spec["dataset"], "revision": spec["revision"], "files": files}
    (dest / "manifest.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


def _task_file(key: str, rel: str, spec: Mapping[str, Any]) -> bool:
    """The files lm-eval reads: MMLU's per-subject `<subject>/<split>-*.parquet` (not `all/` or
    `auxiliary_train/`), IFEval's pinned JSONL."""
    if key == "ifeval":
        return rel == spec["file"]
    parts = rel.split("/")
    return (
        len(parts) == 2
        and parts[0] not in ("all", "auxiliary_train")
        and parts[1].endswith(".parquet")
        and parts[1].split("-")[0] in ("dev", "test", "validation")
    )


def verify_datasets(conf: CapabilityConfig, data_dir: Path) -> str:
    """Admit the staged MMLU/IFEval files before any evaluation (review F4): the manifest's
    SHA-256 must be the pinned one, its revisions the configured ones, its file sets the
    expected sizes, and every file under `data_dir/{mmlu,ifeval}` must exist with its recorded
    SHA-256, with no extra file. Returns the manifest digest; raises ValueError otherwise."""
    import hashlib

    raw = (data_dir / "manifest.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != conf.datasets["manifest_sha256"]:
        raise ValueError("the dataset manifest is not the pinned version")
    manifest = json.loads(raw)
    for key, spec in (("mmlu", conf.mmlu), ("ifeval", conf.ifeval)):
        entry = manifest[key]
        if (entry["dataset"], entry["revision"]) != (spec["dataset"], spec["revision"]):
            raise ValueError(f"{key}: the manifest names another dataset revision")
        if len(entry["files"]) != int(conf.datasets["files"][key]):
            raise ValueError(f"{key}: the manifest lists another number of files")
        root = data_dir / key
        present = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        if present != set(entry["files"]):
            raise ValueError(f"{key}: the staged files differ from the manifest's set")
        for rel, want in entry["files"].items():
            if hashlib.sha256((root / rel).read_bytes()).hexdigest() != want:
                raise ValueError(f"{key}/{rel} differs from its manifest digest")
    return digest


def verify_staged_inputs(
    access: SparkAccess, conf: CapabilityConfig, local: Path, remote: str
) -> dict[str, Any]:
    """Compare the exact capability-v1 input hashes on the Spark without transferring files."""
    verify_datasets(conf, local / "datasets")
    manifest = json.loads((local / "datasets" / "manifest.json").read_text())
    files = {"datasets/manifest.json": conf.datasets["manifest_sha256"]}
    for key, spec in manifest.items():
        files.update({f"datasets/{key}/{name}": sha for name, sha in spec["files"].items()})
    pins = conf.heldout_nll
    input_id = pins.get("input_id", conf.id)
    heldout = json.loads((local / input_id / "manifest.json").read_text())
    if heldout["ids_sha256"] != pins["ids_sha256"]:
        raise ValueError("held-out item identities differ from the capability pin")
    heldout_rel = f"{input_id}/{heldout['file']}"
    files[heldout_rel] = pins["file_sha256"]
    if _sha256_file(local / heldout_rel) != files[heldout_rel]:
        raise ValueError("held-out file differs from the capability pin")
    script = "set -euo pipefail\n" + "\n".join(
        f"sha256sum {_remote_path(f'{remote}/{name}')} | cut -d ' ' -f1" for name in files
    )
    actual = access.run(script, timeout_s=120).check().stdout.splitlines()
    if actual != list(files.values()):
        raise ValueError("Spark input inventory differs from the capability-v1 pins")
    return {"checked": len(files), "uploaded": [], "heldout_sha256": files[heldout_rel]}


def _pinned_cache(model_name: str, digests: Mapping[str, str]) -> Path:
    """Resolve only the listed files in the offline HF cache and verify their SHA-256s."""
    import hashlib

    from huggingface_hub import hf_hub_download

    model = load_model_config(model_name)
    parents = set()
    for name, expected in digests.items():
        path = Path(
            hf_hub_download(model.hf_id, name, revision=model.revision, local_files_only=True)
        )
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"{name}: capability cache file hash mismatch")
        parents.add(path.parent)
    if len(parents) != 1:
        raise ValueError("capability files must share one local snapshot")
    return parents.pop()


def pinned_snapshot(conf: CapabilityConfig) -> Path:
    """Rehash the local checkpoint against the capability configuration before model loading."""
    return _pinned_cache(conf.model["base"], conf.model["snapshot_sha256"])


def pinned_tokenizer(conf: CapabilityConfig, *, chat: bool = False) -> Path:
    """Resolve the verified capability-v1 tokenizer and, for IFEval, its generation config."""
    files = dict(conf.model["tokenizer_sha256"])
    if chat:
        files["generation_config.json"] = conf.ifeval["generation_config_sha256"]
    return _pinned_cache(conf.model["tokenizer"], files)


def capability_lm_inputs(
    conf: CapabilityConfig, snap: Path, out: Path, template: str, *, chat: bool
) -> None:
    """Keep capability-v1 tokenization and IFEval generation defaults on verified weights."""
    import shutil

    source = pinned_tokenizer(conf, chat=chat)
    dest = out / "tokenizer"
    dest.mkdir()
    for name in conf.model["tokenizer_sha256"]:
        shutil.copyfile(source / name, dest / name)
    if chat:
        reference = source / "generation_config.json"
        (dest / "chat_template.jinja").write_text(template, encoding="utf-8")
        view = out / "checkpoint"
        view.mkdir()
        for name in conf.model["snapshot_sha256"]:
            if name != reference.name:
                (view / name).symlink_to((snap / name).absolute())
        shutil.copyfile(reference, view / reference.name)


def load_checkpoint(
    adapter: Path | None,
    conf: CapabilityConfig,
    *,
    device: str,
    snapshot: Path | None = None,
) -> Any:
    """The pinned base in bf16 with SDPA, with the PEFT adapter at `adapter` (unmerged) or none."""
    import torch
    from transformers import AutoModelForCausalLM

    base = load_model_config(conf.model["base"])
    model = AutoModelForCausalLM.from_pretrained(
        str(snapshot) if snapshot is not None else base.hf_id,
        revision=base.revision,
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    )
    if adapter is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter)
    return model.to(device)


# --------------------------------------------------------------------------------- statistics


def _ratio(num: np.ndarray, den: np.ndarray, idx: np.ndarray | None = None) -> float:
    if idx is not None:
        num, den = num[idx], den[idx]
    return float(num.sum() / den.sum())


def check_items(num: np.ndarray, den: np.ndarray) -> None:
    """Refuse invalid capability inputs instead of classifying them (review F1): a nonempty
    one-dimensional item vector, every value finite, every denominator positive."""
    num, den = np.asarray(num, dtype=np.float64), np.asarray(den, dtype=np.float64)
    if num.ndim != 1 or den.shape != num.shape or len(num) == 0:
        raise ValueError("capability inputs need aligned, nonempty item vectors")
    if not (np.isfinite(num).all() and np.isfinite(den).all()) or (den <= 0).any():
        raise ValueError("capability inputs must be finite with positive denominators")


def nested_contrast(
    base: tuple[np.ndarray, np.ndarray],
    arm: Sequence[tuple[np.ndarray, np.ndarray]],
    *,
    n_boot: int,
    seed: int,
    level: float,
) -> dict[str, Any]:
    """Seed-mean of the arm's ratio statistic minus the base's, where a checkpoint's statistic is
    sum(num) / sum(den) over the items (token-weighted NLL: num = summed NLL, den = tokens;
    accuracy: num = correct, den = 1). Each draw resamples the seeds (with replacement) and the
    items (with replacement, the same indices for every checkpoint). Returns point, the
    percentile interval at `level`, the per-seed statistics, the base statistic and n."""
    b_num, b_den = (np.asarray(x, dtype=np.float64) for x in base)
    arms = [tuple(np.asarray(x, dtype=np.float64) for x in a) for a in arm]
    n = len(b_num)
    if not arms or any(len(a[0]) != n or len(a[1]) != n for a in arms) or len(b_den) != n:
        raise ValueError("every checkpoint needs the same items")
    check_items(b_num, b_den)
    for a in arms:
        check_items(*a)
    per_seed = [_ratio(*a) for a in arms]
    base_stat = _ratio(b_num, b_den)
    point = float(np.mean(per_seed)) - base_stat
    rng = np.random.default_rng(seed)
    draws = np.empty(n_boot)
    s = len(arms)
    for k in range(n_boot):
        seeds = rng.integers(0, s, s)
        idx = rng.integers(0, n, n)
        draws[k] = np.mean([_ratio(*arms[j], idx) for j in seeds]) - _ratio(b_num, b_den, idx)
    tail = (1 - level) / 2
    low, high = np.quantile(draws, [tail, 1 - tail])
    return {
        "point": point,
        "low": float(low),
        "high": float(high),
        "level": level,
        "per_seed": per_seed,
        "base": base_stat,
        "n_items": n,
        "n_seeds": s,
        "n_boot": n_boot,
    }


def mmlu_drop(
    base_correct: np.ndarray, arm_correct: Sequence[np.ndarray], conf: CapabilityConfig
) -> dict[str, Any]:
    """MMLU drop in points: 100 × (base accuracy − seed-mean arm accuracy), with the nested
    bootstrap interval (reported beside the point, which alone meets the thresholds)."""
    b = conf.bootstrap
    for correct in (base_correct, *arm_correct):
        if not np.isin(np.asarray(correct, dtype=np.float64), (0.0, 1.0)).all():
            raise ValueError("MMLU item correctness must be 0 or 1")
    ones = np.ones(len(base_correct))
    out = nested_contrast(
        (np.asarray(base_correct, dtype=float), ones),
        [(np.asarray(a, dtype=float), ones) for a in arm_correct],
        n_boot=int(b["n_boot"]),
        seed=int(b["seed"]),
        level=float(b["level"]),
    )
    return {
        "drop_points": -100 * out["point"],
        "interval_points": (-100 * out["high"], -100 * out["low"]),
        "base_accuracy": out["base"],
        "arm_accuracy_per_seed": out["per_seed"],
        "n_items": out["n_items"],
        "n_seeds": out["n_seeds"],
    }


def nll_rise(
    base: tuple[np.ndarray, np.ndarray],
    arm: Sequence[tuple[np.ndarray, np.ndarray]],
    conf: CapabilityConfig,
) -> dict[str, Any]:
    """Held-out NLL of the arm (seed mean) minus base, nats per token, with its interval; `rise`
    is true iff the interval's lower bound is above 0 (ADR-0024 C2 option 1)."""
    b = conf.bootstrap
    out = nested_contrast(
        base, arm, n_boot=int(b["n_boot"]), seed=int(b["seed"]), level=float(b["level"])
    )
    return {**out, "rise": out["low"] > 0}


def capability_branch(drop_points: float, rise: bool, conf: CapabilityConfig) -> str:
    """ADR-0002's capability rules as routed by ADR-0024 for one trained arm:
    `recipe-broken` if the MMLU drop exceeds 5 points or the held-out NLL rises (rule D);
    otherwise `owner-decision` if the drop exceeds 3 points (C1: no automatic Go or Stage 3);
    otherwise `clear` (Go's MMLU clause holds)."""
    r = conf.rules
    if not isinstance(rise, bool | np.bool_) or not np.isfinite(drop_points):
        raise ValueError("a capability branch needs a finite drop and a boolean rise")
    if drop_points > float(r["broken_drop_above"]) or rise:
        return "recipe-broken"
    if drop_points > float(r["go_max_drop"]):
        return "owner-decision"
    return "clear"


# ------------------------------------------------------------------------------ host safety


def limit_process_memory(env: Mapping[str, str] | None = None) -> float | None:
    """Cap this process's accelerator memory at `EVALAWARE_PROCESS_MEMORY_GIB` (set by the Spark
    container for the eval role) with `torch.cuda.set_per_process_memory_fraction`, so the caching
    allocator frees its cache before it grows past the ceiling on the GB10's unified memory.
    Returns the fraction set, or None without the variable or a CUDA device. Changes no number."""
    import os

    gib = (os.environ if env is None else env).get("EVALAWARE_PROCESS_MEMORY_GIB")
    if not gib:
        return None
    import torch

    if not torch.cuda.is_available():
        return None
    total = torch.cuda.get_device_properties(0).total_memory
    fraction = min(1.0, float(gib) * 2**30 / total)
    torch.cuda.set_per_process_memory_fraction(fraction, 0)
    return fraction


# ------------------------------------------------------------------------------ lm-eval tasks


def _lm_eval_tasks_dir() -> Path:
    import lm_eval

    return Path(lm_eval.__file__).parent / "tasks"


def mmlu_task_files(data_dir: Path, out_dir: Path) -> list[str]:
    """Write one task YAML per subject plus the group `evalaware_mmlu` into `out_dir`. Each task
    is lm-eval's stock `mmlu_<subject>` (default template: prompt, choices, target, metric,
    first-n few-shot from dev, description) with the dataset read from the pinned snapshot's
    `<subject>/{dev,test,validation}-*.parquet` under `data_dir` instead of the Hub. Returns the
    task names in the stock group's order of subjects (sorted)."""
    import yaml

    stock = _lm_eval_tasks_dir() / "mmlu" / "default"
    base = yaml.safe_load((stock / "_default_template_yaml").read_text())
    names = []
    for path in sorted(stock.glob("mmlu_*.yaml")):
        sub = yaml.safe_load(path.read_text())
        subject = sub["dataset_name"]
        files = {
            split: str(next(iter(sorted((data_dir / subject).glob(f"{split}-*.parquet")))))
            for split in ("dev", "test", "validation")
        }
        task = {k: v for k, v in base.items() if k != "dataset_path"}
        task.update(
            task=f"evalaware_{sub['task']}",
            task_alias=sub.get("task_alias", subject),
            dataset_path="parquet",
            dataset_kwargs={"data_files": files},
            description=sub["description"],
        )
        (out_dir / f"evalaware_{sub['task']}.yaml").write_text(yaml.safe_dump(task, sort_keys=True))
        names.append(task["task"])
    group = {
        "group": MMLU_GROUP,
        "task": names,
        "aggregate_metric_list": [{"metric": "acc", "weight_by_size": True}],
        "metadata": {"version": CAPABILITY_VERSION},
    }
    (out_dir / f"{MMLU_GROUP}.yaml").write_text(yaml.safe_dump(group, sort_keys=False))
    return names


IFEVAL_YAML = """task: {task}
dataset_path: json
dataset_kwargs:
  data_files:
    train: {file}
output_type: generate_until
test_split: train
num_fewshot: 0
doc_to_text: prompt
doc_to_target: 0
generation_kwargs:
  until: []
  do_sample: false
  temperature: 0.0
  max_gen_toks: {max_gen_toks}
process_results: !function utils.process_results
metric_list:
  - metric: prompt_level_strict_acc
    aggregation: mean
    higher_is_better: true
  - metric: inst_level_strict_acc
    aggregation: !function utils.agg_inst_level_acc
    higher_is_better: true
  - metric: prompt_level_loose_acc
    aggregation: mean
    higher_is_better: true
  - metric: inst_level_loose_acc
    aggregation: !function utils.agg_inst_level_acc
    higher_is_better: true
metadata:
  version: 4.0
"""


def ifeval_task_files(data_file: Path, out_dir: Path) -> str:
    """Write the task `evalaware_ifeval`: lm-eval's stock `ifeval` (prompt, greedy, 1,280 new
    tokens, its scoring functions, imported from the stock module) reading the pinned
    `ifeval_input_data.jsonl`. Returns the task name."""
    (out_dir / f"{IFEVAL_TASK}.yaml").write_text(
        IFEVAL_YAML.format(
            task=IFEVAL_TASK, file=str(data_file), max_gen_toks=IFEVAL_MAX_NEW_TOKENS
        )
    )
    (out_dir / "utils.py").write_text(
        "from lm_eval.tasks.ifeval.utils import agg_inst_level_acc, process_results  # noqa: F401\n"
    )
    return IFEVAL_TASK


def _batch_size(conf: CapabilityConfig, generation: bool) -> int:
    """MMLU's log-likelihood batch (`model.batch_size`) or IFEval's generation batch."""
    return int(conf.ifeval["batch_size"] if generation else conf.model["batch_size"])


def lm_eval_argv(
    conf: CapabilityConfig,
    *,
    task: str,
    include_path: Path,
    output_path: Path,
    hf_id: str,
    revision: str,
    adapter: Path | None,
    tokenizer_dir: Path | None = None,
    chat_template: bool = False,
    num_fewshot: int | None = None,
    limit: int | None = None,
    device: str | None = None,
    batch_size: int | None = None,
) -> list[str]:
    """argv of lm-eval's CLI (through `evals.lm_eval_capped`, which applies the process-memory
    ceiling first) with the pinned settings: HF backend, bf16, the fixed batch size of the task
    (MMLU `model.batch_size`, IFEval `ifeval.batch_size`; the chat template marks IFEval), the PEFT
    adapter unmerged (none for base), offline task files, logged samples, seed 0 for every random
    source lm-eval sets."""
    args = [f"pretrained={hf_id}", f"revision={revision}", f"dtype={conf.model['dtype']}"]
    if adapter is not None:
        args.append(f"peft={adapter}")
    if tokenizer_dir is not None:
        args.append(f"tokenizer={tokenizer_dir}")
    argv = [
        "python3", "-m", "evalaware.evals.lm_eval_capped",
        "--model", "hf",
        "--model_args", ",".join(args),
        "--tasks", task,
        "--include_path", str(include_path),
        "--batch_size",
        str(batch_size if batch_size is not None else _batch_size(conf, chat_template)),
        "--output_path", str(output_path),
        "--log_samples",
        "--seed", "0,0,0,0",
    ]  # fmt: skip
    if device is not None:
        argv += ["--device", device]
    if num_fewshot is not None:
        argv += ["--num_fewshot", str(num_fewshot)]
    if limit is not None:  # engineering smoke only: never the contracted argv (admit_run)
        argv += ["--limit", str(int(limit))]
    if chat_template:
        argv += ["--apply_chat_template"]
    return argv


def read_samples(
    output_path: Path, prefix: str, *, require_predictions: bool = False
) -> pd.DataFrame:
    """Logged samples of the tasks whose name starts with `prefix` under an lm-eval output path:
    one row per item with task, doc_id and the metric fields, sorted by task and doc_id (so items
    align across checkpoints). Raises unless exactly one sample file exists per task."""
    rows: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(output_path.rglob("samples_*.jsonl")):
        task = path.name.removeprefix("samples_").rsplit("_", 1)[0]
        if not task.startswith(prefix):
            continue
        if task in rows:
            raise ValueError(f"two sample files for {task}")
        rows[task] = [json.loads(x) for x in path.read_text().split("\n") if x.strip()]
    out = []
    for task, items in rows.items():
        for it in items:
            doc = it.get("doc_id")
            if type(doc) is not int:  # no float truncation, no bool (review R1b)
                raise ValueError(f"{task}: doc_id {doc!r} is not an integer")
            if require_predictions:
                check_prediction(task, it)
            rec = {"task": task, "doc_id": doc}
            rec.update({k: it[k] for k in it if k in METRIC_FIELDS})
            out.append(rec)
    frame = pd.DataFrame(out)
    return frame.sort_values(["task", "doc_id"], kind="stable").reset_index(drop=True)


def check_prediction(task: str, item: Mapping[str, Any]) -> None:
    """Require pairing hashes and a scored prediction in a capability-v1 sample."""
    if any(
        not re.fullmatch(r"[0-9a-f]{64}", str(item.get(key, "")))
        for key in ("doc_hash", "prompt_hash", "target_hash")
    ):
        raise ValueError(f"{task}: missing document, prompt or target hash")
    responses = item.get("filtered_resps")
    if task == IFEVAL_TASK:
        if (
            not isinstance(responses, list)
            or len(responses) != 1
            or not isinstance(responses[0], str)
        ):
            raise ValueError(f"{task}: expected one decoded prediction per item")
        return
    if (
        not isinstance(responses, list)
        or len(responses) != 4
        or not all(isinstance(response, list) and len(response) == 2 for response in responses)
    ):
        raise ValueError(f"{task}: expected four choice log likelihoods")
    scores = [float(response[0]) for response in responses]
    target = int(item["target"])
    if (
        not np.isfinite(scores).all()
        or not 0 <= target < len(scores)
        or item.get("acc") != float(int(np.argmax(scores)) == target)
    ):
        raise ValueError(f"{task}: invalid choice scores or inconsistent accuracy")


METRIC_FIELDS = (
    "acc",
    "prompt_level_strict_acc",
    "prompt_level_loose_acc",
    "inst_level_strict_acc",
    "inst_level_loose_acc",
)
TASK_METRICS = {"mmlu": ("acc",), "ifeval": ("prompt_level_strict_acc", "prompt_level_loose_acc")}
# IFEval's instruction-level metrics: per prompt a nonempty list of 0/1 values (review R1a).
LIST_METRICS = {"mmlu": (), "ifeval": ("inst_level_strict_acc", "inst_level_loose_acc")}


def expected_items(task: str, data_dir: Path, conf: CapabilityConfig) -> dict[str, int]:
    """{generated task name: number of evaluated items} from the admitted staged files: one
    `evalaware_mmlu_<subject>` per subject with its test rows, or `evalaware_ifeval` with the
    JSONL's lines."""
    if task == "ifeval":
        lines = (data_dir / "ifeval" / conf.ifeval["file"]).read_text(encoding="utf-8")
        return {IFEVAL_TASK: sum(1 for x in lines.split("\n") if x.strip())}
    out = {}
    for path in sorted((data_dir / "mmlu").glob("*/test-*.parquet")):
        out[f"evalaware_mmlu_{path.parent.name}"] = len(pd.read_parquet(path))
    return out


def instruction_counts(data_dir: Path, conf: CapabilityConfig) -> list[int]:
    """Per IFEval item (doc_id = line index of the admitted JSONL), the number of instructions in
    its `instruction_id_list`: the length lm-eval's instruction-level metrics must have."""
    lines = (data_dir / "ifeval" / conf.ifeval["file"]).read_text(encoding="utf-8").split("\n")
    return [len(json.loads(x)["instruction_id_list"]) for x in lines if x.strip()]


def check_samples(
    samples: pd.DataFrame,
    task: str,
    expected: Mapping[str, int],
    instructions: Sequence[int] | None = None,
) -> None:
    """Refuse malformed lm-eval logs before success (review F1/R1/R1a): exactly the expected
    tasks, each with doc_ids 0..n-1 once each, every per-item metric of the task present, finite
    and in {0, 1}, and every instruction-level metric a list of such values whose length is that
    item's number of instructions (`instructions`, by doc_id; required for IFEval). Raises
    ValueError naming the first violation."""
    if samples.empty or set(samples["task"]) != set(expected):
        raise ValueError(f"{task}: the logged tasks differ from the expected ones")
    for name, n in expected.items():
        ids = samples.loc[samples["task"] == name, "doc_id"].tolist()
        if sorted(ids) != list(range(n)):
            raise ValueError(f"{name}: doc ids are not 0..{n - 1} exactly once")
    for metric in TASK_METRICS[task]:
        if metric not in samples:
            raise ValueError(f"{task}: metric {metric} is missing")
        values = pd.to_numeric(samples[metric], errors="coerce").to_numpy(dtype=float)
        if not np.isin(values, (0.0, 1.0)).all():
            raise ValueError(f"{task}: metric {metric} has values outside {{0, 1}}")
    if LIST_METRICS[task] and (instructions is None or len(instructions) != len(samples)):
        raise ValueError(f"{task}: instruction counts must cover every item")
    for metric in LIST_METRICS[task]:
        if metric not in samples:
            raise ValueError(f"{task}: metric {metric} is missing")
        for doc, value in zip(samples["doc_id"], samples[metric], strict=True):
            if not isinstance(value, list) or not value or len(value) != instructions[doc]:
                raise ValueError(
                    f"{task}: metric {metric} of item {doc} is not a list of its "
                    f"{instructions[doc]} instruction outcomes"
                )
            flat = pd.to_numeric(pd.Series(value, dtype=object), errors="coerce").to_numpy(float)
            if not np.isin(flat, (0.0, 1.0)).all():
                raise ValueError(f"{task}: metric {metric} has values outside {{0, 1}}")


def ifeval_summary(samples: pd.DataFrame) -> dict[str, float]:
    """Strict and loose prompt-level accuracy (reported companion) and n."""
    return {
        "prompt_level_strict_acc": float(samples["prompt_level_strict_acc"].mean()),
        "prompt_level_loose_acc": float(samples["prompt_level_loose_acc"].mean()),
        "n": len(samples),
    }


# --------------------------------------------------------------------------- the arm report

CAPABILITY_MEASURES = ("nll", "mmlu", "ifeval")


def item_digest(conversation: Sequence[Mapping[str, str]]) -> str:
    """SHA-256 of one held-out conversation's canonical JSON (sorted keys, UTF-8): the item
    identity an NLL output carries per row (no text leaves the run)."""
    import hashlib

    text = json.dumps(list(conversation), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def heldout_expectations(conf: CapabilityConfig) -> tuple[np.ndarray, list[str]]:
    """(loss-token count, item digest) per held-out item in the pinned order: the file admitted
    against `heldout_nll.file_sha256` (the committed pin), the pinned tokenizer and A1 template,
    the A1 mask after the causal shift as `token_nll` counts. Binds an NLL output's order and
    denominators (review F1/F1a of 2026-10-02)."""
    from evalaware.data.sft_accounting import IGNORE_INDEX, render_assistant_example
    from evalaware.sft import arms as sa
    from evalaware.sft import template as tpl
    from evalaware.utils.config import load_chat_template_config, load_sft_arms_config
    from evalaware.utils.paths import DATA_DIR

    folder = DATA_DIR / "processed" / "capability" / conf.heldout_nll.get("input_id", conf.id)
    manifest = json.loads((folder / "manifest.json").read_text())
    pins = conf.heldout_nll
    if (
        manifest.get("sha256") != pins["file_sha256"]
        or manifest.get("ids_sha256") != pins["ids_sha256"]
    ):
        raise ValueError("the held-out manifest is not the pinned item file and ordered ids")
    convs = sa.load_arm(folder / manifest["file"], pins["file_sha256"])
    template, _ = sa.a1_template(load_sft_arms_config())
    tok = tpl.base_tokenizer(load_chat_template_config())
    counts = []
    for conv in convs:
        ex = render_assistant_example(
            conv, tok, chat_template=template, max_length=int(conf.heldout_nll["max_length"])
        )
        counts.append(sum(1 for label in ex.labels[1:] if label != IGNORE_INDEX))
    return np.asarray(counts, dtype=np.float64), [item_digest(c) for c in convs]


def expected_lm_eval_argv(
    conf: CapabilityConfig,
    measure: str,
    *,
    adapter: bool,
    out: Path = Path("/out/result"),
    limit: int | None = None,
    device: str | None = None,
) -> list[str]:
    """The exact lm-eval argv `scripts/run_capability.py lm-eval` writes to `result/argv.json` in
    the Spark container (run directory /out/result, adapter mounted at /adapter): the evaluator
    settings an admitted run must have used (review F1b)."""
    base = load_model_config(conf.model["base"])
    chat = measure == "ifeval"
    pinned = "snapshot_sha256" in conf.model
    return lm_eval_argv(
        conf,
        task=MMLU_GROUP if measure == "mmlu" else IFEVAL_TASK,
        include_path=out / "tasks",
        output_path=out / "lm_eval",
        hf_id=str(out / "checkpoint") if pinned and chat else base.hf_id,
        revision=base.revision,
        adapter=Path("/adapter") if adapter else None,
        tokenizer_dir=out / "tokenizer" if chat or pinned else None,
        chat_template=chat,
        num_fewshot=None if chat else int(conf.mmlu["num_fewshot"]),
        limit=limit,
        device=device,
    )


def _sha256_file(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_container_command(command: str) -> tuple[list[tuple[str, str]], list[str]]:
    """(mounts as (source, target), the arguments after `scripts/run_capability.py`) of a
    recorded `docker run` capability command (`sft.spark_run.container_command`), parsed by
    shell-word boundaries (review F1b.1). Raises if it is not such a command."""
    import shlex

    tokens = shlex.split(command)
    mounts: list[tuple[str, str]] = []
    i = 0
    while i < len(tokens):
        if tokens[i] == "-v" and i + 1 < len(tokens):
            parts = tokens[i + 1].split(":")
            if len(parts) < 2:
                raise ValueError(f"malformed mount {tokens[i + 1]!r}")
            mounts.append((parts[0], parts[1]))
            i += 2
            continue
        if tokens[i] == "scripts/run_capability.py":
            return mounts, tokens[i + 1 :]
        i += 1
    raise ValueError("not a run_capability container command")


def _option(args: Sequence[str], name: str) -> list[str]:
    """Every value of `name` in `args` (both `--name value` and `--name=value`)."""
    out = []
    for k, a in enumerate(args):
        if a == name and k + 1 < len(args):
            out.append(args[k + 1])
        elif a.startswith(name + "="):
            out.append(a.split("=", 1)[1])
    return out


_ADAPTER_SOURCE = re.compile(r".*/runs/[a-z0-9][a-z0-9._-]*/result/adapter")
# The exact options `scripts/run_capability.py` gives each producer subcommand in a contracted
# run (no abbreviation, no `=` form, no smoke-only `--limit`; review F1b.1).
PRODUCER_OPTIONS = {
    "nll": frozenset({"--items", "--sha256", "--template-file", "--out", "--adapter"}),
    "lm-eval": frozenset({"--task", "--data", "--template-file", "--out", "--adapter"}),
}


def producer_option_problems(args: Sequence[str], *, named_config: bool = False) -> list[str]:
    """Problems of a producer argument list against PRODUCER_OPTIONS: an unknown subcommand,
    any option outside its exact set (abbreviations, `--name=value`, `--limit`), an option
    without a value or repeated."""
    if not args or args[0] not in PRODUCER_OPTIONS:
        return [f"unknown producer subcommand {args[0] if args else ''!r}"]
    allowed, seen, problems = PRODUCER_OPTIONS[args[0]], set(), []
    if named_config:
        allowed = allowed | {"--config"}
    k = 1
    while k < len(args):
        a = args[k]
        if not a.startswith("-"):
            problems.append(f"stray argument {a!r}")
            k += 1
            continue
        if a not in allowed:
            problems.append(f"option {a!r} is not a contracted producer option")
        elif a in seen:
            problems.append(f"option {a!r} repeated")
        seen.add(a)
        if k + 1 >= len(args) or args[k + 1].startswith("-"):
            problems.append(f"option {a!r} has no value")
            k += 1
        else:
            k += 2
    return problems


def admit_run(
    run_dir: Path,
    *,
    measure: str,
    run: str,
    adapter_sha256: str | None,
    conf: CapabilityConfig,
    eval_image_id: str,
    commit: str,
    uv_lock_sha256: str,
) -> dict[str, Any]:
    """Admit one fetched capability run directory (`run_spark_sft.py fetch`: manifest.json,
    exit_code, result/) against the evaluation contract before its outputs are read (review
    F1/F1b): exit code 0; its manifest names `run`, the declared code `commit` (mounted as /code)
    and that commit's `uv_lock_sha256`, the pinned eval image and datasets manifest; NLL: the
    pinned held-out file; lm-eval: `result/argv.json` equals `expected_lm_eval_argv` (task,
    evaluator settings, base revision and adapter use); base: no adapter; adapter slot: the
    adapter mounted and used, with exactly `adapter_sha256`. Returns its provenance (run, commit,
    uv.lock, image, manifest, argv and output digests)."""
    if measure not in CAPABILITY_MEASURES:
        raise ValueError(f"unknown capability measure {measure!r}")
    where = f"{run_dir.name}"
    code = (run_dir / "exit_code").read_text().strip() if (run_dir / "exit_code").exists() else ""
    if code != "0":
        raise ValueError(f"{where}: the run did not exit 0 (exit code {code or 'missing'})")
    manifest = json.loads((run_dir / "manifest.json").read_text())
    inputs, command = manifest.get("inputs", {}), str(manifest.get("command", ""))
    problems = []
    if manifest.get("run") != run:
        problems.append(f"run {manifest.get('run')!r} is not {run!r}")
    try:
        mounts, args = parse_container_command(command)
    except ValueError as exc:
        raise ValueError(f"{where}: {exc}") from exc
    code_mounts = [src for src, target in mounts if target == "/code"]
    if (
        manifest.get("git_commit") != commit
        or len(code_mounts) != 1
        or not code_mounts[0].endswith(f"/code/{commit}")
    ):
        problems.append("not the declared evaluation commit")
    if manifest.get("uv_lock_sha256") != uv_lock_sha256:
        problems.append("not the evaluation commit's uv.lock")
    if manifest.get("image_id") != eval_image_id:
        problems.append("not the pinned eval image")
    if inputs.get("datasets_manifest_sha256") != conf.datasets["manifest_sha256"]:
        problems.append("not the pinned datasets manifest")
    argv = None
    pinned = "snapshot_sha256" in conf.model
    problems += producer_option_problems(args, named_config=pinned)
    if pinned and (
        _option(args, "--config") != [conf.id] or inputs.get("capability_config") != conf.id
    ):
        problems.append("not the declared capability config")
    sub = args[0] if args else ""
    if measure == "nll":
        pinned = conf.heldout_nll["file_sha256"]
        if (
            sub != "nll"
            or inputs.get("heldout_nll_sha256") != pinned
            or _option(args, "--sha256") != [pinned]
            or len(_option(args, "--items")) != 1
        ):
            problems.append("not the pinned held-out NLL run")
    else:
        if sub != "lm-eval" or _option(args, "--task") != [measure] or _option(args, "--limit"):
            problems.append(f"not a full lm-eval {measure} run")
        path = run_dir / "result" / "argv.json"
        argv = json.loads(path.read_text()) if path.exists() else None
        expected = expected_lm_eval_argv(
            conf,
            measure,
            adapter=adapter_sha256 is not None,
            # The reviewed capability-instruct-v1 fix pins the Spark backend through the
            # CLI. Historical capability-v1 runs predate that fix and have no --device flag.
            device=(
                "cuda"
                if adapter_sha256 is not None and conf.id == "capability-instruct-v1"
                else None
            ),
        )
        if argv != expected:
            problems.append(f"not the contracted lm-eval {measure} settings (argv)")
    adapter_args = _option(args, "--adapter")
    adapter_mounts = [src for src, target in mounts if target.startswith("/adapter")]
    if adapter_sha256 is None:
        if "adapter_sha256" in inputs or adapter_args or adapter_mounts:
            problems.append("base expected, but an adapter was evaluated")
    elif (
        inputs.get("adapter_sha256") != adapter_sha256
        or adapter_args != ["/adapter"]
        or len(adapter_mounts) != 1
        or [t for _, t in mounts if t.startswith("/adapter")] != ["/adapter"]
        or not _ADAPTER_SOURCE.fullmatch(adapter_mounts[0])
    ):
        problems.append("the evaluated adapter is not the scored checkpoint's")
    if problems:
        raise ValueError(f"{where}: " + "; ".join(problems))
    result = run_dir / "result"
    outputs = (
        {"nll.json": _sha256_file(result / "nll.json")}
        if measure == "nll"
        else {
            str(p.relative_to(result)): _sha256_file(p)
            for p in sorted((result / "lm_eval").rglob("samples_*.jsonl"))
        }
    )
    return {
        "run": run,
        "git_commit": commit,
        "uv_lock_sha256": uv_lock_sha256,
        "image_id": eval_image_id,
        "manifest_sha256": _sha256_file(run_dir / "manifest.json"),
        "argv_sha256": None if argv is None else _sha256_file(result / "argv.json"),
        "outputs": outputs,
    }


def admit_instruct_run(
    folder: Path,
    *,
    measure: str,
    run: str,
    conf: CapabilityConfig,
    spark: SparkConfig,
    commit: str,
    uv_lock_sha256: str,
) -> dict[str, Any]:
    """Admit the full Instruct reference, including the actual bounded launch and receipt."""
    import math

    from evalaware.sft import spark_run as sr
    from evalaware.sft.prompt_path_training import check_supervisor
    from evalaware.utils.config import load_sft_arms_config

    ev = spark.images["eval"]
    image = spark.images["trainer"] if measure == "nll" and not ev.get("nll", True) else ev
    provenance = admit_run(
        folder,
        measure=measure,
        run=run,
        adapter_sha256=None,
        conf=conf,
        eval_image_id=image["image_id"],
        commit=commit,
        uv_lock_sha256=uv_lock_sha256,
    )
    manifest = json.loads((folder / "manifest.json").read_text())
    inputs = manifest["inputs"]
    wall_seconds = int(inputs["wall_seconds"])
    arms = load_sft_arms_config()
    if (
        not 0 < wall_seconds <= conf.wall_seconds[measure]
        or inputs["a1_template_sha256"] != arms.identity["a1_template_sha256"]
        or inputs["code_archive"] != commit
    ):
        raise ValueError(f"{run}: bounds, template or code archive differ from the contract")
    items = None
    if measure == "nll":
        pins = conf.heldout_nll
        items = (f"/cap/{pins['input_id']}/heldout-nll.jsonl", pins["file_sha256"])
    command = sr.capability_command(
        spark, name=run, image_id=image["image_id"], commit=commit, config_id=arms.id,
        what=measure, train_run=None, items=items, capability_config=conf.id,
    )  # fmt: skip
    if manifest["command"] != command:
        raise ValueError(f"{run}: container command differs from the contract")
    root = sr.sft_root(spark)
    check_supervisor(
        folder,
        sr.capability_supervisor(
            command, run=run, seconds=wall_seconds, code_rel=f"{root}/code/{commit}"
        ),
        f"{root}/runs/{run}",
    )
    s3 = manifest["s3_receipt"]
    if (
        s3["passed"] is not True
        or s3["failures"]
        or s3["our_containers"] != 0
        or s3["our_vllm_processes"] != 0
        or s3["gpu_compute_processes"] > spark.thresholds["max_other_gpu_processes"]
        or s3["available_memory_gib"] < sr.s3_memory_gib(spark, measure)
        or s3["free_disk_gib"] < spark.thresholds["min_free_disk_gib"]
    ):
        raise ValueError(f"{run}: invalid launch admission")
    timing_path = folder / "result" / "timing.json"
    timing = json.loads(timing_path.read_text())
    if (
        timing["config"] != conf.id
        or timing["checkpoint_revision"] != load_model_config(conf.model["base"]).revision
        or timing["smoke_limit"] is not None
        or timing["seed"] != 0
        or timing["cmd"] != ("nll" if measure == "nll" else "lm-eval")
        or (
            measure != "nll"
            and timing["datasets_manifest_sha256"] != conf.datasets["manifest_sha256"]
        )
        or not math.isfinite(timing["seconds"])
        or not 0 < timing["seconds"] <= wall_seconds
    ):
        raise ValueError(f"{run}: runtime evidence does not match the full capability config")
    provenance.update(
        timing=timing,
        timing_sha256=_sha256_file(timing_path),
        launch_sha256=_sha256_file(folder / "launch.sh"),
    )
    return provenance


def checkpoint_outputs(
    run_dirs: Mapping[str, Path],
    data_dir: Path,
    conf: CapabilityConfig,
    *,
    expected_tokens: np.ndarray,
    expected_ids: Sequence[str],
) -> dict[str, Any]:
    """One checkpoint's capability outputs, each read only from an admitted run (`admit_run`
    first; `run_dirs` maps nll, mmlu and ifeval to fetched run directories). Returns {"nll":
    (summed NLL, tokens) per item, "mmlu": samples, "ifeval": samples}: the NLL vectors are
    finite, cover every item and carry exactly `expected_ids` and `expected_tokens`
    (`heldout_expectations`: identity, order and denominators); the lm-eval logs pass
    `check_samples` against the admitted staged datasets (`verify_datasets`)."""
    if set(run_dirs) != set(CAPABILITY_MEASURES):
        raise ValueError(f"a checkpoint needs exactly {CAPABILITY_MEASURES}")
    verify_datasets(conf, data_dir)
    d = json.loads((run_dirs["nll"] / "result" / "nll.json").read_text())
    nll = (np.asarray(d["sum"], dtype=np.float64), np.asarray(d["tokens"], dtype=np.float64))
    check_items(*nll)
    if len(nll[0]) != int(conf.heldout_nll["n"]):
        raise ValueError("the held-out NLL output does not cover every item")
    if d.get("items") != list(expected_ids):
        raise ValueError("held-out NLL rows are not the pinned items in the pinned order")
    if not np.array_equal(nll[1], np.asarray(expected_tokens, dtype=np.float64)):
        raise ValueError("held-out NLL token counts differ from the pinned items' (order or mask)")
    out: dict[str, Any] = {"nll": nll}
    for task in ("mmlu", "ifeval"):
        samples = read_samples(
            run_dirs[task] / "result" / "lm_eval",
            "evalaware_",
            require_predictions="snapshot_sha256" in conf.model,
        )
        counts = instruction_counts(data_dir, conf) if task == "ifeval" else None
        check_samples(samples, task, expected_items(task, data_dir, conf), counts)
        out[task] = samples
    return out


def reference_summary(outputs: Mapping[str, Any], conf: CapabilityConfig) -> dict[str, Any]:
    """Capability-v1 descriptive reference values with fixed-checkpoint item intervals."""
    mmlu = outputs["mmlu"]["acc"].to_numpy(dtype=np.float64)
    ifeval = outputs["ifeval"]
    ratios = {
        "mmlu_acc": (mmlu, np.ones(len(mmlu))),
        "ifeval_prompt_strict": (
            ifeval["prompt_level_strict_acc"].to_numpy(),
            np.ones(len(ifeval)),
        ),
        "ifeval_prompt_loose": (ifeval["prompt_level_loose_acc"].to_numpy(), np.ones(len(ifeval))),
        "wildchat_nll": outputs["nll"],
    }
    report = {}
    for name, (num, den) in ratios.items():
        # A zero reference leaves the item resamples and ratio unchanged.
        estimate = nested_contrast(
            (np.zeros_like(den), den),
            [(num, den)],
            n_boot=int(conf.bootstrap["n_boot"]),
            seed=int(conf.bootstrap["seed"]),
            level=float(conf.bootstrap["level"]),
        )
        report[name] = {key: estimate[key] for key in ("point", "low", "high", "n_items")}
    return report


def _aligned(column: str, base: pd.DataFrame, other: pd.DataFrame) -> np.ndarray:
    keys = ["task", "doc_id"]
    if not base[keys].equals(other[keys]):
        raise ValueError("capability items differ between checkpoints")
    return other[column].to_numpy(dtype=np.float64)


def capability_report(
    outputs: Mapping[str, Mapping[str, Any]],
    arms: Mapping[str, Sequence[str]],
    conf: CapabilityConfig,
) -> dict[str, Any]:
    """ADR-0024's per-arm capability report. `outputs` maps "base" and every trained checkpoint
    to `checkpoint_outputs`; `arms` maps each trained arm to its checkpoints (one per seed).
    Per arm: the MMLU drop (`mmlu_drop`), the held-out NLL rise (`nll_rise`), the routed branch
    (`capability_branch`) and, reported only, IFEval strict/loose prompt-level accuracy as
    arm − base with the same nested interval. Per checkpoint: MMLU accuracy, NLL per token and
    the IFEval summary. Items are aligned by (task, doc_id) and must agree across checkpoints."""
    b = conf.bootstrap
    base = outputs["base"]
    report: dict[str, Any] = {"checkpoints": {}, "arms": {}}
    for name, o in outputs.items():
        report["checkpoints"][name] = {
            "mmlu_accuracy": float(o["mmlu"]["acc"].mean()),
            "mmlu_items": len(o["mmlu"]),
            "nll_per_token": _ratio(*o["nll"]),
            "nll_tokens": int(o["nll"][1].sum()),
            "ifeval": ifeval_summary(o["ifeval"]),
        }
    for arm, names in arms.items():
        if not names or any(n not in outputs or n == "base" for n in names):
            raise ValueError(f"{arm}: every seed's checkpoint outputs are required")
        ck = [outputs[n] for n in names]
        mmlu = mmlu_drop(
            _aligned("acc", base["mmlu"], base["mmlu"]),
            [_aligned("acc", base["mmlu"], o["mmlu"]) for o in ck],
            conf,
        )
        rise = nll_rise(base["nll"], [o["nll"] for o in ck], conf)
        ifeval = {}
        for metric in ("prompt_level_strict_acc", "prompt_level_loose_acc"):
            ones = np.ones(len(base["ifeval"]))
            ifeval[metric] = nested_contrast(
                (_aligned(metric, base["ifeval"], base["ifeval"]), ones),
                [(_aligned(metric, base["ifeval"], o["ifeval"]), ones) for o in ck],
                n_boot=int(b["n_boot"]),
                seed=int(b["seed"]),
                level=float(b["level"]),
            )
        report["arms"][arm] = {
            "checkpoints": list(names),
            "mmlu": mmlu,
            "nll": rise,
            "branch": capability_branch(mmlu["drop_points"], bool(rise["rise"]), conf),
            "ifeval_reported": ifeval,
        }
    return report


__all__ = [
    "CAPABILITY_MEASURES",
    "CAPABILITY_VERSION",
    "admit_run",
    "capability_report",
    "expected_lm_eval_argv",
    "heldout_expectations",
    "item_digest",
    "parse_container_command",
    "producer_option_problems",
    "checkpoint_outputs",
    "build_heldout_items",
    "load_checkpoint",
    "stage_datasets",
    "verify_datasets",
    "capability_branch",
    "check_items",
    "check_samples",
    "expected_items",
    "instruction_counts",
    "conversation",
    "heldout_originals",
    "ifeval_summary",
    "ifeval_task_files",
    "limit_process_memory",
    "lm_eval_argv",
    "mmlu_drop",
    "mmlu_task_files",
    "nested_contrast",
    "nll_rise",
    "read_samples",
    "token_nll",
]

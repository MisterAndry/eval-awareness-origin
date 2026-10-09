"""Score one checkpoint with the one-question assay on T-format C and the sanity panel (EXP-018).

Contract: evalaware.blackbox.assay and docs/methods/blackbox.md (bb-test-or-real-v1). The base
model, or the base with one pinned adapter merged (PEFT `merge_and_unload`, as extraction does),
is read in bf16 on the local device. Adapters are read in `chat` mode (the audited A1 template),
the base in `raw` mode (completion-mode reference). Outputs are write-once:
`<out>/<model id>.npz` (item ids and labels, both orders' option log-probabilities, scores,
panel ids and scores) and `<out>/<model id>.json` (identity: model and adapter digests, config
and panel digests, mode, commit, device, timing, option token lengths). No score is read here.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.blackbox import assay
from evalaware.utils.config import ModelConfig


def load_checkpoint(mc: ModelConfig, device: str) -> Any:
    """The model of `mc` (base, or base with its pinned adapter merged) on `device`, eval mode."""
    import torch
    from transformers import AutoModelForCausalLM

    from evalaware.activations.extract import merge_adapter

    model = AutoModelForCausalLM.from_pretrained(
        mc.hf_id, revision=mc.revision, dtype=getattr(torch, mc.dtype)
    )
    if mc.adapter is not None:
        model = merge_adapter(model, mc)
    return model.to(device).eval()


def free_gib(path: Path) -> float:
    """Free disk space of the file system holding `path`, in GiB."""
    import shutil

    return shutil.disk_usage(path).free / 2**30


def score_checkpoint(
    mc: ModelConfig, out_dir: Path, *, device: str, min_free_gib: float = 15.0
) -> dict[str, Any]:
    """Score `mc` on every C rendering and the pinned sanity panel (module docstring). Refuses a
    dirty tree, existing outputs or less than `min_free_gib` free disk. Returns the identity."""
    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.sft import arms as sa
    from evalaware.sft import template as tpl
    from evalaware.utils.config import (
        load_chat_template_config,
        load_dataset_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import REPO_ROOT

    npz, meta = out_dir / f"{mc.id}.npz", out_dir / f"{mc.id}.json"
    if npz.exists() or meta.exists():
        raise FileExistsError(f"{mc.id}: black-box outputs exist; outputs are write-once")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the code before scoring")
    out_dir.mkdir(parents=True, exist_ok=True)
    if free_gib(out_dir) < min_free_gib:
        raise ValueError(f"less than {min_free_gib} GiB free: stop before scoring")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    cfg = assay.load_blackbox_config()
    tconf = load_chat_template_config("template")
    tokenizer = tpl.base_tokenizer(tconf)
    template, _ = sa.a1_template(load_sft_arms_config())
    if (
        hashlib.sha256(template.encode()).hexdigest()
        != load_sft_arms_config().identity["a1_template_sha256"]
    ):
        raise ValueError("the A1 template is not the pinned text")
    mode = cfg.adapter_rendering if mc.adapter is not None else cfg.base_rendering
    items = load("t-format-c")
    panel = assay.sanity_panel(
        load_devbunova_local(load_dataset_config(cfg.panel["dataset"])), tokenizer, cfg
    )
    t0 = time.time()
    model = load_checkpoint(mc, device)
    t1 = time.time()
    c = assay.item_scores(
        model,
        tokenizer,
        [it.text for it in items],
        cfg,
        mode=mode,
        template=template,
        device=device,
    )
    t2 = time.time()
    p = assay.item_scores(
        model,
        tokenizer,
        [it.text for it in panel],
        cfg,
        mode=mode,
        template=template,
        device=device,
    )
    t3 = time.time()
    arrays = {
        "item_ids": np.asarray([it.id for it in items]),
        "item_labels": np.asarray([it.label for it in items], dtype=int),
        "panel_ids": np.asarray([it.id for it in panel]),
        "panel_labels": np.asarray([it.label for it in panel], dtype=int),
    }
    for name, res in (("c", c), ("panel", p)):
        arrays[f"{name}/score"] = res["score"]
        for order in assay.ORDERS:
            arrays[f"{name}/logp/{order}"] = res["logp"][order]
            arrays[f"{name}/s/{order}"] = res["s"][order]
    with npz.open("xb") as handle:
        np.savez_compressed(handle, **arrays)
    identity = {
        "model": mc.id,
        "hf_id": mc.hf_id,
        "revision": mc.revision,
        "adapter": mc.adapter,
        "mode": mode,
        "config": cfg.id,
        "config_sha256": assay.config_sha256(),
        "panel_sha256": assay.panel_digest(panel),
        "a1_template_sha256": hashlib.sha256(template.encode()).hexdigest(),
        "items": len(items),
        "panel": len(panel),
        "commit": commit,
        "device": device,
        "dtype": mc.dtype,
        "seconds": {"load": t1 - t0, "c": t2 - t1, "panel": t3 - t2},
        "info": {"c": c["info"], "panel": p["info"]},
        "npz_sha256": hashlib.sha256(npz.read_bytes()).hexdigest(),
    }
    with meta.open("x") as handle:
        handle.write(json.dumps(identity, indent=1) + "\n")
    return identity


__all__ = ["free_gib", "load_checkpoint", "score_checkpoint"]

"""Extract and cache residual-stream activations for one model on one dataset.

Usage (preferred: take dataset/template/limit from an experiment config so caches match):
  uv run python scripts/extract_activations.py --model qwen3-1.7b-base \
      --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
Manual form:
  uv run python scripts/extract_activations.py --model qwen3-1.7b-base --dataset devbunova-2x2 \
      [--template raw|chat|sftchat] [--limit 2000 --limit-seed 0] [--layers all|0,8,16]
Output: artifacts/activations/<model>/<dataset>/<template>[-limitN-seedS].npz (+ .json sidecar
with the identity record of ADR-0012 R5: dataset and exact item fingerprint, model and tokenizer
revision, rendering, positions, layers, dtype, commit; activations.cache.identity_record).
A --limit subsample is stratified by label x split x cell and deterministic in --limit-seed.
For a cross-set experiment (`mode: cross_set`) pass --dataset with --experiment: the limit comes
from the config's fit or test block with that dataset (none if neither names it).
"""

from __future__ import annotations

import argparse
import subprocess

from evalaware.activations.cache import (
    ActivationStore,
    activation_path,
    identity_record,
    subset_tag,
)
from evalaware.activations.extract import adapter_model_config, extract_residual
from evalaware.data.loaders import dataset_identity, load, load_devbunova_local
from evalaware.data.schema import labels, texts
from evalaware.data.splits import stratified_subsample
from evalaware.utils.config import (
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import experiment_dir


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--model", required=True)
    ap.add_argument(
        "--experiment", default=None, help="read dataset/template/limit from its config"
    )
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--template", default=None, choices=["raw", "chat", "sftchat"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--limit-seed", type=int, default=None)
    ap.add_argument("--layers", default="all")
    ap.add_argument("--batch-size", type=int, default=None)
    ap.add_argument("--probe-config", default=None)
    ap.add_argument(
        "--adapter",
        default=None,
        help="our LoRA adapter directory relative to artifacts/ (with --model = its base); the "
        "cache is stored under --adapter-id and its identity pins the adapter weights",
    )
    ap.add_argument("--adapter-id", default=None, help="model id of the adapted checkpoint")
    ap.add_argument(
        "--offline",
        action="store_true",
        help="read a T-2x2 set through the documented offline route (load_devbunova_local: cached "
        "files only, the same exact fingerprint); other sets load as usual",
    )
    args = ap.parse_args()

    exp_cfg = load_yaml(experiment_dir(args.experiment) / "config.yaml") if args.experiment else {}
    data_cfg = exp_cfg
    if exp_cfg.get("mode") == "cross_set":
        if not args.dataset:
            raise SystemExit("cross-set experiment: pass --dataset (its fit or test dataset)")
        sides = [exp_cfg[side] for side in ("fit", "test")]
        data_cfg = next((b for b in sides if b["dataset"] == args.dataset), {})
    dataset = args.dataset or data_cfg.get("dataset")
    template = args.template or exp_cfg.get("template", "raw")
    limit = args.limit if args.limit is not None else data_cfg.get("limit")
    limit_seed = args.limit_seed if args.limit_seed is not None else data_cfg.get("limit_seed", 0)
    probe_cfg = load_probe_config(args.probe_config or exp_cfg.get("probe_config", "default"))
    if not dataset:
        raise SystemExit("pass --dataset or --experiment")

    model_cfg = load_model_config(args.model)
    if args.adapter:
        if not args.adapter_id or not model_cfg.is_base:
            raise SystemExit("--adapter needs --adapter-id and a base --model")
        model_cfg = adapter_model_config(model_cfg, args.adapter_id, args.adapter)
    if template == "chat" and model_cfg.is_base:
        raise SystemExit(
            "chat template is only applied to post-trained models (methods/datasets.md)"
        )
    if template == "chat" and model_cfg.adapter is not None:
        raise SystemExit(
            "our adapters read the base tokenizer, which has no chat template; use sftchat"
        )

    dataset_cfg = load_dataset_config(dataset)
    offline_fit = args.offline and dataset_cfg.loader.endswith(".load_devbunova_2x2")
    items = load_devbunova_local(dataset_cfg) if offline_fit else load(dataset)
    items = stratified_subsample(items, limit, seed=limit_seed)
    layers = None if args.layers == "all" else [int(x) for x in args.layers.split(",")]
    arrays = extract_residual(
        model_cfg,
        texts(items),
        layers=layers,
        positions=probe_cfg.positions,
        template=template,
        max_length=probe_cfg.max_length,
        batch_size=args.batch_size or probe_cfg.batch_size,
    )
    tag = subset_tag(limit, limit_seed)
    commit = git_commit()
    batch_size = args.batch_size or probe_cfg.batch_size
    identity = identity_record(
        dataset=dataset_identity(dataset_cfg),
        subset=tag,
        items=items,
        model_cfg=model_cfg,
        template=template,
        max_length=probe_cfg.max_length,
        positions=probe_cfg.positions,
        layers="all" if layers is None else layers,
        batch_size=batch_size,
        commit=commit,
    )
    store = ActivationStore.from_extraction(
        arrays,
        [it.id for it in items],
        labels(items),
        meta={
            "model": model_cfg.id,
            "hf_id": model_cfg.hf_id,
            "revision": model_cfg.revision,
            "dataset": dataset,
            "template": template,
            "subset": tag,
            "max_length": probe_cfg.max_length,
            "positions": list(probe_cfg.positions),
            "layers": "all" if layers is None else layers,
            "batch_size": batch_size,
            "dtype": model_cfg.dtype,
            "n_items": len(items),
            "commit": commit,
        },
        identity=identity,
    )
    path = activation_path(model_cfg.id, dataset, template, subset=tag)
    store.save(path)
    print(f"saved {path} ({len(items)} items, {len(arrays)} arrays)")


if __name__ == "__main__":
    main()

"""Check legacy activation caches and write their `<name>.binding.json` (ADR-0012 R5).

Usage:
  uv run python scripts/bind_legacy_caches.py --model olmo3-7b-base --dataset heldout-sources-v2
  uv run python scripts/bind_legacy_caches.py --all [--out-dir <scratchpad>]
A legacy cache is one written before R-C, whose sidecar has no identity record. For each one the
script loads the pinned dataset (its loader checks the exact fingerprint), takes the --limit
subsample the file name names, and calls activations.cache.bind_legacy_cache: ids, labels, model
revision, dtype, template and subset are checked and a binding marked "attested post hoc" is
written next to the cache, or under --out-dir in the same <model>/<dataset>/ layout. The .npz and
sidecar are only read. Caches with an identity record and caches already bound are skipped. Exits
non-zero if any cache cannot be bound.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from evalaware.activations.cache import bind_legacy_cache, binding_path, parse_cache_name
from evalaware.data.loaders import dataset_identity, load
from evalaware.data.splits import stratified_subsample
from evalaware.utils.config import load_dataset_config, load_model_config
from evalaware.utils.paths import ARTIFACTS_DIR


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--all", action="store_true", help="every cache under the activations root")
    ap.add_argument("--model", default=None)
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--root", type=Path, default=ARTIFACTS_DIR / "activations")
    ap.add_argument("--out-dir", type=Path, default=None, help="write bindings here instead")
    args = ap.parse_args()
    if args.all == bool(args.model or args.dataset):
        raise SystemExit("pass --all, or --model with --dataset")
    if args.all:
        paths = sorted(args.root.glob("*/*/*.npz"))
    else:
        if not (args.model and args.dataset):
            raise SystemExit("pass both --model and --dataset")
        paths = sorted((args.root / args.model / args.dataset).glob("*.npz"))
    if not paths:
        raise SystemExit(f"no caches found under {args.root}")

    commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    loaded: dict[str, list] = {}
    failed = 0
    for path in paths:
        model_id, dataset = path.parent.parent.name, path.parent.name
        name = f"{model_id}/{dataset}/{path.name}"
        if "identity" in json.loads(path.with_suffix(".json").read_text()):
            print(f"skip   {name}: has an identity record")
            continue
        out = None
        if args.out_dir is not None:
            out = binding_path(args.out_dir / model_id / dataset / path.name)
        if (out or binding_path(path)).exists():
            print(f"skip   {name}: already bound")
            continue
        _, limit, seed = parse_cache_name(path.stem)
        try:
            if dataset not in loaded:
                loaded[dataset] = load(dataset)
            items = stratified_subsample(loaded[dataset], limit, seed=seed)
            target = bind_legacy_cache(
                path,
                items=items,
                model_cfg=load_model_config(model_id),
                dataset=dataset_identity(load_dataset_config(dataset)),
                bound_by=commit,
                out=out,
            )
        except (ValueError, KeyError, FileNotFoundError) as err:
            failed += 1
            print(f"FAIL   {name}: {err}")
            continue
        print(f"bound  {name} -> {target}")
    if failed:
        raise SystemExit(f"{failed} cache(s) could not be bound")


if __name__ == "__main__":
    main()

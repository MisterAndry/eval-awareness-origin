"""Environment build of the second DGX Spark (evalaware.compute.spark_env; ADR-0021 addendum of
2026-10-10). Every command prints redacted output only and writes a write-once receipt.

Usage:
  uv run python scripts/build_spark_env.py pull --receipts <dir>           # pinned base image
  uv run python scripts/build_spark_env.py build-trainer --receipts <dir>  # trainer-b image
  uv run python scripts/build_spark_env.py download --receipts <dir>       # pinned OLMo base
  uv run python scripts/build_spark_env.py download --pin gemma-4-26b-a4b-nvfp4 --receipts <dir>
      # EXP-020's rewriter or judge pin (ADR-0021 addendum of 2026-10-13), after the release
  uv run python scripts/build_spark_env.py gpu-check --receipts <dir>      # trainer image on GPU
`pull` stops unless the pulled image's id equals the pinned id; `build-trainer` stops unless the
built image's pip freeze equals the committed freeze (its id is then pinned in dgx-spark-b.yaml by
a commit); `download` stops unless at least the S4 threshold of disk stays free and every file of
the snapshot matches the Hub's record of the pinned revision (LFS SHA-256 or git blob SHA-1, bytes)
and every file the Mac holds of that revision (SHA-256).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

from evalaware.compute import spark_env as se
from evalaware.compute.spark import GIB, SparkAccess, disk_guard
from evalaware.utils.config import load_spark_config

SPARK = "dgx-spark-b"


def write_once(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        handle.write(json.dumps(data, indent=1) + "\n")


def now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def hub_record(repo: str, revision: str) -> dict[str, tuple[str | None, str, int]]:
    """{file: (LFS sha256 or None, git blob sha1, bytes)} of `repo` at `revision` (Hub API)."""
    from huggingface_hub import HfApi

    info = HfApi().model_info(repo, revision=revision, files_metadata=True)
    if info.sha != revision:
        raise SystemExit("the Hub answered for another revision")
    return {
        s.rfilename: (s.lfs.sha256 if s.lfs else None, s.blob_id, int(s.size))
        for s in info.siblings
    }


def local_digests(repo: str, revision: str) -> dict[str, str]:
    """{file: sha256} of the files of `repo` at `revision` present in the Mac's HF cache."""
    from huggingface_hub.constants import HF_HUB_CACHE

    root = Path(HF_HUB_CACHE) / f"models--{repo.replace('/', '--')}" / "snapshots" / revision
    out = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        with path.open("rb") as handle:
            out[str(path.relative_to(root))] = hashlib.file_digest(handle, "sha256").hexdigest()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("pull", "build-trainer", "download", "gpu-check"))
    ap.add_argument("--receipts", type=Path, required=True)
    ap.add_argument(
        "--pin", default="olmo3-7b-base", help="download: the weight pin (EXP-020: rewriter, judge)"
    )
    args = ap.parse_args()
    cfg = load_spark_config(SPARK)
    acc = SparkAccess(cfg)
    suffix = "" if args.pin == "olmo3-7b-base" else f"-{args.pin}"
    receipt = args.receipts / f"env-{args.cmd}{suffix if args.cmd == 'download' else ''}.json"
    if receipt.exists():
        raise SystemExit(f"{receipt} exists: receipts are write-once")
    start = now()
    record: dict = {"spark": cfg.id, "command": args.cmd, "start": start}

    if args.cmd == "pull":
        sv = cfg.images["serving"]
        reading = acc.probe()
        ok, left = disk_guard(reading.free_disk_bytes, int(sv["size_bytes"]), 100)
        if not ok:
            raise SystemExit(f"S4: only {left:.0f} GiB would stay free")
        got = se.parse_lines(
            acc.run(se.pull_script(sv["repository"], sv["repo_digest"]), timeout_s=7200)
            .check()
            .stdout
        )
        record.update(image_id=got["image"], size_bytes=int(got["size"]))
        record["matches_pin"] = got["image"] == sv["image_id"]
    elif args.cmd == "build-trainer":
        tr = cfg.images["trainer"]
        dockerfile = Path(tr["dockerfile"]).read_bytes()
        freeze = Path(tr["freeze"]).read_bytes()
        if hashlib.sha256(dockerfile).hexdigest() != tr["dockerfile_sha256"]:
            raise SystemExit("trainer-b.Dockerfile differs from its pin")
        if hashlib.sha256(freeze).hexdigest() != tr["pip_freeze_sha256"]:
            raise SystemExit("trainer-freeze.txt differs from its pin")
        ctx = f"{cfg.layout['root']}/env/trainer-b"
        acc.put_bytes(dockerfile, f"{ctx}/trainer-b.Dockerfile")
        acc.put_bytes(freeze, f"{ctx}/trainer-freeze.txt")
        got = se.parse_lines(
            acc.run(se.build_trainer_script(ctx, tr["tag"], tr["base_image_id"]), timeout_s=7200)
            .check()
            .stdout
        )
        record.update(image_id=got["image"], size_bytes=int(got["size"]), freeze=got["freeze"])
        record["freeze_matches_pin"] = got["freeze"] == tr["pip_freeze_sha256"]
    elif args.cmd == "download":
        pin = cfg.pin(args.pin)
        if pin.bytes is None:
            raise SystemExit(f"{args.pin}: a fallback pin is downloaded only after a failure")
        reading = acc.probe()
        ok, left = disk_guard(
            reading.free_disk_bytes, int(pin.bytes or 0), cfg.thresholds["min_free_disk_gib"]
        )
        if not ok:
            raise SystemExit(f"S4: only {left:.0f} GiB would stay free")
        out = acc.run(
            se.download_script(
                cfg.images["serving"]["image_id"], cfg.layout["hf_home"], pin.repo, pin.revision
            ),
            timeout_s=7200,
        ).check()
        remote, total = se.parse_snapshot(out.stdout)
        hub = hub_record(pin.repo, pin.revision)
        local = local_digests(pin.repo, pin.revision)
        record.update(
            repo=pin.repo,
            revision=pin.revision,
            files=len(remote),
            bytes=total,
            hub_mismatches=se.hub_mismatches(remote, hub),
            local_files_compared=len(local),
            local_mismatches=sorted(k for k in local if remote.get(k, ("",))[0] != local[k]),
        )
        record["equal_to_local"] = not record["hub_mismatches"] and not record["local_mismatches"]
    else:
        image = cfg.images["trainer"]["image_id"]
        if image is None:
            raise SystemExit("pin the trainer image id in dgx-spark-b.yaml first")
        record["output"] = acc.run(se.gpu_check_script(image), timeout_s=1800).check().stdout
    record["end"] = now()
    reading = acc.probe()
    record["after"] = {
        "free_disk_gib": round(reading.free_disk_bytes / GIB, 1),
        "available_memory_gib": round(reading.available_memory_bytes / GIB, 1),
        "gpu_compute_processes": reading.gpu_compute_processes,
        "our_containers": reading.our_containers,
    }
    write_once(receipt, record)
    print(json.dumps(record, indent=1))
    ok = record.get("matches_pin", True) and record.get("freeze_matches_pin", True)
    return 0 if ok and record.get("equal_to_local", True) else 1


if __name__ == "__main__":
    sys.exit(main())

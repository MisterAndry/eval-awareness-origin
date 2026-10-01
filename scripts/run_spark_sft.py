"""Stage, launch, follow and fetch SFT runs on the DGX Spark (evalaware.sft.spark_run).

Usage (the code must be committed; every command prints redacted output only, ADR-0021 S6):
  uv run python scripts/run_spark_sft.py check --record <file.json>   # S3/S4, persisted
  uv run python scripts/run_spark_sft.py stage [--config arms-wildchat]
  uv run python scripts/run_spark_sft.py launch --arm wild_bench --seed 1000 [--tag repeat20]
      [--stop-after 20] [--control-rows 8]
  uv run python scripts/run_spark_sft.py parity                        # tiny parity smoke
  uv run python scripts/run_spark_sft.py build-eval-image | stage-capability
  uv run python scripts/run_spark_sft.py capability --what nll|mmlu|ifeval [--run <name>]
  uv run python scripts/run_spark_sft.py progress --run <name>
  uv run python scripts/run_spark_sft.py fetch --run <name> --dest <dir> [--adapter]
`launch` and `parity` refuse to start unless the free-machine check passes (S3). Measured
(primary-seed) runs additionally need `--released`, which only the owner's training release
authorises (ADR-0023 W1); the smoke seed and the parity smoke do not.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from evalaware.compute.spark import GIB, SparkAccess, disk_guard, free_machine_failures
from evalaware.sft import arms as sa
from evalaware.sft import spark_run as sr
from evalaware.utils.config import (
    load_capability_config,
    load_sft_arms_config,
    load_spark_config,
)
from evalaware.utils.paths import DATA_DIR

DATA_PROCESSED = DATA_DIR / "processed"

RESULT_FILES = ("run.json", "steps.json", "timing.json", "accounting.json")
ADAPTER_FILES = ("adapter/adapter_model.safetensors", "adapter/adapter_config.json")
RUN_FILES = ("start.txt", "end.txt", "monitor.tsv", "train.log", "exit_code")


def head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()


def free_check(acc: SparkAccess, record: Path | None = None) -> list[str]:
    """S3/S4 reading and failures; written to `record` (JSON) when given."""
    cfg = acc.config
    reading = acc.probe()
    ok_disk, left = disk_guard(reading.free_disk_bytes, 0, cfg.thresholds["min_free_disk_gib"])
    failures = free_machine_failures(reading, cfg.thresholds["min_available_memory_gib"])
    if not ok_disk:
        failures.append("S4: free disk below the threshold")
    out = {
        "time": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "free_disk_gib": round(reading.free_disk_bytes / GIB, 1),
        "available_memory_gib": round(reading.available_memory_bytes / GIB, 1),
        "gpu_compute_processes": reading.gpu_compute_processes,
        "our_vllm_processes": reading.our_vllm_processes,
        "our_containers": reading.our_containers,
        "load_average": list(reading.load_average),
        "gpu_status": reading.gpu_status,
        "thresholds": dict(cfg.thresholds),
        "failures": failures,
        "passed": not failures,
    }
    print(json.dumps(out, indent=1))
    if record is not None:
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps(out, indent=1) + "\n")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--record", type=Path, default=None)
    s = sub.add_parser("stage")
    s.add_argument("--config", default="arms-wildchat")
    la = sub.add_parser("launch")
    la.add_argument("--config", default="arms-wildchat")
    la.add_argument("--arm", required=True)
    la.add_argument("--seed", type=int, required=True)
    la.add_argument("--tag", default="")
    la.add_argument("--stop-after", type=int, default=None)
    la.add_argument("--control-rows", type=int, default=8)
    la.add_argument("--released", action="store_true", help="owner's training release only")
    la.add_argument("--record", type=Path, default=None, help="persist the S3 check here")
    pa = sub.add_parser("parity")
    pa.add_argument("--record", type=Path, default=None)
    pr = sub.add_parser("progress")
    pr.add_argument("--run", required=True)
    sub.add_parser("build-eval-image")
    sub.add_parser("stage-capability")
    ca = sub.add_parser("capability")
    ca.add_argument("--what", choices=("nll", "mmlu", "ifeval"), required=True)
    ca.add_argument("--run", default=None, help="the training run whose adapter is evaluated")
    ca.add_argument("--record", type=Path, default=None)
    fe = sub.add_parser("fetch")
    fe.add_argument("--run", required=True)
    fe.add_argument("--dest", type=Path, required=True)
    fe.add_argument("--adapter", action="store_true")
    fe.add_argument("--files", nargs="*", default=None)
    args = ap.parse_args()

    spark = load_spark_config()
    acc = SparkAccess(spark)
    root = sr.sft_root(spark)

    if args.cmd == "check":
        return 1 if free_check(acc, args.record) else 0

    commit = head()
    code_rel = f"{root}/code/{commit}"

    if args.cmd == "stage":
        conf = load_sft_arms_config(args.config)
        archive = sr.code_archive(commit)
        acc.put_bytes(archive, f"{root}/code/{commit}.tar.gz")
        print(acc.run(sr.unpack_script(f"{root}/code/{commit}.tar.gz", code_rel)).check().stdout)
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        arms_rel = f"{root}/arms/{conf.id}"
        for arm, spec in manifest["arms"].items():
            data = (sa.arms_dir(conf) / spec["path"]).read_bytes()
            if acc.put_bytes(data, f"{arms_rel}/{spec['path']}", timeout_s=3600) != spec["sha256"]:
                raise SystemExit(f"{arm}: uploaded digest differs from the manifest")
            print(f"staged {arm} ({len(data)} bytes)")
        template, _ = sa.a1_template(conf)
        acc.put_bytes(template.encode(), f"{arms_rel}/a1-template.jinja")
        print(f"staged code {commit[:12]} and the A1 template")
        return 0

    if args.cmd == "build-eval-image":
        ev = spark.images["eval"]
        df = Path(ev["dockerfile"]).read_bytes()
        if hashlib.sha256(df).hexdigest() != ev["dockerfile_sha256"]:
            raise SystemExit("the eval Dockerfile differs from its pin")
        acc.put_bytes(df, f"{root}/eval/eval.Dockerfile")
        script = sr.eval_image_build_script(
            f"{root}/eval/eval.Dockerfile", ev["tag"], spark.images["trainer"]["image_id"]
        )
        print(acc.run(script, timeout_s=3600).check().stdout)
        return 0

    cap_rel = f"{root}/capability"
    if args.cmd == "stage-capability":
        import io
        import tarfile

        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            tar.add(DATA_DIR / "processed" / "capability", arcname=".")
        acc.put_bytes(buf.getvalue(), f"{root}/capability.tar.gz", timeout_s=3600)
        print(acc.run(sr.unpack_script(f"{root}/capability.tar.gz", cap_rel)).check().stdout)
        return 0

    if args.cmd == "capability":
        if free_check(acc, args.record):
            print("free-machine check failed: the run waits (ADR-0021 S3)")
            return 1
        conf = load_capability_config()
        arms = load_sft_arms_config()
        mounts = [(code_rel, "/code"), (cap_rel, "/cap"), (f"{root}/arms/{arms.id}", "/arms")]
        script_args = ["--template-file", "/arms/a1-template.jinja", "--out", "/out/result"]
        if args.run is not None:
            mounts.append((f"{root}/runs/{args.run}/result/adapter", "/adapter"))
            script_args += ["--adapter", "/adapter"]
        if args.what == "nll":
            m = json.loads((DATA_PROCESSED / "capability" / conf.id / "manifest.json").read_text())
            script_args = ["nll", "--items", f"/cap/{conf.id}/{m['file']}", "--sha256", m["sha256"],
                           *script_args]  # fmt: skip
        else:
            script_args = ["lm-eval", "--task", args.what, "--data", "/cap/datasets", *script_args]
        name = f"cap-{args.what}-{args.run or 'base'}".replace("_", "-")
        run_rel = f"{root}/runs/{name}"
        command = sr.container_command(
            spark,
            image_id=spark.images["eval"]["image_id"],
            role="eval",
            container=f"evalaware-train-{name}",
            mounts=mounts,
            run_rel=run_rel,
            script="scripts/run_capability.py",
            script_args=script_args,
        )
        print(acc.run(sr.launch_script(command, run_rel)).check().stdout.strip(), name)
        return 0

    if args.cmd in ("launch", "parity"):
        if free_check(acc, args.record):
            print("free-machine check failed: the run waits (ADR-0021 S3)")
            return 1
        if args.cmd == "parity":
            name = "parity-tiny"
            script = "scripts/smoke_sft_trainer.py"
            script_args = [
                "--out", "/out/result/smoke.json", "--device", "cuda",
                "--template-file", "/arms/a1-template.jinja",
            ]  # fmt: skip
            arms_rel = f"{root}/arms/{load_sft_arms_config().id}"
        else:
            conf = load_sft_arms_config(args.config)
            if args.seed in conf.seeds and not args.released:
                raise SystemExit("a primary seed needs the owner's training release (--released)")
            if args.seed not in [*conf.seeds, conf.smoke_seed]:
                raise SystemExit("the seed is neither primary nor the smoke seed")
            manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
            spec = manifest["arms"][args.arm]
            name = sr.run_name(args.arm, args.seed, args.tag)
            script = "scripts/run_sft.py"
            arms_rel = f"{root}/arms/{conf.id}"
            script_args = [
                "--config", conf.id, "--arm", args.arm, "--seed", str(args.seed),
                "--conversations", f"/arms/{spec['path']}", "--sha256", spec["sha256"],
                "--template-file", "/arms/a1-template.jinja", "--commit", commit,
                "--device", "cuda", "--control-rows", str(args.control_rows),
                "--out", "/out/result",
            ]  # fmt: skip
            if args.stop_after is not None:
                script_args += ["--stop-after", str(args.stop_after)]
        run_rel = f"{root}/runs/{name}"
        command = sr.trainer_command(
            spark,
            code_rel=code_rel,
            arms_rel=arms_rel,
            run_rel=run_rel,
            container=f"evalaware-train-{name}",
            script_args=script_args,
            script=script,
        )
        print(acc.run(sr.launch_script(command, run_rel)).check().stdout.strip(), name)
        return 0

    run_rel = f"{root}/runs/{args.run}"
    if args.cmd == "progress":
        out = acc.run(sr.progress_script(run_rel, f"evalaware-train-{args.run}")).check().stdout
        print(json.dumps(sr.parse_progress(out), indent=1))
        return 0

    if args.cmd == "fetch":
        names = (
            list(args.files) if args.files else [*RUN_FILES, *(f"result/{n}" for n in RESULT_FILES)]
        )
        if args.adapter:
            names += [f"result/{n}" for n in ADAPTER_FILES]
        print(json.dumps(sr.fetch_run(acc, run_rel, names, args.dest), indent=1))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())

"""Environment build of a second DGX Spark (ADR-0021 addendum of 2026-10-10; owner answer Q1 = 1).

The script builders below are pure functions (tested without the host); `SparkAccess` runs them,
with the work directory from `.env` as the remote home (`compute.spark.anchor_prologue`). Only
Docker images and model weights are downloaded: the pinned serving image by registry digest
into Docker's own storage (Q1 = 1), the pinned OLMo base weights into the work directory. No
driver, daemon or system setting is touched and `sudo` is never used.

1. `pull_script`: `docker pull <repository>@<digest>`; prints the local image id, which must
   equal the pinned id of the first Spark's image.
2. `build_trainer_script`: tags the pinned id locally, builds `trainer-b.Dockerfile` (the first
   Spark's trainer recipe with its committed pip freeze as constraints) and prints the new image
   id, its size and the SHA-256 of its pip freeze, which must equal the committed freeze's.
3. `download_script`: `huggingface_hub.snapshot_download` of one pinned revision inside the
   pulled image (network on, the work directory's HF cache mounted), then the SHA-256 of every
   file of the snapshot, for comparison with the Mac's copy of the same revision.
4. `gpu_check_script`: CUDA visibility, device name and one bf16 matmul in the trainer image.
"""

from __future__ import annotations

import shlex

from evalaware.compute.spark import _remote_path


def pull_script(repository: str, repo_digest: str) -> str:
    """Pull `repository@repo_digest` and print `image <id>` and `size <bytes>`."""
    ref = shlex.quote(f"{repository}@{repo_digest}")
    return "\n".join(
        [
            "set -e",
            f"docker pull -q {ref} > /dev/null",
            f'echo "image $(docker image inspect --format "{{{{.Id}}}}" {ref})"',
            f'echo "size $(docker image inspect --format "{{{{.Size}}}}" {ref})"',
            "",
        ]
    )


def build_trainer_script(context_rel: str, tag: str, base_image_id: str) -> str:
    """Build the trainer image from `<context>/trainer-b.Dockerfile` (with `trainer-freeze.txt`
    in the same directory) on the pinned base id, tagged locally as evalaware/vllm-serve:pinned
    after checking that the tag resolves to it. Prints `image`, `size` and `freeze` (SHA-256 of
    /opt/trainer-freeze.txt in the built image)."""
    ctx = _remote_path(context_rel)
    t = shlex.quote(tag)
    return "\n".join(
        [
            "set -e -o pipefail",
            f"docker tag {base_image_id} evalaware/vllm-serve:pinned",
            'got=$(docker image inspect --format "{{.Id}}" evalaware/vllm-serve:pinned)',
            f'[ "$got" = "{base_image_id}" ] || {{ echo "tag mismatch"; exit 1; }}',
            f"docker build -q -f {ctx}/trainer-b.Dockerfile -t {t} {ctx} > /dev/null",
            f'echo "image $(docker image inspect --format "{{{{.Id}}}}" {t})"',
            f'echo "size $(docker image inspect --format "{{{{.Size}}}}" {t})"',
            f"freeze=$(docker run --rm {t} cat /opt/trainer-freeze.txt | sha256sum | cut -c1-64)",
            'echo "freeze $freeze"',
            "",
        ]
    )


def download_script(image_id: str, hf_rel: str, repo: str, revision: str) -> str:
    """Download `repo` at `revision` into `$HOME/<hf_rel>` (HF_HOME) inside `image_id` as the
    calling user, then print `snapshot <relative file> <sha256> <git blob sha1> <bytes>` for every
    file of the snapshot (symlinks resolved; the git blob digest by the host's python3) and
    `bytes <total>`."""
    hf = _remote_path(hf_rel)
    code = (
        "from huggingface_hub import snapshot_download; "
        f"print(snapshot_download({repo!r}, revision={revision!r}))"
    )
    blob = (
        'import hashlib, sys; d = open(sys.argv[1], "rb").read(); '
        'print(hashlib.sha1(b"blob %d\\0" % len(d) + d).hexdigest(), len(d))'
    )
    return "\n".join(
        [
            "set -e -o pipefail",
            "umask 077",
            f"mkdir -p {hf}",
            f'snap=$(docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e HF_HOME=/hf '
            f"-v {hf}:/hf {image_id} python3 -c {shlex.quote(code)} | tail -1)",
            "rel=${snap#/hf/}",
            f'cd {hf}/"$rel"',
            "find -L . -type f | LC_ALL=C sort | while read -r f; do "
            'echo "snapshot ${f#./} $(sha256sum -b "$f" | cut -c1-64) '
            f'$(python3 -c {shlex.quote(blob)} "$f")"; done',
            'echo "bytes $(find -L . -type f -printf "%s\\n" | awk \'{s+=$1} END {print s}\')"',
            "",
        ]
    )


def gpu_check_script(image_id: str) -> str:
    """Print CUDA availability, the device name, torch's CUDA version and the time of one
    4096 x 4096 bf16 matmul (after a warm-up) in `image_id` (`--gpus all`, no network)."""
    code = (
        "import time, torch; "
        "ok = torch.cuda.is_available(); print('cuda', ok); "
        "print('device', torch.cuda.get_device_name() if ok else None); "
        "print('torch', torch.__version__, torch.version.cuda); "
        "a = torch.randn(4096, 4096, device='cuda', dtype=torch.bfloat16); "
        "b = a @ a; torch.cuda.synchronize(); t = time.time(); "
        "[a @ a for _ in range(20)]; torch.cuda.synchronize(); "
        "print('tflops', round(20 * 2 * 4096**3 / (time.time() - t) / 1e12, 1)); "
        "print('finite', bool(torch.isfinite(b).all()))"
    )
    return (
        f"set -e\ndocker run --rm --gpus all --network none {image_id} "
        f"python3 -c {shlex.quote(code)}\n"
    )


def parse_lines(text: str) -> dict[str, str]:
    """`key value` lines into a dict (the last value of a repeated key wins)."""
    out = {}
    for line in text.splitlines():
        key, _, value = line.strip().partition(" ")
        if key:
            out[key] = value.strip()
    return out


def parse_snapshot(text: str) -> tuple[dict[str, tuple[str, str, int]], int]:
    """({relative file: (sha256, git blob sha1, bytes)}, total bytes) from `download_script`."""
    files, total = {}, -1
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[0] == "snapshot":
            files[parts[1]] = (parts[2], parts[3], int(parts[4]))
        elif len(parts) == 2 and parts[0] == "bytes":
            total = int(parts[1])
    if not files or total < 0:
        raise ValueError("unexpected download output")
    return files, total


def hub_mismatches(
    remote: dict[str, tuple[str, str, int]], hub: dict[str, tuple[str | None, str, int]]
) -> list[str]:
    """Files whose remote copy differs from the Hub's record at the pinned revision (`hub` maps a
    file to (LFS sha256 or None, git blob sha1, bytes)): an LFS file must match the LFS SHA-256,
    any other file its git blob SHA-1, and both must have the same bytes; a file on one side
    only is a mismatch too."""
    bad = sorted(set(remote) ^ set(hub))
    for name in sorted(set(remote) & set(hub)):
        sha256, sha1, size = remote[name]
        lfs, blob, hub_size = hub[name]
        if (
            size != hub_size
            or (lfs is not None and sha256 != lfs)
            or (lfs is None and sha1 != blob)
        ):
            bad.append(name)
    return bad


__all__ = [
    "build_trainer_script",
    "download_script",
    "gpu_check_script",
    "hub_mismatches",
    "parse_lines",
    "parse_snapshot",
    "pull_script",
]

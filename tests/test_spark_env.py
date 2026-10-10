"""Environment build of the second DGX Spark (evalaware.compute.spark_env): pure script builders."""

from __future__ import annotations

import pytest

from evalaware.compute import spark_env as se
from evalaware.utils import config as cfg


def test_pull_uses_the_registry_digest_and_reports_the_local_id():
    s = se.pull_script("ghcr.io/x/y", "sha256:" + "a" * 64)
    assert "docker pull -q ghcr.io/x/y@sha256:" + "a" * 64 in s
    assert "{{.Id}}" in s and "sudo" not in s


def test_trainer_build_checks_the_base_tag_and_reports_the_freeze():
    b = cfg.load_spark_config("dgx-spark-b")
    tr = b.images["trainer"]
    s = se.build_trainer_script("evalaware/env/trainer-b", tr["tag"], tr["base_image_id"])
    assert f"docker tag {tr['base_image_id']} evalaware/vllm-serve:pinned" in s
    assert "tag mismatch" in s and "$HOME/evalaware/env/trainer-b/trainer-b.Dockerfile" in s
    assert "cat /opt/trainer-freeze.txt | sha256sum" in s and "sudo" not in s


def test_download_mounts_the_work_dir_cache_and_lists_file_digests():
    s = se.download_script("sha256:" + "b" * 64, "evalaware/hf", "allenai/Olmo-3-1025-7B", "a" * 40)
    assert "-v $HOME/evalaware/hf:/hf" in s and "HF_HOME=/hf" in s and "--user" in s
    assert "snapshot_download(" in s and "allenai/Olmo-3-1025-7B" in s and "a" * 40 in s
    assert "sha256sum" in s and "--gpus" not in s


def test_parsers_read_key_values_and_snapshots():
    assert se.parse_lines("image sha256:x\nsize 12\n") == {"image": "sha256:x", "size": "12"}
    files, total = se.parse_snapshot(
        "snapshot config.json abc s1 4\nsnapshot m.safetensors def s2 5\nbytes 9\n"
    )
    assert files == {"config.json": ("abc", "s1", 4), "m.safetensors": ("def", "s2", 5)}
    assert total == 9
    with pytest.raises(ValueError):
        se.parse_snapshot("bytes 9\n")


def test_hub_check_uses_lfs_sha256_for_weights_and_git_blob_for_the_rest():
    hub = {"config.json": (None, "s1", 4), "m.safetensors": ("def", "pointer", 5)}
    good = {"config.json": ("abc", "s1", 4), "m.safetensors": ("def", "s2", 5)}
    assert se.hub_mismatches(good, hub) == []
    assert se.hub_mismatches({**good, "config.json": ("abc", "zz", 4)}, hub) == ["config.json"]
    assert se.hub_mismatches({**good, "m.safetensors": ("bad", "s2", 5)}, hub) == ["m.safetensors"]
    assert se.hub_mismatches({**good, "m.safetensors": ("def", "s2", 6)}, hub) == ["m.safetensors"]
    assert se.hub_mismatches({"config.json": good["config.json"]}, hub) == ["m.safetensors"]
    assert se.hub_mismatches({**good, "extra": ("a", "b", 1)}, hub) == ["extra"]


def test_download_script_hashes_git_blobs_like_git(tmp_path):
    import re
    import subprocess
    import sys

    s = se.download_script("sha256:" + "b" * 64, "evalaware/hf", "org/r", "a" * 40)
    code = re.search(r"python3 -c '([^']*)' \"\$f\"", s).group(1)
    f = tmp_path / "x"
    f.write_bytes(b"hello")
    out = subprocess.run([sys.executable, "-c", code, str(f)], capture_output=True, text=True)
    assert out.stdout.split() == [
        "b6fc4c620b67d95f953a5c1c1230aaab5db5a1b0",
        "5",
    ]  # git hash-object


def test_trainer_b_dockerfile_constrains_to_the_committed_freeze():
    import hashlib
    from pathlib import Path

    b = cfg.load_spark_config("dgx-spark-b").images["trainer"]
    text = Path(b["dockerfile"]).read_text()
    assert hashlib.sha256(text.encode()).hexdigest() == b["dockerfile_sha256"]
    assert "COPY trainer-freeze.txt" in text and "-c /tmp/constraints.txt" in text
    assert "freeze differs" in text
    freeze = Path(b["freeze"]).read_bytes()
    assert hashlib.sha256(freeze).hexdigest() == b["pip_freeze_sha256"]

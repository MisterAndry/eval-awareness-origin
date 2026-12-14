"""Model-free tests for the Spark engineering gate."""

import base64
import json
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_spark as qa
from evalaware.blackbox import spark_worker as worker
from evalaware.compute import spark_inference as gpu
from evalaware.compute import spark_setup as setup
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

RUN = setup.runtime(Path("configs/compute/qwen-spark-runtime.yaml"))


def profile():
    return from_dict(qa.Exclusive, load_yaml(Path(RUN.profile)), where=RUN.profile)


def test_logical_minimum():
    config = dict(
        layer_types=["linear_attention"] * 24 + ["full_attention"] * 8,
        mamba_ssm_dtype="float32",
        head_dim=256,
        num_key_value_heads=4,
        linear_key_head_dim=128,
        linear_value_head_dim=128,
        linear_num_value_heads=32,
        linear_num_key_heads=16,
        linear_conv_kernel_dim=4,
    )
    result = qa.cache_cost(config, [1024, 5120, 18432], [1, 16, 256])
    assert result["kv_per_token"] == 32768
    assert result["conv"] == 1179648
    assert result["recurrent"] == 48 * 2**20
    assert result["logical_bytes"]["1"] == [int(m * 2**20) for m in (81.125, 209.125, 625.125)]
    assert result["logical_bytes"]["256"][-1] > profile().memory_kib * 1024
    with pytest.raises(ValueError):
        qa.cache_cost({**config, "mamba_ssm_dtype": "bfloat16"}, [1], [1])


@pytest.mark.parametrize(
    "change",
    [
        {"input_ids": [2, 1]},
        {"finish": "length"},
        {"stop": 8},
        {"output_ids": [3]},
        {"output_ids": [4, 3]},
        {"output_ids": [5, 6, 4]},
        {"output_ids": [False, 4]},
    ],
)
def test_token_contract(change):
    q = dict(ids=[1, 2], limit=2)
    row = dict(input_ids=[1, 2], output_ids=[3, 4], finish="stop", stop=4)
    worker.validate_turn(row, q, [4, 5])
    worker.validate_turn(dict(row, output_ids=[3, 2], finish="length", stop=None), q, [4, 5])
    with pytest.raises(ValueError):
        worker.validate_turn(dict(row, **change), q, [4, 5])


def test_actual_dtypes_required():
    layout = dict(
        capability=[12, 1],
        device="NVIDIA GB10",
        parameters={"torch.bfloat16": 1000},
        full=[dict(dtype="torch.bfloat16", backend="TRITON_ATTN")],
        linear=[
            dict(
                conv="torch.bfloat16",
                state="torch.float32",
                prefill="triton",
                backend="QwenGDNAttentionBackend",
            )
        ],
    )
    layers = ["full_attention", "linear_attention"]
    worker.verify_layout(layout, layers)
    for key in ("state", "conv", "backend", "prefill"):
        changed = dict(layout, linear=[dict(layout["linear"][0], **{key: "wrong"})])
        with pytest.raises(ValueError):
            worker.verify_layout(changed, layers)


def test_closed_receipts():
    cfg = profile()
    idle = "idle 110000000 1000000000000\n"
    host = b"1 110000000\n2 100000000\n4 100000000\n"
    output = b"{}"
    data = 3 * idle + "".join(
        gpu.digest(v) + "\n" + base64.b64encode(v).decode() + "\n" for v in (host, output)
    )
    assert gpu.decode_receipt(cfg, data)[:2] == (host, output)
    assert qa.memory_trace(host.decode(), cfg) == dict(samples=3, min_kib=100000000, max_gap_s=2)
    for bad in (data + idle, data.replace(gpu.digest(output), "bad"), data.replace(idle, "")):
        with pytest.raises(ValueError):
            gpu.decode_receipt(cfg, bad)
    for bad in ("", "1 0\n2 123\n", "1 110000000\n0 110000000\n"):
        with pytest.raises(ValueError):
            qa.memory_trace(bad, cfg)


def test_heredocs_and_guards(tmp_path):
    cfg = replace(profile(), local=str(tmp_path))
    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    acc = SimpleNamespace(config=load_spark_config(cfg.host), env_value=lambda _: str(tmp_path))
    for name, flag in (("ordinary", 0), ("invariant", 1)):
        job = {"mode": name}
        script = gpu.launch_script(cfg, acc, RUN, name, b"test", job)
        assert f"VLLM_BATCH_INVARIANT={flag}" in script
        assert "drop_caches" not in script
        assert "--network none" in script and "--read-only" in script
        assert script.index("sha256sum -c") < script.index("guarded docker start")
        assert script.count("read_idle\n") == 3
        assert script.count("docker start") == 1
        result = subprocess.run(["bash", "-n"], input=script, text=True, capture_output=True)
        assert result.returncode == 0, result.stderr
        assert json.loads(gpu.payload(job)) == job
    with pytest.raises(ValueError):
        gpu.launch_script(cfg, acc, RUN, "../untrusted", b"test", job)

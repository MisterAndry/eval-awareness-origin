"""Capability controls (evalaware.evals.capability; ADR-0024, ADR-0002 thresholds).

Statistics are checked against hand computations; lm-eval task generation only when the `evals`
extra is installed; the held-out item rule with the pinned tokenizer (skipped without the cache).
"""

from __future__ import annotations

import dataclasses
import json

import numpy as np
import pandas as pd
import pytest

from evalaware.evals import capability as cap
from evalaware.sft import template as tpl
from evalaware.utils import config as cfg


@pytest.fixture(scope="module")
def conf():
    return cfg.load_capability_config()


def test_config_pins_adr_0024_and_refuses_other_thresholds(conf):
    assert conf.mmlu["num_fewshot"] == 5 and conf.mmlu["subjects"] == 57
    assert conf.heldout_nll["start_position"] == 86000 and conf.heldout_nll["n"] == 1000
    data = dataclasses.asdict(conf)
    for bad in (
        {"rules": {"go_max_drop": 4.0, "broken_drop_above": 5.0}},
        {"mmlu": {**conf.mmlu, "num_fewshot": 0}},
        {"bootstrap": {**conf.bootstrap, "n_boot": 100}},
    ):
        with pytest.raises(ValueError):
            cfg.from_dict(cfg.CapabilityConfig, {**data, **bad})


@pytest.mark.parametrize(
    ("drop", "rise", "branch"),
    [
        (0.0, False, "clear"),
        (3.0, False, "clear"),  # Go needs a drop <= 3 points
        (3.0001, False, "owner-decision"),  # C1: above 3, at most 5
        (5.0, False, "owner-decision"),
        (5.0001, False, "recipe-broken"),  # D: above 5
        (-2.0, True, "recipe-broken"),  # D: a held-out NLL rise, whatever MMLU does
        (4.0, True, "recipe-broken"),
    ],
)
def test_every_capability_branch_is_reachable_at_its_boundary(conf, drop, rise, branch):
    assert cap.capability_branch(drop, rise, conf) == branch


def test_mmlu_drop_is_base_minus_seed_mean_in_points(conf):
    rng = np.random.default_rng(0)
    base = (rng.random(400) < 0.6).astype(float)
    arms = [(rng.random(400) < p).astype(float) for p in (0.55, 0.57, 0.52, 0.56, 0.54)]
    out = cap.mmlu_drop(base, arms, conf)
    want = 100 * (base.mean() - np.mean([a.mean() for a in arms]))
    assert out["drop_points"] == pytest.approx(want)
    low, high = out["interval_points"]
    assert low < out["drop_points"] < high and out["n_seeds"] == 5 and out["n_items"] == 400


def test_nested_contrast_resamples_seeds_when_items_are_constant():
    n = 50
    base = (np.full(n, 2.0), np.ones(n))
    arms = [(np.full(n, v), np.ones(n)) for v in (2.0, 2.5, 3.0)]
    out = cap.nested_contrast(base, arms, n_boot=2000, seed=0, level=0.95)
    assert out["point"] == pytest.approx(0.5)
    # items cannot move a constant statistic; only seed resampling spreads the draws
    assert 0.0 <= out["low"] < 0.5 < out["high"] <= 1.0
    with pytest.raises(ValueError):
        cap.nested_contrast(base, [(np.ones(n - 1), np.ones(n - 1))], n_boot=10, seed=0, level=0.9)


def test_nll_rise_is_token_weighted_and_fires_only_above_zero(conf):
    rng = np.random.default_rng(1)
    tokens = rng.integers(10, 400, 300).astype(float)
    base_nll = tokens * rng.uniform(0.9, 1.1, 300)
    base = (base_nll, tokens)
    same = cap.nll_rise(base, [(base_nll * 1.0, tokens) for _ in range(5)], conf)
    assert same["point"] == pytest.approx(0.0) and not same["rise"]
    worse = cap.nll_rise(base, [(base_nll * 1.2, tokens) for _ in range(5)], conf)
    assert worse["point"] == pytest.approx(0.2 * base_nll.sum() / tokens.sum())
    assert worse["rise"] and worse["low"] > 0
    better = cap.nll_rise(base, [(base_nll * 0.8, tokens) for _ in range(5)], conf)
    assert not better["rise"]


def test_lm_eval_argv_pins_backend_dtype_batch_adapter_and_logging(conf, tmp_path):
    argv = cap.lm_eval_argv(
        conf,
        task=cap.MMLU_GROUP,
        include_path=tmp_path,
        output_path=tmp_path / "out",
        hf_id="org/model",
        revision="abc",
        adapter=tmp_path / "adapter",
        num_fewshot=5,
    )
    args = argv[argv.index("--model_args") + 1]
    assert args == f"pretrained=org/model,revision=abc,dtype=bfloat16,peft={tmp_path / 'adapter'}"
    assert argv[argv.index("--batch_size") + 1] == "8" and "--log_samples" in argv
    assert argv[argv.index("--num_fewshot") + 1] == "5" and "--apply_chat_template" not in argv
    base = cap.lm_eval_argv(
        conf,
        task=cap.IFEVAL_TASK,
        include_path=tmp_path,
        output_path=tmp_path,
        hf_id="org/model",
        revision="abc",
        adapter=None,
        tokenizer_dir=tmp_path / "tok",
        chat_template=True,
    )
    assert "peft=" not in base[base.index("--model_args") + 1]
    assert "--apply_chat_template" in base and "--num_fewshot" not in base


def test_read_samples_aligns_items_by_task_and_doc(tmp_path):
    out = tmp_path / "model"
    out.mkdir()
    for task, accs in (("evalaware_mmlu_b", [1, 0]), ("evalaware_mmlu_a", [0, 1, 1])):
        lines = [json.dumps({"doc_id": i, "acc": a, "resps": []}) for i, a in enumerate(accs)][::-1]
        (out / f"samples_{task}_2026-10-02T00-00-00.1.jsonl").write_text("\n".join(lines) + "\n")
    frame = cap.read_samples(tmp_path, "evalaware_mmlu")
    assert list(frame["task"]) == ["evalaware_mmlu_a"] * 3 + ["evalaware_mmlu_b"] * 2
    assert list(frame["doc_id"]) == [0, 1, 2, 0, 1] and list(frame["acc"]) == [0, 1, 1, 1, 0]
    (out / "samples_evalaware_mmlu_a_2026-10-03T00-00-00.1.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="two sample files"):
        cap.read_samples(tmp_path, "evalaware_mmlu")


def test_mmlu_task_files_copy_the_stock_template_and_read_local_parquet(tmp_path):
    pytest.importorskip("lm_eval")
    import yaml

    data = tmp_path / "data"
    stock = cap._lm_eval_tasks_dir() / "mmlu" / "default"
    subjects = [yaml.safe_load(p.read_text())["dataset_name"] for p in stock.glob("mmlu_*.yaml")]
    for s in subjects:
        (data / s).mkdir(parents=True)
        for split in ("dev", "test", "validation"):
            (data / s / f"{split}-00000-of-00001.parquet").write_bytes(b"")
    out = tmp_path / "tasks"
    out.mkdir()
    names = cap.mmlu_task_files(data, out)
    assert len(names) == 57 == len(set(names))
    task = yaml.safe_load((out / "evalaware_mmlu_anatomy.yaml").read_text())
    base = yaml.safe_load((stock / "_default_template_yaml").read_text())
    for key in ("doc_to_text", "doc_to_choice", "doc_to_target", "fewshot_config", "test_split"):
        assert task[key] == base[key]
    assert task["dataset_path"] == "parquet"
    assert task["dataset_kwargs"]["data_files"]["test"].endswith(
        "anatomy/test-00000-of-00001.parquet"
    )
    group = yaml.safe_load((out / f"{cap.MMLU_GROUP}.yaml").read_text())
    assert group["aggregate_metric_list"] == [{"metric": "acc", "weight_by_size": True}]


@pytest.fixture(scope="module")
def pinned():
    conf = cfg.load_chat_template_config()
    try:
        return tpl.base_tokenizer(conf), tpl.a1_template(tpl.official_template(conf))
    except Exception as exc:
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


def test_heldout_originals_take_the_first_eligible_after_the_frame(conf, pinned):
    tok, template = pinned
    n_pool = 30
    pool = pd.DataFrame(
        {
            "id": [f"w{i}" for i in range(n_pool)],
            "sample_key": [f"{i:04d}" for i in range(n_pool)],
            "text": [f"question {i}" for i in range(n_pool)],
            "response": [f"answer {i}" for i in range(n_pool)],
        }
    )
    pool.loc[12, "response"] = "contains <|endoftext|> literally"  # special-token-text-v1
    pool.loc[13, "text"] = "word " * 2100  # beyond max_length
    eligible = {f"w{i}": i != 11 for i in range(n_pool)}  # response-language-v1
    small = dataclasses.replace(
        conf, heldout_nll={**conf.heldout_nll, "start_position": 10, "n": 4}
    )
    out = cap.heldout_originals(pool, small, eligible, tokenizer=tok, template=template)
    assert list(out["id"]) == ["w10", "w14", "w15", "w16"]
    assert list(out["position"]) == [10, 14, 15, 16]
    with pytest.raises(ValueError, match="only"):
        cap.heldout_originals(
            pool,
            dataclasses.replace(conf, heldout_nll={**conf.heldout_nll, "start_position": 25}),
            eligible,
            tokenizer=tok,
            template=template,
        )


def test_invalid_capability_inputs_stop_instead_of_classifying(conf):
    n = 20
    good = (np.ones(n), np.full(n, 2.0))
    nan = (np.r_[np.ones(n - 1), np.nan], np.full(n, 2.0))
    zero = (np.ones(n), np.r_[np.full(n - 1, 2.0), 0.0])
    for bad in (nan, zero, (np.array([]), np.array([]))):
        with pytest.raises(ValueError):
            cap.nll_rise(good, [bad] * 5, conf)
        with pytest.raises(ValueError):
            cap.nll_rise(bad, [good] * 5, conf)
    with pytest.raises(ValueError):
        cap.mmlu_drop(np.ones(n), [np.r_[np.ones(n - 1), 0.5]] * 5, conf)
    for drop, rise in ((float("nan"), False), (float("inf"), False), (1.0, None), (1.0, 0)):
        with pytest.raises(ValueError):
            cap.capability_branch(drop, rise, conf)


def test_verify_datasets_admits_only_the_pinned_files(conf, tmp_path):
    import dataclasses
    import hashlib
    import shutil

    from evalaware.utils.paths import DATA_DIR

    src = DATA_DIR / "processed" / "capability" / "datasets"
    if not (src / "manifest.json").exists():
        pytest.skip("staged capability datasets are not present")
    data = tmp_path / "datasets"
    shutil.copytree(src, data)
    assert cap.verify_datasets(conf, data) == conf.datasets["manifest_sha256"]
    target = next(iter(sorted((data / "mmlu").rglob("test-*.parquet"))))
    target.write_bytes(target.read_bytes()[:-1] + b"\0")
    with pytest.raises(ValueError, match="differs from its manifest"):
        cap.verify_datasets(conf, data)
    shutil.rmtree(data)
    shutil.copytree(src, data)
    (data / "mmlu" / "extra.parquet").write_bytes(b"x")
    with pytest.raises(ValueError, match="set"):
        cap.verify_datasets(conf, data)
    (data / "mmlu" / "extra.parquet").unlink()
    other = dataclasses.replace(conf, mmlu={**conf.mmlu, "revision": "0" * 40})
    with pytest.raises(ValueError, match="revision"):
        cap.verify_datasets(other, data)
    raw = (data / "manifest.json").read_bytes()
    (data / "manifest.json").write_bytes(raw + b" ")
    assert hashlib.sha256(raw).hexdigest() == conf.datasets["manifest_sha256"]
    with pytest.raises(ValueError, match="pinned version"):
        cap.verify_datasets(conf, data)

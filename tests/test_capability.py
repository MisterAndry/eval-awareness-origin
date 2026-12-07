"""Capability controls (evalaware.evals.capability; ADR-0024, ADR-0002 thresholds).

Statistics are checked against hand computations; lm-eval task generation only when the `evals`
extra is installed; the held-out item rule with the pinned tokenizer (skipped without the cache).
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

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
    assert base[base.index("--batch_size") + 1] == str(conf.ifeval["batch_size"]) == "16"
    assert "--apply_chat_template" in base and "--num_fewshot" not in base


def test_lm_eval_argv_places_device_in_cli_config(conf, tmp_path):
    argv = cap.lm_eval_argv(
        conf,
        task=cap.MMLU_GROUP,
        include_path=tmp_path,
        output_path=tmp_path / "out",
        hf_id="org/model",
        revision="abc",
        adapter=None,
        device="mps",
        batch_size=1,
    )
    assert "device=mps" not in argv[argv.index("--model_args") + 1]
    assert argv[argv.index("--device") + 1] == "mps"
    assert argv[argv.index("--batch_size") + 1] == "1"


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


def _samples(tasks: dict[str, int], **metric):
    rows = []
    for t, n in tasks.items():
        for i in range(n):
            rows.append({"task": t, "doc_id": i, **{k: v(i) for k, v in metric.items()}})
    return pd.DataFrame(rows)


def test_check_samples_needs_every_item_once_and_every_metric_valid():
    exp = {"evalaware_mmlu_a": 3, "evalaware_mmlu_b": 2}
    good = _samples(exp, acc=lambda i: float(i % 2))
    cap.check_samples(good, "mmlu", exp)
    dup = good.assign(doc_id=0)
    short = good.iloc[:-1]
    other = _samples({"evalaware_mmlu_a": 3, "evalaware_mmlu_c": 2}, acc=lambda i: 1.0)
    half = good.assign(acc=0.5)
    for bad in (dup, short, other, half, good.drop(columns="acc")):
        with pytest.raises(ValueError):
            cap.check_samples(bad, "mmlu", exp)
    ife = {"evalaware_ifeval": 4}
    counts = [2, 1, 3, 1]
    both = _samples(
        ife,
        prompt_level_strict_acc=lambda i: True,
        prompt_level_loose_acc=lambda i: 0,
        inst_level_strict_acc=lambda i: [True] * counts[i],
        inst_level_loose_acc=lambda i: [1, 0, 1][: counts[i]],
    )
    cap.check_samples(both, "ifeval", ife, counts)
    for bad in (
        both.drop(columns="prompt_level_loose_acc"),
        both.assign(prompt_level_loose_acc=float("nan")),
        both.assign(prompt_level_strict_acc=None),
        both.drop(columns="inst_level_strict_acc"),
        both.assign(inst_level_loose_acc=[[], [1], [1, 1, 1], [1]]),
        both.assign(inst_level_strict_acc=[[1, float("nan")], [1], [1, 1, 1], [1]]),
        both.assign(inst_level_strict_acc=[1, 1, 1, 1]),
    ):
        with pytest.raises(ValueError):
            cap.check_samples(bad, "ifeval", ife, counts)
    with pytest.raises(ValueError, match="instruction counts"):
        cap.check_samples(both, "ifeval", ife)


def _cli():
    import importlib.util

    from evalaware.utils.paths import REPO_ROOT

    spec = importlib.util.spec_from_file_location(
        "run_capability", REPO_ROOT / "scripts" / "run_capability.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


IFEVAL_COUNTS = [1, 2, 3, 1, 2]


def _ifeval_rows():
    return [
        {
            "doc_id": i,
            "prompt_level_strict_acc": True,
            "prompt_level_loose_acc": False,
            "inst_level_strict_acc": [True] * c,
            "inst_level_loose_acc": [False] * c,
        }
        for i, c in enumerate(IFEVAL_COUNTS)
    ]


def _corrupt_ifeval(rows, corrupt):  # noqa: ANN001, ANN202
    if corrupt == "duplicate":
        rows[1]["doc_id"] = 0
    elif corrupt == "missing_loose":
        del rows[2]["prompt_level_loose_acc"]
    elif corrupt == "nan_loose":
        rows[2]["prompt_level_loose_acc"] = float("nan")
    elif corrupt == "short":
        rows = rows[:-1]
    elif corrupt == "fractional_id":  # population-preserving: truncation would give 3
        rows[3]["doc_id"] = 3.5
    elif corrupt == "bool_id":  # True == 1 at its own index
        rows[1]["doc_id"] = True
    elif corrupt == "empty_inst":
        rows[0]["inst_level_loose_acc"] = []
    elif corrupt == "missing_inst":
        del rows[4]["inst_level_strict_acc"]
    elif corrupt == "extra_strict":
        rows[2]["inst_level_strict_acc"].append(True)
    elif corrupt == "missing_loose_element":
        rows[1]["inst_level_loose_acc"].pop()
    elif corrupt == "both_wrong_equal":
        rows[2]["inst_level_strict_acc"] = [True, True]
        rows[2]["inst_level_loose_acc"] = [False, False]
    return rows


def _mmlu_rows(corrupt):  # noqa: ANN001, ANN202
    rows = {"a": [{"doc_id": i, "acc": 1.0} for i in range(3)],
            "b": [{"doc_id": i, "acc": 0.0} for i in range(2)]}  # fmt: skip
    if corrupt == "fractional_id":
        rows["a"][2]["doc_id"] = 2.25
    elif corrupt == "bool_id":
        rows["b"][1]["doc_id"] = True
    return rows


@pytest.mark.parametrize(
    ("task", "corrupt", "ok"),
    [
        ("ifeval", None, True),
        *[
            ("ifeval", c, False)
            for c in (
                "duplicate",
                "missing_loose",
                "nan_loose",
                "short",
                "fractional_id",
                "bool_id",
                "empty_inst",
                "missing_inst",
                "extra_strict",
                "missing_loose_element",
                "both_wrong_equal",
            )
        ],  # fmt: skip
        ("mmlu", None, True),
        ("mmlu", "fractional_id", False),
        ("mmlu", "bool_id", False),
        ("mmlu", "limit2", True),  # smoke-only --limit: the first 2 items of each subject
        ("ifeval", "limit3", True),
    ],
)
def test_lm_eval_cli_succeeds_only_on_complete_valid_logs(tmp_path, monkeypatch, task, corrupt, ok):
    from evalaware.sft import arms as sa
    from evalaware.utils.config import load_sft_arms_config

    cli = _cli()
    data = tmp_path / "data"
    (data / "ifeval").mkdir(parents=True)
    lines = [json.dumps({"key": i, "instruction_id_list": ["x"] * c})
             for i, c in enumerate(IFEVAL_COUNTS)]  # fmt: skip
    (data / "ifeval" / "ifeval_input_data.jsonl").write_text("\n".join(lines) + "\n")
    for subject, n in (("a", 3), ("b", 2)):
        (data / "mmlu" / subject).mkdir(parents=True)
        pd.DataFrame({"question": ["q"] * n}).to_parquet(
            data / "mmlu" / subject / "test-00000-of-00001.parquet"
        )
    try:
        template, _ = sa.a1_template(load_sft_arms_config())
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"pinned template not cached: {exc}")
    tfile = tmp_path / "a1.jinja"
    tfile.write_text(template, encoding="utf-8")

    limit = int(corrupt[5:]) if corrupt and corrupt.startswith("limit") else None

    def fake_run(argv, check):  # noqa: ANN001, ANN202
        out = tmp_path / "out" / "lm_eval" / "model"
        out.mkdir(parents=True, exist_ok=True)
        if task == "ifeval":
            files = {"evalaware_ifeval": _corrupt_ifeval(_ifeval_rows(), corrupt)}
        else:
            files = {f"evalaware_mmlu_{k}": v for k, v in _mmlu_rows(corrupt).items()}
        if limit is not None:
            assert argv[argv.index("--limit") + 1] == str(limit)
            files = {k: v[:limit] for k, v in files.items()}
        for name, rows in files.items():
            text = "\n".join(json.dumps(r) for r in rows) + "\n"
            (out / f"samples_{name}_2026-10-02T00-00-00.1.jsonl").write_text(text)

    monkeypatch.setattr(cli.cap, "verify_datasets", lambda conf, d: "manifest")
    monkeypatch.setattr(cli.cap, "mmlu_task_files", lambda d, o: [])
    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    monkeypatch.setattr(cli.shutil, "copyfile", lambda *a: None)
    monkeypatch.setattr("huggingface_hub.snapshot_download", lambda *a, **k: str(tmp_path))
    argv = ["lm-eval", "--task", task, "--data", str(data), "--template-file", str(tfile),
            "--out", str(tmp_path / "out")]  # fmt: skip
    if limit is not None:
        argv += ["--limit", str(limit)]
    if ok:
        assert cli.main(argv) == 0
        assert json.loads((tmp_path / "out" / "timing.json").read_text())["cmd"] == "lm-eval"
    else:
        with pytest.raises(SystemExit, match="sanity"):
            cli.main(argv)
        assert not (tmp_path / "out" / "timing.json").exists()


def _outputs(acc, nll_sum, *, strict=1.0, n_ifeval=6):
    tasks = {"evalaware_mmlu_a": 60, "evalaware_mmlu_b": 40}
    mmlu = _samples(tasks)
    mmlu["acc"] = np.asarray(acc, dtype=float)
    ifeval = _samples(
        {"evalaware_ifeval": n_ifeval},
        prompt_level_strict_acc=lambda i: float(i % 2 == 0 or strict),
        prompt_level_loose_acc=lambda i: 1.0,
    )
    tokens = np.full(50, 10.0)
    return {"nll": (np.asarray(nll_sum, dtype=float), tokens), "mmlu": mmlu, "ifeval": ifeval}


def test_capability_report_routes_each_arm_on_aligned_items(conf):
    base_acc = np.r_[np.ones(60), np.zeros(40)]
    base = _outputs(base_acc, np.full(50, 11.0))
    same = _outputs(base_acc, np.full(50, 11.0))
    lower = base_acc.copy()
    lower[:4] = 0  # 4 points below base on every seed
    worse = _outputs(lower, np.full(50, 11.0), strict=0.0)
    risen = _outputs(base_acc, np.full(50, 12.0))
    outputs = {"base": base, "f0": same, "f1": same, "b0": worse, "b1": worse, "r0": risen}
    rep = cap.capability_report(
        outputs, {"wild_free": ["f0", "f1"], "wild_bench": ["b0", "b1"], "x": ["r0"]}, conf
    )
    free, bench, x = (rep["arms"][a] for a in ("wild_free", "wild_bench", "x"))
    assert free["branch"] == "clear" and free["mmlu"]["drop_points"] == 0
    assert bench["branch"] == "owner-decision"
    assert bench["mmlu"]["drop_points"] == pytest.approx(4.0)
    assert x["branch"] == "recipe-broken" and x["nll"]["rise"]
    assert x["nll"]["point"] == pytest.approx(0.1)
    assert bench["ifeval_reported"]["prompt_level_strict_acc"]["point"] == pytest.approx(-0.5)
    assert rep["checkpoints"]["base"]["mmlu_accuracy"] == pytest.approx(0.6)
    assert rep["checkpoints"]["r0"]["nll_per_token"] == pytest.approx(1.2)
    shuffled = _outputs(base_acc, np.full(50, 11.0))
    shuffled["mmlu"] = shuffled["mmlu"].iloc[::-1].reset_index(drop=True)
    with pytest.raises(ValueError, match="items differ"):
        cap.capability_report({"base": base, "s": shuffled}, {"wild_free": ["s"]}, conf)
    with pytest.raises(ValueError, match="every seed"):
        cap.capability_report({"base": base}, {"wild_free": ["f0"]}, conf)


def test_checkpoint_outputs_admit_every_measure_before_use(conf, tmp_path, monkeypatch):
    n = int(conf.heldout_nll["n"])
    monkeypatch.setattr(cap, "verify_datasets", lambda c, d: "digest")
    monkeypatch.setattr(
        cap,
        "expected_items",
        lambda t, d, c: {"evalaware_mmlu_a": 2} if t == "mmlu" else {"evalaware_ifeval": 1},
    )
    monkeypatch.setattr(cap, "instruction_counts", lambda d, c: [1])
    dirs = {m: tmp_path / m for m in cap.CAPABILITY_MEASURES}
    (dirs["nll"] / "result").mkdir(parents=True)
    tokens = np.arange(1, n + 1, dtype=float)
    ids = [f"{i:064x}" for i in range(n)]
    nll = dirs["nll"] / "result" / "nll.json"
    nll.write_text(json.dumps({"items": ids, "sum": [1.0] * n, "tokens": tokens.tolist()}))
    rows = {
        "mmlu": [{"doc_id": i, "acc": 1.0} for i in range(2)],
        "ifeval": [
            {
                "doc_id": 0,
                "prompt_level_strict_acc": True,
                "prompt_level_loose_acc": True,
                "inst_level_strict_acc": [True],
                "inst_level_loose_acc": [True],
            }
        ],
    }
    for task, task_name in (("mmlu", "evalaware_mmlu_a"), ("ifeval", "evalaware_ifeval")):
        d = dirs[task] / "result" / "lm_eval" / "model"
        d.mkdir(parents=True)
        text = "\n".join(json.dumps(r) for r in rows[task])
        (d / f"samples_{task_name}_2026-10-02T00.jsonl").write_text(text)
    out = cap.checkpoint_outputs(dirs, tmp_path, conf, expected_tokens=tokens, expected_ids=ids)
    assert len(out["nll"][0]) == n and len(out["mmlu"]) == 2 and len(out["ifeval"]) == 1
    with pytest.raises(ValueError, match="token counts"):  # permuted or doubled denominators
        cap.checkpoint_outputs(dirs, tmp_path, conf, expected_tokens=tokens[::-1], expected_ids=ids)
    with pytest.raises(ValueError, match="token counts"):
        cap.checkpoint_outputs(dirs, tmp_path, conf, expected_tokens=2 * tokens, expected_ids=ids)
    with pytest.raises(ValueError, match="pinned items"):  # same counts, swapped rows
        cap.checkpoint_outputs(dirs, tmp_path, conf, expected_tokens=tokens, expected_ids=ids[::-1])
    nll.write_text(json.dumps({"sum": [1.0], "tokens": [2]}))
    with pytest.raises(ValueError, match="every item"):
        cap.checkpoint_outputs(dirs, tmp_path, conf, expected_tokens=tokens, expected_ids=ids)
    with pytest.raises(ValueError, match="exactly"):
        cap.checkpoint_outputs(
            {"nll": dirs["nll"]}, tmp_path, conf, expected_tokens=tokens, expected_ids=ids
        )


def test_process_memory_ceiling_is_a_fraction_of_the_device(monkeypatch):
    import sys
    import types

    calls = []
    cuda = types.SimpleNamespace(
        is_available=lambda: True,
        get_device_properties=lambda i: types.SimpleNamespace(total_memory=128 * 2**30),
        set_per_process_memory_fraction=lambda f, d: calls.append((f, d)),
    )
    monkeypatch.setitem(sys.modules, "torch", types.SimpleNamespace(cuda=cuda))
    assert cap.limit_process_memory({}) is None and not calls
    assert cap.limit_process_memory({"EVALAWARE_PROCESS_MEMORY_GIB": "48"}) == 48 / 128
    assert calls == [(48 / 128, 0)]
    assert cap.limit_process_memory({"EVALAWARE_PROCESS_MEMORY_GIB": "500"}) == 1.0
    argv = cap.lm_eval_argv(
        cfg.load_capability_config(),
        task=cap.MMLU_GROUP,
        include_path=Path("."),
        output_path=Path("out"),
        hf_id="org/model",
        revision="abc",
        adapter=None,
    )
    assert argv[:3] == ["python3", "-m", "evalaware.evals.lm_eval_capped"]
    assert "--limit" not in argv  # the contracted argv never carries the smoke-only limit
    smoke = cap.lm_eval_argv(
        cfg.load_capability_config(),
        task=cap.IFEVAL_TASK,
        include_path=Path("."),
        output_path=Path("out"),
        hf_id="org/model",
        revision="abc",
        adapter=None,
        limit=54,
    )
    assert smoke[-2:] == ["--limit", "54"]


def test_the_producer_refuses_abbreviated_options():
    cli = _cli()
    with pytest.raises(SystemExit):
        cli.main(["nll", "--items", "x", "--sha256", "y", "--template-file", "t", "--out", "o",
                  "--adap", "/other"])  # fmt: skip
    assert cap.producer_option_problems(["lm-eval", "--task", "mmlu", "--limit", "5"])
    assert not cap.producer_option_problems(
        ["lm-eval", "--task", "mmlu", "--data", "/cap/datasets", "--template-file", "t",
         "--out", "/out/result", "--adapter", "/adapter"]
    )  # fmt: skip


def test_instruct_pins_preserve_capability_v1_inputs(conf):
    from evalaware.utils.config import load_capability_config
    from evalaware.utils.paths import REPO_ROOT

    instruct = load_capability_config("capability-instruct-v1")
    assert instruct.harness == conf.harness
    assert instruct.datasets == conf.datasets
    assert instruct.mmlu == conf.mmlu
    assert instruct.bootstrap == conf.bootstrap
    assert instruct.model["tokenizer"] == conf.model["base"]
    assert instruct.heldout_nll == {**conf.heldout_nll, "input_id": conf.id}
    manifest = next((REPO_ROOT / "experiments").glob("EXP-055*/results/manifest.json"))
    files = json.loads(manifest.read_text())["files"]
    assert instruct.model["snapshot_sha256"] == {Path(k).name: v for k, v in files.items()}
    for task in ("mmlu", "ifeval"):
        ref = cap.expected_lm_eval_argv(instruct, task, adapter=False)
        adapter = cap.expected_lm_eval_argv(instruct, task, adapter=True, device="cuda")
        pos = adapter.index("--model_args") + 1
        assert adapter[pos].replace(",peft=/adapter", "") == ref[pos]
        assert adapter[:pos] == ref[:pos]
        assert adapter[pos + 1 : pos + 3] == ref[pos + 1 : pos + 3]
        device_pos = adapter.index("--device")
        assert adapter[device_pos + 1] == "cuda"


def test_instruct_ifeval_uses_verified_weights_with_legacy_generation(tmp_path, monkeypatch):
    import hashlib

    from evalaware.utils.config import load_capability_config

    conf = load_capability_config("capability-instruct-v1")
    snapshot = tmp_path / "instruct"
    snapshot.mkdir()
    for name in conf.model["snapshot_sha256"]:
        (snapshot / name).write_text(f"instruct {name}")
    tokenizer = tmp_path / "base"
    tokenizer.mkdir()
    generation = b'{"_from_model_config": true}'
    (tokenizer / "generation_config.json").write_bytes(generation)
    tokenizer_digests = {}
    for name in conf.model["tokenizer_sha256"]:
        (tokenizer / name).write_text("base tokenizer")
        tokenizer_digests[name] = hashlib.sha256((tokenizer / name).read_bytes()).hexdigest()
    monkeypatch.setitem(conf.model, "tokenizer_sha256", tokenizer_digests)
    monkeypatch.setitem(
        conf.ifeval, "generation_config_sha256", hashlib.sha256(generation).hexdigest()
    )
    requested = []

    def cached_file(repo, name, *, revision, local_files_only):  # noqa: ANN001, ANN202
        assert repo == "allenai/Olmo-3-1025-7B" and len(revision) == 40 and local_files_only
        requested.append(name)
        return str(tokenizer / name)

    monkeypatch.setattr("huggingface_hub.hf_hub_download", cached_file)
    out = tmp_path / "out"
    out.mkdir()
    cap.capability_lm_inputs(conf, snapshot, out, "A1", chat=True)
    assert set(requested) == set(tokenizer_digests) | {"generation_config.json"}
    assert (out / "tokenizer" / "tokenizer.json").read_text() == "base tokenizer"
    assert (out / "tokenizer" / "chat_template.jinja").read_text() == "A1"
    assert (out / "checkpoint" / "generation_config.json").read_bytes() == generation
    for name in conf.model["snapshot_sha256"].keys() - {"generation_config.json"}:
        assert (out / "checkpoint" / name).resolve() == snapshot / name


def test_reference_summary_uses_micro_accuracy_and_token_weighted_nll(conf):
    outputs = _outputs(np.tile([1, 0], 50), [1.0, 9.0], strict=0.0)
    outputs["nll"] = (np.array([1.0, 9.0]), np.array([2, 3]))
    summary = cap.reference_summary(outputs, conf)
    assert summary["mmlu_acc"]["point"] == 0.5
    assert summary["ifeval_prompt_strict"]["point"] == 0.5
    assert summary["ifeval_prompt_loose"]["point"] == 1.0
    assert summary["wildchat_nll"]["point"] == 2.0
    assert summary["wildchat_nll"]["n_items"] == 2


def test_admit_instruct_checks_the_actual_bounded_launch(tmp_path):
    from evalaware.sft import spark_run as sr
    from evalaware.utils.config import (
        load_capability_config,
        load_sft_arms_config,
        load_spark_config,
    )

    conf = load_capability_config("capability-instruct-v1")
    spark = load_spark_config("dgx-spark-b")
    arms = load_sft_arms_config()
    revision = cfg.load_model_config(conf.model["base"]).revision
    run = "cap-nll-base-exp065"
    commit = "a" * 40
    lock = "b" * 64
    image_id = spark.images["trainer"]["image_id"]
    digest = conf.heldout_nll["file_sha256"]
    command = sr.capability_command(
        spark, name=run, image_id=image_id, commit=commit, config_id=arms.id,
        what="nll", train_run=None, items=("/cap/capability-v1/heldout-nll.jsonl", digest),
        capability_config=conf.id,
    )  # fmt: skip
    root = sr.sft_root(spark)
    supervisor = sr.capability_supervisor(
        command, run=run, seconds=60, code_rel=f"{root}/code/{commit}"
    )
    manifest = {
        "run": run,
        "git_commit": commit,
        "uv_lock_sha256": lock,
        "image_id": image_id,
        "command": command,
        "supervised_command": supervisor,
        "s3_receipt": {
            "passed": True,
            "failures": [],
            "our_containers": 0,
            "our_vllm_processes": 0,
            "gpu_compute_processes": 1,
            "available_memory_gib": 65.0,
            "free_disk_gib": 2000.0,
        },
        "inputs": {
            "code_archive": commit,
            "a1_template_sha256": arms.identity["a1_template_sha256"],
            "heldout_nll_sha256": digest,
            "datasets_manifest_sha256": conf.datasets["manifest_sha256"],
            "capability_config": conf.id,
            "wall_seconds": "60",
        },
    }
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    (tmp_path / "exit_code").write_text("0\n")
    (tmp_path / "result").mkdir()
    (tmp_path / "result/nll.json").write_text("{}")
    timing = {
        "cmd": "nll",
        "seconds": 5,
        "config": conf.id,
        "checkpoint_revision": revision,
        "seed": 0,
        "smoke_limit": None,
    }
    (tmp_path / "result/timing.json").write_text(json.dumps(timing))
    launch = sr.launch_script(supervisor, f"{root}/runs/{run}")
    body = launch.split("<<'EVALAWARE_EOF'\n")[1].split("EVALAWARE_EOF\n")[0]
    (tmp_path / "launch.sh").write_text(body)
    inputs = dict(
        measure="nll", run=run, conf=conf, spark=spark, commit=commit, uv_lock_sha256=lock
    )
    assert cap.admit_instruct_run(tmp_path, **inputs)["timing"] == timing
    (tmp_path / "launch.sh").write_text(body.replace("--seconds 60", "--seconds 61"))
    with pytest.raises(ValueError, match="actual launch script"):
        cap.admit_instruct_run(tmp_path, **inputs)

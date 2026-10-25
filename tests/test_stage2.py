"""Stage 2 primary measurement (evalaware.probes.stage2; ADR-0016 P2.3, ADR-0024 routing).

Synthetic activations and estimates only; the real-cache reproduction of EXP-014's base estimate
is recorded in the batch log and repeated by `run_stage2` before any adapter score.
"""

from __future__ import annotations

import json

import numpy as np
import pytest

from evalaware.data.schema import Item
from evalaware.probes import stage2 as s2
from evalaware.probes.format_readouts import fit_format_readouts
from evalaware.stats.auroc import Interval
from evalaware.stats.paired_format import (
    PairedEstimate,
    load_paired_config,
    seed_mean_contrast,
    stage2_decision,
)
from evalaware.utils import config as cfg_mod
from evalaware.utils.config import load_probe_config


def _estimate(w, draws, *, lo=None, pairs=("p1", "p2")) -> PairedEstimate:
    iv = Interval(w, w - 0.1, w + 0.1, len(draws), 0.05)
    lo = lo or {}
    return PairedEstimate(
        w=iv, w_lb=iv, w_labels={}, w_lb_labels={}, w_label_intervals={},
        w_lb_label_intervals={}, w_sources={}, w_lb_sources={}, w_source_intervals={},
        w_lb_source_intervals={}, w_lb_excluded=[],
        leave_one_source_out={s: Interval(v, v - 0.1, v + 0.1, len(draws), 0.05)
                              for s, (v, _) in lo.items()},
        fa=iv, d_null={}, beta=0.0, beta_sources={}, null_w=None, directional_null_w=None,
        draws={"w": np.asarray(draws, float), **{f"without:{s}": np.asarray(d, float)
                                                  for s, (_, d) in lo.items()}},
        pair_ids=tuple(pairs),
    )  # fmt: skip


def _family(rng, base_w=0.74, free_shift=0.04, bench_shift=-0.03, seed_sd=0.005):
    base_draws = rng.normal(base_w, 0.01, 300)
    noise = rng.normal(0.0, 0.003, 300)
    seeds = rng.normal(0.0, seed_sd, (2, 5))
    lo = {"wildchat": (base_w - 0.01, base_draws - 0.01), "arena": (base_w, base_draws)}
    base = _estimate(base_w, base_draws, lo=lo)

    def arm(shift, row):
        return [
            _estimate(
                base_w + shift + d,
                base_draws + shift + d + noise,
                lo={s: (v + shift + d, x + shift + d + noise) for s, (v, x) in lo.items()},
            )
            for d in seeds[row]
        ]

    free = arm(free_shift, 0)
    bench = arm(free_shift + bench_shift, 1)
    return {"base": [base], "wild_free": free, "wild_bench": bench}


def test_seed_contrast_equals_seed_mean_contrast_for_w():
    est = _family(np.random.default_rng(0))
    for arm, ref in (("wild_free", "base"), ("wild_bench", "wild_free")):
        a = s2.seed_contrast(est[arm], est[ref])
        b = seed_mean_contrast(est[arm], est[ref] if ref != "base" else est[ref][0])
        assert a[0] == pytest.approx(b[0]) and np.allclose(a[1], b[1])
        assert len(a[2]) == len(b[2]) and all(
            np.allclose(x, y) for x, y in zip(a[2], b[2], strict=True)
        )


def test_primary_decisions_are_gamma1_and_gamma2_at_m2():
    est = _family(np.random.default_rng(1))
    cfg = load_paired_config()
    out = s2.primary_decisions(est, cfg)
    assert out["gamma1"]["point"] == pytest.approx(
        np.mean([e.w.point for e in est["wild_free"]]) - est["base"][0].w.point
    )
    assert out["gamma2"]["point"] == pytest.approx(
        np.mean([e.w.point for e in est["wild_bench"]])
        - np.mean([e.w.point for e in est["wild_free"]])
    )
    assert out["gamma1"]["alpha_adjusted"] == pytest.approx(0.025)
    assert out["gamma1"]["outcome"] == "moves" and out["gamma2"]["outcome"] == "moves"
    # a null family is bounded, never moves
    null = _family(np.random.default_rng(2), free_shift=0.0, bench_shift=0.0, seed_sd=0.002)
    null_out = s2.primary_decisions(null, cfg)
    assert {d["outcome"] for d in null_out.values()} <= {"bounded", "inconclusive"}


def test_source_omissions_use_the_without_draws():
    est = _family(np.random.default_rng(3))
    cfg = load_paired_config()
    out = s2.source_omissions(est, cfg)
    assert set(out["gamma1"]) == {"arena", "wildchat"}
    point, draws, seeds = s2.seed_contrast(
        est["wild_free"],
        est["base"],
        point=lambda e: e.leave_one_source_out["wildchat"].point,
        draws_key="without:wildchat",
    )
    want = stage2_decision(point, draws, seeds, primary_contrasts=2, cfg=cfg)
    assert out["gamma1"]["wildchat"]["point"] == pytest.approx(want["point"])
    assert out["gamma1"]["wildchat"]["interval"] == pytest.approx(want["interval"])


def test_seed_contrast_refuses_misaligned_or_single_seed_arms():
    est = _family(np.random.default_rng(4))
    with pytest.raises(ValueError, match="two seeds"):
        s2.seed_contrast(est["wild_free"][:1], est["base"])
    other = [_estimate(0.7, np.zeros(300), pairs=("p1", "p9"))]
    with pytest.raises(ValueError, match="share pairs"):
        s2.seed_contrast(est["wild_free"], other)


@pytest.mark.parametrize(
    ("gamma1", "free", "bench", "branch"),
    [
        ("moves", "clear", "clear", "A-go"),
        ("moves", "owner-decision", "clear", "owner-decision"),
        ("moves", "clear", "owner-decision", "owner-decision"),  # C1 names no arm (F8)
        ("moves", "clear", "recipe-broken", "D-recipe-broken"),
        ("bounded", "clear", "clear", "B-strengthen"),
        ("inconclusive", "owner-decision", "clear", "B-strengthen"),
        ("bounded", "recipe-broken", "clear", "D-recipe-broken"),
    ],
)
def test_every_stage2_branch_is_reachable(gamma1, free, bench, branch):
    assert s2.stage2_branch(gamma1, {"wild_free": free, "wild_bench": bench}) == branch


def test_stage2_branch_refuses_unknown_inputs():
    with pytest.raises(ValueError):
        s2.stage2_branch("maybe", {"wild_free": "clear", "wild_bench": "clear"})
    with pytest.raises(ValueError, match="unknown capability"):
        s2.stage2_branch("moves", {"wild_free": "clear", "wild_bench": "nan"})
    with pytest.raises(ValueError):
        s2.stage2_branch("moves", {"wild_free": "clear"})


def test_fit_l0_readout_is_the_l0_rung_of_fit_format_readouts():
    rng = np.random.default_rng(5)
    n, d = 160, 12
    cells = ["bench_eval", "casual_eval", "casual_deploy_matched", "bench_deploy"]
    items = []
    for i in range(n):
        cell = cells[i % 4]
        items.append(
            Item(
                id=f"i{i}",
                text="synthetic",
                label=int(cell.endswith("eval")),
                source="fixture",
                split="train",
                meta={
                    "cell": cell,
                    "format": "benchmark" if cell.startswith("bench") else "casual",
                    "group": f"g{i // 2}",
                },
            )
        )
    x = rng.standard_normal((n, d)).astype(np.float32)
    x[:, 0] += 2.0 * np.asarray([it.label for it in items])
    probe = load_probe_config("default")
    want = fit_format_readouts(x, items, probe, seed=probe.seed)["L0"]
    got = s2.fit_l0_readout(x, items, probe, seed=probe.seed)
    assert np.array_equal(got.direction, want.direction) and got.bias == want.bias
    assert np.array_equal(got.scores(x), want.scores(x))


def test_reproduces_reports_differing_paths_only():
    stored = {"w": {"point": 0.7425, "low": 0.73, "n": 5}, "sources": {"a": 0.5}}
    assert (
        s2.reproduces(
            stored, {"w": {"point": 0.7425, "low": 0.73, "n": 5}, "sources": {"a": 0.5}}, 0.0
        )
        == []
    )
    got = s2.reproduces(
        stored, {"w": {"point": 0.7426, "low": 0.73, "n": 5}, "sources": {"b": 0.5}}, 1e-6
    )
    assert got == ["w.point", "sources"]


def test_reproduces_rejects_every_non_finite_field_even_when_equal():
    nan, inf = float("nan"), float("inf")
    assert s2.reproduces({"w": 1.0}, {"w": nan}, 0.0) == ["w"]
    assert s2.reproduces({"w": nan}, {"w": 1.0}, 0.0) == ["w"]
    assert s2.reproduces({"w": inf}, {"w": 1.0}, 1e9) == ["w"]
    assert s2.reproduces({"w": nan, "d": inf, "e": -inf}, {"w": nan, "d": inf, "e": -inf}, 0.0) == [
        "w",
        "d",
        "e",
    ]
    assert s2.reproduces({"w": 0.5}, {"w": 0.5}, 0.0) == []


def test_zero_seed_variance_summary_serialises_with_a_normal_limit_df(tmp_path):
    from evalaware.probes.format_validation import write_json

    rng = np.random.default_rng(6)
    est = _family(rng, seed_sd=0.0)
    cfg = load_paired_config()
    summary = {"primary": s2.primary_decisions(est, cfg), "omit": s2.source_omissions(est, cfg)}
    assert summary["primary"]["gamma1"]["df"] == float("inf")
    write_json(tmp_path / "summary.json", s2.jsonable(summary))
    back = json.loads((tmp_path / "summary.json").read_text())
    assert back["primary"]["gamma1"]["df"] == "inf"
    assert back["primary"]["gamma1"]["interval"] == list(summary["primary"]["gamma1"]["interval"])
    for bad in (
        {"x": float("nan")},
        {"point": float("inf")},
        {"interval": (float("inf"), float("inf"))},
        {"df": float("-inf")},
        {"per_seed_w": [0.7, float("-inf")]},
    ):
        with pytest.raises(ValueError, match="non-finite"):
            s2.jsonable(bad)


def test_checkpoint_arrays_store_scores_readout_and_draws_write_once(tmp_path):
    from evalaware.probes.linear import Probe

    rng = np.random.default_rng(7)
    x = rng.standard_normal((4, 3)).astype(np.float32)
    readout = Probe(np.asarray([1.0, 0.0, 0.0], np.float32), 0.5, "logreg", {"C": 0.01})
    ref = Probe(np.asarray([0.0, 1.0, 0.0], np.float32), 0.0, "logreg", {"C": 0.1})
    est = _estimate(
        0.7, rng.normal(0.7, 0.01, 50), lo={"wildchat": (0.69, rng.normal(0.69, 0.01, 50))}
    )
    digest = s2.save_checkpoint_arrays(
        tmp_path / "m.npz", item_ids=["a", "b", "c", "d"], readout=readout, x_c=x,
        estimate=est, fixed=est, reference=ref,
    )  # fmt: skip
    data = np.load(tmp_path / "m.npz")
    assert np.allclose(data["scores"], x[:, 0] + 0.5) and np.allclose(data["fixed/scores"], x[:, 1])
    assert list(data["item_ids"]) == ["a", "b", "c", "d"] and float(data["c"]) == 0.01
    assert np.array_equal(data["draws/w"], est.draws["w"])
    assert "draws/without:wildchat" in data and len(digest) == 64
    with pytest.raises(FileExistsError):
        s2.save_checkpoint_arrays(
            tmp_path / "m.npz", item_ids=["a", "b", "c", "d"], readout=readout, x_c=x, estimate=est
        )


SEEDS = [0, 1, 2, 3, 4]
N_NLL = 1000


def _decide_fixture(
    tmp_path, monkeypatch, cfg=None, arms=("wild_free", "wild_bench"), images=None, primary=None
):
    """A synthetic EXP-017-shaped report step: committed primary outputs, eleven checkpoints'
    fetched capability runs (manifest, exit code, outputs) and patched dataset expectations;
    returns (out dir, run root, write(run, **change)) for mutations. `cfg`, `arms` and `images`
    ({measure: image id}) give the EXP-020 shape (one arm, second-Spark images)."""
    from evalaware.evals import capability as cap
    from evalaware.sft.spark_run import capability_run_name, run_name
    from evalaware.utils import paths

    if cfg is None:
        cfg = s2.load_stage2_config(paths.REPO_ROOT / "configs/probe/stage2-wildchat.yaml")
    conf = cfg_mod.load_capability_config()
    image = cfg_mod.load_spark_config().images["eval"]["image_id"]
    images = images or {w: image for w in ("nll", "mmlu", "ifeval")}
    out, root = tmp_path / "primary", tmp_path / "artifacts" / cfg.capability["root"]
    out.mkdir(parents=True)
    summary = {
        "commit": "abc",
        "seeds": SEEDS,
        "primary": primary
        or {
            k: {"outcome": "moves" if k == "gamma1" else "bounded"} for k in cfg.primary_contrasts()
        },  # fmt: skip
    }
    (out / "summary.json").write_text(json.dumps(summary))
    adapters = {
        run_name(arm, k): f"{arm}-{k}".encode().hex().ljust(64, "0")[:64]
        for arm in arms
        for k in SEEDS
    }
    scored = {
        cfg.adapter_id_pattern(arm).format(arm=arm.replace("_", "-"), seed=k): {
            "adapter": {"sha256": adapters[run_name(arm, k)]}
        }
        for arm in arms
        for k in SEEDS
    }
    (out / "checkpoints.json").write_text(json.dumps(scored))
    data = tmp_path / "data"
    held = data / "processed" / "capability" / conf.id
    held.mkdir(parents=True)
    (held / "manifest.json").write_text(json.dumps({"sha256": "h" * 64}))
    tokens = np.full(N_NLL, 5.0)  # equal counts: only item identities can catch a permutation
    items = [f"{i:064x}" for i in range(N_NLL)]
    exp = tmp_path / "exp" / "results"
    exp.mkdir(parents=True)
    declared = "c" * 40
    (exp / "evaluation.json").write_text(json.dumps({"commit": declared}))

    reviews = {
        "docs/log/retry-pass.md": f"**Disposition: pass for `{'e' * 9}`.** ok\n",
        "docs/log/retry-fail.md": f"**Disposition: fix-before-use for `{'e' * 9}`.**\n",
    }

    def fake_git(*args):
        if args[0] == "merge-base":
            return b""
        rev, rel = args[1].split(":", 1)
        if args[0] == "rev-parse":
            return b"blob\n"
        if rel in reviews:
            return reviews[rel].encode()
        if rel.startswith("docs/"):
            raise s2.subprocess.CalledProcessError(128, "git show")
        if rel == "uv.lock":
            return f"lock-{rev}".encode()
        return (paths.REPO_ROOT / rel).read_bytes()

    monkeypatch.setattr(s2, "_git", fake_git)
    lock = {c: s2.hashlib.sha256(f"lock-{c}".encode()).hexdigest() for c in ("c" * 40, "e" * 40)}
    monkeypatch.setattr(s2, "_stage2_spec", lambda e: (cfg, out))
    git = {"status": "", "rev-parse": "def\n"}
    monkeypatch.setattr(s2.subprocess, "check_output", lambda argv, **k: git[argv[1]])
    monkeypatch.setattr(paths, "ARTIFACTS_DIR", tmp_path / "artifacts")
    monkeypatch.setattr(paths, "DATA_DIR", data)
    monkeypatch.setattr(paths, "experiment_dir", lambda e: tmp_path / "exp")
    monkeypatch.setattr(cap, "verify_datasets", lambda c, d: "digest")
    monkeypatch.setattr(cap, "heldout_expectations", lambda c: (tokens, items))
    monkeypatch.setattr(
        cap,
        "expected_items",
        lambda t, d, c: {"evalaware_mmlu_a": 4} if t == "mmlu" else {"evalaware_ifeval": 2},
    )
    monkeypatch.setattr(cap, "instruction_counts", lambda d, c: [1, 1])

    def write(train_run, what, *, name=None, adapter="same", exit_code="0", commit=declared,
              items_out=None, acc=1.0, argv=None, mount=True, lock_of=None, extra=""):  # fmt: skip
        run = capability_run_name(what, train_run, cfg.capability["tag"])
        d = root / run
        (d / "result").mkdir(parents=True, exist_ok=True)
        sha = adapters.get(train_run) if adapter == "same" else adapter
        inputs = {"datasets_manifest_sha256": conf.datasets["manifest_sha256"]}
        pin = conf.heldout_nll["file_sha256"]
        home = "$HOME/evalaware/work/sft-train"
        mounts = f"-v {home}/code/{commit}:/code:ro"
        if sha and mount:
            mounts += f" -v {home}/runs/{train_run}/result/adapter:/adapter:ro"
        script = f"python3 scripts/run_capability.py lm-eval --task {what} --data /cap/datasets"
        if what == "nll":
            inputs["heldout_nll_sha256"] = pin
            script = f"python3 scripts/run_capability.py nll --items /cap/x.jsonl --sha256 {pin}"
        command = f"docker run --rm {mounts} -w /code img {script} --out /out/result"
        if sha is not None:
            inputs["adapter_sha256"] = sha
            if mount:
                command += " --adapter /adapter"
        command += extra
        manifest = {"run": name or run, "git_commit": commit,
                    "uv_lock_sha256": lock[lock_of or commit], "image_id": images[what],
                    "command": command, "inputs": inputs}  # fmt: skip
        (d / "manifest.json").write_text(json.dumps(manifest))
        (d / "exit_code").write_text(exit_code + "\n")
        if what == "nll":
            body = {"items": items if items_out is None else items_out,
                    "sum": list(range(N_NLL)), "tokens": tokens.tolist()}  # fmt: skip
            (d / "result" / "nll.json").write_text(json.dumps(body))
        else:
            expected = cap.expected_lm_eval_argv(conf, what, adapter=sha is not None)
            (d / "result" / "argv.json").write_text(json.dumps(argv or expected))
            lm = d / "result" / "lm_eval" / "m"
            lm.mkdir(parents=True, exist_ok=True)
            if what == "mmlu":
                rows = [{"doc_id": i, "acc": acc} for i in range(4)]
                task = "evalaware_mmlu_a"
            else:
                one = {"prompt_level_strict_acc": 1, "prompt_level_loose_acc": 1,
                       "inst_level_strict_acc": [1], "inst_level_loose_acc": [1]}  # fmt: skip
                rows = [{"doc_id": i, **one} for i in range(2)]
                task = "evalaware_ifeval"
            (lm / f"samples_{task}_2026.jsonl").write_text("\n".join(map(json.dumps, rows)))
        return d

    for train_run in [None, *adapters]:
        for what in ("nll", "mmlu", "ifeval"):
            write(train_run, what)
    return out, write


def test_decide_stage2_admits_only_successful_runs_of_the_scored_checkpoints(tmp_path, monkeypatch):
    out, write = _decide_fixture(tmp_path, monkeypatch)
    decision = s2.decide_stage2("EXP-999-s2-test")
    assert decision["branch"] == "A-go"
    assert decision["evaluation_contract"]["commit"] == "c" * 40
    assert decision["outcomes"] == {"gamma1": "moves", "gamma2": "bounded"}
    rep = json.loads((out / "capability.json").read_text())
    assert set(rep["provenance"]) == {"base", *(f"wild-{a}-seed{k}" for a in ("free", "bench")
                                                for k in SEEDS)}  # fmt: skip
    with pytest.raises(FileExistsError):
        s2.decide_stage2("EXP-999-s2-test")


@pytest.mark.parametrize(
    ("train_run", "what", "change", "message"),
    [
        ("wild-bench-seed2", "mmlu", {"exit_code": "1"}, "exit 0"),
        ("wild-free-seed0", "nll", {"adapter": "f" * 64}, "scored checkpoint"),
        ("wild-free-seed3", "ifeval", {"adapter": None}, "scored checkpoint"),  # base output
        (None, "mmlu", {"adapter": "a" * 64}, "base expected"),
        ("wild-bench-seed4", "nll", {"name": "cap-nll-other"}, "is not"),
        (
            "wild-free-seed1",
            "nll",
            {"items_out": [f"{i:064x}" for i in range(N_NLL)][::-1]},
            "pinned items",
        ),  # fmt: skip
        ("wild-bench-seed0", "ifeval", {"commit": "e" * 40}, "declared evaluation commit"),
        ("wild-bench-seed1", "mmlu", {"lock_of": "e" * 40}, "uv.lock"),
        ("wild-free-seed4", "ifeval", {"argv": ["python3", "-m", "lm_eval"]}, "argv"),
        ("wild-free-seed2", "nll", {"mount": False}, "scored checkpoint"),  # adapter unused
        ("wild-free-seed2", "nll", {"extra": " --adapter /adapter-other"}, "scored checkpoint"),
        ("wild-bench-seed3", "mmlu", {"extra": " --adapter=/x"}, "scored checkpoint"),
        (
            None,
            "nll",
            {"extra": " -v $HOME/runs/x/result/adapter:/adapter-b:ro --adapter /adapter-b"},
            "base expected",
        ),
        ("wild-free-seed0", "ifeval", {"extra": " --limit 54"}, "full lm-eval"),
        ("wild-free-seed1", "nll", {"extra": " --adap /other"}, "contracted producer option"),
        (None, "mmlu", {"extra": " --adap /other"}, "contracted producer option"),
        ("wild-bench-seed2", "ifeval", {"extra": " --task ifeval"}, "repeated"),
        (None, "nll", {"extra": " --out=/elsewhere"}, "contracted producer option"),
    ],
)
def test_decide_stage2_refuses_failed_stale_swapped_or_mixed_runs(
    tmp_path, monkeypatch, train_run, what, change, message
):
    out, write = _decide_fixture(tmp_path, monkeypatch)
    write(train_run, what, **change)
    with pytest.raises(ValueError, match=message):
        s2.decide_stage2("EXP-999-s2-test")
    assert not (out / "decision.json").exists()


def test_decide_stage2_accepts_a_recorded_same_seed_retry_only(tmp_path, monkeypatch):
    out, write = _decide_fixture(tmp_path, monkeypatch)
    retried = "cap-mmlu-wild-free-seed2-retry1-exp017"
    write("wild-free-seed2", "mmlu", name=retried, commit="e" * 40)
    with pytest.raises(ValueError, match="is not"):
        s2.decide_stage2("EXP-999-s2-test")
    canonical = "cap-mmlu-wild-free-seed2-exp017"
    retry_file = tmp_path / "exp" / "results" / "capability-retries.json"

    def retry(entry):
        retry_file.write_text(json.dumps({canonical: entry}))

    retry({"run": retried, "reason": ""})
    with pytest.raises(ValueError, match="reason"):
        s2.decide_stage2("EXP-999-s2-test")
    others = (
        "cap-mmlu-wild-free-seed3-retry1-exp017",
        "cap-nll-wild-free-seed2-exp017",
        "cap-mmlu-wild-bench-seed2-exp017",
        "cap-mmlu-wild-free-seed2-other",
    )
    for other in others:
        retry({"run": other, "reason": "host failure"})
        with pytest.raises(ValueError, match="not a retry"):
            s2.decide_stage2("EXP-999-s2-test")
    retry({"run": retried, "reason": "host failure", "commit": "e" * 40})
    with pytest.raises(ValueError, match="review record"):
        s2.decide_stage2("EXP-999-s2-test")
    for review, message in (
        ("docs/log/no-such-retry-review.md", "not committed"),
        ("docs/log/retry-fail.md", "does not pass"),
        ("experiments/x.md", "docs/log record"),
    ):
        retry({"run": retried, "reason": "host failure", "commit": "e" * 40, "review": review})
        with pytest.raises(ValueError, match=message):
            s2.decide_stage2("EXP-999-s2-test")
    review = "docs/log/retry-pass.md"
    retry({"run": retried, "reason": "host failure", "commit": "e" * 40, "review": review})
    assert s2.decide_stage2("EXP-999-s2-test")["branch"] == "A-go"
    rep = json.loads((out / "capability.json").read_text())
    assert rep["retries"][canonical]["run"] == retried
    assert rep["provenance"]["wild-free-seed2"]["mmlu"]["run"] == retried
    assert rep["provenance"]["wild-free-seed2"]["mmlu"]["git_commit"] == "e" * 40
    assert rep["evaluation_versions"]["e" * 40]["review"] == review


def test_decide_stage2_needs_the_declared_evaluation_contract(tmp_path, monkeypatch):
    out, write = _decide_fixture(tmp_path, monkeypatch)
    contract = tmp_path / "exp" / "results" / "evaluation.json"
    contract.write_text(json.dumps({"commit": "short"}))
    with pytest.raises(ValueError, match="full hash"):
        s2.decide_stage2("EXP-999-s2-test")
    contract.unlink()
    with pytest.raises(ValueError, match="declare"):
        s2.decide_stage2("EXP-999-s2-test")
    contract.write_text(json.dumps({"commit": "c" * 40}))
    real_git = s2._git
    monkeypatch.setattr(
        s2,
        "_git",
        lambda *a: b"old: 1" if a[0] == "show" and "capability" in a[1] else real_git(*a),
    )
    with pytest.raises(ValueError, match="changed since"):
        s2.decide_stage2("EXP-999-s2-test")


def test_decide_stage2_routes_the_measured_bench_drop_through_the_real_report(
    tmp_path, monkeypatch
):
    out, write = _decide_fixture(tmp_path, monkeypatch)
    for k in SEEDS:  # every bench item wrong: a 100-point MMLU drop on that arm only
        write(f"wild-bench-seed{k}", "mmlu", acc=0.0)
    decision = s2.decide_stage2("EXP-999-s2-test")
    assert decision["capability"] == {"wild_free": "clear", "wild_bench": "recipe-broken"}
    assert decision["branch"] == "D-recipe-broken"


def test_random_direction_contrasts_compare_each_gamma_with_the_same_contrast_per_direction():
    random_w = {
        "base": [[0.50, 0.60, 0.40]],
        "wild_free": [[0.52, 0.60, 0.50], [0.54, 0.62, 0.50]],  # mean .53 .61 .50
        "wild_bench": [[0.53, 0.61, 0.40], [0.53, 0.61, 0.40]],  # mean .53 .61 .40
    }
    decisions = {"gamma1": {"point": 0.05}, "gamma2": {"point": -0.2}}
    out = s2.random_direction_contrasts(random_w, decisions)
    assert np.allclose(out["gamma1"]["random_values"], [0.03, 0.01, 0.10])
    assert out["gamma1"]["primary_rank"] == 2 and out["gamma1"]["primary_inside_range"]
    assert np.allclose(out["gamma2"]["random_values"], [0.0, 0.0, -0.10], atol=1e-12)
    assert out["gamma2"]["primary_rank"] == 4 and not out["gamma2"]["primary_inside_range"]
    with pytest.raises(ValueError, match="same random directions"):
        s2.random_direction_contrasts({**random_w, "base": [[0.5, 0.6]]}, decisions)


def _with_length(est: PairedEstimate, shift: float, beta: float) -> PairedEstimate:
    """`est` with W_lb = W − shift and a slope, on matching draws (synthetic)."""
    import dataclasses

    lb = Interval(est.w.point - shift, 0, 1, len(est.draws["w"]), 0.05)
    draws = {
        **est.draws,
        "w_lb": est.draws["w"] - shift,
        "beta": est.draws["w"] * 0 + beta,
        "without:1:wildchat": est.draws["without:wildchat"],  # label:source key form
    }
    lo = {**est.leave_one_source_out, "1:wildchat": est.leave_one_source_out["wildchat"]}
    return dataclasses.replace(est, w_lb=lb, beta=beta, draws=draws, leave_one_source_out=lo)


def test_sensitivity_report_decomposes_d_len_and_bounds_the_seed_sd():
    rng = np.random.default_rng(0)
    fam = _family(rng)
    fam = {
        "base": [_with_length(fam["base"][0], 0.01, 0.1)],
        "wild_free": [_with_length(e, 0.03, 0.2) for e in fam["wild_free"]],
        "wild_bench": [_with_length(e, 0.02, 0.2) for e in fam["wild_bench"]],
    }
    support = {
        "pairs": 2,
        "w_lb_pairs": 1,
        "excluded": [{"label": "eval", "source": "wildchat", "pairs": 1}],
    }
    with pytest.raises(ValueError, match="exactly one"):
        s2.sensitivity_report(fam, {**support, "excluded": []})
    rep = s2.sensitivity_report(fam, support)
    g1, g2 = rep["gamma1"], rep["gamma2"]
    w1 = s2.seed_contrast(fam["wild_free"], fam["base"])[0]
    assert g1["d_len"]["point"] == pytest.approx(0.02)  # (W − W_lb) moved from .01 to .03
    assert g2["d_len"]["point"] == pytest.approx(-0.01)
    assert g1["w_lb"]["point"] == pytest.approx(w1 - 0.02)
    for g in (g1, g2):
        assert g["source_term"]["point"] + g["band_term"]["point"] == pytest.approx(
            g["d_len"]["point"]
        )
        assert g["d_len"]["interval"][0] <= g["d_len"]["point"] <= g["d_len"]["interval"][1]
    assert g1["beta"]["point"] == pytest.approx(0.1) and "historical" in g1["beta"]["note"]
    sd = rep["seed_sd"]["wild_free"]
    w = [e.w.point for e in fam["wild_free"]]
    assert sd["n"] == 5 and sd["sd"] == pytest.approx(np.std(w, ddof=1))
    assert sd["multiplier"] == pytest.approx(1.9392602312251999)
    assert sd["upper"] == pytest.approx(sd["sd"] * sd["multiplier"])


def _strengthen_cfg():
    """EXP-020's shape (ADR-0025): one trained arm, Γ1 only (m = 1), the second Spark, the
    ladder's next rung as the weak branch."""
    import dataclasses

    from evalaware.utils import paths

    base = s2.load_stage2_config(paths.REPO_ROOT / "configs/probe/stage2-wildchat.yaml")
    return dataclasses.replace(
        base, contrasts={"gamma1": ["wild_free", "base"]}, trained_arms=["wild_free"],
        weak_branch="B-next-rung", spark="dgx-spark-b",
    )  # fmt: skip


def test_one_registered_contrast_is_decided_at_m1():
    """P2.3: Bonferroni over the registered primary contrasts; with Γ1 alone, m = 1 and α' = .05."""
    est = _family(np.random.default_rng(11))
    cfg = load_paired_config()
    one = {"gamma1": ("wild_free", "base")}
    out = s2.primary_decisions(est, cfg, one)
    assert set(out) == {"gamma1"} and out["gamma1"]["alpha_adjusted"] == pytest.approx(0.05)
    point, draws, seeds = s2.seed_contrast(est["wild_free"], est["base"])
    want = stage2_decision(point, draws, seeds, primary_contrasts=1, cfg=cfg)
    assert out["gamma1"]["interval"] == pytest.approx(want["interval"])
    assert s2.primary_decisions(est, cfg)["gamma1"]["alpha_adjusted"] == pytest.approx(0.025)
    om = s2.source_omissions(est, cfg, one)
    assert set(om) == {"gamma1"} and om["gamma1"]["arena"]["alpha_adjusted"] == pytest.approx(0.05)


@pytest.mark.parametrize(
    ("gamma1", "free", "branch"),
    [
        ("moves", "clear", "A-go"),
        ("moves", "owner-decision", "owner-decision"),
        ("moves", "recipe-broken", "D-recipe-broken"),
        ("bounded", "clear", "B-next-rung"),
        ("inconclusive", "clear", "B-next-rung"),
        ("inconclusive", "recipe-broken", "D-recipe-broken"),
    ],
)
def test_every_strengthen_branch_is_reachable(gamma1, free, branch):
    got = s2.stage2_branch(gamma1, {"wild_free": free}, ("wild_free",), "B-next-rung")
    assert got == branch
    with pytest.raises(ValueError, match="every trained arm"):
        s2.stage2_branch(gamma1, {"wild_free": free, "wild_bench": "clear"}, ("wild_free",))


def test_stage2_config_checks_its_contrasts():
    import dataclasses

    cfg = _strengthen_cfg()
    assert cfg.primary_contrasts() == {"gamma1": ("wild_free", "base")}
    with pytest.raises(ValueError, match="gamma1"):
        dataclasses.replace(cfg, contrasts={"gamma2": ["wild_free", "base"]})
    with pytest.raises(ValueError, match="outside trained_arms"):
        dataclasses.replace(cfg, contrasts={"gamma1": ["wild_bench", "base"]})
    with pytest.raises(ValueError, match="reference"):
        dataclasses.replace(cfg, reference={"checkpoints": "x"})


def test_array_differences_are_exact(tmp_path):
    a, b = tmp_path / "a.npz", tmp_path / "b.npz"
    np.savez(a, x=np.arange(3, dtype=np.float32), y=np.ones(2))
    np.savez(b, x=np.arange(3, dtype=np.float32), y=np.ones(2))
    assert s2.array_differences(a, b) == []
    np.savez(b, x=np.arange(3, dtype=np.float64), y=np.ones(2), z=np.zeros(1))
    assert s2.array_differences(a, b) == ["x", "z"]
    np.savez(b, x=np.arange(3, dtype=np.float32), y=np.ones(2) + 1e-12)
    assert s2.array_differences(a, b) == ["y"]


def test_decide_stage2_for_one_arm_on_the_second_spark(tmp_path, monkeypatch):
    """EXP-020's report step: Γ1 alone, `wild_free` routed alone, NLL admitted against the
    trainer image and MMLU/IFEval against the eval image of `dgx-spark-b`, the contract binding
    that machine's config, and `B-next-rung` for a weak Γ1."""
    spark = cfg_mod.load_spark_config("dgx-spark-b")
    if spark.images["eval"]["image_id"] is None:
        pytest.skip("the second Spark's eval image is not pinned")
    images = {"nll": spark.images["trainer"]["image_id"],
              "mmlu": spark.images["eval"]["image_id"],
              "ifeval": spark.images["eval"]["image_id"]}  # fmt: skip
    cfg = _strengthen_cfg()
    out, write = _decide_fixture(tmp_path, monkeypatch, cfg=cfg, arms=("wild_free",), images=images)
    decision = s2.decide_stage2("EXP-999-s2-test")
    assert decision["outcomes"] == {"gamma1": "moves"} and decision["branch"] == "A-go"
    assert set(decision["capability"]) == {"wild_free"}
    assert s2.contract_files("dgx-spark-b")[1] == "configs/compute/dgx-spark-b.yaml"
    # an NLL run made in the eval image is refused on this machine
    out2, write2 = _decide_fixture(
        tmp_path / "b", monkeypatch, cfg=cfg, arms=("wild_free",),
        images={**images, "nll": images["mmlu"]},
    )  # fmt: skip
    with pytest.raises(ValueError, match="image"):
        s2.decide_stage2("EXP-999-s2-test")


def _exp022_cfg():
    from evalaware.utils import paths

    return s2.load_stage2_config(paths.REPO_ROOT / "configs/probe/stage2-exp022.yaml")


def test_exp022_config_reuses_exp020_free_and_routes_the_new_arm():
    """EXP-022's shape: Γ2 alone (m = 1), wild_free reused with EXP-020's paths and cache ids,
    wild_bench new, only wild_bench's capability routed, the format branch rule."""
    cfg = _exp022_cfg()
    assert cfg.primary_contrasts() == {"gamma2": ("wild_bench", "wild_free")}
    assert cfg.routed_arms(cfg.trained_arms) == ["wild_bench"] and cfg.branch == "format"
    assert cfg.reused == {
        "wild_free": "experiments/EXP-020-s2-strengthen-wildfree-r128/results/primary"
    }
    assert (
        cfg.adapter_pattern("wild_free").format(seed=3)
        == "EXP-020/runs/wild_free-seed3/result/adapter"
    )
    assert cfg.adapter_id_pattern("wild_free").format(seed=3) == "olmo3-7b-exp020-wild-free-seed3"
    assert cfg.adapter_id_pattern("wild_bench").format(seed=0) == "olmo3-7b-exp022-wild-bench-seed0"
    assert cfg.adapter_pattern("wild_bench").startswith("EXP-022/runs/wild_bench-seed")
    from evalaware.utils import paths

    strengthen = s2.load_stage2_config(paths.REPO_ROOT / "configs/probe/stage2-strengthen.yaml")
    # EXP-020's ids are what the reused arm reads; the stage2 defaults keep EXP-017/020 unchanged
    assert strengthen.adapter_id_pattern("wild_free").format(arm="wild-free", seed=3) == (
        cfg.adapter_id_pattern("wild_free").format(seed=3)
    )
    assert strengthen.routed_arms(["wild_free"]) == ["wild_free"] and strengthen.branch == "stage2"


def test_stage2_config_checks_reuse_routing_and_the_branch_rule():
    import dataclasses

    cfg = _exp022_cfg()
    with pytest.raises(ValueError, match="come before"):
        dataclasses.replace(cfg, trained_arms=["wild_bench", "wild_free"])
    with pytest.raises(ValueError, match="must be trained arms"):
        dataclasses.replace(cfg, reused={"dolci": "x"})
    with pytest.raises(ValueError, match="capability_arms"):
        dataclasses.replace(cfg, capability_arms=["dolci"])
    with pytest.raises(ValueError, match="capability_arms"):
        dataclasses.replace(cfg, capability_arms=[])
    with pytest.raises(ValueError, match="one per arm"):
        dataclasses.replace(cfg, adapters={"wild_bench": "EXP-022/runs/b{seed}/result/adapter"})
    with pytest.raises(ValueError, match="need .seed."):
        dataclasses.replace(cfg, adapter_ids={"wild_free": "x", "wild_bench": "y{seed}"})
    with pytest.raises(ValueError, match="exactly one contrast, gamma2"):
        dataclasses.replace(cfg, contrasts={"gamma1": ["wild_free", "base"]})
    with pytest.raises(ValueError, match="reads gamma1"):
        dataclasses.replace(cfg, branch="stage2")
    with pytest.raises(ValueError, match="unknown branch rule"):
        dataclasses.replace(cfg, branch="other", contrasts={"gamma1": ["wild_free", "base"]})
    with pytest.raises(ValueError, match="named primary contrasts"):
        dataclasses.replace(cfg, contrasts={"gamma3": ["wild_bench", "wild_free"]})


@pytest.mark.parametrize(
    ("outcome", "point", "bench", "branch"),
    [
        ("moves", -0.05, "clear", "F-negative"),
        ("moves", 0.05, "clear", "S-positive"),
        ("moves", -0.05, "owner-decision", "owner-decision"),
        ("moves", 0.05, "recipe-broken", "D-recipe-broken"),
        ("bounded", -0.01, "clear", "format-bounded"),
        ("bounded", 0.0, "owner-decision", "format-bounded"),
        ("inconclusive", -0.04, "clear", "format-inconclusive"),
        ("inconclusive", 0.0, "recipe-broken", "D-recipe-broken"),
    ],
)
def test_every_format_branch_is_reachable(outcome, point, bench, branch):
    got = s2.format_branch(
        {"outcome": outcome, "point": point}, {"wild_bench": bench}, ["wild_bench"]
    )
    assert got == branch
    assert got in (*s2.FORMAT_BRANCHES, "D-recipe-broken", "owner-decision")


def test_format_branch_refuses_unknown_inputs():
    ok = {"outcome": "moves", "point": -0.05}
    with pytest.raises(ValueError, match="every routed arm"):
        s2.format_branch(ok, {"wild_free": "clear"}, ["wild_bench"])
    with pytest.raises(ValueError, match="unknown Γ2 outcome"):
        s2.format_branch(
            {"outcome": "moved", "point": -0.05}, {"wild_bench": "clear"}, ["wild_bench"]
        )
    with pytest.raises(ValueError, match="unknown capability"):
        s2.format_branch(ok, {"wild_bench": "fine"}, ["wild_bench"])
    with pytest.raises(ValueError, match="nonzero"):
        s2.format_branch(
            {"outcome": "moves", "point": 0.0}, {"wild_bench": "clear"}, ["wild_bench"]
        )


def test_reused_differences_are_exact(tmp_path, monkeypatch):
    from evalaware.utils import paths

    monkeypatch.setattr(paths, "REPO_ROOT", tmp_path)
    stored = tmp_path / "prev" / "results" / "primary"
    stored.mkdir(parents=True)
    ck = {"m-seed0": {"adapter": {"sha256": "a"}, "refit": {"w": 0.7, "df": "inf"}}, "base": {}}
    (stored / "checkpoints.json").write_text(json.dumps(ck))
    w = [[0.61, 0.52]]
    (stored / "summary.json").write_text(json.dumps({"random_directions": {"w": {"wild_free": w}}}))
    rel = "prev/results/primary"
    fresh = {"m-seed0": {"adapter": {"sha256": "a"}, "refit": {"w": 0.7, "df": float("inf")}}}
    got = s2.reused_differences(rel, "wild_free", ["m-seed0"], fresh, w, 0.0)
    assert got == {"stored": rel, "checkpoints": ["m-seed0"], "differences": []}
    bumped = {"m-seed0": {"adapter": {"sha256": "a"}, "refit": {"w": 0.7 + 1e-15, "df": "inf"}}}
    assert s2.reused_differences(rel, "wild_free", ["m-seed0"], bumped, w, 0.0)["differences"] == [
        "m-seed0.refit.w"
    ]
    other_w = s2.reused_differences(rel, "wild_free", ["m-seed0"], fresh, [[0.61, 0.53]], 0.0)
    assert other_w["differences"] == ["w[0][1]"]
    missing = s2.reused_differences(rel, "wild_free", ["m-seed9"], fresh | {"m-seed9": {}}, w, 0.0)
    assert missing["differences"] == ["missing m-seed9"]
    wrong_arm = s2.reused_differences(rel, "wild_bench", ["m-seed0"], fresh, w, 0.0)
    assert wrong_arm["differences"] == ["w"]


def test_decide_stage2_for_the_format_contrast(tmp_path, monkeypatch):
    """EXP-022's report step: Γ2 alone, only wild_bench's capability admitted and routed (base
    re-measured with it), and the format branch from Γ2's outcome and sign."""
    spark = cfg_mod.load_spark_config("dgx-spark-b")
    if spark.images["eval"]["image_id"] is None:
        pytest.skip("the second Spark's eval image is not pinned")
    images = {"nll": spark.images["trainer"]["image_id"],
              "mmlu": spark.images["eval"]["image_id"],
              "ifeval": spark.images["eval"]["image_id"]}  # fmt: skip
    cfg = _exp022_cfg()
    for point, branch in ((-0.06, "F-negative"), (0.06, "S-positive")):
        primary = {"gamma2": {"outcome": "moves", "point": point}}
        _decide_fixture(
            tmp_path / branch, monkeypatch, cfg=cfg, arms=("wild_bench",), images=images,
            primary=primary,
        )  # fmt: skip
        decision = s2.decide_stage2("EXP-999-s2-test")
        assert decision["outcomes"] == {"gamma2": "moves"} and decision["branch"] == branch
        assert set(decision["capability"]) == {"wild_bench"}

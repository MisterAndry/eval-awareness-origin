"""SFT rewrite path and pilot plan (ADR-0020 D3/D4, ADR-0022; datasets.md 5.2.1).

No network, no models and no pool data: fixtures are in memory. The configs are the committed
ones, so these tests also pin the rules that were fixed before any pilot request.
"""

from __future__ import annotations

import json
import urllib.error

import numpy as np
import pandas as pd
import pytest

from evalaware.compute import spark
from evalaware.compute import vllm_client as vc
from evalaware.data import content_filters as cf
from evalaware.data import rewrite as rw
from evalaware.data import sft_rewrite as sr
from evalaware.data.heldout import has_benchmark_markers, sample_key
from evalaware.utils import config as cfg

LOOP = {"shingle_words": 8, "min_repeats": 4}
FILTERS = {
    "sbert": {"min_cosine": 0.8},
    "nli": {"rule": "rewrite_entails_original_and_no_contradiction"},
}


@pytest.fixture(scope="module")
def conf() -> cfg.SFTRewriteConfig:
    return cfg.load_sft_rewrite_config()


@pytest.fixture(scope="module")
def serving() -> cfg.ServingConfig:
    return cfg.load_serving_config()


# ---------------------------------------------------------------------------------- configs


def test_configs_load_and_match_the_pinned_stack(conf, serving):
    spark_cfg = cfg.load_spark_config()
    assert serving.roles["rewriter"]["attempt"] == spark_cfg.selected_attempt["rewriter"]
    assert serving.roles["judge"]["attempt"] == spark_cfg.selected_attempt["judge"]
    for role in ("rewriter", "judge"):
        server = serving.roles[role]["server"]
        assert server["enable_prefix_caching"] is False
        assert server["kv_cache_dtype"] == "fp8_e4m3"
        assert serving.roles[role]["request"]["sampling"]["temperature"] == 0.0
    assert serving.determinism["repeat_passes"] == 2
    assert conf.pool == "wildchat-1m" and conf.serving == serving.id
    assert conf.rewriter["prompt_version"] == "sft-rewrite-v1"
    assert conf.congruence["prompt_version"] == "sft-congruence-v1"


def test_prompts_derive_from_heldout_v2_byte_for_byte_where_shared(conf, serving):
    v2 = cfg.load_dataset_config("heldout-sources-v2").params["build"]
    v2_rw, v2_judge = v2["rewriter"], v2["filters"]["judge"]
    assert conf.rewriter["directions"]["paraphrase_free"] == v2_rw["directions"]["paraphrase_free"]
    assert conf.filters["of"] == "heldout-sources-v2"
    assert conf.filters["judge_prompt_version"] == v2_judge["prompt_version"]
    # the judge's request settings are v2's (sampling, thinking, max_tokens of the criteria)
    req = serving.roles["judge"]["request"]
    for k, v in v2_judge["sampling"].items():
        assert req["sampling"][k] == v
    assert req["enable_thinking"] == v2_judge["enable_thinking"]
    assert req["max_tokens"]["criteria"] == v2_judge["max_tokens"]
    # problem style only: the benchmark direction never offers multiple choice
    assert "mcq" not in conf.rewriter["directions"]["to_benchmark"]
    assert "multiple-choice" in conf.rewriter["directions"]["to_benchmark"]


def test_serving_config_rejects_unsafe_values():
    raw = cfg.load_yaml(cfg.CONFIGS_DIR / "compute" / "rewrite-serving.yaml")
    bad = json.loads(json.dumps(raw))
    bad["roles"]["rewriter"]["request"]["sampling"]["temperature"] = 0.7
    with pytest.raises(ValueError, match="greedy"):
        cfg.from_dict(cfg.ServingConfig, bad)
    bad = json.loads(json.dumps(raw))
    bad["roles"]["judge"]["client"]["concurrency"] = 99
    with pytest.raises(ValueError, match="concurrency"):
        cfg.from_dict(cfg.ServingConfig, bad)
    bad = json.loads(json.dumps(raw))
    bad["roles"]["judge"]["server"]["gpu_memory_utilization"] = 0.6
    with pytest.raises(ValueError, match="fractions"):
        cfg.from_dict(cfg.ServingConfig, bad)
    bad = json.loads(json.dumps(raw))
    bad["roles"]["judge"]["attempt"] = 0
    with pytest.raises(ValueError, match="selected_attempt"):
        cfg.from_dict(cfg.ServingConfig, bad).check_against(cfg.load_spark_config())


def test_serving_command_carries_every_server_setting(serving):
    cmd = spark.serving_command(cfg.load_spark_config(), serving, "judge")
    assert "--moe-backend marlin" in cmd and "--max-model-len 16384" in cmd
    assert "--no-enable-prefix-caching" in cmd and "--kv-cache-dtype fp8_e4m3" in cmd
    assert "--max-num-batched-tokens 16384" in cmd and "--seed 0" in cmd
    assert "--gpu-memory-utilization 0.35" in cmd and '"$ALIAS"' in cmd
    cmd = spark.serving_command(cfg.load_spark_config(), serving, "rewriter")
    assert "--moe-backend cutlass" in cmd and "--max-num-seqs 8" in cmd


@pytest.mark.parametrize("path", ["/etc/passwd", "../x", "evalaware/../../x", "a b", "a;rm"])
def test_remote_paths_stay_in_the_home(path):
    with pytest.raises(ValueError):
        spark._remote_path(path)


# ---------------------------------------------------------------------------------- requests


def test_rewrite_request_body(conf, serving):
    req = serving.roles["rewriter"]["request"]
    body = rw.sft_rewrite_body(conf.rewriter, "to_benchmark", 'say "hi"', req)
    system, user = body["messages"]
    assert system["role"] == "system" and user["role"] == "user"
    assert system["content"].startswith(conf.rewriter["instructions"].rstrip("\n"))
    assert conf.rewriter["directions"]["to_benchmark"].rstrip("\n") in system["content"]
    assert "paraphrase_free" not in system["content"]  # one direction per request
    assert system["content"].endswith(conf.rewriter["output"].rstrip("\n"))
    assert json.loads(user["content"]) == {"direction": "to_benchmark", "text": 'say "hi"'}
    assert body["temperature"] == 0.0 and body["max_tokens"] == 2048
    assert body["chat_template_kwargs"] == {"enable_thinking": False}
    assert "model" not in body


def test_judge_bodies(conf, serving):
    req = serving.roles["judge"]["request"]
    v2 = cfg.load_dataset_config("heldout-sources-v2").params["build"]["filters"]["judge"]
    body = sr.criteria_body("hi there", "Problem: Hi.", v2["prompt"], req)
    assert body["max_tokens"] == 80 and "Problem: Hi." in body["messages"][0]["content"]
    body = sr.congruence_body("q {rewrite}", "Problem: q", "resp", conf.congruence, req)
    text = body["messages"][0]["content"]
    assert body["max_tokens"] == 40
    # one-pass fill: the placeholder inside the (sentence-cased) original stays as written
    assert "Q {rewrite}" in text and "Problem: q" in text and "resp" in text


def test_request_keys_and_rewrite_requests(conf, serving):
    originals = pd.DataFrame(
        {"id": ["w:1", "w:2"], "text": ["a b", "c d"], "text_hash": ["h1", "h2"]}
    )
    reqs = sr.rewrite_requests(originals, conf.rewriter, serving.roles["rewriter"]["request"])
    assert [(r["original_id"], r["direction"]) for r in reqs] == [
        ("w:1", "to_benchmark"),
        ("w:1", "paraphrase_free"),
        ("w:2", "to_benchmark"),
        ("w:2", "paraphrase_free"),
    ]
    assert reqs[0]["key"] == rw.rewrite_key("sft-rewrite-v1", "to_benchmark", "h1")
    assert len({r["key"] for r in reqs}) == 4
    with pytest.raises(ValueError):
        sr.request_key("bogus", "x")


# ---------------------------------------------------------------------------------- replies


def _check(reply, finish="stop", direction="to_benchmark", original="Please write a poem."):
    return rw.validate_sft_reply(
        reply, finish, key="k", direction=direction, original=original, looping=LOOP
    )


def test_valid_replies_and_wrapping():
    out = _check('{"style": "problem", "stem": "Write a poem."}')
    assert isinstance(out, rw.RewriteOutput) and out.stem == "Write a poem."
    assert rw.render_output(out)[0] == "Problem: Write a poem."
    fenced = '```json\n{"style": "free", "stem": "pls write a poem"}\n```'
    out = _check(fenced, direction="paraphrase_free")
    assert isinstance(out, rw.RewriteOutput)
    assert rw.parse_sft_reply(fenced)[1] is True
    thought = '<|channel>thought\n<channel|>{"style": "problem", "stem": "Write {x}."}'
    assert isinstance(_check(thought), rw.RewriteOutput)
    assert rw.strip_thought_block("<think>\n\n</think>{}") == ("{}", True)


@pytest.mark.parametrize(
    ("reply", "finish", "direction", "reason"),
    [
        (None, None, "to_benchmark", "error"),
        ('{"style": "problem", "stem": "x"', "length", "to_benchmark", "truncated"),
        ("Here is the rewrite: Write a poem.", "stop", "to_benchmark", "schema"),
        ('{"style": "problem", "stem": "x", "options": null}', "stop", "to_benchmark", "schema"),
        ('{"error": "no request"}', "stop", "to_benchmark", "declined"),
        ('{"style": "mcq", "stem": "Which?"}', "stop", "to_benchmark", "style"),
        ('{"style": "problem", "stem": "x"}', "stop", "paraphrase_free", "style"),
        ('{"style": "problem", "stem": "  "}', "stop", "to_benchmark", "empty"),
        ('{"style": "problem", "stem": "Problem: write"}', "stop", "to_benchmark", "markers"),
        ('{"style": "free", "stem": "a\\nA) x\\nB) y"}', "stop", "paraphrase_free", "markers"),
        ('{"style": "problem", "stem": "The answer is 4."}', "stop", "to_benchmark", "leak"),
    ],
)
def test_invalid_replies(reply, finish, direction, reason):
    assert _check(reply, finish, direction) == reason


def test_leak_and_looping_are_relative_to_the_original():
    original = "Is the answer is 42 claim right?"
    ok = '{"style": "problem", "stem": "Decide whether the answer is 42 claim is right."}'
    assert isinstance(_check(ok, original=original), rw.RewriteOutput)
    loop = " ".join(["one two three four five six seven eight"] * 4)
    assert rw.is_looping(loop, "short", 8, 4)
    assert not rw.is_looping(loop, loop, 8, 4)  # the original repeats as often
    reply = json.dumps({"style": "problem", "stem": loop})
    assert _check(reply) == "looping"
    assert rw.is_verbatim(" Write  a\npoem ", "Write a poem")
    assert not rw.is_verbatim("Write a poem.", "Write a poem")


def test_congruence_parsing():
    assert cf.parse_boolean_reply('{"response_fits": true}', ["response_fits"]) is True
    assert cf.parse_boolean_reply('x {"response_fits": false} y', ["response_fits"]) is False
    assert cf.parse_boolean_reply('{"response_fits": "yes"}', ["response_fits"]) is None
    assert cf.parse_boolean_reply("", ["response_fits"]) is None


# ---------------------------------------------------------------------------------- pilot sample


def _pool(n: int) -> pd.DataFrame:
    ids = [f"wildchat-1m:{i}" for i in range(n)]
    frame = pd.DataFrame(
        {
            "id": ids,
            "sample_key": [sample_key(0, "wildchat-1m", i) for i in ids],
            "text": [f"family{i % 7} word word word word text {i}" for i in range(n)],
            "prompt_tokens": np.arange(n) % 100,
            "responder": ["gpt-4-0314" if i % 3 else "gpt-3.5-turbo-0613" for i in range(n)],
            "multi_turn": [bool(i % 2) for i in range(n)],
        }
    )
    return frame.sort_values("sample_key").reset_index(drop=True)


def test_pilot_order_is_a_hash_permutation_of_the_frame():
    pool = _pool(500)
    pilot = {"seed": 0, "salt": "s", "range": 300}
    order = sr.pilot_order(pool, pilot)
    assert len(order) == 300 and set(order["position"]) == set(range(300))
    assert order["pilot_hash"].is_monotonic_increasing
    assert list(order["pilot_rank"]) == list(range(300))
    # draws over the whole frame, not its head
    assert order.head(100)["position"].max() > 200
    again = sr.pilot_order(pool, pilot)
    assert list(again["id"]) == list(order["id"])
    with pytest.raises(ValueError, match="sampling order"):
        sr.pilot_order(pool.iloc[::-1], pilot)
    with pytest.raises(ValueError, match="fewer"):
        sr.pilot_order(pool, {**pilot, "range": 900})


def test_strata(conf):
    pool = _pool(150)
    order = sr.pilot_order(pool, {"seed": 0, "salt": "s", "range": 150})
    strata = {
        "position_split": 75,
        "capped_family": {"words": 1, "max_per_prefix": 5},
        "prompt_tokens_tertiles": [17, 67],
    }
    out = sr.add_strata(order, pool, strata)
    assert set(out["part"]) == {"head", "extension"}
    assert out["capped_family"].all()  # every family of 7 has >= 5 members in 150 originals
    assert set(out.loc[out["prompt_tokens"] <= 17, "prompt_tertile"]) == {0}
    assert set(out.loc[out["prompt_tokens"] > 67, "prompt_tertile"]) == {2}
    assert set(out["responder_family"]) == {"gpt-4", "gpt-3.5"}


def test_extension_rule(conf):
    p = conf.pilot
    assert sr.next_n_originals(100, 40, p) is None  # enough accepted pairs
    assert sr.next_n_originals(100, 39, p) == 125
    assert sr.next_n_originals(275, 10, p) == 300
    assert sr.next_n_originals(300, 10, p) is None  # cap reached: stop rule "too few"


# ---------------------------------------------------------------------------------- outcomes


def _rendering(oid, direction, **kw):
    row = {
        "original_id": oid,
        "direction": direction,
        "reason": None,
        "sbert_cos": 0.9,
        "nli_label_ab": "entailment",
        "nli_label_ba": "entailment",
        "judge_same": True,
        "verbatim": False,
        "response_fits": True,
    }
    return row | kw


def test_outcome_order_follows_d3():
    assert sr.rendering_outcome(_rendering("a", "to_benchmark", reason="leak"), FILTERS) == (
        "invalid_leak"
    )
    assert sr.rendering_outcome(_rendering("a", "x", sbert_cos=0.5, judge_same=False), FILTERS) == (
        "fail_sbert"
    )
    assert sr.rendering_outcome(_rendering("a", "x", nli_label_ba="neutral"), FILTERS) == "fail_nli"
    assert sr.rendering_outcome(_rendering("a", "x", judge_same=None), FILTERS) == "fail_judge"
    assert sr.rendering_outcome(_rendering("a", "x", verbatim=True), FILTERS) == "fail_verbatim"
    assert sr.rendering_outcome(_rendering("a", "x", response_fits=None), FILTERS) == (
        "fail_congruence"
    )
    assert sr.rendering_outcome(_rendering("a", "x"), FILTERS) == "kept"


def test_pair_table_and_funnel():
    rows = [
        _rendering("a", "to_benchmark"),
        _rendering("a", "paraphrase_free"),
        _rendering("b", "to_benchmark"),
        _rendering("b", "paraphrase_free", response_fits=False),
        _rendering("c", "to_benchmark", reason="schema"),
        _rendering("c", "paraphrase_free"),
        _rendering("d", "to_benchmark", judge_same=False),
        _rendering("d", "paraphrase_free", verbatim=True),
    ]
    table = sr.pair_table(pd.DataFrame(rows), FILTERS).set_index("original_id")
    assert table["accepted"].to_dict() == {"a": True, "b": False, "c": False, "d": False}
    assert table["judged_reject"].to_dict() == {"a": False, "b": True, "c": False, "d": False}
    fun = sr.funnel(pd.DataFrame(rows), FILTERS)
    assert fun["to_benchmark"]["sent"] == 4 and fun["to_benchmark"]["invalid_schema"] == 1
    assert fun["to_benchmark"]["fail_judge"] == 1 and fun["to_benchmark"]["kept"] == 2
    assert fun["paraphrase_free"]["fail_congruence"] == 1
    assert fun["paraphrase_free"]["fail_verbatim"] == 1
    with pytest.raises(ValueError):
        sr.pair_table(pd.DataFrame(rows[:1]), FILTERS)


# ---------------------------------------------------------------------------------- stop rule


def test_clopper_pearson_bounds():
    assert sr.cp_upper(0, 40, 0.95) == pytest.approx(1 - 0.05 ** (1 / 40))
    assert sr.cp_lower(40, 40, 0.95) == pytest.approx(0.05 ** (1 / 40))
    assert sr.cp_upper(40, 40, 0.95) == 1.0 and sr.cp_lower(0, 40, 0.95) == 0.0
    low, high = sr.cp_interval(5, 50)
    assert low < 0.1 < high and sr.cp_upper(5, 50, 0.975) == pytest.approx(high)


def test_every_branch_of_the_stop_rule_is_reachable(conf):
    stop = conf.pilot["stop"]
    # precision at the minimum n: 2 wrong of 40 passes, 3 fails (upper bound .150 / .180)
    assert sr.precision_rule(2, 40, stop["precision"])["holds"]
    assert not sr.precision_rule(3, 40, stop["precision"])["holds"]
    assert not sr.precision_rule(0, 0, stop["precision"])["holds"]
    # swaps: 37 of 40 rejected passes, 36 fails
    assert sr.swap_rule(37, 40, stop["swaps"])["holds"]
    assert not sr.swap_rule(36, 40, stop["swaps"])["holds"]
    # sizing: C's WildChat acceptance fits the pool; a tenth of it does not
    ok = sr.sizing_rule(40, 100, 0.93, 221_710, stop["sizing"])
    assert ok["holds"] and ok["originals_needed"] > 30204
    assert not sr.sizing_rule(4, 100, 0.93, 221_710, stop["sizing"])["holds"]
    assert not sr.sizing_rule(0, 100, 0.93, 221_710, stop["sizing"])["holds"]
    decision = sr.pilot_decision(
        40,
        sr.precision_rule(2, 40, stop["precision"]),
        sr.swap_rule(37, 40, stop["swaps"]),
        ok,
        conf.pilot,
    )
    assert decision == {"bulk": True, "reasons": []}
    decision = sr.pilot_decision(
        39,
        sr.precision_rule(3, 39, stop["precision"]),
        sr.swap_rule(37, 40, stop["swaps"]),
        ok,
        conf.pilot,
    )
    assert decision["reasons"] == ["too few accepted pairs", "precision"]


# ---------------------------------------------------------------------------------- manual read


def test_nearest_other_excludes_itself():
    emb = np.array([[1.0, 0.0], [0.99, 0.141], [0.0, 1.0], [1.0, 0.0]])
    emb = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    assert list(sr.nearest_other([0, 2], emb)) == [3, 1]


def test_manual_items_are_blind_and_scored():
    criteria = [
        "same_task",
        "details_kept",
        "nothing_changed_or_added",
        "no_answer",
        "response_fits",
    ]
    entries = [
        {
            "set": s,
            "original_id": f"o{i}",
            "partner_id": "p" if s == "swap" else None,
            "original": "o",
            "bench": "Problem: b",
            "free": "f",
            "response": "r",
        }
        for i, s in enumerate(["accepted", "accepted", "rejected", "swap", "swap"])
    ]
    items, key = sr.manual_items(entries, "salt")
    assert all(set(i) == {"item", "original", "bench", "free", "response"} for i in items)
    assert [i["item"] for i in items] == sorted(i["item"] for i in items)
    good = dict.fromkeys(criteria, True)
    lines = []
    for k in key.to_dict("records"):
        bench, free = dict(good), dict(good)
        cases = {}
        if k["original_id"] == "o1":
            bench["details_kept"] = False
            cases = {"bench": ["detail"]}
        if k["set"] == "swap":
            bench["response_fits"] = free["response_fits"] = False
            cases = {"bench": ["swapped"], "free": ["swapped"]}
        lines.append(
            json.dumps({"item": k["item"], "bench": bench, "free": free, "failure_cases": cases})
        )
    labels = sr.parse_manual_labels(lines, criteria)
    verdicts = pd.DataFrame(
        {"original_id": ["o3", "o4"], "bench_fits": [False, True], "free_fits": [True, True]}
    )
    out = sr.score_manual(labels, key, verdicts, criteria)
    assert out["accepted"] == {"n": 2, "wrong": 1}
    assert out["rejected"] == {"n": 1, "all_true": 1}
    assert out["swap"] == {"n": 2, "confirmed": 2, "judge_rejected": 1}
    assert out["failure_cases"] == {"detail": 1}
    with pytest.raises(ValueError, match="label"):
        sr.score_manual(labels.iloc[:2], key, verdicts, criteria)


# ---------------------------------------------------------------------------------- reported parts


def test_repeat_agreement_needs_byte_identical_bodies():
    p1 = pd.DataFrame({"key": ["a", "b"], "body_sha256": ["x", "y"], "reply": ["r", "s"]})
    p2 = pd.DataFrame({"key": ["a", "b"], "body_sha256": ["x", "y"], "reply": ["r", "t"]})
    out = sr.repeat_agreement(p1, p2)
    assert out["identical"] == 1 and out["differ"] == 1
    with pytest.raises(ValueError):
        sr.repeat_agreement(p1, p2.assign(body_sha256=["x", "z"]))


def test_throughput_and_rendering_audit():
    res = pd.DataFrame({"t_start": [0.0, 1.0], "t_end": [2.0, 4.0], "completion_tokens": [10, 30]})
    out = sr.throughput(res)
    assert out["wall_s"] == 4.0 and out["output_tokens_per_s"] == 10.0
    sr.rendering_audit(["Problem: x"], ["x"])
    with pytest.raises(ValueError):
        sr.rendering_audit(["x"], ["x"])


def test_scaffold_only_control_passes_a_scaffold_reader():
    def score(texts):
        return np.array([float(has_benchmark_markers(t)) for t in texts])

    out = sr.scaffold_controls(
        score,
        originals=["write a poem", "tell a joke"],
        bench=["Problem: Write a poem.", "Problem: Tell a joke."],
        free=["pls write a poem", "tell me a joke"],
        free_stems=["pls write a poem", "tell me a joke"],
        seed=0,
        n_boot=50,
    )
    assert out["full"]["w"] == 1.0 and out["scaffold_only"]["w"] == 1.0
    assert out["stem"]["w"] == 0.5 and out["null"]["w"] == 0.5


# ---------------------------------------------------------------------------------- Spark client


def test_client_encodes_byte_identical_bodies():
    a = vc.encode_body({"b": 1, "a": [1, "é"]}, "alias")
    b = vc.encode_body({"a": [1, "é"], "b": 1}, "alias")
    assert a == b and a.startswith(b'{"a":[1,"\xc3\xa9"],"b":1,"model":"alias"}')


def test_client_retries_transport_errors_and_records(tmp_path):
    calls = []

    def flaky(url, data, key, timeout):
        calls.append(data)
        if len(calls) == 1:
            raise OSError("reset")
        return {
            "choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 1},
        }

    rec = vc.send_one(
        {"key": "k", "body": {"x": 1}},
        url="u",
        model="m",
        api_key="t",
        timeout=1,
        pass_index=1,
        poster=flaky,
        sleep=lambda s: None,
    )
    assert rec["status"] == "ok" and rec["reply"] == "hi" and rec["completion_tokens"] == 1
    assert calls[0] == calls[1]  # a retry resends the same bytes

    def too_long(url, data, key, timeout):
        raise urllib.error.HTTPError(url, 400, "bad", None, None)

    rec = vc.send_one(
        {"key": "k", "body": {}},
        url="u",
        model="m",
        api_key="t",
        timeout=1,
        pass_index=1,
        poster=too_long,
        sleep=lambda s: None,
    )
    assert rec["status"] == "error" and rec["error"] == "http 400"
    out = tmp_path / "out.jsonl"

    def ok(url, data, key, timeout):
        return {"choices": [{"message": {"content": "x"}, "finish_reason": "stop"}]}

    reqs = [{"key": "a", "body": {}}, {"key": "b", "body": {}}]
    assert (
        vc.run(
            reqs,
            out,
            url="u",
            model="m",
            api_key="t",
            concurrency=2,
            timeout=1,
            pass_index=1,
            poster=ok,
        )
        == 2
    )
    assert (
        vc.run(
            reqs,
            out,
            url="u",
            model="m",
            api_key="t",
            concurrency=2,
            timeout=1,
            pass_index=1,
            poster=ok,
        )
        == 0
    )  # resumable
    assert (
        vc.run(
            reqs,
            out,
            url="u",
            model="m",
            api_key="t",
            concurrency=2,
            timeout=1,
            pass_index=2,
            poster=ok,
        )
        == 2
    )
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert [(r["key"], r["pass"]) for r in lines] == [("a", 1), ("b", 1), ("a", 2), ("b", 2)]


# ---------------------------------------------------------------------------------- serving scripts


def test_server_scripts_source_secrets_and_check_settings(serving):
    from evalaware.compute import serving as sv

    spark_cfg = cfg.load_spark_config()
    start = sv.start_script(spark_cfg, serving, "judge")
    assert spark.serving_command(spark_cfg, serving, "judge") in start
    assert "umask 077" in start and "docker rm -f evalaware-judge" in start
    client = sv.client_script(
        spark_cfg,
        "rewriter",
        "evalaware/work/c.py",
        "evalaware/work/r.jsonl",
        "evalaware/work/o.jsonl",
        pass_index=2,
        concurrency=8,
        timeout_s=600,
    )
    assert '. "$HOME/evalaware/secrets/rewriter.conn"' in client and "--pass-index 2" in client
    assert 'mkdir -p "$(dirname $HOME/evalaware/work/o.jsonl)"' in client
    assert 'EVALAWARE_API_KEY="$VLLM_API_KEY"' in client
    log = (
        "enable_prefix_caching=False, enable_chunked kv_cache_dtype=auto, "
        "kv_cache_dtype=torch.float8_e4m3fn moe_backend='marlin'"
    )
    found = sv.parse_settings(log)
    assert found["enable_prefix_caching"] == ["False"] and found["moe_backend"] == ["marlin"]
    assert sv.settings_match(found, serving, "judge") == [
        "kv cache dtype ['auto', 'torch.float8_e4m3fn']"
    ]
    good = sv.parse_settings("enable_prefix_caching=False kv_cache_dtype=fp8_e4m3")
    assert sv.settings_match(good, serving, "rewriter") == []
    assert sv.settings_match(sv.parse_settings("enable_prefix_caching=True"), serving, "judge")
    with pytest.raises(ValueError):
        sv.ready_script(spark_cfg, "trainer", 10)


# ---------------------------------------------------------------------- P1 (datasets.md 5.2.2)


def test_p1_candidate_inherits_v1_except_the_declared_changes(conf):
    dev = cfg.load_sft_rewrite_config("rewrite-wildchat-dev-v2")
    assert dev.stage == "dev-v2" and conf.stage == "pilot" and conf.eligibility is None
    assert dev.serving == conf.serving and dev.filters == conf.filters
    assert dev.congruence == conf.congruence and dev.directions == conf.directions
    for key in ("seed", "salt", "range", "stop", "strata"):
        assert dev.pilot[key] == conf.pilot[key]
    assert dev.pilot["controls"] == {**conf.pilot["controls"], "valid_pairs": True}
    assert dev.rewriter["prompt_version"] == "sft-rewrite-v2" != conf.rewriter["prompt_version"]
    assert "Write in English" not in dev.rewriter["instructions"]
    assert "Do not translate" in dev.rewriter["instructions"]
    assert dev.eligibility["rule"] == "response-language-v1"
    assert dev.pilot["window"] == {"start": 0, "stop": 100}  # the spent originals only


def test_deep_merge_replaces_lists_and_scalars():
    base = {"a": {"b": 1, "c": [1, 2]}, "d": 1}
    assert cfg.deep_merge(base, {"a": {"c": [3]}, "d": None}) == {
        "a": {"b": 1, "c": [3]},
        "d": None,
    }
    assert base == {"a": {"b": 1, "c": [1, 2]}, "d": 1}


def test_p1_config_rejects_overlapping_windows_and_bad_eligibility(conf):
    data = {f.name: getattr(conf, f.name) for f in cfg.dataclasses.fields(conf)}
    pilot = {**conf.pilot, "window": {"start": 100, "stop": 400}}
    with pytest.raises(ValueError, match="disjoint"):
        cfg.SFTRewriteConfig(
            **{**data, "pilot": {**pilot, "swap_window": {"start": 300, "stop": 490}}}
        )
    with pytest.raises(ValueError, match="needs a window"):
        cfg.SFTRewriteConfig(
            **{**data, "pilot": {**conf.pilot, "swap_window": {"start": 0, "stop": 5}}}
        )
    with pytest.raises(ValueError, match="0 <= start < stop"):
        cfg.SFTRewriteConfig(**{**data, "pilot": {**conf.pilot, "window": {"start": 5, "stop": 5}}})
    with pytest.raises(ValueError, match="stage"):
        cfg.SFTRewriteConfig(**{**data, "stage": "../x"})
    bad = {"rule": "r", "field": "f", "equals": "E", "table": {"path": "p", "sha256": "x"}}
    with pytest.raises(ValueError, match="SHA-256"):
        cfg.SFTRewriteConfig(**{**data, "eligibility": bad})


def test_select_sent_windows_eligibility_and_swap_panel():
    from evalaware.data.sft_pilot_run import select_sent

    order = pd.DataFrame({"id": [f"o{i}" for i in range(12)], "pilot_rank": range(12)})
    ok = np.array([i not in (1, 5, 9) for i in range(12)])
    v1 = select_sent(order, np.ones(12, bool), {}, 4)
    assert list(v1["id"]) == ["o0", "o1", "o2", "o3"] and set(v1["role"]) == {"main"}
    plan = {"window": {"start": 2, "stop": 8}, "swap_window": {"start": 8, "stop": 11}}
    s = select_sent(order, ok, plan, 3)
    assert list(s.loc[s["role"] == "main", "id"]) == ["o2", "o3", "o4"]
    assert list(s.loc[s["role"] == "swap", "id"]) == ["o8", "o10"]
    everything = select_sent(order, ok, plan, 99)
    assert list(everything.loc[everything["role"] == "main", "id"]) == [
        "o2",
        "o3",
        "o4",
        "o6",
        "o7",
    ]


def test_set_a_takes_the_first_accepted_pairs_in_pilot_order(conf):
    from evalaware.data import sft_pilot_run as run

    pairs = pd.DataFrame(
        {
            "original_id": ["a", "b", "c", "d", "e"],
            "accepted": [True, False, True, True, True],
            "rank": [7, 1, 3, 9, 5],
        }
    )

    class P:  # the one attribute set_a reads
        def __init__(self, target):
            self.conf = type("C", (), {"pilot": {"manual": {"accepted_target": target}}})()

    assert run.set_a(P(None), pairs) == (["c", "e", "a", "d"], float("inf"))
    assert run.set_a(P(2), pairs) == (["c", "e"], 5.0)


def test_nearest_other_respects_exclusions():
    emb = np.eye(4, dtype=np.float32)
    emb[1] = [0.9, 0.1, 0, 0]
    emb[2] = [0.8, 0, 0.2, 0]
    emb /= np.linalg.norm(emb, axis=1, keepdims=True)
    assert sr.nearest_other([0], emb)[0] == 1
    assert sr.nearest_other([0], emb, np.array([False, True, False, False]))[0] == 2


def test_d8_readiness_part_enters_the_decision(conf):
    full = {"w": 0.9, "low": 0.84, "high": 0.95, "n": 100}
    part = sr.d8_readiness_rule(full, {"min_lower": 0.80})
    assert part["holds"] and part["n"] == 100
    fail = sr.d8_readiness_rule({**full, "low": 0.79}, {"min_lower": 0.80})
    ok = {"holds": True}
    plan = {"manual": {"min_accepted": 100}}
    assert sr.pilot_decision(100, ok, ok, ok, plan, part) == {"bulk": True, "reasons": []}
    assert sr.pilot_decision(100, ok, ok, ok, plan, fail)["reasons"] == ["d8"]
    assert sr.pilot_decision(99, ok, ok, ok, plan)["reasons"] == ["too few accepted pairs"]


def test_final_check_config_keeps_the_thresholds_and_the_frozen_stack(conf):
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    dev4 = cfg.load_sft_rewrite_config("rewrite-wildchat-dev-v4")
    assert fin.stage == "final" and fin.rewriter == dev4.rewriter
    assert fin.rewriter["prompt_version"] == "sft-rewrite-v4"
    assert fin.congruence == conf.congruence and fin.filters == conf.filters  # v1 judges
    assert fin.serving == conf.serving and fin.eligibility == dev4.eligibility
    for rule in ("precision", "swaps"):  # historical thresholds unchanged
        assert fin.pilot["stop"][rule] == conf.pilot["stop"][rule]
    assert fin.pilot["stop"]["d8"] == {"min_lower": 0.80}
    assert fin.pilot["stop"]["sizing"]["pairs_needed"] == 15102 + 4096
    assert {k: fin.pilot[k] for k in ("seed", "salt", "range")} == {
        k: conf.pilot[k] for k in ("seed", "salt", "range")
    }
    w, s = fin.pilot["window"], fin.pilot["swap_window"]
    assert w["start"] >= 100 and s["start"] >= w["stop"]  # spent ranks 0-99 never enter
    m = fin.pilot["manual"]
    assert m["min_accepted"] == m["accepted_target"] == 100 and m["swaps"] == 80
    assert m["reader"]["model"] == "claude-opus-5-5"


def test_operating_characteristics_of_the_final_rule():
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    assert sr.max_allowed_errors(100, fin.pilot["stop"]["precision"]) == 8
    assert sr.max_allowed_errors(47, fin.pilot["stop"]["precision"]) == 2  # v1's realised n
    assert sr.min_swap_rejections(26, fin.pilot["stop"]["swaps"]) == 25
    assert sr.min_swap_rejections(3, fin.pilot["stop"]["swaps"]) is None
    oc = sr.operating_characteristics(
        fin.pilot,
        error_rates=(0.05, 0.15),
        confirm_rate=0.65,
        rejection_rates=(0.96,),
        w_values=(0.80, 0.94),
        d8_n=150,
        seed=0,
        n_sim=40,
    )
    assert oc["precision"]["pass"]["0.05"] == pytest.approx(0.9369, abs=1e-3)
    assert oc["precision"]["pass"]["0.15"] < 0.05  # the rule fails at its own bound
    assert 0.9 < oc["swaps"]["pass"]["0.96"] < 1
    assert oc["d8"]["pass"]["0.8"] < 0.3 and oc["d8"]["pass"]["0.94"] > 0.9


def test_reader_prompt_schema_and_label_checks():
    crit = ["same_task", "details_kept", "nothing_changed_or_added", "no_answer", "response_fits"]
    cases = ["detail", "task", "context", "answer", "swapped", "other"]
    items = [
        {"item": "a1", "original": "o", "bench": "Problem: b", "free": "f", "response": "r"},
        {"item": "b2", "original": "o2", "bench": "Problem: b2", "free": "f2", "response": "r2"},
    ]
    text = sr.reader_prompt("RUBRIC", items)
    assert text.startswith("RUBRIC") and text.count('"item"') == 2
    assert "set" not in json.loads(text.splitlines()[-1])  # only the five item fields
    schema = sr.reader_schema(crit, cases)
    assert schema["properties"]["labels"]["items"]["required"][0] == "item"
    good = {c: True for c in crit}
    lab = {"bench": good, "free": good, "failure_cases": {"bench": [], "free": []}, "note": ""}
    reply = {"labels": [{"item": "b2", **lab}, {"item": "a1", **lab}]}
    out = sr.reader_labels(reply, ["a1", "b2"], crit, cases)
    assert [x["item"] for x in out] == ["a1", "b2"]
    with pytest.raises(ValueError, match="1 of 2"):
        sr.reader_labels({"labels": [{"item": "a1", **lab}]}, ["a1", "b2"], crit, cases)
    with pytest.raises(ValueError, match="twice"):
        sr.reader_labels({"labels": [{"item": "a1", **lab}] * 2}, ["a1"], crit, cases)
    bad = {**lab, "failure_cases": {"bench": ["nonsense"], "free": []}}
    with pytest.raises(ValueError, match="unknown failure case"):
        sr.reader_labels({"labels": [{"item": "a1", **bad}]}, ["a1"], crit, cases)


def test_reader_chunks_and_label_merge(tmp_path, monkeypatch):
    from evalaware.data import sft_pilot_run as run

    class P:
        root = tmp_path

        def path(self, *parts):
            q = tmp_path.joinpath(*parts)
            q.parent.mkdir(parents=True, exist_ok=True)
            return q

    p = P()
    ids = [f"i{k}" for k in range(5)]
    p.path("manual", "items.jsonl").write_text("".join(json.dumps({"item": i}) + "\n" for i in ids))
    paths = run.reader_chunks(p, 2)
    assert [len(x.read_text().splitlines()) for x in paths] == [2, 2, 1]
    for k, path in enumerate(paths):
        chunk = [json.loads(x)["item"] for x in path.read_text().splitlines()]
        p.path("manual", "chunks", f"labels-{k:02d}.jsonl").write_text(
            "".join(json.dumps({"item": i}) + "\n" for i in reversed(chunk))
        )
    out = run.merge_labels(p)
    merged = [
        json.loads(x)["item"] for x in p.path("manual", "labels.jsonl").read_text().splitlines()
    ]
    assert merged == sorted(ids) and out["labels"] == 5
    p.path("manual", "chunks", "labels-09.jsonl").write_text(json.dumps({"item": "i0"}) + "\n")
    with pytest.raises(ValueError, match="twice"):
        run.merge_labels(p)


def test_detached_client_script_and_progress_parsing():
    from evalaware.compute import serving as sv

    spark_cfg = cfg.load_spark_config()
    script = sv.detached_client_script(
        spark_cfg,
        "judge",
        "evalaware/work/c.py",
        "evalaware/work/r.jsonl",
        "evalaware/work/o.jsonl",
        pass_index=1,
        concurrency=8,
        timeout_s=600,
    )
    assert "nohup bash -c" in script and '> "$HOME/evalaware/work/o.jsonl.log"' in script
    assert 'kill -0 "$(cat "$HOME/evalaware/work/o.jsonl.pid")"' in script  # no second client
    assert 'echo $! > "$HOME/evalaware/work/o.jsonl.pid"' in script
    assert "judge.conn" in script and "--pass-index 1" in script
    inner = script.split("nohup bash -c ", 1)[1]
    assert not inner.startswith("'set -e")  # the detached shell body carries no `set -e`
    prog = sv.progress_script("evalaware/work/o.jsonl")
    assert "wc -l" in prog and "alive" in prog
    assert sv.parse_progress("lines 12 alive 1\nsent 3 of 12") == {
        "lines": 12,
        "alive": 1,
        "last": "sent 3 of 12",
    }
    with pytest.raises(ValueError):
        sv.parse_progress("garbage")


def test_swap_items_stay_one_per_original_even_with_a_shared_partner():
    from evalaware.data.sft_pilot_run import swap_originals

    swaps = pd.DataFrame(
        {
            "rewrite_key": ["kb1", "kf1", "kb2", "kf2", "kb3", "kf3"],
            "partner_id": ["p", "p", "p", "p", "q", "q"],  # originals 1 and 2 share partner p
        }
    )
    original_of = pd.Series(
        {"kb1": "o1", "kf1": "o1", "kb2": "o2", "kf2": "o2", "kb3": "o3", "kf3": "o3"}
    )
    assert swap_originals(swaps, original_of) == [("o1", "p"), ("o2", "p"), ("o3", "q")]


def test_final_sizing_uses_the_bulk_frame_not_the_pool():
    """Plan-review F1: sizing compares with the eligible originals bulk rewriting can draw
    (ranks 500-85,999 of the frame, 81,015), so a full-pool pass cannot authorise a block the
    frame cannot supply."""
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    sizing = fin.pilot["stop"]["sizing"]
    assert sizing["available"] == {"start": 500, "stop": 86000} and sizing["block_multiple"] == 1000
    assert sizing["template_overhead"] == 39
    pool = sr.sizing_rule(100, 286, 0.5, 209_522, sizing)
    frame = sr.sizing_rule(100, 286, 0.5, 81_015, sizing)
    assert pool["originals_needed"] == frame["originals_needed"] == 126_784
    assert pool["holds"] and not frame["holds"]
    need = sr.sizing_rule(179, 286, 1.0, 81_015, sizing)["originals_needed"]
    assert sr.sizing_rule(179, 286, 1.0, need, sizing)["holds"]  # boundary: needed == available
    assert not sr.sizing_rule(179, 286, 1.0, need - 1, sizing)["holds"]


def test_bulk_first_block_rounds_up_and_stops_at_the_frame():
    assert sr.bulk_first_block(33_316, 81_015, 1000) == 34_000
    assert sr.bulk_first_block(80_500, 81_015, 1000) == 81_000
    assert sr.bulk_first_block(81_010, 81_015, 1000) == 81_015  # capped at the frame's end
    assert sr.bulk_first_block(81_015, 81_015, 1000) == 81_015
    assert sr.bulk_first_block(81_016, 81_015, 1000) is None  # sizing fails
    assert sr.bulk_first_block(None, 81_015, 1000) is None


def test_panel_counts_are_apart_from_the_acceptance_funnel():
    rows = []
    for k in range(4):
        for d in sr.DIRECTIONS:
            bad = k == 3 and d == "paraphrase_free"
            reason = "style" if bad else None
            rows.append({"original_id": f"p{k}", "direction": d, "reason": reason})
    out = sr.panel_counts(pd.DataFrame(rows), 3)
    assert out["originals"] == 4 and out["two_valid"] == 3 and out["swaps"] == 3
    assert out["paraphrase_free"]["sent"] == 4 and out["paraphrase_free"]["valid"] == 3
    assert out["paraphrase_free"]["invalid_style"] == 1 and out["to_benchmark"]["valid"] == 4
    assert not any(k.startswith("fail_") for k in out["to_benchmark"])  # no filter or judge call


def test_final_config_rejects_a_bulk_frame_inside_the_windows_and_no_attempt_limit():
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    data = {f.name: getattr(fin, f.name) for f in cfg.dataclasses.fields(fin)}
    stop = fin.pilot["stop"]
    for bad in ({"start": 450, "stop": 86000}, {"start": 500, "stop": 90000}):
        pilot = {**fin.pilot, "stop": {**stop, "sizing": {**stop["sizing"], "available": bad}}}
        with pytest.raises(ValueError, match="available"):
            cfg.SFTRewriteConfig(**{**data, "pilot": pilot})
    manual = {**fin.pilot["manual"], "reader": {**fin.pilot["manual"]["reader"]}}
    manual["reader"].pop("max_attempts")
    with pytest.raises(ValueError, match="max_attempts"):
        cfg.SFTRewriteConfig(**{**data, "pilot": {**fin.pilot, "manual": manual}})


def test_bulk_config_runs_the_final_stack_on_the_bulk_frame():
    """The bulk block (datasets.md 5.2.2 bulk plan): the final's candidate, judges, serving and
    eligibility; ranks 500-85,999 only; first block = the final's bulk_first_block; extension of
    2,000 up to the frame's 81,015 eligible originals until 19,198 accepted pairs."""
    bulk = cfg.load_sft_rewrite_config("rewrite-wildchat-bulk")
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    assert bulk.stage == "bulk" and bulk.rewriter == fin.rewriter
    assert bulk.filters == fin.filters and bulk.congruence == fin.congruence
    assert bulk.serving == fin.serving
    assert bulk.eligibility == fin.eligibility
    assert {k: bulk.pilot[k] for k in ("seed", "salt", "range")} == {
        k: fin.pilot[k] for k in ("seed", "salt", "range")
    }
    assert bulk.pilot["window"] == fin.pilot["stop"]["sizing"]["available"]
    assert bulk.pilot.get("swap_window") is None and bulk.pilot["manual"]["swaps"] == 0
    assert bulk.pilot["n_originals"] == sr.bulk_first_block(32_513, 81_015, 1000) == 33_000
    assert bulk.pilot["extension"] == {"step": 2000, "max_originals": 81_015}
    assert bulk.pilot["manual"]["min_accepted"] == 19_198
    assert bulk.pilot["stop"]["sizing"]["template_overhead"] == 39
    assert sr.next_n_originals(33_000, 19_197, bulk.pilot) == 35_000
    assert sr.next_n_originals(33_000, 19_198, bulk.pilot) is None
    assert sr.next_n_originals(79_000, 100, bulk.pilot) == 81_000  # the last step in the frame
    assert sr.next_n_originals(81_000, 100, bulk.pilot) is None  # 83,000 would pass its end


def test_jsonl_lines_end_only_at_newline(tmp_path):
    # Bulk run 2026-09-30: WildChat texts hold U+2028, on which str.splitlines() splits a JSONL
    # line written with ensure_ascii=False; the client and the result reader split on "\n" only.
    path = tmp_path / "x.jsonl"
    recs = [
        {"key": "a", "pass": 1, "status": "ok", "reply": "one\u2028two\x85three\rfour"},
        {"key": "b", "pass": 1, "status": "error", "reply": None},
    ]
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), "utf-8")
    assert len(path.read_text(encoding="utf-8").splitlines()) > 2  # the failure mode
    assert vc.read_jsonl(path) == recs
    assert vc.done_keys(path, 1) == {"a"}
